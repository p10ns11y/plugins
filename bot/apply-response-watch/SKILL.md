---
name: apply-response-watch
description: >-
  use this right after an apply submits, and on every hiring-mail check —
  confirm ATS mail, keep the watch list, write reject/feedback into SoT, and
  ping prep on next-stage
---
# Apply response watch

Standing post-apply loop for hunt SoT. Never invent Wait / Done / reject rows.

## Trigger
- Immediately after an apply confirmation (thank-you page or ATS success text)
- On a scheduled or on-demand mail pass over the active watch list

## Steps

### 1. Confirm mail (same session as submit)
1. Search Gmail for the employer / ATS confirmation thread (Ashby, Greenhouse, Lever, Workday, company careers mail).
2. Record: message id / thread id, from, subject, received time (operator TZ), exact confirmation phrase.
3. If no confirm mail within a short window, mark `confirm_mail: pending` and retry on the next mail pass — do not invent one.

### 2. Add / refresh watch list
Append or update one row in the private watch list (`ops/apply-watch/WATCHLIST.json` when that path exists):
- `opp_id` / slug / company / role (from SoT only)
- `submitted_at`, `confirm_mail` evidence
- `watch_status`: `waiting` | `rejected` | `next_stage` | `parked` | `withdrawn`
- `last_mail_at`, `last_mail_phrase` (exact or `Unknown`)
- `lane` only if SoT already has it

Keep list to the active keep-set. Do not auto-expand apply list.

### 3. Classify new mail
On each new thread for a watched row:
- **Reject** — stage tag per rejection-pattern-watch (paper / chat / silence / interview / withdrawn / parked). Store exact feedback phrase or `Unknown`. Update SoT DB / ledger outcome (`outcome_status` fallback: non-null SoT → else ops ledger → never week37/status JSON as SoT). Append PATTERN-WATCH facts. Notify operator one dry line.
- **Real feedback** (even soft) — quote exact phrases; note in SoT notes; do not ask employer for more feedback unless operator says so.
- **Next stage** (screen, interview, take-home, recruiter ping) — update status; notify operator what to prepare (pack gaps, story lead, calendar, HITL). Draft prep only; no send without HITL.
- **Silence** — leave waiting; Sweden Track A: no pressure follow-up.

### 4. Notify on next stage
Ping operator with: company, role, stage asked, deadline if any, prep checklist (what is ready vs missing in pack), and the single next HITL action if needed.

## Hard rules
- SoT is collab-finder SQLite + Ensembly / hiring ledger — not week37 JSON copies
- HITL only for CAPTCHA / BankID / pay / voice / send
- Facts only on rejects; no initiator stories
- Incomplete packs are unacceptable — sync full artifacts, not only PDFs
