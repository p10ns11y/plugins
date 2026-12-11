"""Anonymous downloads. The token file is never read or written."""

from __future__ import annotations

import hashlib
import os
import struct
import tarfile
import urllib.error
import urllib.request
from pathlib import Path

from audit import AuditError, audit_by_suffix, audit_gguf, audit_safetensors, check_pin

CHUNK = 1024 * 1024


def _opener() -> urllib.request.OpenerDirector:
    class StripAuth(urllib.request.BaseHandler):
        def http_request(self, request):
            if request.has_header("Authorization"):
                request.remove_header("Authorization")
            return request

        https_request = http_request

    return urllib.request.build_opener(StripAuth)


def map_http_status(status: int, url: str) -> None:
    if status in (401, 403):
        raise AuditError(
            f"anonymous download was refused ({status}) for {url}. Do not edit the token file."
        )
    if status != 200:
        raise AuditError(f"download failed ({status}) for {url}")


def download_pinned(url: str, dest: Path, pin: dict, free_bytes: int, floor: int) -> str:
    """Stream url to dest and return the content sha256."""
    if free_bytes - pin["size"] < floor:
        raise AuditError("free disk would fall below 10 GiB")
    dest.parent.mkdir(parents=True, exist_ok=True)
    partial = dest.with_name(dest.name + ".partial")
    request = urllib.request.Request(url, headers={"User-Agent": "local-open-weights"})
    try:
        with _opener().open(request, timeout=120) as response:
            map_http_status(getattr(response, "status", 200), url)
            with partial.open("wb") as handle:
                while True:
                    block = response.read(CHUNK)
                    if not block:
                        break
                    handle.write(block)
        digest = match_pin_file(partial, pin)
        audit_path(partial, pin["path"])
        os.replace(partial, dest)
        return digest
    except urllib.error.HTTPError as exc:
        partial.unlink(missing_ok=True)
        map_http_status(exc.code, url)
        raise AuditError(f"download failed ({exc.code})") from exc
    except Exception:
        partial.unlink(missing_ok=True)
        raise


def match_pin_file(path: Path, pin: dict) -> str:
    size = path.stat().st_size
    if size != pin["size"]:
        raise AuditError(f"{pin['path']}: size {size} != {pin['size']}")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            block = handle.read(CHUNK)
            if not block:
                break
            digest.update(block)
    data_sha = digest.hexdigest()
    pinned = pin.get("sha256")
    if not isinstance(pinned, str) or len(pinned) != 64:
        raise AuditError(f"{pin['path']}: sha256 is required")
    if data_sha != pinned:
        raise AuditError(f"{pin['path']}: sha256 does not match")
    if pin["kind"] == "lfs":
        return data_sha
    if pin["kind"] != "git":
        raise AuditError(f"{pin['path']}: unknown pin kind")
    blob = hashlib.sha1()
    blob.update(f"blob {size}\0".encode("ascii"))
    with path.open("rb") as handle:
        while True:
            block = handle.read(CHUNK)
            if not block:
                break
            blob.update(block)
    if blob.hexdigest() != pin["git_blob_sha1"]:
        raise AuditError(f"{pin['path']}: git blob sha1 does not match")
    return data_sha


def require_existing(path: Path, pin: dict) -> str:
    """Check a file that is already on disk. A mismatch stops the run."""
    try:
        digest = match_pin_file(path, pin)
    except AuditError as exc:
        raise AuditError(
            f"{pin['path']} is already on disk and failed its hash. "
            "Stopping so the change can be investigated. "
            f"{exc}"
        ) from exc
    audit_path(path, pin["path"])
    return digest


def audit_path(path: Path, label: str) -> None:
    """Format-check a file on disk. Large safetensors and GGUF files stay streamed."""
    lower = label.lower()
    size = path.stat().st_size
    with path.open("rb") as handle:
        if lower.endswith(".gguf"):
            audit_gguf(handle.read(8), label)
            return
        if lower.endswith(".safetensors"):
            head = handle.read(8)
            if len(head) < 8:
                raise AuditError(f"{label}: safetensors header truncated")
            header_len = struct.unpack("<Q", head)[0]
            header = handle.read(header_len)
            audit_safetensors(head + header, label, total_size=size)
            return
        data = handle.read()
    audit_by_suffix(data, label)


def check_bytes(data: bytes, pin: dict) -> str:
    digest = check_pin(data, pin)
    audit_by_suffix(data, pin["path"])
    return digest


def hf_url(repo: str, revision: str, path: str) -> str:
    return f"https://huggingface.co/{repo}/resolve/{revision}/{path}"


def github_release_url(repo: str, tag: str, filename: str) -> str:
    return f"https://github.com/{repo}/releases/download/{tag}/{filename}"


def extract_tar(archive: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive) as handle:
        handle.extractall(dest, filter="data")
