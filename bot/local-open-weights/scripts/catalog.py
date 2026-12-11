"""Pinned repos, profiles, and the install plan."""

from __future__ import annotations

import json
from pathlib import Path

from audit import AuditError

ROOT = Path(__file__).resolve().parents[1]
PINS_PATH = ROOT / "pins.json"
ALLOWED_SUFFIXES = {
    ".safetensors",
    ".gguf",
    ".onnx",
    ".json",
    ".txt",
    ".model",
    ".jinja",
    ".yml",
    ".pdiparams",
    "LICENSE",
    "NOTICE",
}


def load_pins(path: Path = PINS_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _suffix(path: str) -> str:
    name = path.rsplit("/", 1)[-1]
    if name in {"LICENSE", "NOTICE"}:
        return name
    dot = name.rfind(".")
    if dot < 0:
        raise AuditError(f"{path}: missing suffix")
    return name[dot:]


def _file_pins(model: dict) -> list[dict]:
    found = list(model.get("files", []))
    found.extend(model.get("common", []))
    for variant in model.get("variants", {}).values():
        if isinstance(variant, dict):
            found.extend(variant["files"])
        else:
            found.extend(variant)
    return found


def _repo_specs(model: dict) -> list[dict]:
    specs = []
    if "repo" in model:
        specs.append(model)
    for variant in model.get("variants", {}).values():
        if isinstance(variant, dict) and "repo" in variant:
            specs.append(variant)
    return specs


def _check_revision(label: str, spec: dict, refused: set[str]) -> None:
    if spec["repo"] in refused:
        raise AuditError(f"{label}: refused repo {spec['repo']}")
    revision = spec["revision"]
    if len(revision) != 40 or any(ch not in "0123456789abcdef" for ch in revision):
        raise AuditError(f"{label}: revision is not a full commit")


def _check_file(pin: dict, suffixes: set[str]) -> None:
    suffix = _suffix(pin["path"])
    if suffix in suffixes or suffix not in ALLOWED_SUFFIXES:
        raise AuditError(f"{pin['path']}: suffix is not allowed")
    if ".." in pin["path"].split("/"):
        raise AuditError(f"{pin['path']}: path escapes the repo")
    digest = pin.get("sha256")
    if not isinstance(digest, str) or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
        raise AuditError(f"{pin['path']}: sha256 is required")
    if pin["kind"] == "git" and len(pin["git_blob_sha1"]) != 40:
        raise AuditError(f"{pin['path']}: git blob")


def validate_pins(pins: dict) -> None:
    refused = {item["repo"] for item in pins["refused"]}
    suffixes = set(pins["refused_suffixes"])
    for model_id, model in pins["models"].items():
        for spec in _repo_specs(model):
            _check_revision(model_id, spec, refused)
        for pin in _file_pins(model):
            _check_file(pin, suffixes)
    clip = pins.get("speech_clip")
    if not isinstance(clip, dict) or not clip.get("files"):
        raise AuditError("speech clip pins are missing")
    _check_revision("speech_clip", clip, refused)
    for pin in clip["files"]:
        _check_file(pin, suffixes)
    for build in pins["llama"]["builds"].values():
        if len(build["sha256"]) != 64:
            raise AuditError("llama.cpp digest")
    if len(pins["llama"]["commit"]) != 40:
        raise AuditError("llama.cpp commit")


def source_for(model_id: str, target: str, pins: dict) -> dict:
    model = pins["models"][model_id]
    if model_id == "speech":
        key = pins["targets"][target]["speech"]
        return model["variants"][key]
    if model_id == "reranker":
        key = pins["targets"][target]["reranker"]
        files = list(model["common"]) + list(model["variants"][key])
        return {
            "repo": model["repo"],
            "revision": model["revision"],
            "license": model["license"],
            "files": files,
        }
    return model


def bytes_for(spec: dict) -> int:
    total = sum(item["size"] for item in spec["files"])
    total += int(spec.get("quant_work_bytes", 0))
    return total


def plan(
    target: str,
    profile: str | None,
    mem_bytes: int,
    free_bytes: int,
    with_layout: bool,
    gemma: str,
    pins: dict | None = None,
) -> dict:
    """Decide which models to fetch. gemma is auto, yes, or no."""
    pins = pins if pins is not None else load_pins()
    validate_pins(pins)
    if target not in pins["targets"]:
        raise AuditError(f"unknown target {target}")
    chosen = profile or pins["targets"][target]["default_profile"]
    if chosen not in pins["profiles"]:
        raise AuditError(f"unknown profile {chosen}")
    if gemma not in ("auto", "yes", "no"):
        raise AuditError("gemma must be auto, yes, or no")
    names = list(pins["profiles"][chosen])
    notes: list[str] = []
    if "gemma" in names:
        include = gemma == "yes" or (gemma == "auto" and mem_bytes >= pins["gemma_min_bytes"])
        if not include:
            names.remove("gemma")
            if gemma == "yes":
                raise AuditError("Gemma 4 12B was requested and this machine is below 22 GiB")
            notes.append("Gemma 4 12B skipped: memory is below 22 GiB")
    if with_layout:
        if "paddleocr" not in names:
            raise AuditError("the layout file is only available with paddleocr")
        names.append("layout")
    need = 0
    selected = []
    for name in names:
        spec = source_for(name, target, pins)
        need += bytes_for(spec)
        selected.append({"id": name, "spec": spec})
    llama = pins["llama"]["builds"][pins["targets"][target]["llama"]]
    need += llama["size"]
    if "ornith" in names or "gemma" in names:
        need += 80_000_000
    floor = pins["disk_floor_bytes"]
    if free_bytes - need < floor:
        raise AuditError(
            f"free disk would fall below 10 GiB (free {free_bytes}, need {need})"
        )
    return {
        "target": target,
        "profile": chosen,
        "models": selected,
        "llama": llama,
        "need_bytes": need,
        "small_machine": mem_bytes < pins["small_machine_bytes"],
        "notes": notes,
        "torch": pins["targets"][target]["torch"],
        "speech_runtime": pins["targets"][target]["speech"],
    }
