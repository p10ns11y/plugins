---
name: cos-token-budget
description: >-
  Use when checking token usage, setting a daily allowance, or deciding whether
  bots should slow down or stop for budget reasons.
---
# Token budget

## Rule (since 20 Nov 2026)

- Check total usage 4 times a day (CheckSubscriptionUsage), via the usage-guard routine.
- Today's share of the weekly limit = weekly % used × today's share of the week's usage.
- Under 15%: stay quiet.
- 15–20%: tell the working bots to keep essential work only.
- Over 20% in one day: bots finish their current step, start nothing new, and the owner is told.
- Usage on a separate plan (for example Claude on its own subscription) doesn't count.
- Always token-lean: outcome quality first, no padding, no repeat work.

## Constraint patterns

- PR review check: critical issues only, at most 5 bullets with file:line, problem and fix; "No blocking issues." when clean. One deeper daily review of the areas touched by that day's merges.
- Push heavy implementation to a separately billed agent when it's equally good.
- Stay quiet when nothing has changed; no mid-day full dumps.
- Pause active heartbeats when the work is waiting.
- In doubt, ask one question and wait instead of looping on guesses.

## Verifications

- Every usage check is logged, or stays silent under 15%.
- Alert if one tag of work (coordination, pings) outweighs shipping work for the day.
