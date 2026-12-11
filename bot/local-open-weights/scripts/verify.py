#!/usr/bin/env python3
"""Run one small check per installed model and record pass or fail."""

from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from audit import AuditError
from catalog import ROOT, load_pins
from fetch import audit_path, download_pinned, hf_url
from manifest import render
from score import city_json, completion, letters, ranking, similarity, speech
from serve import BIND_HOST, acquire_run_lock, minicpm_body, release_run_lock, server_command

# Packages below are imported inside the checks. They live in the models venv,
# which does not exist when this file is only compiled.


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check installed local models")
    parser.add_argument("--models-dir", type=Path)
    parser.add_argument("--clip", type=Path)
    return parser.parse_args(argv)


def wait_port(port: int, proc: subprocess.Popen[bytes]) -> None:
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise AuditError("server exited before it listened")
        try:
            with socket.create_connection((BIND_HOST, port), 1):
                return
        except OSError:
            time.sleep(0.4)
    raise AuditError("server did not listen on 127.0.0.1")


def stop(proc: subprocess.Popen[bytes]) -> None:
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


def post(port: int, path: str, body: dict) -> dict:
    request = urllib.request.Request(
        f"http://{BIND_HOST}:{port}{path}",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise AuditError("server returned a non-object")
    return payload


def chat(port: int, body: dict) -> str:
    payload = post(port, "/v1/chat/completions", body)
    return str(payload["choices"][0]["message"]["content"])


def run_server(command: list[str], port: int, body: dict, path: str = "/v1/chat/completions") -> str:
    proc = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        wait_port(port, proc)
        if path == "/v1/chat/completions":
            return chat(port, body)
        payload = post(port, path, body)
        return str(payload.get("content", ""))
    finally:
        stop(proc)


def check_minicpm(root: Path, server: Path) -> tuple[bool, str]:
    model = root / "weights" / "minicpm" / "MiniCPM5-2B-Q4_K_M.gguf"
    text = run_server(
        server_command(server, model, 18080),
        18080,
        minicpm_body('Return only a JSON object {"city":"Stockholm"}.'),
    )
    return city_json(text), text


def check_harrier(model_dir: Path) -> tuple[bool, str]:
    import torch
    from transformers import AutoModel, AutoTokenizer

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, trust_remote_code=False)
    model = AutoModel.from_pretrained(model_dir, local_files_only=True, trust_remote_code=False)
    model.eval()
    model.to(device)

    def vector(text: str) -> torch.Tensor:
        batch = tokenizer(text, return_tensors="pt")
        batch = {key: value.to(device) for key, value in batch.items()}
        with torch.no_grad():
            hidden = model(**batch).last_hidden_state[0, -1]
        return hidden / hidden.norm()

    close = float(torch.dot(vector("The cat sits on the mat"), vector("Katten sitter på mattan")))
    far = float(torch.dot(vector("The cat sits on the mat"), vector("The stock market closed higher today")))
    return similarity(close, far), f"close={close:.4f} far={far:.4f}"


def onnx_file(model_dir: Path) -> Path:
    quant = model_dir / "onnx" / "model_quantized.onnx"
    if quant.exists():
        return quant
    return model_dir / "onnx" / "model.onnx"


def check_reranker(model_dir: Path) -> tuple[bool, str]:
    import numpy as np
    import onnxruntime
    from transformers import AutoTokenizer

    session = onnxruntime.InferenceSession(str(onnx_file(model_dir)), providers=["CPUExecutionProvider"])
    tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, trust_remote_code=False)
    query = "What is the capital of Sweden?"
    passages = [
        "Stockholm is the capital of Sweden.",
        "Bananas grow in warm climates.",
        "The piano has 88 keys.",
    ]

    def one(passage: str) -> float:
        encoded = tokenizer(query, passage, return_tensors="np", truncation=True, max_length=256)
        feeds = {}
        for item in session.get_inputs():
            if item.name in encoded:
                feeds[item.name] = encoded[item.name]
        value = np.asarray(session.run(None, feeds)[0]).reshape(-1)[0]
        return float(value)

    scores = [one(passage) for passage in passages]
    return ranking(scores), " ".join(f"{score:.4f}" for score in scores)


def check_ocr(root: Path, server: Path) -> tuple[bool, str]:
    model = root / "weights" / "paddleocr" / "PaddleOCR-VL-1.8-GGUF.gguf"
    mmproj = root / "weights" / "paddleocr" / "PaddleOCR-VL-1.8-GGUF-mmproj.gguf"
    image = base64.b64encode((ROOT / "fixtures" / "letters.png").read_bytes()).decode("ascii")
    body = {
        "model": "local",
        "temperature": 0,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Read the letters in the image."},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image}"}},
                ],
            }
        ],
    }
    text = run_server(server_command(server, model, 18081, mmproj), 18081, body)
    return letters(text), text


