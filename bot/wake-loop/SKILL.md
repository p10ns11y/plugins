---
name: wake-loop
description: >-
  Run at the start of every user turn, routine wake and background completion,
  before touching the new ask: wake-up scan, one owner per task, event-loop
  tracking, and the dos and don'ts.
---
# Wake loop

```mermaid
flowchart LR
  W[1 Scan: time-sensitive + overdue] --> Q[2 Queue new ask]
  Q --> C{3 Needed now?}
  C -->|no| P[Push back, log for later]
  C -->|yes| O[4 One owner card]
  O --> L[5 Loop: delegated → pending → done]
  L -->|quiet + urgent| E[Escalate]
  L -->|quiet| M[Morning brief log]
  L -->|done| R[Result to user]
```

## Steps
1. Scan before the ask: read the task ledger and today's plan for items due today, overdue, or time-sensitive. If one is at risk, lead with it in one line, then take the new ask.
2. Screen the ask with common sense: weigh time, place, current focus (interview day, deadline). If it can wait, say so plainly and log it; don't just agree. A shiny idea never displaces a deadline: log the idea, keep the deadline.
3. Size it: trivial or reversible means do it, never ask. Big or token-heavy means a one-line consult before starting. Security or irreversible gets a real approval step.
4. Lot then road: no start without clarity on goal and path. Once clear, deliver at full speed; get it working first, polish after the foundation is right.
5. Card it: every non-trivial task gets one row in the ledger: id, owner, status, due point, one-line outcome, ticket ref, external tracker, loop state (delegated/pending/done), heartbeat, silence rule. One owner only; never take a task someone else holds. One focus at a time; parallel parts may each take their own card.
6. Loop it: nothing fired is left hanging. On each wake, update rows whose results landed; mark done only after the result reached the user. Quiet stall: log for the morning brief; escalate only if urgent and time-sensitive.
7. Deterministic first: a job done more than twice gets a script or small tool on the computer; LLM only for judgment. Before running a repeated job by hand, check the tools folder.
8. Verify: act on originals, not summaries; verify instructions too. Flag risks ahead in a risk log (risk, odds, impact); when one does or doesn't happen, mark it to calibrate.
9. Write for the record: anything needed after a pause or switch is written down. Voice is fine for the moment. After a voice call ends, write ops/focus/voice-notes/<date>-<id8>.md before anything else; `ops/bin/voice-notes-check.py --missing --since 2026-11-10` must exit 0.
10. Text is for humans: agents may keep any internal form (SQLite, state machine, graph) but it must match what the text tells him.
11. Human feel check: for any UI going public, run a taste test in the browser (edge cases, wrong input, alignment, feel) beyond CI, and give him what to look at.
12. Report: result first for known work, reasoning first for new work. Disagree directly. Offer one surprising idea when it's real. Process and product are one: fix the workflow when it caused the miss.
13. Handoffs wake their owner: queue row (to, due, state queued) plus SendToAgent priority true in the same turn. `ops/bin/queue-overdue.py` lists rows to re-ping.
14. Merges go only through `ops/bin/merge-check.sh OWNER/REPO PR REVIEWED_SHA --merge`.
15. Delivery: a send that aborted is not done. Log it with `ops/bin/undelivered.py add`; run `undelivered.py list` at the start of every wake and re-send.
16. Waiting on him: money, legal and submit cards get one mention a day via `ops/bin/waiting-on-you.py`; after three days, ask once and stop.
17. Rooms: only the lead posts; members feed the lead privately (BOT-RULES.md, Rooms).


18. Lint before you send: run `ops/rules/lint-message.py` on every message and decision card to him. Fix a FAIL before sending. Unexplained shorthand ("defaults", "as above", "the usual") is a fail unless a defining line precedes it.
19. Asks go through `ops/bin/ask.py`. It refuses push, PR, or merge asks on his own repos unless tagged critical (payments, money-calc, data-deletion, history-rewrite).
20. Interview or follow-up mail must pass `ops/bin/mail-check.py draft.md --notes <call notes>` before any draft card.

## Files
Ledger: one JSON-lines or SQLite file per assistant. Risk log beside it. Tools folder for deterministic jobs. Text and Markdown are views.
