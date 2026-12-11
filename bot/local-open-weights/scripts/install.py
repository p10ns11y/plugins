#!/usr/bin/env python3
"""Install pinned weights, the pinned llama.cpp build, and a local virtualenv."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from audit import AuditError
from catalog import ROOT, load_pins, plan
from fetch import (
    audit_path,
    download_pinned,
    extract_tar,
    github_release_url,
    hf_url,
    match_pin_file,
)
from manifest import render
from serve import assert_user_dir, pip_command, server_command

CHECKS = [
    "Download is anonymous. An HTTP 401 stops the run and the token file is left untouched.",
    "Every file matches the pinned revision and its LFS sha256 or git blob sha1.",
    "Accepted weight types are safetensors, GGUF, and ONNX. A .nemo torch pickle is refused.",
    "Safetensors headers parse, GGUF files start with the magic bytes, and ONNX graphs use standard domains with no external data.",
    "picklescan and modelscan run on each file. A clean scanner result does not replace the format checks.",
    "trust_remote_code is never enabled. Repo Python is not downloaded.",
    "Linux torch comes from the CPU wheel index.",
    "The layout file is optional, hash-pinned, and still refused if it is a pickle.",
    "Free disk stays at or above 10 GiB. Servers bind to 127.0.0.1. No autostart unless asked.",
]


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install pinned local open-weight models")
    parser.add_argument("--target", required=True, choices=("box", "mac-mini", "laptop-1"))
    parser.add_argument("--profile", choices=("light-services", "cpu-box", "heavy-laptop"))
    parser.add_argument("--models-dir", type=Path)
    parser.add_argument("--with-layout", action="store_true")
    parser.add_argument("--gemma", choices=("auto", "yes", "no"), default="auto")
    parser.add_argument("--autostart", action="store_true")
    return parser.parse_args(argv)


def memory_bytes() -> int:
    if sys.platform == "darwin":
        text = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True)
        return int(text.strip())
    for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        if line.startswith("MemTotal:"):
            return int(line.split()[1]) * 1024
    raise AuditError("could not read memory size")


def free_bytes(path: Path) -> int:
    probe = path if path.exists() else path.parent
    return shutil.disk_usage(probe).free


def python_in(venv: Path) -> Path:
    return venv / "bin" / "python"


def unlock(root: Path) -> None:
    if not root.exists():
        return
    for dirpath, _dirnames, filenames in os.walk(root):
        os.chmod(dirpath, 0o755)
        for name in filenames:
            os.chmod(Path(dirpath) / name, 0o644)


def lock(root: Path, executable: bool) -> None:
    if not root.exists():
        return
    file_mode = 0o555 if executable else 0o444
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            os.chmod(Path(dirpath) / name, file_mode)
        os.chmod(dirpath, 0o555)


def install_python(venv: Path, torch_kind: str, pins: dict) -> str:
    subprocess.check_call([sys.executable, "-m", "venv", str(venv)])
    py = python_in(venv)
    requirements = ROOT / ("requirements-linux.lock.txt" if torch_kind == "cpu" else "requirements-mac.txt")
    subprocess.check_call(pip_command(py, torch_kind, requirements, pins["cpu_wheel_index"]))
    freeze = subprocess.check_output([str(py), "-m", "pip", "freeze"], text=True)
    for line in freeze.splitlines():
        name = line.split("==", 1)[0].lower().replace("_", "-")
        if name.startswith("nvidia") or "cuda" in name:
            raise AuditError(f"CUDA package installed: {line}")
    script = (
        "import torch\n"
        f"kind = {torch_kind!r}\n"
        "cuda = getattr(torch.version, 'cuda', None)\n"
        "if kind == 'cpu':\n"
        "    assert str(torch.__version__).endswith('+cpu'), torch.__version__\n"
        "    assert not cuda, cuda\n"
        "else:\n"
        "    assert not str(torch.__version__).endswith('+cpu'), torch.__version__\n"
    )
    subprocess.check_call([str(py), "-c", script])
    return freeze


def scan_file(venv: Path, path: Path, exception: bool) -> str:
    """Run both scanners. A skipped format is not a finding. Exit 1 is."""
    commands = [
        ([str(venv / "bin" / "picklescan"), "-p", str(path)], {0}),
        ([str(venv / "bin" / "modelscan"), "scan", "-p", str(path)], {0, 3}),
    ]
    notes = []
    for command, allowed in commands:
        binary = Path(command[0])
        if not binary.exists():
            raise AuditError(f"missing scanner {binary}")
        proc = subprocess.run(command, capture_output=True, text=True)
        if proc.returncode == 1 or (proc.returncode not in allowed and not exception):
            raise AuditError(f"{binary.name} exited {proc.returncode} for {path.name}")
        notes.append(f"{binary.name}={proc.returncode}")
    return ",".join(notes)


def ensure_llama_source(dest: Path, tag: str, commit: str) -> None:
    if not (dest / ".git").is_dir():
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.check_call(
            [
                "git",
                "clone",
                "--branch",
                tag,
                "--depth",
                "1",
                "https://github.com/ggml-org/llama.cpp.git",
                str(dest),
            ]
        )
    rev = subprocess.check_output(["git", "-C", str(dest), "rev-parse", "HEAD"], text=True).strip()
    if rev != commit:
        raise AuditError(f"llama.cpp commit is {rev}")


def find_tool(root: Path, name: str) -> Path:
    for path in root.rglob(name):
        if path.is_file():
            path.chmod(0o755)
            return path
    raise AuditError(f"missing {name}")


def quantise(python: Path, source: Path, llama_src: Path, quant_bin: Path, out_file: Path) -> str:
    env = os.environ.copy()
    env.pop("HF_TOKEN", None)
    env.pop("HUGGING_FACE_HUB_TOKEN", None)
    env["HF_HUB_OFFLINE"] = "1"
    env["PYTHONPATH"] = str(llama_src)
    f16 = out_file.with_name("model-f16.gguf")
    subprocess.check_call(
        [
            str(python),
            str(llama_src / "convert_hf_to_gguf.py"),
            "--outtype",
            "f16",
            "--outfile",
            str(f16),
            str(source),
        ],
        cwd=llama_src,
        env=env,
    )
    subprocess.check_call([str(quant_bin), str(f16), str(out_file), "Q4_K_M"])
    f16.unlink(missing_ok=True)
    audit_path(out_file, out_file.name)
    return match_local_sha(out_file)


def match_local_sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def fetch_spec(spec: dict, dest: Path, venv: Path, floor: int, exception: bool) -> list[dict]:
    rows = []
    for pin in spec["files"]:
        target = dest / pin["path"]
        if target.exists():
            try:
                digest = match_pin_file(target, pin)
                audit_path(target, pin["path"])
            except AuditError:
                target.unlink(missing_ok=True)
                digest = ""
        else:
            digest = ""
        if not digest:
            digest = download_pinned(
                hf_url(spec["repo"], spec["revision"], pin["path"]),
                target,
                pin,
                free_bytes(target.parent),
                floor,
            )
        rows.append(
            {
                "model": spec["repo"],
                "path": pin["path"],
                "size": str(pin["size"]),
                "sha256": digest,
                "check": pin["kind"],
                "scan": scan_file(venv, target, exception),
                "verify": "not-run",
                "seconds": "-",
            }
        )
    return rows


def write_state(root: Path, header: dict, files: list[dict], verify_rows: list[dict]) -> None:
    payload = {"header": header, "files": files, "verify": verify_rows, "checks": CHECKS}
    (root / "manifest.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    text = render(header, files, CHECKS)
    extra = ["", "## Verify", "", "| Model | Result | Seconds |", "|---|---|---|"]
    for row in verify_rows:
        extra.append(f"| {row['model']} | {row['result']} | {row['seconds']} |")
    extra.append("")
    (root / "MANIFEST.md").write_text(text + "\n".join(extra), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        raise AuditError("do not run as root")
    args = parse_args(argv)
    pins = load_pins()
    default_dir = Path.home() / "models" / "local-open-weights"
    root = assert_user_dir(args.models_dir or default_dir, Path.home())
    chosen = plan(
        args.target,
        args.profile,
        memory_bytes(),
        free_bytes(root if root.exists() else Path.home()),
        args.with_layout,
        args.gemma,
        pins,
    )
    root.mkdir(parents=True, exist_ok=True)
    weights = root / "weights"
    runtimes = root / "runtimes"
    unlock(weights)
    unlock(runtimes)
    freeze = install_python(root / "venv", chosen["torch"], pins)
    (root / "requirements.freeze.txt").write_text(freeze, encoding="utf-8")
    site = next((root / "venv" / "lib").glob("python*/site-packages"))
    sys.path.insert(0, str(site))
    llama_pin = {
        "path": chosen["llama"]["file"],
        "size": chosen["llama"]["size"],
        "sha256": chosen["llama"]["sha256"],
        "kind": "lfs",
    }
    archive = runtimes / chosen["llama"]["file"]
    if not archive.exists():
        download_pinned(
            github_release_url(pins["llama"]["repo"], pins["llama"]["tag"], chosen["llama"]["file"]),
            archive,
            llama_pin,
            free_bytes(runtimes if runtimes.exists() else root),
            pins["disk_floor_bytes"],
        )
    else:
        match_pin_file(archive, llama_pin)
    extract_root = runtimes / "llama-cpp"
    if not extract_root.exists():
        extract_tar(archive, extract_root)
    server = find_tool(extract_root, "llama-server")
    needs_source = any(item["spec"].get("quantize") for item in chosen["models"])
    quant_bin = find_tool(extract_root, "llama-quantize") if needs_source else None
    llama_src = runtimes / "llama.cpp-src"
    if needs_source:
        ensure_llama_source(llama_src, pins["llama"]["tag"], pins["llama"]["commit"])
    files: list[dict] = []
    verify_rows = []
    py = python_in(root / "venv")
    for item in chosen["models"]:
        spec = item["spec"]
        dest = weights / item["id"]
        dest.mkdir(parents=True, exist_ok=True)
        exception = spec.get("exception") == "paddle"
        files.extend(fetch_spec(spec, dest, root / "venv", pins["disk_floor_bytes"], exception))
        produced = ""
        if spec.get("quantize"):
            out = dest / f"{item['id']}-Q4_K_M.gguf"
            if quant_bin is None:
                raise AuditError("missing llama-quantize")
            produced = quantise(py, dest, llama_src, quant_bin, out)
            files.append(
                {
                    "model": spec["repo"],
                    "path": out.name,
                    "size": str(out.stat().st_size),
                    "sha256": produced,
                    "check": "local-quant",
                    "scan": scan_file(root / "venv", out, False),
                    "verify": "not-run",
                    "seconds": "-",
                }
            )
        verify_rows.append({"model": item["id"], "result": "not-run", "seconds": "-"})
    header = {
        "target": chosen["target"],
        "profile": chosen["profile"],
        "torch": chosen["torch"],
        "small_machine": chosen["small_machine"],
        "notes": chosen["notes"]
        + [
            f"llama.cpp {pins['llama']['tag']} {pins['llama']['commit']}",
            "MiniCPM needs enable_thinking false on every request.",
        ],
    }
    if args.autostart:
        unit = Path.home() / ".config" / "systemd" / "user" / "local-open-weights.service"
        write_unit = unit
        write_unit.parent.mkdir(parents=True, exist_ok=True)
        command = server_command(server, weights / "minicpm" / "MiniCPM5-2B-Q4_K_M.gguf", 8080)
        write_unit.write_text(
            "[Unit]\nDescription=local open weights\n\n[Service]\nExecStart="
            + " ".join(command)
            + "\n\n[Install]\nWantedBy=default.target\n",
            encoding="utf-8",
        )
        header["notes"].append("autostart unit written; it is not enabled")
    write_state(root, header, files, verify_rows)
    lock(weights, False)
    lock(runtimes, True)
    print(f"installed {chosen['profile']} for {chosen['target']} at {root}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AuditError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