def ensure_clip(root: Path, clip: Path | None, torch_kind: str, pins: dict) -> Path:
    if clip is not None:
        return clip
    dest_dir = root / "clip"
    dest_dir.mkdir(parents=True, exist_ok=True)
    spec = pins["speech_clip"]
    for pin in spec["files"]:
        target = dest_dir / Path(pin["path"]).name
        if not target.exists():
            download_pinned(
                hf_url(spec["repo"], spec["revision"], pin["path"]),
                target,
                pin,
                shutil.disk_usage(root).free,
                pins["disk_floor_bytes"],
            )
        audit_path(target, pin["path"])
    wav = dest_dir / "phrase.wav"
    if wav.exists():
        return wav
    venv = root / "clip-venv"
    py = venv / "bin" / "python"
    if not py.exists():
        subprocess.check_call([sys.executable, "-m", "venv", str(venv)])
        index = pins["cpu_wheel_index"] if torch_kind == "cpu" else "https://pypi.org/simple"
        req = dest_dir / "requirements.txt"
        req.write_text(spec["package"] + "\n", encoding="utf-8")
        command = [str(py), "-m", "pip", "install"]
        if torch_kind == "cpu":
            command.extend(["--index-url", index, "--extra-index-url", "https://pypi.org/simple"])
        command.extend(["-r", str(req)])
        subprocess.check_call(command)
    voice = dest_dir / "sv_SE-nst-medium.onnx"
    subprocess.run(
        [str(venv / "bin" / "piper"), "--model", str(voice), "--output_file", str(wav)],
        input=spec["phrase"].encode("utf-8"),
        check=True,
    )
    return wav


def check_speech(model_dir: Path, clip: Path, runtime: str) -> tuple[bool, str]:
    if runtime == "onnx":
        import onnx_asr

        model = onnx_asr.load_model(path=str(model_dir), quantization="int8")
        text = str(model.recognize(str(clip)))
    else:
        from parakeet_mlx.utils import from_config

        config = json.loads((model_dir / "config.json").read_text(encoding="utf-8"))
        model = from_config(config)
        model.load_weights(str(model_dir / "model.safetensors"))
        text = str(model.transcribe(str(clip)).text)
    return speech(text), text


def check_heavy(root: Path, model_id: str, filename: str, server: Path) -> tuple[bool, str]:
    model = root / "weights" / model_id / filename
    text = run_server(
        server_command(server, model, 18082),
        18082,
        {"prompt": "Skriv hej.", "n_predict": 32, "temperature": 0},
        "/completion",
    )
    return completion(text), text


def find_server(root: Path) -> Path:
    matches = [path for path in (root / "runtimes").rglob("llama-server") if path.is_file()]
    if not matches:
        raise AuditError("llama-server is not installed")
    return matches[0]


def rewrite(root: Path, state: dict) -> None:
    text = render(state["header"], state["files"], state["checks"])
    lines = ["", "## Verify", "", "| Model | Result | Seconds |", "|---|---|---|"]
    for row in state["verify"]:
        lines.append(f"| {row['model']} | {row['result']} | {row['seconds']} |")
    lines.append("")
    (root / "manifest.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    (root / "MANIFEST.md").write_text(text + "\n".join(lines), encoding="utf-8")


def dispatch(root: Path, model_id: str, server: Path, clip: Path | None, pins: dict, torch_kind: str) -> tuple[bool, str]:
    weights = root / "weights"
    if model_id == "minicpm":
        return check_minicpm(root, server)
    if model_id == "harrier":
        return check_harrier(weights / "harrier")
    if model_id == "reranker":
        return check_reranker(weights / "reranker")
    if model_id == "paddleocr":
        return check_ocr(root, server)
    if model_id == "speech":
        runtime = "mlx" if (weights / "speech" / "model.safetensors").exists() else "onnx"
        wav = ensure_clip(root, clip, torch_kind, pins)
        return check_speech(weights / "speech", wav, runtime)
    if model_id == "hence":
        return check_heavy(root, "hence", "gguf/hence-mini-4b-Q4_K_M.gguf", server)
    if model_id == "ornith":
        return check_heavy(root, "ornith", "ornith-Q4_K_M.gguf", server)
    if model_id == "gemma":
        return check_heavy(root, "gemma", "gemma-Q4_K_M.gguf", server)
    if model_id == "layout":
        return True, "hash-pinned format exception"
    raise AuditError(f"unknown model {model_id}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    root = args.models_dir or (Path.home() / "models" / "local-open-weights")
    venv_python = root / "venv" / "bin" / "python"
    if venv_python.exists() and Path(sys.prefix).resolve() != (root / "venv").resolve():
        os.execv(str(venv_python), [str(venv_python), str(Path(__file__).resolve()), *sys.argv[1:]])
    state_path = root / "manifest.json"
    if not state_path.exists():
        raise AuditError("manifest.json is missing; run install first")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    pins = load_pins()
    server = find_server(root)
    small = state["header"].get("small_machine", False)
    # Older manifests omit the flag. Recompute from the header note is unnecessary;
    # install writes it below. Fall back to false when absent.
    lock = root / "run.lock"
    torch_kind = state["header"]["torch"]
    for row in state["verify"]:
        acquire_run_lock(lock, small)
        started = time.monotonic()
        try:
            ok, detail = dispatch(root, row["model"], server, args.clip, pins, torch_kind)
            row["result"] = "pass" if ok else "fail"
            row["seconds"] = f"{time.monotonic() - started:.3f}"
            row["detail"] = detail
        except (AuditError, OSError, subprocess.CalledProcessError, TimeoutError, KeyError) as exc:
            row["result"] = "fail"
            row["seconds"] = f"{time.monotonic() - started:.3f}"
            row["detail"] = str(exc)
        finally:
            release_run_lock(lock)
        print(f"{row['model']} {row['result']} {row['seconds']}")
    rewrite(root, state)
    failed = [row["model"] for row in state["verify"] if row["result"] != "pass"]
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AuditError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
