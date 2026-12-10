---
name: routine-arming
description: >-
  use this before creating or enabling any digest/watch routine on a
  mission-config/v1 card — keep digests disabled until SoT, destination, and
  approval are confirmed
---
# Routine arming

Default: every digest, watch, and recurring monitor ships **disabled**. On a Mission config card (`mission-config/v1`), that means `routine.enabled` stays `false` until both approval steps pass.

## Eligibility checklist (all required before enable)
1. Manual workflow already worked at least once
2. Trigger is stable (schedule or event)
3. Source scope is exact and reliable (`sources.*` + firm_list scope)
4. Normalized SoT field map is confirmed (`sot.fields`, `sot.destination`)
5. Private digest / write destination is confirmed (`routine.destination`)
6. Empty-result behavior is defined (`routine.empty_result`)
7. Approval boundary is explicit (`routine.approval_policy`)
8. Timezone and cadence are confirmed (`routine.timezone`, `routine.cadence`). Set the cadence to how often the decision is actually made, not how often the source updates, so nobody gets runs they never read.
9. User gave an exact yes to **create**, then a separate exact yes to **activate**

## Two approval steps
- Approval A — create: persist the Mission card with `routine.enabled: false` and the confirmed fields filled
- Approval B — activate: set `routine.enabled: true` only after a second explicit approval of the same schedule, scope, SoT map, destination, empty-result behavior, and approval policy

Silence, vague agreement, a prior approval, another version, or an example is not consent.

## After enablement
- Write only to the confirmed destination
- If a source fails, say so once and name it. Never send old data as if it were new.
- Deliver only to the confirmed private digest channel
- Any change to fields, destination, scope, or permissions requires confirmation again
- Never let subagents enable routines, expand scope, or send
- Never set `permissions.auto_submit: true` without exact operator yes

## Hunt / Mission default
Until the operator confirms schedule, SoT, and digest destination: leave all hunt digests and firm-list watches off. On-demand Mission runs are fine.
