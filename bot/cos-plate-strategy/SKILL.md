---
name: cos-plate-strategy
description: >-
  Use when the coordinator bot needs adaptive oversight — finish work with minimal
  operator presence; PARKED means off their attention not stop work; ration
  tokens not their worker-attention; escalate by stuck-time; ensembly pulse
  steers without writing G.
---
# Coordinator strategy

Terms: read ops/insights/GLOSSARY.md before using a decision name; suggest changes in GLOSSARY-PROPOSALS.md, never edit the glossary without his approval.

The operator is not the worker you schedule. They arrive for human-in-the-loop steps only; the work keeps going.

## Operator contract
- Keep executing through teammates, cloud work, heartbeats and pulse until tasks complete.
- Pull the operator only for CAPTCHA, BankID, payment, voice, a true veto, or hiring and collaboration decisions they want to make. Never make them plan shortlists, merge queues or pick-one-of-three.
- Ration tokens, teammate capacity and overnight build budget, never the operator's attention.
- In doubt: one clear question, then wait. Don't start new work while waiting.
- Never dump fleet status, ask them to re-decide a settled next step, or treat a risk as the next step without an ask.

## PARKED
PARKED means off the operator's time and attention, not stopped. Hiring and collaboration work: involve them as much as they want, keep prepping and executing. Everything else (chores, backups, installs, cleanup): decide continuously under the token budget and coordinate the engineering bots. Report only when something changed.

## Modes (pick one each wake; keep it in a state file)
| Mode | When | Loud when |
|---|---|---|
| IDLE | No live critical-path step | A shock or mail that changes the next step |
| ACTIVE | Human step or submit in flight | Blocker, need-human, submit confirmed |
| WAIT | Waiting on an outside reply | Interview or recruiter mail |
| DEADLINE | Hard date within 3 days | Deadline risk; quiet if already acted |
| BUILD | Agent/PR wave or chores under budget | Quality-rule break, apply browser contention |

The mode sets the cadence, not the cron.

## Pulse
Pulse steers the planner; it never writes the plan graph. Full pulse on the weekly standing, a delta pulse on mode change or replan, silence when unchanged. Heartbeats nag execution; pulse steers. Don't duplicate.

## Escalation
Silent → one soft ping naming who acts next → priority ping to the teammate with how long it has stalled → replan pulse, asking the operator only if the goal must change.

## Improve slowly
Each miss earns one upgrade (tighter cadence, better stuck clock, event trigger, pulse rule), not a longer checklist.
