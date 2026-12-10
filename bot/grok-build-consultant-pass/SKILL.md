---
name: grok-build-consultant-pass
description: >-
  Use when launching short consultant coding passes with Grok Build on the
  laptop until a stated deadline.
---
# Grok Build consultant pass

## When
User allocated Grok Build tokens for parallel/consultant implementation on existing repos until a deadline. Prefer this for thrash, docs, tests, small features. Hard law/architecture → Cursor cloud agent instead.

## Preconditions
- laptop-1 connected; local-exec on.
- CLI: `~/.grok/bin/grok` (also `~/.local/bin/grok`).
- Use `--yolo` / `--always-approve` for unattended. Prefer `--prompt-file` **or** `-p`, not both.
- cwd = the target repo on the laptop (never tunnel ports or copy `~/.grok`).

## Steps
1. Confirm laptop-1's machineId + repo path exists.
2. Write a tight prompt: goal, constraints, verify commands, PR expected.
3. Run via Shell with machineId: `grok --yolo --cwd <repo> -p "…"`.
4. Capture branch/diff/test output; open PR via `gh` when green.
5. Report tip SHA + verify table.

## Cost
Leave ~half remaining tokens unless user said burn. Serialize heavy jobs.
