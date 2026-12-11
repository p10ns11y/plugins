"""Local server command lines. The bind address is fixed."""

from __future__ import annotations

import os
from pathlib import Path

from audit import AuditError

BIND_HOST = "127.0.0.1"


def server_command(binary: Path, model: Path, port: int, mmproj: Path | None = None) -> list[str]:
    if BIND_HOST != "127.0.0.1":
        raise AuditError("servers bind to 127.0.0.1")
    command = [
        str(binary),
        "--host",
        BIND_HOST,
        "--port",
        str(port),
        "-m",
        str(model),
        "-c",
        "2048",
        "--jinja",
    ]
    if mmproj is not None:
        command.extend(["--mmproj", str(mmproj)])
    return command


def minicpm_body(prompt: str) -> dict:
    return {
        "model": "local",
        "temperature": 0,
        "messages": [{"role": "user", "content": prompt}],
        "chat_template_kwargs": {"enable_thinking": False},
    }


def pip_command(
    python: Path,
    target_torch: str,
    requirements: Path,
    cpu_index: str,
    require_hashes: bool = False,
) -> list[str]:
    command = [str(python), "-m", "pip", "install"]
    if require_hashes:
        command.append("--require-hashes")
    if target_torch == "cpu":
        command.extend(["--index-url", cpu_index, "--extra-index-url", "https://pypi.org/simple"])
    command.extend(["-r", str(requirements)])
    return command


def pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def acquire_run_lock(lock: Path, small_machine: bool) -> None:
    if not small_machine:
        return
    if lock.exists():
        try:
            old = int(lock.read_text(encoding="utf-8").strip())
        except ValueError:
            old = -1
        if pid_alive(old):
            raise AuditError("another model is running; a 16 GB machine runs one at a time")
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_text(f"{os.getpid()}\n", encoding="utf-8")


def release_run_lock(lock: Path) -> None:
    if lock.exists() and lock.read_text(encoding="utf-8").strip() == str(os.getpid()):
        lock.unlink()


def assert_user_dir(path: Path, home: Path) -> Path:
    resolved = path.expanduser().resolve()
    home = home.resolve()
    if "workspace" in resolved.parts:
        raise AuditError("choose a user-owned models directory")
    if resolved != home and home not in resolved.parents:
        raise AuditError("models directory must sit under the home directory")
    return resolved
