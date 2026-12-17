#!/usr/bin/env bash
# Stage loop and the opt-in hook.
set -euo pipefail
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
fail=0
ok() { echo "ok  $*"; }
bad() { echo "FAIL $*"; fail=$((fail + 1)); }

need() {
  [[ -f "$ROOT/$1" ]] && ok "exists $1" || bad "missing $1"
}

need plugin.json
need LICENSE
need NOTICE.md
need README.md
need commands/steer-accel.md
need agents/steer-accel.md
need skills/steer-accel/SKILL.md
need skills/steer-accel/references/steps.md
need bin/steer_accel.py
need bin/steer-accel
need bin/steer-accel-pretool.sh
need hooks/hooks.json
need hooks.json
need bin/steer-accel-portable.sh
need cursor/hooks/hooks.json

grep -q 'loop.on' "$ROOT/skills/steer-accel/SKILL.md" && ok "marker named" || bad "marker"
grep -q 'coordinator' "$ROOT/skills/steer-accel/SKILL.md" && ok "coordinator arms watch" || bad "coordinator"
grep -q 'steer-log' "$ROOT/skills/steer-accel/SKILL.md" && ok "door stays" || bad "door"
grep -q 'Read|Write|Edit|Bash' "$ROOT/hooks/hooks.json" && ok "hook matcher" || bad "hook matcher"
grep -q 'preToolUse' "$ROOT/cursor/hooks/hooks.json" && ok "cursor write hook" || bad "cursor write hook"
grep -q 'failClosed' "$ROOT/cursor/hooks/hooks.json" && ok "cursor fail closed" || bad "cursor fail closed"

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
CHK=(python3 "$ROOT/bin/steer_accel.py")

write_now() {
  cat >"$TMP/now.md" <<EOF
stage: $1
actor: $2
resumed: $3
card: $4
verify: $5
change: ${6:--}
EOF
}

run() {
  local expect=$1
  shift
  set +e
  out=$("${CHK[@]}" "$@" 2>/dev/null)
  rc=$?
  set -e
  if [[ "$rc" -ne "$expect" ]]; then
    bad "$* rc $rc want $expect ($out)"
    return
  fi
  ok "$* → $rc"
}

write_now question builder no INVARIANT.md "pnpm test card"
run 0 check "$TMP/now.md" "$TMP/stage.log"

write_now automate builder no INVARIANT.md "pnpm test card"
run 2 check "$TMP/now.md" "$TMP/stage.log"

printf '%s\n' 'delete | drop the extra pass | pnpm test card' >"$TMP/stage.log"
write_now accelerate builder no INVARIANT.md "pnpm test faster"
run 0 check "$TMP/now.md" "$TMP/stage.log"

write_now accelerate builder no INVARIANT.md "pnpm test card"
printf '%s\n' 'delete | drop the extra pass | pnpm test card' 'accelerate | shorter loop | pnpm test card' >"$TMP/stage.log"
run 2 check "$TMP/now.md" "$TMP/stage.log"

write_now delete coordinator no - "pnpm test card"
run 2 check "$TMP/now.md" "$TMP/stage.log"
write_now delete coordinator no "$TMP/missing-card.md" "pnpm test card"
run 2 check "$TMP/now.md" "$TMP/stage.log"
set +e
out=$("${CHK[@]}" check "$TMP/now.md" "$TMP/stage.log" 2>/dev/null)
set -e
python3 -c 'import json,sys; d=json.loads(sys.argv[1]); assert d["reason"]=="coordinator has no invariant card"' "$out" \
  && ok "coordinator missing card" || bad "coordinator missing card ($out)"

# session read required when --reads is set
write_now delete builder yes INVARIANT.md "pnpm test card"
: >"$TMP/reads"
run 2 check "$TMP/now.md" "$TMP/stage.log" --reads "$TMP/reads" --session s1
printf '%s\n' $'s1\tINVARIANT.md' >"$TMP/reads"
run 0 check "$TMP/now.md" "$TMP/stage.log" --reads "$TMP/reads" --session s1
printf '%s\n' $'old\tINVARIANT.md' >"$TMP/reads"
run 2 check "$TMP/now.md" "$TMP/stage.log" --reads "$TMP/reads" --session s1

