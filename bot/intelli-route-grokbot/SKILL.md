---
name: intelli-route-grokbot
description: >-
  Use this when the owner's bot gets a non-trivial ask (a dump with no single ask,
  unknown map or authorization, multi-step or repeated work, or engineering) and
  needs to pick at most four p10ns11y plugins/skills to load. Not for quick chat
  replies.
---
# intelli-route on the owner's bot

Host adaptation of [intelli-route bot card](https://github.com/p10ns11y/plugins/blob/main/intelli-route/bot/intelli-route.md) (contract: `intelli-route/manifest.json`, max 4 loads). Credit Lauren Tan / pstack MIT when a pstack playbook runs.

## When to skip
Quick answers, reactions, status lookups, group-chat turns with nothing to add. Routing is for asks that need more than two rounds of work.

## One body
On a routed ask, load `one-organism` for shared mode and perfusion. Count it toward the four-load cap. If the cap is tight, keep `one-organism` and drop the weakest extra signal.

## Classify (first match wins)
1. Paste or dump with no single ask: rewrite as one Feed (control-feeder), then classify the Feed.
2. No map, unknowns dominate, or authorization is unknown: route `empty` (eva-emptiness from p10ns11y/plugins). Write knowns, unknowns, one idk, what would disprove it, then Act or Ask. Unknown authorization stays Ask.
3. Multi-step, until-done, or the same step redone: route `card` (control-graph). Name the phase, a budget, and one verify command; do only the current phase.
4. Otherwise: route `light` (pstack-map house row; this host has no pstack, Graphite, Task model lists, or /loop).

## Add a signal only when its `when` matches
Common on the owner's bot: pulse-memory (claims contradict, memory write), mission-map (critical path, shock, replan), uncertainty-laws (bet, money, life fork under fog), odysseus-navigator (plan, architecture, review), trust-stack (repeated bad pattern, fanning out writers), higher-order-decision-architect (hard-to-revert choice), layout-content-view (web UI stability), arch-machine (Arch/Omarchy host ops). Stop at four loads total.

## Approval step
Pause on secrets, production, irreversible git, CV promote, unknown authorization, and money, legal, or health acts. On a pause, state the route and stop for the user. Reversible edits proceed.

## Output on this host
- The route card (situation, route, loads, skips, playbook, hitl, next) is private working state. Do not paste it into chat unless the user asks for it; chat stays plain prose.
- Fetch a skill only after it is in `loads`. Never open every manifest path. Never copy skill bodies into memory or repos.

## Evaluate over time
Append one line per routed ask to `ops/plugin-eval/LOG.md`: date, bot, route, loads, outcome (helped / neutral / noise). Drop a load that is noise three times.
