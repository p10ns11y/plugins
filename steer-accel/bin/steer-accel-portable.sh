#!/bin/sh
# Agent Plugins 1.1 PreToolUse entry. Armed crash denies with exit 0.
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
input=$(cat || true)

watch_armed_shell() {
  cwd=$input
  case $input in
    *\"cwd\":\"*)
      cwd=${input#*\"cwd\":\"}
      cwd=${cwd%%\"*}
      ;;
    *)
      cwd=""
      ;;
  esac
  if [ -z "$cwd" ]; then
    return 1
  fi
  if [ -f "$cwd/.steer/loop.on" ]; then
    return 0
  fi
  if [ -f "$cwd/.steer/now.md" ] && grep -q '^actor:[[:space:]]*coordinator[[:space:]]*$' "$cwd/.steer/now.md"; then
    return 0
  fi
  return 1
}

deny_crash() {
  printf '%s\n' '{"decision":"deny","reason":"checker crashed"}'
  exit 0
}

if ! command -v python3 >/dev/null 2>&1; then
  if watch_armed_shell; then
    deny_crash
  fi
  exit 0
fi

printf '%s' "$input" | python3 "$HERE/steer_accel.py" hook --portable
status=$?
if [ "$status" -ne 0 ]; then
  if watch_armed_shell; then
    deny_crash
  fi
  exit 0
fi
exit 0
