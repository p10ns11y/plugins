#!/bin/sh
# Agent Plugins 1.1 PreToolUse entry. Does not run the platform binary.
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=${PLUGIN_ROOT:-}
if [ -z "$ROOT" ]; then
  ROOT=$(CDPATH= cd -- "$HERE/.." && pwd)
fi

INC=""
for _inc in "$HERE/eva-tether-shell.inc" "$ROOT/bin/eva-tether-shell.inc"; do
  if [ -r "$_inc" ]; then
    INC=$_inc
    break
  fi
done
if [ -z "$INC" ]; then
  printf '%s\n' '{"decision":"deny","reason":"eva-emptiness tether: policy unreadable"}'
  exit 0
fi

input=$(cat || true)
set +e
command=$(printf '%s' "$input" | python3 -c '
import json
import sys

raw = sys.stdin.read()
try:
    event = json.loads(raw) if raw.strip() else {}
except json.JSONDecodeError:
    raise SystemExit(0)
if not isinstance(event, dict):
    raise SystemExit(0)
profile = event.get("tool_profile")
if isinstance(profile, dict):
    if profile.get("name") != "shell":
        raise SystemExit(0)
    body = profile.get("input")
    if not isinstance(body, dict):
        raise SystemExit(0)
    cmd = body.get("command")
    if isinstance(cmd, str) and cmd:
        sys.stdout.write(cmd)
    raise SystemExit(0)
body = event.get("tool_input")
if isinstance(body, dict):
    cmd = body.get("command")
    if isinstance(cmd, str) and cmd:
        sys.stdout.write(cmd)
')
py_status=$?
set -e
if [ "$py_status" -ne 0 ]; then
  printf '%s\n' '{"decision":"deny","reason":"eva-emptiness tether: payload unreadable"}'
  exit 0
fi
if [ -z "$command" ]; then
  exit 0
fi

EVA_TETHER_MODE=grok
export EVA_TETHER_MODE
# shellcheck source=eva-tether-shell.inc
. "$INC"
if eva_tether_match_always_approve "$command"; then
  eva_tether_emit_deny "refusing always-approve/yolo under EVA tether (auth event horizon)"
  exit 0
fi
if eva_tether_match_force_push "$command"; then
  eva_tether_emit_deny "force-push blocked"
  exit 0
fi
if eva_tether_match_git_push "$command"; then
  exit 0
fi
if eva_tether_match_reset_hard "$command"; then
  eva_tether_emit_deny "git reset --hard blocked"
  exit 0
fi
if eva_tether_match_rm_root "$command"; then
  eva_tether_emit_deny "recursive delete targeting filesystem root blocked"
  exit 0
fi
eva_tether_emit_allow
exit 0
