# Playbook map

Expand only to pick a row. Bodies live in installed **pstack** (`skills/poteto-mode/playbooks/`) or the house skill named here.

Credit: playbook names from [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT). Synced to upstream `aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb` (pstack 0.15.51).

| Playbook | pstack if installed | House fallback | Skip on Grok when |
|----------|---------------------|----------------|-------------------|
| investigation | `/how` `/why` + investigation.md | how · why · structured-repo-explore | — |
| bug-fix | bug-fix.md | reproduce; fix; VERIFY real cmds | — |
| perf-issue | perf-issue.md | measure baseline; then change | no metric |
| hillclimb | hillclimb.md | one metric; one commit per win | — |
| runtime-forensics | runtime-forensics.md | instrument live; diagnosis first | — |
| trace-forensics | trace-forensics.md | read the artifact; diagnosis first | no trace file |
| feature | feature.md | named data shape; CG Inner ≤7 | — |
| refactoring | refactoring.md | behavior-preserving; smallest diff | — |
| prototype | prototype.md | throwaway; observe; do not ship | — |
| visual-parity | visual-parity.md | browser/screenshot verify | no UI |
| authoring-a-skill | authoring-a-skill.md | portable-skill-author | — |
| eval | eval.md | scale the design; preregister; control arm; skip a full eval on a mechanical fix | — |
| babysit | babysit.md | pr-babysit | — |
| shipping | shipping.md | tidy-commit-push; PR body is a picture, a before and an after, then door and blast radius | Graphite MWR / auto-land |
| autonomous-run | autonomous-run.md | CG budgets | “until morning” without HITL |
| autopilot-full | autopilot-full.md | one owner per PR; human merge | auto-merge |
| autopilot-stack | autopilot-stack.md | linear branches; human land | Graphite-only land |
| session-pickup | session-pickup.md | orchestrator resume (gap only) | — |
| pause-safely | pause-safely.md | write Card + leftover; stop | — |
| multi-phase-plan | multi-phase-plan.md | CG PLAN; HITL if large | — |
| worktree-cleanup | worktree-cleanup.md | git-worktrees | — |
| opening-a-pr | opening-a-pr.md | this repo PR template; ready, not draft; wait for human push | auto-push |

Large, cross-cutting, or unattended work, or a task no playbook fits, routes to the **figure-it-out** skill. The Orchestrate playbook is gone upstream. Do not route to it.

## Skills (load, do not copy)

| pstack skill | House / note |
|--------------|----------------|
| poteto-mode | load `/poteto-mode` if installed; else this map |
| poteto-help | load if installed; else this map |
| in-your-own-words | restate the goal and the problem before work |
| sharpen | deepen the prompt; do not start the task |
| reframe | name the likely problem; teach the expert words; rewrite the ask |
| how / why | load if installed; else structured-repo-explore |
| recall | pulse-memory; rebuild recent context |
| ketchup / ketchup-video | catch up this chat since the last user message |
| blast-radius | grep callers; run the proof |
| architect | architecture-synthesis |
| arena / swarm | concurrent-cli-agents |
| interrogate | review · adversarial-audit |
| automate-me / make-bot-ui / benny | skip |
| setup-pstack | writes `~/.cursor/rules/pstack-models.mdc`; see [models.md](models.md) |
| reflect | capture one session as a skill edit |
| correct | encode a repeated mistake in the repo |
| no-prose | encode enforceable claims; prune leftover agent prose |
| teach | how + why in one plain account |
| tdd | failing test first when cheap; see [ub-mode.md](ub-mode.md) |
| benchmark-checklist | vet a measured number before you report it |
| no-comments | strip narrating comments |
| typescript-best-practices | when editing `.ts`/`.tsx` |
| figure-it-out | CG PLAN + VERIFY when no playbook fits |
| show-me-your-work | decision trail the operator can review |
| create-verification-skill / maintain-verification-skill | project-local verify skill; layout-content-view when the surface is UI |
| create-formal-verification-skill / maintain-formal-verification-skill | trust-stack when a proof or model checker fits |
| statechart | draw a TLA+ model or a Lean 4 proof; mark the gap |
| unslop | load if installed; else short formal English |
| bro | restate the last message in plain words |
| technical-writing | README/PR/commit: short, factual |

## Principles (load the leaf, do not copy)

| Principle | House / note |
|-----------|----------------|
| principle-laziness-protocol | smallest change that solves the problem |
| principle-foundational-thinking | name types and data shape first |
| principle-redesign-from-first-principles | redesign; do not bolt on |
| principle-attack-the-premise | test the shared premise before another fix |
| principle-subtract-before-you-add | delete dead weight first |
| principle-minimize-reader-load | fewer layers and less hidden state |
| principle-outcome-oriented-execution | converge on the target; drop throwaway states |
| principle-experience-first | user outcome over convenience |
| principle-exhaust-the-design-space | compare prototypes before you commit |
| principle-build-the-lever | script the repeat; do not do it by hand |
| principle-model-the-domain | structure over scattered branches |
| principle-boundary-discipline | validate at the edge |
| principle-type-system-discipline | illegal states unrepresentable |
| principle-make-operations-idempotent | retries converge |
| principle-migrate-callers-then-delete-legacy-apis | migrate and delete in one wave |
| principle-separate-before-serializing-shared-state | remove sharing first |
| principle-prove-it-works | VERIFY real cmds |
| principle-fix-root-causes | fix the first fault |
| principle-sequence-verifiable-units | small checked units |
| principle-test-behavior-not-implementation | assert what a user can observe |
| principle-explain-the-number | find what limits a measured number |
| principle-guard-the-context-window | bulk work goes to a subagent |
| principle-never-block-on-the-human | **override:** HITL on secrets/prod/irreversible/auth unknown |
| principle-encode-lessons-in-structure | lint, type, or test over more prose |

## Models

Read [models.md](models.md). On Cursor, prefer `~/.cursor/rules/pstack-models.mdc` when present; else upstream setup-pstack defaults. Code, prose, and judgment default to Opus 5.5. On other hosts, map CG `fast` / `coding` / `deep` / `review` to pstack roles there.

When pstack is installed, a spawned worker reads `skills/poteto-mode/worker.md` first. See [handover.md](handover.md).

## Cursor-only (name, do not emulate)

- Graphite `merge-when-ready`
- `cursor-team-kit` `/deslop`, `control-cli`, `control-ui` (use unslop / browser verify)
- Slack **benny** automations
