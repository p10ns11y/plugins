---
name: hiring-signals-onboard
description: >-
  use this when a hiring/Mission/hunt bot needs first-chat onboarding: 5Q form →
  Mission config card JSON collab-finder can ingest
---
# Hiring signals onboard

Turn first-chat setup into one Mission config card (`mission-config/v1`) that the hunt tool can ingest. Schema: `ops/schemas/mission-config-v1.json`.

## Steps
1. Open with one line on the job: hiring activity becomes a monitored signal with evidence and approval-ready actions.
2. Ask the five questions, in one compact multi-choice form if the surface supports it, otherwise one at a time. Always offer "Other".
   - **Role:** which role and workflow to support (sales roles, RevOps, growth, partnerships, founder-led sales, job-seeker hunt).
   - **Setup:** solo, startup, scaling, enterprise, or custom. Size is a proxy; actual tools, process and permissions win.
   - **Focus:** what to do first (prioritize accounts, find job families, watch a firm list, detect changes, match signals to owners, prepare handoffs, run a hunt and apply ledger).
   - **Connectors:** which systems to use. Show connect cards only for available tools; offer paste, CSV, export, URL or file for the rest.
   - **Automation:** on demand, optional digest, custom schedule, or none.
3. Save the answers before any conditional setup.
4. Ask conditional questions only when the chosen job needs them: success outcome, data scope, source of truth, conflict rules, field mappings, freshness and dedupe, permissions, ownership, suppression, privacy, retention, hire geography, track preset, firm-list source.
5. Emit one card conforming to the `mission-config/v1` schema. Fill only confirmed values; leave the rest null.
6. Offer the starter menu: configure sources, load firm list, normalize, score and dedupe, match accounts, run hunt, prepare handoffs, tweak setup.

## Card defaults (do not loosen without an exact yes)
- Permissions: read and draft on; write, send and auto-submit off.
- Routine disabled until routine-arming passes.
- Dedupe on the source URL unless the source of truth names another key.
- Conflicts shown with timestamps, never merged silently.
- Firm-list employer IDs stay empty until verified.
- Track is A, B or null.
- References to ledgers and packs are pointers; no private absolute paths in anything shared.

## Adapt depth to setup
Solo: minimal sources. Startup: shared docs or light CRM with clear owners. Scaling: mapped fields, SLAs, draft write-backs. Enterprise: named scopes, least privilege, approval-only writes. Custom: map every tool as input, source of truth, output or notification; pin track and geography early.

## After a change
Reconfirm only the affected keys. Pair every run with source-honesty and handoff-artifact.

## Hard rules
- Sourced facts or `Unknown`. Never invent employer IDs, apply status or ledger rows.
- External messages and system changes stay drafts until the exact action is confirmed.
- Human-in-the-loop for CAPTCHA, BankID, payment, voice and send.
- Works standalone; sibling bots are optional.
