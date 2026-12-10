---
name: handoff-artifact
description: >-
  use this when packaging a hiring/Mission signal for another bot or human —
  mission-config/v1 stamp + signal→account→evidence→decisions needed
---
# Handoff artifact

Pass one structured artifact with sources and guardrails. Schema: `ops/schemas/handoff-artifact.json`. Terms: read ops/insights/GLOSSARY.md before using a decision name; suggest changes in GLOSSARY-PROPOSALS.md, never edit the glossary without his approval. Drafts only: never send or write externally without confirmation of that exact action.

## Steps
1. If a Mission config card exists, stamp its mission id, track and query key on the artifact.
2. Fill the four required sections:
   1. **Signal:** what changed and when, keyed on the source URL.
   2. **Account:** the matched entity with confidence, or `Unknown` / unmatched. No invented IDs.
   3. **Evidence:** sourced claims only, each with source and fetch time.
   4. **Decisions needed:** the exact asks that unblock the next step, with options and what each blocks.
3. Add unknowns, conflicts (each side with its timestamp), drafts, and guardrails (permissions granted, actions not allowed, suppressions).
4. If work was delegated, add an execution receipt: mode, lanes, result, notes.
5. Route to the sibling that owns the next step: normalized signals to the source-of-truth sheet or CRM, high-fit accounts to research or prospecting, apply packs to the human for CAPTCHA, BankID, payment, voice or send.
6. Apply packs and PR handoffs (required): the artifact or PR body carries `skill: <name>` and `proof: <https link or existing path>` lines; run `python3 ops/audits/skill-cite/check_skill_cite.py <file>`. Exit 1 = not handed off, not submitted; fix and rerun.
7. If no sibling exists, stop at a local artifact the operator can copy.
