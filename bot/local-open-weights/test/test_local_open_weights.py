"""Offline checks for pins, format auditors, and the install plan."""

from __future__ import annotations

import hashlib
import json
import struct
import tarfile
import tempfile
import unittest
from pathlib import Path

from audit import (
    AuditError,
    audit_gguf,
    audit_onnx,
    audit_paddle,
    audit_safetensors,
    check_pin,
    git_blob_sha1,
    require_exception_audit,
)
from catalog import load_pins, plan, validate_pins
from fetch import extract_tar, require_existing
from manifest import POLICY, render
from score import city_json, completion, letters, ranking, similarity, speech
from serve import assert_user_dir, minicpm_body, pip_command, server_command

ROOT = Path(__file__).resolve().parents[1]
GIB = 1024 ** 3


def varint(value: int) -> bytes:
    out = bytearray()
    while True:
        piece = value & 0x7F
        value >>= 7
        if value:
            out.append(piece | 0x80)
        else:
            out.append(piece)
            return bytes(out)


def field_bytes(number: int, payload: bytes) -> bytes:
    return varint((number << 3) | 2) + varint(len(payload)) + payload


def field_varint(number: int, value: int) -> bytes:
    return varint((number << 3) | 0) + varint(value)


def onnx_model(op_type: bytes, domain: bytes = b"", external: bool = False) -> bytes:
    node = field_bytes(4, op_type)
    if domain:
        node += field_bytes(7, domain)
    graph = field_bytes(1, node)
    if external:
        graph += field_bytes(5, field_varint(14, 1))
    opset = field_bytes(8, field_varint(2, 17))
    return field_bytes(7, graph) + opset


class PinsTest(unittest.TestCase):
    def test_pins_match_the_checked_revisions(self) -> None:
        pins = load_pins()
        validate_pins(pins)
        models = pins["models"]
        self.assertTrue(models["minicpm"]["revision"].startswith("8ad02b7"))
        self.assertTrue(models["harrier"]["revision"].startswith("f9b9dc8"))
        self.assertTrue(models["reranker"]["revision"].startswith("71cee4b"))
        self.assertTrue(models["paddleocr"]["revision"].startswith("160d75a"))
        self.assertTrue(models["speech"]["variants"]["mlx"]["revision"].startswith("7b4d528"))
        self.assertTrue(models["speech"]["variants"]["onnx"]["revision"].startswith("63730c6"))
        digest = pins["llama"]["builds"]["cpu"]["sha256"]
        self.assertTrue(digest.startswith("9dfd0678"))
        self.assertTrue(digest.endswith("e9b"))
        self.assertEqual(pins["llama"]["commit"], "88405c1afe4557e6e90e078650d94d61a3a568aa")
        self.assertEqual(pins["refused"][0]["repo"], "KlangAI/pianissimo-sv")

    def test_refused_suffix_and_repo(self) -> None:
        pins = load_pins()
        pins["models"]["minicpm"]["files"].append(
            {"path": "bad.nemo", "size": 4, "kind": "lfs", "sha256": "ab" * 32}
        )
        with self.assertRaises(AuditError):
            validate_pins(pins)

    def test_profiles(self) -> None:
        pins = load_pins()
        free = 400 * GIB
        light = plan("mac-mini", None, 16 * GIB, free, False, "auto", pins)
        self.assertEqual(light["profile"], "light-services")
        self.assertEqual(
            [item["id"] for item in light["models"]],
            ["minicpm", "harrier", "reranker", "paddleocr", "speech"],
        )
        self.assertEqual(light["speech_runtime"], "mlx")
        self.assertTrue(light["small_machine"])
        box = plan("box", None, 32 * GIB, free, False, "auto", pins)
        self.assertEqual(box["profile"], "cpu-box")
        self.assertNotIn("paddleocr", [item["id"] for item in box["models"]])
        self.assertEqual(box["torch"], "cpu")
        heavy = plan("laptop-1", None, 16 * GIB, free, False, "auto", pins)
        self.assertEqual(heavy["profile"], "heavy-local")
        names = [item["id"] for item in heavy["models"]]
        self.assertEqual(names, ["ornith", "hence"])
        self.assertTrue(any("22 GiB" in note for note in heavy["notes"]))
        heavy_ram = plan("laptop-1", None, 32 * GIB, free, False, "auto", pins)
        self.assertIn("gemma", [item["id"] for item in heavy_ram["models"]])
        with self.assertRaises(AuditError):
            plan("box", "cpu-box", 32 * GIB, 11 * GIB, False, "auto", pins)
        with self.assertRaises(AuditError):
            plan("box", "cpu-box", 32 * GIB, free, True, "auto", pins)