# append a green row, then the same stage and verify is a stall
cat >"$TMP/card.md" <<'EOF'
# Invariant card
- File creates a draft only on File. Fails: `python3 -c "import sys; sys.exit(1)"`
EOF
GREEN='python3 -c "import sys; sys.exit(0)"'
RED='python3 -c "import sys; sys.exit(1)"'
write_now delete builder no "$TMP/card.md" "$GREEN" "drop the extra pass"
: >"$TMP/stage.log"
run 0 append "$TMP/now.md" "$TMP/stage.log"
run 2 check "$TMP/now.md" "$TMP/stage.log"
set +e
out=$("${CHK[@]}" check "$TMP/now.md" "$TMP/stage.log" 2>/dev/null)
set -e
python3 -c 'import json,sys; d=json.loads(sys.argv[1]); assert d["reason"]=="same stage and verify as the last row"' "$out" \
  && ok "green repeat reason" || bad "green repeat reason ($out)"

# red verify blocks the next pass until the card changes, and seven lines still cap it
write_now delete builder no "$TMP/card.md" "$RED" "missed the file press"
: >"$TMP/stage.log"
run 0 append "$TMP/now.md" "$TMP/stage.log"
grep -q '| red |' "$TMP/stage.log" && ok "row records red" || bad "row records red"
run 2 check "$TMP/now.md" "$TMP/stage.log"
set +e
out=$("${CHK[@]}" check "$TMP/now.md" "$TMP/stage.log" 2>/dev/null)
set -e
python3 -c 'import json,sys; d=json.loads(sys.argv[1]); assert d["reason"]=="last verify is red and the card is unchanged" and d["next"]=="question"' "$out" \
  && ok "red unchanged" || bad "red unchanged ($out)"
printf '%s\n' '- A bare budget asks per person or total. Fails: `python3 -c "import sys; sys.exit(1)"`' >>"$TMP/card.md"
run 0 check "$TMP/now.md" "$TMP/stage.log"
python3 - "$TMP/card.md" <<'PY'
from pathlib import Path
import sys
path = Path(sys.argv[1])
lines = ["# Invariant card"]
for i in range(8):
    lines.append(f"- Rule {i} holds in the product. Fails: `python3 -c \"import sys; sys.exit(1)\"`")
path.write_text("\n".join(lines) + "\n")
PY
run 2 check "$TMP/now.md" "$TMP/stage.log"
set +e
out=$("${CHK[@]}" check "$TMP/now.md" "$TMP/stage.log" 2>/dev/null)
set -e
python3 -c 'import json,sys; d=json.loads(sys.argv[1]); assert d["reason"]=="more than seven lines"' "$out" \
  && ok "seven line cap" || bad "seven line cap ($out)"

# hook: quiet without marker, deny without a read, allow after a read
HOOK=(python3 "$ROOT/bin/steer_accel.py" hook)
mkdir -p "$TMP/proj/.steer"
write_now delete builder no INVARIANT.md "pnpm test card"
cp "$TMP/now.md" "$TMP/proj/.steer/now.md"
: >"$TMP/proj/.steer/stage.log"

hook_out() {
  python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["decision"])' <<<"$1"
}

out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"sessionId\":\"s9\",\"toolName\":\"search_replace\",\"toolInput\":{\"file_path\":\"src/app.ts\"}}" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "allow" ]] && ok "hook quiet" || bad "hook quiet ($out)"

: >"$TMP/proj/.steer/loop.on"
out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"sessionId\":\"s9\",\"toolName\":\"search_replace\",\"toolInput\":{\"file_path\":\"src/app.ts\"}}" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "deny" ]] && ok "hook denies unread write" || bad "hook deny ($out)"

