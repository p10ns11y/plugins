"""Hash and format checks for pinned weight files."""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path
from typing import Iterable

STANDARD_ONNX_DOMAINS = {
    "",
    "ai.onnx",
    "ai.onnx.ml",
    "ai.onnx.training",
    "ai.onnx.preview.training",
}

SAFETENSORS_DTYPES = {
    "BOOL",
    "U8",
    "I8",
    "U16",
    "I16",
    "U32",
    "I32",
    "U64",
    "I64",
    "F16",
    "BF16",
    "F32",
    "F64",
    "F8_E4M3",
    "F8_E5M2",
    "F8_E8M0",
    "F4",
    "U4",
}


class AuditError(Exception):
    """A file failed a hash or format check."""


def git_blob_sha1(data: bytes) -> str:
    digest = hashlib.sha1()
    digest.update(f"blob {len(data)}\0".encode("ascii"))
    digest.update(data)
    return digest.hexdigest()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require_sha256(pin: dict) -> str:
    """Every pin carries a content sha256. A missing digest is a hard failure."""
    digest = pin.get("sha256")
    if not isinstance(digest, str) or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
        raise AuditError(f"{pin.get('path', 'pin')}: sha256 is required")
    return digest


def check_pin(data: bytes, pin: dict) -> str:
    """Return the content sha256 when the pin matches."""
    pinned = require_sha256(pin)
    if len(data) != pin["size"]:
        raise AuditError(f"{pin['path']}: size {len(data)} != {pin['size']}")
    digest = sha256(data)
    if digest != pinned:
        raise AuditError(f"{pin['path']}: sha256 does not match")
    kind = pin["kind"]
    if kind == "lfs":
        return digest
    if kind == "git":
        blob = git_blob_sha1(data)
        if blob != pin["git_blob_sha1"]:
            raise AuditError(f"{pin['path']}: git blob sha1 does not match")
        return digest
    raise AuditError(f"{pin['path']}: unknown pin kind {kind}")


def reject_pickle(data: bytes, label: str) -> None:
    if data.startswith(b"\x80"):
        raise AuditError(f"{label}: pickle protocol header")
    if data.startswith(b"PK\x03\x04") and (b"data.pkl" in data[:65536] or b".pkl" in data[:65536]):
        raise AuditError(f"{label}: zip contains a pickle")


def audit_safetensors(data: bytes, label: str, total_size: int | None = None) -> None:
    reject_pickle(data, label)
    if len(data) < 8:
        raise AuditError(f"{label}: safetensors header truncated")
    header_len = struct.unpack_from("<Q", data, 0)[0]
    total = len(data) if total_size is None else total_size
    if header_len <= 0 or header_len > 100_000_000 or 8 + header_len > total or 8 + header_len > len(data):
        raise AuditError(f"{label}: safetensors header length")
    raw = data[8 : 8 + header_len]
    if b"pickle" in raw or b"__reduce__" in raw:
        raise AuditError(f"{label}: safetensors header is not a weight header")
    try:
        header = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise AuditError(f"{label}: safetensors header is not JSON") from exc
    if not isinstance(header, dict):
        raise AuditError(f"{label}: safetensors header is not an object")
    data_len = total - 8 - header_len
    for key, value in header.items():
        if key == "__metadata__":
            if not isinstance(value, dict):
                raise AuditError(f"{label}: safetensors metadata is not an object")
            continue
        if not isinstance(value, dict):
            raise AuditError(f"{label}: tensor {key} is not an object")
        dtype = value.get("dtype")
        offsets = value.get("data_offsets")
        if dtype not in SAFETENSORS_DTYPES:
            raise AuditError(f"{label}: tensor {key} dtype {dtype}")
        if (
            not isinstance(offsets, list)
            or len(offsets) != 2
            or not all(isinstance(item, int) and item >= 0 for item in offsets)
            or offsets[1] < offsets[0]
            or offsets[1] > data_len
        ):
            raise AuditError(f"{label}: tensor {key} offsets")