class FormatTest(unittest.TestCase):
    def test_safetensors_and_gguf(self) -> None:
        meta = {"t": {"dtype": "U8", "shape": [1], "data_offsets": [0, 1]}}
        raw = json.dumps(meta).encode("utf-8")
        good = struct.pack("<Q", len(raw)) + raw + b"\x00"
        audit_safetensors(good, "weights.safetensors")
        with self.assertRaises(AuditError):
            audit_safetensors(b"\x80\x04junk", "weights.safetensors")
        audit_gguf(b"GGUF" + struct.pack("<I", 3), "model.gguf")
        with self.assertRaises(AuditError):
            audit_gguf(b"GGML" + struct.pack("<I", 3), "model.gguf")

    def test_onnx_domain_and_external_data(self) -> None:
        audit_onnx(onnx_model(b"Identity"), "model.onnx", {"Identity"})
        with self.assertRaises(AuditError):
            audit_onnx(onnx_model(b"Identity", b"com.example"), "model.onnx", {"Identity"})
        with self.assertRaises(AuditError):
            audit_onnx(onnx_model(b"Identity", external=True), "model.onnx", {"Identity"})
        with self.assertRaises(AuditError):
            audit_onnx(onnx_model(b"CustomOp"), "model.onnx", {"Identity"})

    def test_git_blob_pin(self) -> None:
        data = b'{"ok":true}\n'
        pin = {
            "path": "config.json",
            "size": len(data),
            "kind": "git",
            "git_blob_sha1": git_blob_sha1(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        self.assertEqual(check_pin(data, pin), pin["sha256"])

    def test_tar_rejects_escape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "bad.tar"
            with tarfile.open(archive, "w") as handle:
                payload = Path(tmp) / "inside.txt"
                payload.write_text("nope", encoding="utf-8")
                handle.add(payload, arcname="../outside.txt")
            with self.assertRaises(Exception):
                extract_tar(archive, Path(tmp) / "dest")


class CallerTest(unittest.TestCase):
    def test_minicpm_request_disables_thinking(self) -> None:
        body = minicpm_body("hi")
        self.assertEqual(body["chat_template_kwargs"], {"enable_thinking": False})
        self.assertTrue(city_json('note {"city":"Stockholm"} tail'))
        self.assertFalse(city_json("{}"))

    def test_scores(self) -> None:
        self.assertTrue(similarity(0.8, 0.2))
        self.assertTrue(ranking([0.9, 0.1, 0.2]))
        self.assertFalse(ranking([0.1, 0.9, 0.2]))
        self.assertTrue(letters("å ä ö"))
        self.assertTrue(speech("Å Ä Ö är svenska"))
        self.assertTrue(completion("hej"))
        self.assertFalse(completion("  "))

    def test_server_and_pip(self) -> None:
        command = server_command(Path("llama-server"), Path("model.gguf"), 8080)
        self.assertIn("127.0.0.1", command)
        self.assertNotIn("0.0.0.0", command)
        cpu = pip_command(Path("python"), "cpu", Path("req.txt"), "https://download.pytorch.org/whl/cpu", True)
        self.assertIn("https://download.pytorch.org/whl/cpu", cpu)
        self.assertIn("--require-hashes", cpu)
        mac = pip_command(Path("python"), "mps", Path("req.txt"), "https://download.pytorch.org/whl/cpu", True)
        self.assertNotIn("--index-url", mac)
        self.assertIn("--require-hashes", mac)

    def test_models_dir_stays_under_home(self) -> None:
        home = Path("/opt/home")
        self.assertEqual(assert_user_dir(home / "models", home), (home / "models").resolve())
        with self.assertRaises(AuditError):
            assert_user_dir(home / "workspace" / "models", home)
        with self.assertRaises(AuditError):
            assert_user_dir(Path("/tmp/models"), home)

    def test_manifest_records_policy(self) -> None:
        text = render(
            {"target": "box", "profile": "cpu-box", "torch": "cpu", "notes": ["kept"]},
            [
                {
                    "model": "openbmb/MiniCPM5-2B-GGUF",
                    "path": "MiniCPM5-2B-Q4_K_M.gguf",
                    "size": "1",
                    "sha256": "ab",
                    "check": "lfs",
                    "scan": "ok",
                    "verify": "pass",
                    "seconds": "1.250",
                }
            ],
            ["hash"],
        )
        self.assertIn("pass", text)
        self.assertIn("1.250", text)
        self.assertIn("127.0.0.1", text)
        self.assertTrue(any("enable_thinking" in line for line in POLICY))


class PinGapTest(unittest.TestCase):
    def test_every_pin_has_sha256(self) -> None:
        pins = load_pins()
        validate_pins(pins)
        pins["models"]["minicpm"]["files"][0].pop("sha256")
        with self.assertRaises(AuditError):
            validate_pins(pins)

    def test_speech_clip_pins_are_checked(self) -> None:
        pins = load_pins()
        validate_pins(pins)
        self.assertTrue(pins["speech_clip"]["revision"].startswith("a71e68e"))
        pins["speech_clip"]["files"][0].pop("sha256")
        with self.assertRaises(AuditError):
            validate_pins(pins)

    def test_existing_file_hash_mismatch_stops(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_bytes(b"changed")
            pin = {"path": "config.json", "size": 7, "kind": "lfs", "sha256": "ab" * 32}
            with self.assertRaises(AuditError) as caught:
                require_existing(path, pin)
            self.assertIn("already on disk", str(caught.exception))
            self.assertTrue(path.exists())

    def test_layout_audit_is_required(self) -> None:
        record = load_pins()["models"]["layout"]["audit"]
        require_exception_audit(record, "layout")
        self.assertFalse(record["can_execute_code"])
        self.assertEqual(record["scanner_versions"]["picklescan"], "1.0.5")
        self.assertEqual(record["scanner_versions"]["modelscan"], "0.8.8")
        self.assertIn("picklescan", record["auditor"])
        self.assertIn("modelscan", record["auditor"])
        self.assertEqual(record["approved_by"], "owner")
        self.assertEqual(record["approval_ref"], "decision log 2026-12-11")
        self.assertNotIn("'", record["approval_ref"])
        self.assertNotIn('"', record["approval_ref"])
        self.assertIn("Paddle PIR", record["observed_format"])
        self.assertIn("audit.py", record["loader"])
        self.assertNotIn("Pera" + "manathan", json.dumps(record))
        for field in (
            "scanners",
            "scanner_versions",
            "loader",
            "observed_format",
            "can_execute_code",
            "auditor",
            "approved_by",
            "approval_ref",
            "reason",
        ):
            broken = dict(record)
            broken.pop(field)
            with self.assertRaises(AuditError):
                require_exception_audit(broken, "layout")
        executable = dict(record)
        executable["can_execute_code"] = True
        with self.assertRaises(AuditError):
            require_exception_audit(executable, "layout")
        audit_paddle(b"paddle-weights-not-a-pickle", "inference.pdiparams")
        with self.assertRaises(AuditError):
            audit_paddle(b"\x80\x04junk", "inference.pdiparams")

    def test_hashed_locks(self) -> None:
        mac = (ROOT / "requirements-mac.txt").read_text(encoding="utf-8")
        linux = (ROOT / "requirements-linux.lock.txt").read_text(encoding="utf-8")
        piper = (ROOT / "requirements-piper.lock.txt").read_text(encoding="utf-8")
        self.assertIn("torch==2.9.1", mac)
        self.assertIn("mlx==0.32.5", mac)
        self.assertGreater(mac.count("--hash=sha256:"), 100)
        self.assertNotIn("nvidia", mac.lower())
        self.assertIn("torch==2.9.1+cpu", linux)
        self.assertIn("--require-hashes", linux)
        self.assertGreater(linux.count("--hash=sha256:"), 100)
        self.assertNotIn("nvidia", linux.lower())
        self.assertNotIn("cuda", linux.lower())
        packages = [line for line in linux.splitlines() if "==" in line and not line.startswith("#")]
        self.assertGreater(len(packages), 40)
        for line in packages:
            self.assertIn("\\", line)
        self.assertIn("piper-tts==1.9.1", piper)
        self.assertIn("onnxruntime==1.32.0", piper)
        self.assertGreater(piper.count("--hash=sha256:"), 20)


class PublicTextTest(unittest.TestCase):
    def test_public_copy(self) -> None:
        banned_ai = []
        for path in (
            ROOT / "SKILL.md",
            ROOT / "requirements-mac.txt",
            ROOT / "requirements-linux.lock.txt",
            ROOT / "requirements-piper.lock.txt",
        ):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("/" + "workspace", text)
            self.assertNotIn("/" + "home/", text)
            self.assertNotRegex(text, "(?i)\\b" + "de" + "mo" + "\\b")
            self.assertNotRegex(text, "(?i)\\b" + "ga" + "te" + "\\b")
            cleaned = text.replace("KlangAI", "").replace("ornith-ai", "")
            if "AI" in cleaned:
                banned_ai.append(str(path))
        self.assertEqual(banned_ai, [])
        for path in (ROOT / "scripts").rglob("*"):
            if path.name.startswith("test_"):
                continue
            if not path.is_file() or path.suffix not in {".py", ".sh"}:
                continue
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("/" + "workspace", text, path.name)
            self.assertNotIn("/" + "home/", text, path.name)
            self.assertNotIn("0.0.0.0", text, path.name)
            self.assertNotIn("ngrok", text, path.name)
            self.assertNotIn("cloudflared", text, path.name)
            self.assertNotIn("sudo", text, path.name)
            self.assertNotIn("trust_remote_code=True", text, path.name)
            self.assertNotRegex(text, "(?i)\\b" + "de" + "mo" + "\\b")
            self.assertNotRegex(text, "(?i)\\b" + "ga" + "te" + "\\b")
        fetch = (ROOT / "scripts" / "fetch.py").read_text(encoding="utf-8")
        self.assertNotIn("HF_TOKEN", fetch)
        self.assertNotIn(".huggingface", fetch)
        verify = (ROOT / "scripts" / "verify.py").read_text(encoding="utf-8")
        self.assertIn("trust_remote_code=False", verify)


if __name__ == "__main__":
    unittest.main()