out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"sessionId\":\"s9\",\"toolName\":\"read_file\",\"toolInput\":{\"file_path\":\"INVARIANT.md\"}}" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "allow" ]] && ok "hook records read" || bad "hook read ($out)"
grep -q $'s9\tINVARIANT.md' "$TMP/proj/.steer/reads" && ok "read line" || bad "read line"

out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"sessionId\":\"s9\",\"toolName\":\"search_replace\",\"toolInput\":{\"file_path\":\"src/app.ts\"}}" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "allow" ]] && ok "hook allows after read" || bad "hook allow ($out)"

out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"sessionId\":\"s9\",\"toolName\":\"search_replace\",\"toolInput\":{\"file_path\":\"$TMP/proj/.steer/now.md\"}}" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "allow" ]] && ok "hook allows .steer write" || bad "steer write ($out)"

# coordinator is watched without the marker file
rm -f "$TMP/proj/.steer/loop.on"
write_now delete coordinator no INVARIANT.md "pnpm test card"
cp "$TMP/now.md" "$TMP/proj/.steer/now.md"
out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"sessionId\":\"s9\",\"toolName\":\"search_replace\",\"toolInput\":{\"file_path\":\"src/app.ts\"}}" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "deny" ]] && ok "coordinator watch without marker" || bad "coordinator watch ($out)"

# steering doc prose is refused even when the stretch watch is off
write_now delete builder no INVARIANT.md "pnpm test card"
cp "$TMP/now.md" "$TMP/proj/.steer/now.md"
cat >"$TMP/proj/.steer/log.md" <<'EOF'
| decision | why | verify |
| File creates a draft only on File. | A filed draft was sticking to the next brief. | `pnpm test file-press` |
EOF
out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"sessionId\":\"s9\",\"toolName\":\"Write\",\"toolInput\":{\"file_path\":\"notes/steering.md\",\"contents\":\"The last half hour was pixel polish.\\n\\n> File creates a draft only on File.\\n\"}}" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "deny" ]] && ok "hook denies steering prose" || bad "steering prose ($out)"
out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"sessionId\":\"s9\",\"toolName\":\"Write\",\"toolInput\":{\"file_path\":\"notes/steering.md\",\"contents\":\"> File creates a draft only on File.\\n\"}}" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "allow" ]] && ok "hook allows quote-only steering doc" || bad "quote-only doc ($out)"
out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"sessionId\":\"s9\",\"toolName\":\"bash\",\"toolInput\":{\"command\":\"cat > notes/steering.md <<EOF\\nnarrative\\nEOF\"}}" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "deny" ]] && ok "hook denies hidden steering write" || bad "hidden steering ($out)"

# older log rows cannot be replaced through a write
event=$(python3 - "$TMP/proj" <<'PY'
import json, sys
project = sys.argv[1]
print(json.dumps({
    "cwd": project,
    "sessionId": "s9",
    "toolName": "Write",
    "toolInput": {
        "file_path": project + "/.steer/log.md",
        "contents": "| decision | why | verify |\n| File creates a draft on any click. | rewritten | `pnpm test file-press` |\n",
    },
}))
PY
)
out=$(printf '%s' "$event" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "deny" ]] && ok "hook denies edited log row" || bad "edited log ($out)"
event=$(python3 - "$TMP/proj" <<'PY'
import json, sys
project = sys.argv[1]
print(json.dumps({
    "cwd": project,
    "sessionId": "s9",
    "toolName": "Write",
    "toolInput": {
        "file_path": project + "/.steer/log.md",
        "contents": (
            "| decision | why | verify |\n"
            "| File creates a draft only on File. | A filed draft was sticking to the next brief. | `pnpm test file-press` |\n"
            "| Prices stay in their own currency. | A conversion was a guess. | `pnpm test currency` |\n"
        ),
    },
}))
PY
)
out=$(printf '%s' "$event" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "allow" ]] && ok "hook allows appended log row" || bad "appended log ($out)"
event=$(python3 - "$TMP/proj" <<'PY'
import json, sys
project = sys.argv[1]
print(json.dumps({
    "cwd": project,
    "sessionId": "s9",
    "toolName": "Write",
    "toolInput": {
        "file_path": project + "/.steer/log.md.prior",
        "contents": "rewritten\n",
    },
}))
PY
)
out=$(printf '%s' "$event" | "${HOOK[@]}")
[[ "$(hook_out "$out")" == "deny" ]] && ok "hook denies prior edit" || bad "prior edit ($out)"

