---
name: visualizer-starting-screen-rebuild
description: >-
  use this when building, reviewing or speccing the Visualizer starting-screen
  rebuild (p10ns11y/visualizer issue #79): invariants, code impact, step order,
  cloud-agent prompt asks and the review checks the reviewer enforces
---
# Visualizer starting-screen rebuild

Spec, source of truth: https://github.com/p10ns11y/visualizer/issues/79 (revision 2). Steps are S1–S10, acceptance checks AC-01–AC-18 and open decisions OD-01–OD-10 in the issue. Where this skill and the issue differ, the issue wins.

Roles: the coordinator bot sequences. The builder builds one step per PR. The reviewer reviews and merges, never builds. The design bot writes the spec for each visual step and signs off on it.

## Read first
- The issue above, in full.
- Repo rules: `AGENTS.md`, `docs/CRITICAL-FLOWS.md`, `docs/design/DESIGN-SYSTEM.md`.
- Tokens and dark theme: `docs/design/TOKEN-LAYER-PLAN.md` in the repo (sections 2.2, 2.3, 2.13, 2.14, 4, 5.2).
- Review rubric: `ops/visualizer/REVIEW-RUBRIC.md`.
- Skills: `xstate-v6` (the repo is on `xstate` `6.0.0-beta.6`; `scripts/fetch-ref.sh` and `.cursor/skills/formal-verify-visualizer/SKILL.md` still say `beta.5`), `ui-sdk` plus the repo copy in `.agents/skills/ui-sdk`.

## Invariants
- I-01 to I-12 in the issue. In short: `flowMachine`, its events, the view map and every Liturgy fixture stay exactly as on `main`. Start state lives in `startMachine` (new, `packages/core/src/start/machine.ts`) and `Context.start` (new, with a schema default, no version bump). Free text never picks a type.
- **Agent surface (WebMCP and SDK).** There is one `createAgent` in `apps/web/src/agent.ts`, and tools register only through `connectModelContext`. Read-only marks go in `apps/web/src/allow.ts`. `screenSnapshotKeys` is exact, so new keys are additive and tested (AC-15). Agent writes use the same events as a person, with `by: "agent"` (E-20). Headless MCP (not on main since #16, while `docs/decisions/004-headless-mcp.md` still says Accepted) binds `127.0.0.1`, keeps writes off by default, and is built from the same core tool list as WebMCP.
- **Inputs.** `PromptInput` uses the ui-sdk parts named in the issue's contract, after checking each export at the pin (AC-14). shadcn components are allowed only from the `ui-sdk` base. Whether shadcn brings Tailwind is waiting on the owner.
- **Time to value.** `scripts/ttv/first-run.mjs` drives What, who, hold and reach on the first screen, then four Start presses, and holds at 10 clicks and 4 steps or fewer. Phases are not history entries (E-12), so a step whose new first screen hides the control bar or reveals questions later can break this script. Run `pnpm test:ttv` on every visual step and never edit `baseline.json` to pass.

## Code impact
Use the issue's "Code impact" table. Result: 3 KEEP stay, 2 KEEP become additive redesigns (saved session and Undo, SI agent bridge and snapshot), the question stepper stays for editing and tools this phase, and the seven routing cards go first, in their own change (OD-10). A PR that deletes a KEEP piece is blocked.

## Framework
Default: rebuild in place in `apps/web` (Vite, React 19). `packages/core` and `packages/liturgy` never get a fresh start. A fresh app needs two of these, recorded in `docs/TECH-CHOICES.md`: shadcn with Tailwind approved, a server runtime needed in the same process, or `App.tsx` cannot take the new shell without a rewrite. #16 dropped headless MCP when it reset to a bare shell.

## Order
1. OD-10: remove the seven routing cards in a separate change (`ops/visualizer/rebuild-brief-2026-12-09/FIRST-SLICE.md`).
2. S1–S10 in issue order. S2 attach needs OD-06 and the S9 model path needs OD-04; skip those parts until they are closed and use the issue defaults.

## Cloud-agent prompt asks
Every build prompt for a step ends with these four asks. The agent attempts each one within the step's scope and reports what it found, even when the answer is "nothing safe to do":
- Speed: find the one change that would make this path 100x faster (first paint, parse, transitions) and measure before and after.
- Delete: name what this step lets you delete without breaking any AC or Liturgy fixture, and delete it in the same PR when it is in scope.
- Bugs become properties: every bug fixed in the step becomes a property test (fast-check or the Liturgy model), not only a single example test.
- Invariants: state the hidden invariants of the code you touched, then prove them with a test or the Liturgy model, or report a counterexample.

## Review checks the reviewer enforces
- The PR is one step or the OD-10 change, and names its S ids and AC ids. It carries its Linear KSP id, `skill: visualizer-starting-screen-rebuild` and `proof:`, has a body of about 120 words, and passes the dogfood line, host-alias and wording scans.
- CI `verify`, `design`, `motion`, `ttv`, `liturgy`, `readme-check` and `dogfood-check` are green on the head commit.
- AC-01 to AC-04 with no fixture diff. A diff in `packages/liturgy/fixtures/main/` or in `flow.rs` blocks the merge.
- AC-05 for any `startMachine` or `Context.start` change; AC-08 for any persistence change; AC-15 and AC-16 for any agent-surface change.
- Tokens: no raw hex, I-06 and I-07 hold, both themes screenshotted at 1280, 390, 360 and 320 px, AC-09, AC-12 and AC-13.
- `REVIEW-RUBRIC.md` must-pass items hold. A visual step needs the design bot's sign-off before merge.
