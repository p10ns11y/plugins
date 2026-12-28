# Model resolution

Playbook bodies stay upstream. This file is only for **which model** each pstack role uses.

## Cursor (Task `model` slugs)

1. If `~/.cursor/rules/pstack-models.mdc` exists, read it. Treat each role line and the `# budget` line as the live choices. Do not rewrite that file from pstack-map.
2. Else use the upstream defaults in [setup-pstack step 5](https://github.com/cursor/plugins/blob/main/pstack/skills/setup-pstack/SKILL.md) (or the dated snapshot below).

Never pass a slug you have not confirmed is available in this session. `inherit-parent` and `auto` are always valid.

If the rule has no `# defaults: 3` line, an older setup wrote it. Keep honoring its lines, and tell the user once per session to rerun `/setup-pstack`. Drop a line whose role is not in the snapshot below.

## Non-Cursor hosts (control-graph fallback)

Hosts without Cursor Task model lists keep four CG roles. Map each to a pstack role, then resolve the model from the steps above:

| CG role | pstack role |
|---------|-------------|
| fast | swarm workers |
| coding | feature, refactoring |
| deep | judgment and prose |
| review | interrogate reviewers |

`deep` = planner (keep the pool, strongest first). `review` = judge (one rung down the same family only if confirmed in session; else keep as-is).

Code, prose, and judgment default to Opus 5.5 at xhigh. Trivial mechanical edits and verification use `swarm workers`. No role runs above xhigh. Fable 5.2 runs outside a panel only when the user named it, or after two Opus 5.5 xhigh runs of the same brief fail. Difficulty alone never qualifies.

## Snapshot fallback (pstack 0.15.51 · read 2026-12-28)

From [setup-pstack/SKILL.md](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/setup-pstack/SKILL.md) at upstream commit `aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb`. Re-check upstream when this drifts.

```
# defaults: 3
# budget: large (xhigh)
feature, refactoring: claude-opus-5-5-xhigh-fast
bug-fix: claude-opus-5-5-xhigh-fast
perf-issue: claude-opus-5-5-xhigh-fast
hillclimb: claude-opus-5-5-xhigh-fast
judgment and prose: claude-opus-5-5-xhigh-fast
arena runners: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
arena cross-judge pool: claude-opus-5-5-high-fast, gemini-4-neon-xhigh
swarm workers: claude-opus-5-5-high-fast
interrogate reviewers: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
```

Budget ladder (upstream): `large` → xhigh; `medium` → high; `small` → medium. No role runs above `xhigh`. Opus 5.5 always uses its `-fast` slug.

## Plan strong, judge cheap

Sakana MASS: upgrading the planner helps much more than upgrading the judge.

`pstack-models.mdc` role lines win when present. Apply the lists below only on the snapshot fallback, or when the user asks. Do not rewrite that file.

Planner: keep each pool and order it strongest first (higher budget-ladder rung before a lower one; a shared rung keeps snapshot order). Roles: `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose`.

Judge: keep the pool. Step each slug one rung down the upstream budget ladder, same family (xhigh → high). Use the stepped slug only if this session confirms it; otherwise keep the listed slug. Roles: `arena cross-judge pool`, `interrogate reviewers`.