# a crash while the watch is on denies; a crash while it is off allows
mkdir -p "$TMP/stub"
printf '%s\n' '#!/bin/sh' 'exit 1' >"$TMP/stub/python3"
chmod +x "$TMP/stub/python3"
: >"$TMP/proj/.steer/loop.on"
set +e
out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"toolName\":\"Write\",\"toolInput\":{\"file_path\":\"src/app.ts\"}}" | PATH="$TMP/stub:$PATH" "$ROOT/bin/steer-accel-pretool.sh")
rc=$?
set -e
[[ "$rc" -eq 2 && "$(hook_out "$out")" == "deny" ]] && ok "armed crash denies" || bad "armed crash rc $rc ($out)"
rm -f "$TMP/proj/.steer/loop.on"
write_now delete builder no INVARIANT.md "pnpm test card"
cp "$TMP/now.md" "$TMP/proj/.steer/now.md"
set +e
out=$(printf '%s' "{\"cwd\":\"$TMP/proj\",\"toolName\":\"Write\",\"toolInput\":{\"file_path\":\"src/app.ts\"}}" | PATH="$TMP/stub:$PATH" "$ROOT/bin/steer-accel-pretool.sh")
rc=$?
set -e
[[ "$rc" -eq 0 && "$(hook_out "$out")" == "allow" ]] && ok "quiet crash allows" || bad "quiet crash rc $rc ($out)"

out=$(python3 - "$ROOT/bin/steer_accel.py" "$TMP/proj" <<'PY'
import importlib.util
import io
import json
import sys
from pathlib import Path

script, project = sys.argv[1], sys.argv[2]
Path(project, ".steer", "loop.on").write_text("")
spec = importlib.util.spec_from_file_location("steer_accel_hook", script)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def boom(*_args, **_kwargs):
    raise RuntimeError("boom")

module.evaluate = boom
event = {
    "cwd": project,
    "sessionId": "s9",
    "toolName": "search_replace",
    "toolInput": {"file_path": "src/app.ts"},
}
module.sys.stdin = io.StringIO(json.dumps(event))
module.hook_main()
PY
)
[[ "$(hook_out "$out")" == "deny" ]] && ok "armed exception denies" || bad "armed exception ($out)"

cmd=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["hooks"]["PreToolUse"][0]["hooks"][0]["command"])' "$ROOT/hooks/hooks.json")
[[ "$cmd" == *'${CLAUDE_PLUGIN_ROOT}'* && "$cmd" == *'${GROK_PLUGIN_ROOT}'* ]] && ok "hook names both roots" || bad "hook names both roots"
out=$(printf '%s' "{\"cwd\":\"$TMP/absent\",\"toolName\":\"Read\",\"toolInput\":{\"file_path\":\"x\"}}" | env -u GROK_PLUGIN_ROOT CLAUDE_PLUGIN_ROOT="$ROOT" sh -c "$cmd")
[[ "$(hook_out "$out")" == "allow" ]] && ok "claude root hook allows" || bad "claude root hook ($out)"
out=$(printf '%s' "{\"cwd\":\"$TMP/absent\",\"toolName\":\"Read\",\"toolInput\":{\"file_path\":\"x\"}}" | env -u CLAUDE_PLUGIN_ROOT GROK_PLUGIN_ROOT="$ROOT" sh -c "$cmd")
[[ "$(hook_out "$out")" == "allow" ]] && ok "grok root hook allows" || bad "grok root hook ($out)"

