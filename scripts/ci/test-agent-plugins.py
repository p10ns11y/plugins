#!/usr/bin/env python3
"""Agent Plugins 1.1 manifest, hook, and portable pre-tool checks."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "scripts" / "ci" / "check-agent-plugins.py"
FIXTURES = ROOT / "scripts" / "ci" / "fixtures" / "agent-plugins"
FAILURES = []


def run_check(root):
    return subprocess.run(
        [sys.executable, str(CHECK), str(root)],
        capture_output=True,
        text=True,
    )


def expect(ok, label):
    if ok:
        print("ok " + label)
        return
    FAILURES.append(label)
    print("FAIL " + label)


def expect_fail(name, needle):
    if not CHECK.is_file():
        expect(False, name + " checker missing")
        return
    proc = run_check(FIXTURES / name)
    blob = proc.stdout + proc.stderr
    expect(proc.returncode != 0 and needle in blob, name + " (" + blob.strip() + ")")


def test_repo():
    if not CHECK.is_file():
        expect(False, "repo checker missing")
        return
    proc = run_check(ROOT)
    blob = proc.stdout + proc.stderr
    expect(proc.returncode == 0, "repo manifests (" + blob.strip() + ")")
    for name in ("context-ignite", "control-plane", "dependency-harden"):
        expect(
            proc.returncode == 0 and name + "/plugin.json: ignored" in proc.stdout,
            "ignored unknown fields " + name,
        )
    valid = run_check(FIXTURES / "valid")
    expect(valid.returncode == 0, "valid fixture (" + (valid.stdout + valid.stderr).strip() + ")")


def test_missing_schema():
    if not CHECK.is_file():
        expect(False, "missing schema checker missing")
        return
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "sample-valid"
        shutil.copytree(FIXTURES / "valid", dest)
        manifest = dest / "plugin.json"
        data = json.loads(manifest.read_text(encoding="utf-8"))
        data.pop("$schema", None)
        manifest.write_text(json.dumps(data), encoding="utf-8")
        proc = run_check(dest)
        blob = proc.stdout + proc.stderr
        expect(proc.returncode != 0 and "$schema" in blob, "missing $schema (" + blob.strip() + ")")


def portable_eva(payload):
    script = ROOT / "eva-emptiness" / "bin" / "eva-tether-portable.sh"
    proc = subprocess.run(
        ["env", "-i", "PATH=" + os_path(), "PLUGIN_ROOT=" + str(ROOT / "eva-emptiness"), "PLUGIN_DATA=" + str(ROOT / "eva-emptiness"), str(script)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        cwd=ROOT / "eva-emptiness",
    )
    return proc


def os_path():
    return os.environ["PATH"]


def shell_profile(command):
    return {
        "hook_event_name": "PreToolUse",
        "session_id": "s",
        "cwd": "/tmp",
        "tool_use_id": "t",
        "tool_name": "shell",
        "tool_input": {},
        "tool_profile": {"name": "shell", "input": {"command": command}},
    }


def test_eva_portable():
    script = ROOT / "eva-emptiness" / "bin" / "eva-tether-portable.sh"
    if not script.is_file():
        expect(False, "eva portable entry missing")
        return
    denied = portable_eva(shell_profile("git push --force"))
    expect(denied.returncode == 0 and denied.stdout.strip(), "eva force push denies")
    if denied.stdout.strip():
        data = json.loads(denied.stdout)
        expect(set(data) == {"decision", "reason"} and data["decision"] == "deny", "eva force push keys")
        expect("force-push" in data["reason"], "eva force push reason")
    pushed = portable_eva(shell_profile("git push origin main"))
    expect(pushed.returncode == 0 and pushed.stdout.strip() == "", "eva git push has no opinion")
    read = portable_eva(
        {
            "hook_event_name": "PreToolUse",
            "session_id": "s",
            "cwd": "/tmp",
            "tool_use_id": "t",
            "tool_name": "file.read",
            "tool_input": {"command": "git push --force"},
            "tool_profile": {"name": "file.read", "input": {"path": "notes/git push --force.txt"}},
        }
    )
    expect(read.returncode == 0 and read.stdout.strip() == "", "eva file read has no opinion")


def steer_project(root, armed):
    steer = root / ".steer"
    steer.mkdir(parents=True)
    (steer / "now.md").write_text(
        "stage: delete\nactor: builder\nresumed: no\ncard: INVARIANT.md\nverify: pnpm test card\nchange: -\n",
        encoding="utf-8",
    )
    (steer / "stage.log").write_text("", encoding="utf-8")
    if armed:
        (steer / "loop.on").write_text("", encoding="utf-8")


def portable_steer(project, payload):
    script = ROOT / "steer-accel" / "bin" / "steer-accel-portable.sh"
    proc = subprocess.run(
        [
            "env",
            "-i",
            "PATH=" + os_path(),
            "PLUGIN_ROOT=" + str(ROOT / "steer-accel"),
            "PLUGIN_DATA=" + str(project),
            str(script),
        ],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        cwd=ROOT / "steer-accel",
    )
    return proc


def test_steer_portable():
    script = ROOT / "steer-accel" / "bin" / "steer-accel-portable.sh"
    if not script.is_file():
        expect(False, "steer portable entry missing")
        return
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "proj"
        steer_project(project, True)
        denied = portable_steer(
            project,
            {
                "cwd": str(project),
                "session_id": "s9",
                "tool_profile": {
                    "name": "file.modify",
                    "input": {"operations": [{"kind": "write", "path": "src/app.ts"}]},
                },
            },
        )
        expect(denied.returncode == 0, "steer unread write status")
        data = json.loads(denied.stdout) if denied.stdout.strip() else {}
        expect(
            set(data) == {"decision", "reason"} and data.get("decision") == "deny" and "permission" not in denied.stdout,
            "steer unread write keys",
        )
        quiet = portable_steer(
            project,
            {
                "cwd": str(Path(tmp) / "absent"),
                "session_id": "s9",
                "tool_profile": {
                    "name": "file.modify",
                    "input": {"operations": [{"kind": "write", "path": "src/app.ts"}]},
                },
            },
        )
        expect(quiet.returncode == 0, "steer unarmed status")
        allowed = json.loads(quiet.stdout) if quiet.stdout.strip() else {}
        expect(allowed == {"decision": "allow"} and "permission" not in quiet.stdout, "steer unarmed allow")


def test_legacy_files_stay():
    eva = json.loads((ROOT / "eva-emptiness" / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    expect("matcher" in json.dumps(eva), "eva legacy matcher stays")
    cursor = json.loads((ROOT / "eva-emptiness" / "cursor" / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    expect(cursor.get("version") == 1, "eva cursor hook version stays")
    steer = json.loads((ROOT / "steer-accel" / "cursor" / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    expect("failClosed" in json.dumps(steer), "steer cursor hook stays")


def main():
    test_legacy_files_stay()
    test_repo()
    test_missing_schema()
    expect_fail("legacy-nested", "legacy key matcher")
    expect_fail("matcher", "legacy key matcher")
    expect_fail("shell-string", "shell-string command")
    expect_fail("version-mismatch", "schema version mismatch")
    expect_fail("empty-handlers", "empty handler array")
    test_eva_portable()
    test_steer_portable()
    if FAILURES:
        print(str(len(FAILURES)) + " failed")
        return 1
    print("ok agent plugins 1.1")
    return 0


if __name__ == "__main__":
    sys.exit(main())
