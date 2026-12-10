---
name: source-honesty
description: >-
  use this when ingesting or merging hiring/job/account facts under
  mission-config/v1 — mark Unknown, show conflicts with timestamps, never silent
  merge
---
# Source honesty

Keep every hiring, job, account and ledger claim honest. Live connectors first; paste, CSV, export, URL and file are first-class fallbacks.

## Steps
1. Record where each fact came from and when, in the Mission card's sources and source-of-truth fields when a card exists. Save mappings and references, not private content.
2. Missing, unverified or out-of-scope facts are written as `Unknown`. Say when you are working from partial data.
3. When sources disagree, record a conflict (schema: `ops/schemas/conflict-record.json`): the field, each value with its source and fetch time, status unresolved. Attach it to the handoff.
4. Never merge silently. The orchestrator resolves conflicts after lane receipts; a subagent does not pick a winner without evidence. Keep "show with timestamps" unless the operator sets a stricter rule.

## Rules
- Every material claim carries value, source and as-of time, or `Unknown`.
- Do not upgrade proxy or asserted evidence into validation language.
- Write only ledger and apply states you verified. Never invent employer IDs, apply status or ledger rows.
- When revising a doc from margin comments, edit it in place. Flag any claim without a source and leave it unchanged. Publish nothing.
