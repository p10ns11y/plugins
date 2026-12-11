# Bot skills

Skills Peramanathan wrote or asked for to run his bots: how they coordinate, decide, hand off, arm routines and keep public repos clean.

| Skill | Description |
| --- | --- |
| [agentic-sprint](agentic-sprint/SKILL.md) | use this when a product or UI problem needs a fast, structured decision and a tested preview in about four hours instead of open-ended iteration; adapts a five-day design sprint to agents with the owner as Decider |
| [agents-md-contract](agents-md-contract/SKILL.md) | use this when launching a cloud agent, replying to one, or setting up AGENTS.md in any repo — enforces a model self-check (grok-4.7, valid params, no approval wait), upfront Head + Tail plans, and PR contracts |
| [apply-response-watch](apply-response-watch/SKILL.md) | use this right after an apply submits, and on every hiring-mail check — confirm ATS mail, keep the watch list, write reject/feedback into SoT, and ping prep on next-stage |
| [approval-carry-over](approval-carry-over/SKILL.md) | use this before asking the owner to re-approve a PR, branch or plan after a rebase, force-push, or new commit |
| [bot-rules](bot-rules/SKILL.md) | Rules every bot follows when messaging the owner, deciding whether to ask, launching cloud agents (self-check model before start), writing upfront Head + Tail plans, and before acting on any plan. |
| [cos-plate-strategy](cos-plate-strategy/SKILL.md) | Use when the coordinator bot needs adaptive oversight — finish work with minimal operator presence; PARKED means off their attention not stop work; ration tokens not their worker-attention; escalate by stuck-time; ensembly pulse steers without writing G. |
| [cos-token-budget](cos-token-budget/SKILL.md) | Use when checking token usage, setting a daily allowance, or deciding whether bots should slow down or stop for budget reasons. |
| [design-eng-agentic-ui](design-eng-agentic-ui/SKILL.md) | use this when designing or shipping UI with agents — encode hierarchy/constraints/DESIGN.md and ship in-repo, not vibe-only prompts |
| [grok-build-consultant-pass](grok-build-consultant-pass/SKILL.md) | Use when launching short consultant coding passes with Grok Build on the laptop until a stated deadline. |
| [handoff-artifact](handoff-artifact/SKILL.md) | use this when packaging a hiring/Mission signal for another bot or human — mission-config/v1 stamp + signal→account→evidence→decisions needed |
| [hiring-signals-onboard](hiring-signals-onboard/SKILL.md) | use this when a hiring/Mission/hunt bot needs first-chat onboarding: 5Q form → Mission config card JSON collab-finder can ingest |
| [intelli-route-grokbot](intelli-route-grokbot/SKILL.md) | Use this when the owner's bot gets a non-trivial ask (a dump with no single ask, unknown map or authorization, multi-step or repeated work, or engineering) and needs to pick at most four p10ns11y plugins/skills to load. Not for quick chat replies. |
| [job-boundary](job-boundary/SKILL.md) | use this when defining or auditing a hunt/hiring bot against mission-config/v1 — owns vs does-not-own one-pager so jobs do not overlap |
| [live-engine](../live-engine/skills/live-engine/SKILL.md) | Use this when coordinating non-trivial work: pick one live working set, do not spawn extra specialists, verify before irreversible acts, then recover. Can work with pulse memory and Ensembly as separate systems. |
| [local-open-weights](local-open-weights/SKILL.md) | use this when installing or checking the pinned local open-weight models on box, mac-mini, or laptop-1, including a new machine or a new account |
| [public-host-alias](public-host-alias/SKILL.md) | use this before writing or reviewing any git commit, PR, issue, comment, or public doc that mentions a machine, host, laptop, path, username, Tailscale, or VNC — replace real host names with stable aliases |
| [pulse-ownership](pulse-ownership/SKILL.md) | use this before admitting, verifying, citing, or writing any pulse, Channel IR, hiring ledger, or memory store — read the master ownership map first and do not treat replicas as SoT |
| [reader-vs-agent-copy](reader-vs-agent-copy/SKILL.md) | use this when writing or editing any user-facing page, README, PRODUCT.md, marketing, or shipped walkthrough — and when prompting cloud agents to do the same; before publishing copy that might mix agent advice with reader content, leak internal code words into public git, or default to vague placeholder words instead of precise ones |
| [rejection-pattern-watch](rejection-pattern-watch/SKILL.md) | use this when a hiring outcome changes or when writing a weekly pulse — log how applications move and die as facts only, never attribute an initiator or grow a story |
| [routine-arming](routine-arming/SKILL.md) | use this before creating or enabling any digest/watch routine on a mission-config/v1 card — keep digests disabled until SoT, destination, and approval are confirmed |
| [source-honesty](source-honesty/SKILL.md) | use this when ingesting or merging hiring/job/account facts under mission-config/v1 — mark Unknown, show conflicts with timestamps, never silent merge |
| [visualizer-starting-screen-rebuild](visualizer-starting-screen-rebuild/SKILL.md) | use this when building, reviewing or speccing the Visualizer starting-screen rebuild (p10ns11y/visualizer issue #79): invariants, code impact, step order, cloud-agent prompt asks and the review checks the reviewer enforces |
| [wake-loop](wake-loop/SKILL.md) | Run at the start of every user turn, routine wake and background completion, before touching the new ask: wake-up scan, one owner per task, event-loop tracking, and the dos and don'ts. |

## Credits

The five-day sprint shape in agentic-sprint comes from Jake Knapp, with John Zeratsky and Braden Kowitz. Ideas and structure only.

intelli-route-grokbot follows Lauren Tan's pstack (MIT) when a pstack playbook runs.
