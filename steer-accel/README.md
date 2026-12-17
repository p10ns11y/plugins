# steer-accel

Why this exists: A long stretch needs a stage log the chat cannot overwrite.

A loop for a long stretch. Five steps, in order. Question the requirement, delete, simplify, accelerate, automate. The stage log says which of those the work has earned. The chat does not.

| Check | What it stops |
|-------|----------------|
| Earn table | Accelerate before a delete or a simplify. Automate before both. |
| Repeat | A red verify blocks the next pass until the card changes and still passes `steer-log`. A green row with the same stage and verify is refused. |
| Session reads | A product write after a break, or by a coordinator, with nothing read in this session. |
| Card | A coordinator with `card: -`. |

The hook runs on read, write, and shell. It watches when `.steer/loop.on` exists, or when `actor: coordinator` is in `.steer/now.md`. A coordinator does not also need the marker file. A crash while the watch is on denies the call. Create the marker for a long stretch. Delete it when the stretch ends. With neither signal, the hook allows the call.

Cursor `preToolUse` on Write and Edit uses the same script and fails closed. The hook does not run during token generation or compaction.

`steer-log` still admits the brief. `trust-stack` still places the invariant. `findings-first` still stores observations.

Slash: `/steer-accel`.

Earn table: [skills/steer-accel/references/steps.md](skills/steer-accel/references/steps.md).

## Install

```bash
grok plugin marketplace add https://github.com/p10ns11y/plugins.git
grok plugin marketplace update
grok plugin install steer-accel --trust
```

Dev tree:

```bash
ln -sfn "$HOME/Work/personal/plugins/steer-accel" "$HOME/.grok/plugins/steer-accel"
ln -sfn "$HOME/Work/personal/plugins/steer-accel/skills/steer-accel" "$HOME/.grok/skills/steer-accel"
```

Review `hooks/hooks.json` and `bin/steer-accel-pretool.sh` before `--trust`. The script allows a call when the watch is off. When the watch is on, a crash denies the call.

Cursor wires `beforeShellExecution`, `beforeReadFile`, and `preToolUse` for Write and Edit to the same script. Grok `PreToolUse` on Write and Edit is the write watch.

## Verify

```bash
./test/test-thin.sh
```

## Agent Plugins 1.1

Why this exists: A 1.1 client loads `hooks.json` at the plugin root. Claude and Grok keep `hooks/hooks.json`. Cursor keeps `cursor/hooks/hooks.json`.

1. Read `hooks.json` in the plugin root on a 1.1 client.
   Why: That file is the hook list a 1.1 client loads.
2. Leave `hooks/hooks.json` in place for Claude and Grok.
   Why: Those clients still read the nested hook file.
3. Leave `cursor/hooks/hooks.json` in place for Cursor.
   Why: Cursor still reads its own hook file.
4. Deny a `file.modify` write when the new text is absent.
   Why: That profile has paths and kinds only, so `steering.md` and `.steer/log.md` stay denied without `tool_input` text.

Done when:

- The plugin root has `hooks.json`.
- `hooks/hooks.json` is unchanged.
- `cursor/hooks/hooks.json` is unchanged.
- A write with no visible text is denied.
