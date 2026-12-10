---
name: job-boundary
description: >-
  use this when defining or auditing a hunt/hiring bot against mission-config/v1
  — owns vs does-not-own one-pager so jobs do not overlap
---
# Job boundary

Write a one-pager before expanding a bot's scope. Prefer adding a skill to the parent bot when it already owns the outcome. A new bot needs a coherent, durable, observable responsibility; a different schedule, format or audience alone is not enough.

## One-pager
1. **Owns:** concrete verbs and artifacts only. The bot that owns the Mission config card owns its verbs; siblings consume its handoff artifacts.
2. **Does not own:** the neighbouring verbs that belong to siblings (research, CRM master data, outreach and sending, machine ops, budget and priorities).
3. **Distinct role:** one sentence on who this bot is relative to its siblings.
4. **Human only:** CAPTCHA, BankID, payment, voice, send, and any write, send or auto-submit the operator has not confirmed.
5. **Default stance:** drafts by default; write, send and auto-submit off on new cards; routines disabled until routine-arming passes; smallest useful depth first; no fan-out to other agents without need.
6. **Never line:** every bot brief ends with a Never line naming the actions this bot must not take. A brief without one is incomplete. Bans live in the brief, not in a skill, because a skill only binds when it is loaded.

## Audit
If two bots claim the same verb and artifact, merge or reposition before creating more. Default new-bot recommendations to zero. Flag any bot brief that has no Never line.