# legacy deny keeps permission and agent_message
LEG=$(mktemp -d)
mkdir -p "$LEG/proj/.steer"
cat >"$LEG/proj/.steer/now.md" <<'EOF'
stage: delete
actor: builder
resumed: no
card: INVARIANT.md
verify: pnpm test card
change: -
EOF
: >"$LEG/proj/.steer/stage.log"
: >"$LEG/proj/.steer/loop.on"
legacy_event="{\"cwd\":\"$LEG/proj\",\"sessionId\":\"s9\",\"toolName\":\"search_replace\",\"toolInput\":{\"file_path\":\"src/app.ts\"}}"
legacy_out=$(printf '%s' "$legacy_event" | python3 "$ROOT/bin/steer_accel.py" hook)
legacy_want='{"decision": "deny", "permission": "deny", "reason": "nothing read in this session", "agent_message": "nothing read in this session"}'
[[ "$legacy_out" == "$legacy_want" ]] && ok "legacy deny shape" || bad "legacy deny shape ($legacy_out)"
rm -rf "$LEG"

if [[ -x "$ROOT/bin/steer-accel-portable.sh" ]]; then
  PDIR=$(mktemp -d)
  PPROJ="$PDIR/proj"
  mkdir -p "$PPROJ/.steer"
  cat >"$PPROJ/.steer/now.md" <<'EOF'