def audit_gguf(data: bytes, label: str) -> None:
    reject_pickle(data, label)
    if len(data) < 8 or data[:4] != b"GGUF":
        raise AuditError(f"{label}: GGUF magic missing")
    version = struct.unpack_from("<I", data, 4)[0]
    if version not in (2, 3):
        raise AuditError(f"{label}: GGUF version {version}")


def _varint(buf: bytes, index: int) -> tuple[int, int]:
    shift = 0
    value = 0
    while True:
        if index >= len(buf) or shift > 63:
            raise AuditError("onnx protobuf truncated")
        byte = buf[index]
        index += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return value, index
        shift += 7


def _fields(buf: bytes) -> list[tuple[int, int, bytes | int]]:
    index = 0
    found: list[tuple[int, int, bytes | int]] = []
    while index < len(buf):
        key, index = _varint(buf, index)
        field = key >> 3
        wire = key & 7
        if field <= 0:
            raise AuditError("onnx protobuf field")
        if wire == 0:
            value, index = _varint(buf, index)
            found.append((field, wire, value))
        elif wire == 1:
            if index + 8 > len(buf):
                raise AuditError("onnx protobuf truncated")
            found.append((field, wire, buf[index : index + 8]))
            index += 8
        elif wire == 2:
            length, index = _varint(buf, index)
            if index + length > len(buf):
                raise AuditError("onnx protobuf truncated")
            found.append((field, wire, buf[index : index + length]))
            index += length
        elif wire == 5:
            if index + 4 > len(buf):
                raise AuditError("onnx protobuf truncated")
            found.append((field, wire, buf[index : index + 4]))
            index += 4
        else:
            raise AuditError(f"onnx protobuf wire {wire}")
    return found


def _text(payload: bytes | int) -> str:
    if not isinstance(payload, bytes):
        raise AuditError("onnx string field")
    return payload.decode("utf-8")


def _domain_ok(domain: str, label: str) -> None:
    if domain not in STANDARD_ONNX_DOMAINS:
        raise AuditError(f"{label}: custom domain {domain}")


def audit_onnx(data: bytes, label: str, allowed_ops: Iterable[str] | None) -> None:
    """Walk the ONNX graph. Domains, external data, and op names are the checks."""
    reject_pickle(data, label)
    if allowed_ops is None:
        allowed_ops = _onnx_schema_ops()
    allowed = set(allowed_ops)
    nodes = 0

    def tensor(payload: bytes) -> None:
        for field, _wire, value in _fields(payload):
            if field == 13:
                raise AuditError(f"{label}: external data")
            if field == 14 and value == 1:
                raise AuditError(f"{label}: external data")

    def sparse(payload: bytes) -> None:
        for field, wire, value in _fields(payload):
            if field in (1, 2) and wire == 2 and isinstance(value, bytes):
                tensor(value)

    def attribute(payload: bytes) -> None:
        for field, wire, value in _fields(payload):
            if wire != 2 or not isinstance(value, bytes):
                continue
            if field in (5, 10):
                tensor(value)
            elif field in (6, 11):
                graph(value)
            elif field in (22, 23):
                sparse(value)

    def node(payload: bytes) -> None:
        nonlocal nodes
        op_type = ""
        domain = ""
        for field, wire, value in _fields(payload):
            if field == 4 and wire == 2:
                op_type = _text(value)
            elif field == 7 and wire == 2:
                domain = _text(value)
            elif field == 5 and wire == 2 and isinstance(value, bytes):
                attribute(value)
        if not op_type:
            raise AuditError(f"{label}: node has no op type")
        _domain_ok(domain, label)
        if op_type not in allowed:
            raise AuditError(f"{label}: op {op_type} is not a standard op")
        nodes += 1

    def graph(payload: bytes) -> None:
        for field, wire, value in _fields(payload):
            if wire != 2 or not isinstance(value, bytes):
                continue
            if field == 1:
                node(value)
            elif field == 5:
                tensor(value)
            elif field == 15:
                sparse(value)

    def function(payload: bytes) -> None:
        domain = ""
        for field, wire, value in _fields(payload):
            if field == 10 and wire == 2:
                domain = _text(value)
            elif field == 9 and wire == 2 and isinstance(value, bytes):
                opset(value)
            elif field == 7 and wire == 2 and isinstance(value, bytes):
                node(value)
            elif field == 11 and wire == 2 and isinstance(value, bytes):
                attribute(value)
        _domain_ok(domain, label)

    def opset(payload: bytes) -> None:
        domain = ""
        for field, wire, value in _fields(payload):
            if field == 1 and wire == 2:
                domain = _text(value)
        _domain_ok(domain, label)

    saw_graph = False
    for field, wire, value in _fields(data):
        if wire != 2 or not isinstance(value, bytes):
            continue
        if field == 7:
            graph(value)
            saw_graph = True
        elif field == 8:
            opset(value)
        elif field == 25:
            function(value)
    if not saw_graph or nodes < 1:
        raise AuditError(f"{label}: onnx graph has no nodes")