stage: delete
actor: builder
resumed: no
card: INVARIANT.md
verify: pnpm test card
change: -
EOF
  : >"$PPROJ/.steer/stage.log"
  printf '%s\n' '| decision | why | verify |' >"$PPROJ/.steer/log.md"
  : >"$PPROJ/.steer/loop.on"

  modify_event() {
    python3 -c 'import json,sys; print(json.dumps({"cwd":sys.argv[1],"session_id":"s9","tool_profile":{"name":"file.modify","input":{"operations":[{"kind":"write","path":sys.argv[2]}]}}}))' "$1" "$2"
  }
  run_portable() {
    printf '%s' "$1" | env -i PATH="$PATH" PLUGIN_ROOT="$ROOT" PLUGIN_DATA="$PDIR" "$ROOT/bin/steer-accel-portable.sh"
  }
  assert_portable() {
    local raw=$1
    local want=$2
    local label=$3
    python3 -c '
import json, sys
raw, want, label = sys.argv[1], sys.argv[2], sys.argv[3]
if "permission" in raw or "agent_message" in raw:
    print("FAIL " + label + " extra fields")
    raise SystemExit(1)
data = json.loads(raw)
if want == "deny":
    if set(data) != {"decision", "reason"} or data["decision"] != "deny" or not data["reason"]:
        print("FAIL " + label)
        raise SystemExit(1)
else:
    if data != {"decision": "allow"}:
        print("FAIL " + label)
        raise SystemExit(1)
print("ok " + label)
' "$raw" "$want" "$label" || bad "$label"
  }

  out=$(run_portable "$(modify_event "$PPROJ" src/app.ts)")
  assert_portable "$out" deny "portable modify without read"
  python3 -c 'import json,sys; d=json.loads(sys.argv[1]); assert "nothing read" in d["reason"]' "$out" \
    && ok "portable unread reason" || bad "portable unread reason ($out)"

  read_event=$(python3 -c 'import json,sys; print(json.dumps({"cwd":sys.argv[1],"session_id":"s9","tool_profile":{"name":"file.read","input":{"path":sys.argv[2]}}}))' "$PPROJ" "$PPROJ/INVARIANT.md")
  out=$(run_portable "$read_event")
  assert_portable "$out" allow "portable read allows"
  grep -q $'s9\t'"$PPROJ/INVARIANT.md" "$PPROJ/.steer/reads" && ok "portable read recorded" || bad "portable read recorded"

  out=$(run_portable "$(modify_event "$PPROJ" src/app.ts)")
  assert_portable "$out" allow "portable write after read"

  shell_event=$(python3 -c 'import json,sys; print(json.dumps({"cwd":sys.argv[1],"session_id":"s9","tool_profile":{"name":"shell","input":{"command":"echo x >> "+sys.argv[1]+"/.steer/log.md"}}}))' "$PPROJ")
  out=$(run_portable "$shell_event")
  assert_portable "$out" deny "portable shell redirect denies"
  python3 -c 'import json,sys; d=json.loads(sys.argv[1]); assert "not visible" in d["reason"]' "$out" \
    && ok "portable shell redirect reason" || bad "portable shell redirect reason ($out)"

  doc_event=$(python3 -c 'import json,sys; print(json.dumps({"cwd":sys.argv[1],"session_id":"s9","tool_input":{},"tool_profile":{"name":"file.modify","input":{"operations":[{"kind":"write","path":"notes/steering.md"}]}}}))' "$PPROJ")
  out=$(run_portable "$doc_event")
  assert_portable "$out" deny "portable hidden steering text"
  python3 -c 'import json,sys; d=json.loads(sys.argv[1]); assert "not visible" in d["reason"]' "$out" \
    && ok "portable steering text reason" || bad "portable steering text reason ($out)"

  mcp_event=$(python3 -c 'import json,sys; print(json.dumps({"cwd":sys.argv[1],"session_id":"s9","tool_profile":{"name":"mcp","input":{"name":"srv/tool","arguments":{}}}}))' "$PPROJ")
  out=$(run_portable "$mcp_event")
  assert_portable "$out" allow "portable mcp allows"

  rm -f "$PPROJ/.steer/loop.on"
  out=$(run_portable "$(modify_event "$PPROJ" src/app.ts)")
  assert_portable "$out" allow "portable unarmed allow"

  mkdir -p "$PDIR/stub"
  printf '%s\n' '#!/bin/sh' 'exit 1' >"$PDIR/stub/python3"
  chmod +x "$PDIR/stub/python3"
  : >"$PPROJ/.steer/loop.on"
  crash_event="{\"cwd\":\"$PPROJ\",\"session_id\":\"s9\",\"tool_profile\":{\"name\":\"file.modify\",\"input\":{\"operations\":[{\"kind\":\"write\",\"path\":\"src/app.ts\"}]}}}"
  set +e
  out=$(printf '%s' "$crash_event" | env -i PATH="$PDIR/stub:$PATH" PLUGIN_ROOT="$ROOT" PLUGIN_DATA="$PDIR" "$ROOT/bin/steer-accel-portable.sh")
  rc=$?
  set -e
  [[ "$rc" -eq 0 ]] && ok "portable armed crash status" || bad "portable armed crash status $rc"
  assert_portable "$out" deny "portable armed crash denies"
  python3 -c 'import json,sys; d=json.loads(sys.argv[1]); assert d["reason"]=="checker crashed"' "$out" \
    && ok "portable armed crash reason" || bad "portable armed crash reason ($out)"

  rm -f "$PPROJ/.steer/loop.on"
  set +e
  out=$(printf '%s' "$crash_event" | env -i PATH="$PDIR/stub:$PATH" PLUGIN_ROOT="$ROOT" PLUGIN_DATA="$PDIR" "$ROOT/bin/steer-accel-portable.sh")
  rc=$?
  set -e
  [[ "$rc" -eq 0 && -z "$out" ]] && ok "portable quiet crash empty" || bad "portable quiet crash rc $rc ($out)"

  move_event=$(python3 -c 'import json,sys; print(json.dumps({"cwd":sys.argv[1],"session_id":"s9","tool_profile":{"name":"file.modify","input":{"operations":[{"kind":"move","from":"src/old.ts","to":"src/new.ts"}]}}}))' "$PPROJ")
  : >"$PPROJ/.steer/loop.on"
  : >"$PPROJ/.steer/reads"
  out=$(run_portable "$move_event")
  assert_portable "$out" deny "portable move without read"
  rm -rf "$PDIR"
else
  bad "missing portable entry"
fi

if [[ "$fail" -ne 0 ]]; then
  echo "$fail failed"
  exit 1
fi
echo "ok steer-accel thin"