def _onnx_schema_ops() -> set[str]:
    # The install venv is created after this module loads, so import at check time.
    import importlib

    module = importlib.import_module("onnx")
    names = set()
    for schema in module.defs.get_all_schemas_with_history():
        names.add(schema.name)
    if not names:
        raise AuditError("onnx schema list is empty")
    return names


def layout_audit_record() -> dict | None:
    pins_path = Path(__file__).resolve().parents[1] / "pins.json"
    pins = json.loads(pins_path.read_text(encoding="utf-8"))
    record = pins.get("models", {}).get("layout", {}).get("audit")
    return record if isinstance(record, dict) else None


def _need_text(record: dict, label: str, field: str) -> str:
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise AuditError(f"{label}: audit record missing {field}")
    return value


def _need_scanner_map(record: dict, label: str, field: str) -> None:
    bucket = record.get(field)
    if not isinstance(bucket, dict) or not bucket:
        raise AuditError(f"{label}: audit record missing {field}")
    for name in ("picklescan", "modelscan"):
        result = bucket.get(name)
        if not isinstance(result, str) or not result.strip():
            raise AuditError(f"{label}: audit record missing {name}")


def require_exception_audit(record: dict | None, label: str) -> None:
    """Refuse a format exception unless every audit field is present."""
    if not isinstance(record, dict):
        raise AuditError(f"{label}: missing audit record")
    for field in (
        "loader",
        "observed_format",
        "auditor",
        "approved_by",
        "approval_ref",
        "reason",
    ):
        _need_text(record, label, field)
    _need_scanner_map(record, label, "scanners")
    _need_scanner_map(record, label, "scanner_versions")
    if not isinstance(record.get("can_execute_code"), bool):
        raise AuditError(f"{label}: audit record missing can_execute_code")
    if record["can_execute_code"]:
        raise AuditError(f"{label}: exception refused because the file can execute code")
    auditor = record["auditor"]
    if "picklescan" not in auditor or "modelscan" not in auditor:
        raise AuditError(f"{label}: audit record missing auditor")
    if len(record["reason"].strip()) < 8:
        raise AuditError(f"{label}: audit record missing reason")


def audit_paddle(data: bytes, label: str) -> None:
    """Approved format exception. Still refuse a pickle or a missing audit."""
    require_exception_audit(layout_audit_record(), label)
    reject_pickle(data, label)
    if data.startswith(b"GGUF") or data.startswith(b"\x7b"):
        return
    if len(data) < 16:
        raise AuditError(f"{label}: paddle file is too small")


def audit_by_suffix(data: bytes, path: str, allowed_ops: Iterable[str] | None = None) -> None:
    lower = path.lower()
    if lower.endswith(".safetensors"):
        audit_safetensors(data, path)
    elif lower.endswith(".gguf"):
        audit_gguf(data, path)
    elif lower.endswith(".onnx"):
        audit_onnx(data, path, allowed_ops)
    elif lower.endswith(".pdiparams"):
        audit_paddle(data, path)
    else:
        reject_pickle(data, path)
