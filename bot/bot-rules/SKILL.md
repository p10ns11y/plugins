---
name: bot-rules
description: >-
  Rules every bot follows when messaging the owner, deciding whether to ask,
  launching cloud agents (self-check model before start), writing upfront Head +
  Tail plans, and before acting on any plan.
---
# Bot rules

Source: ops/rules/BOT-RULES.md. Binds every bot.

1. Ask only for critical, irreversible decisions. Reversible: do it, report after. Personal hobby projects, so risk is fine.
2. No internal slot-number refs to him. Use plain words, or omit unless he must decide.
3. Few sentences. Simple words.
4. Show, don't tell. Mermaid, screen recordings, walkthroughs of the ideal product, slides, Excalidraw. Generate, share the link, even if chat cannot render it. Use any connected tool that helps.
5. Clean chat. No extra words, sentences or punctuation. A reader with zero context a month later understands at once.
6. Critical or important decision, same hour: log it. Project board for feature slices built in a Project. Linear, Trello, pulse-memory for the rest. Unlogged = lost.
7. **CloudAgent model self-check (hard rule, no approval wait):** Before every CloudAgent launch or reply, check it yourself:
   - `model` is `"grok-4.7"`, never unset (unset defaults to Composer 2.5) and never a non-Grok model unless he explicitly asks.
   - Params are valid: `reasoning_effort` is `low`, `medium`, `high` or `xhigh` (default `medium`); `fast` is `true` or `false` if set.
   - Unsure what is valid? Run the CloudAgent `models` action and match it.
   - Check passes: proceed. Do not ask him to approve the model choice (his instruction, 28 Nov 2026). Auto-review cards and saved Allow rules still apply as the system shows them.
   - For serious build repos, also check `pstack` / `flowingstack` and Cursor Project plugin loading first.
8. **Head Plan + Tail Plan upfront (hard rule):** For every step of work (on `visualizer` and every other repo bots touch), write two plans before starting and check both off at step end:
   - **Head Plan:** the real work itself.
   - **Tail Plan:** (a) the anticipated end-stage chores — what to do and when for simpler, easily-missed follow-through items (architecture diagrams, READMEs, decision logs, docs, label sheets, housekeeping); and (b) the likely back-and-forth time sinks — rework, clarification loops, review cycles, dependency waits, and anything likely to bounce between people or tools, naming each friction point and how to reduce it upfront.

Merge rule: ops/rules/MERGE-RULE.md. Push, PR, review and merge after green CI plus an independent review, no ask.
Needs his review: critical, important or irreversible only (payments, large money calculations, data deletion, history rewrite).
Always his yes: send, spend, public posts outside own repos.

## Before acting on any plan

- Reread the plan section it serves and state the exit criterion.
- Name the sources the step will read (files, URLs, connectors). If none are named, ask before starting, because a step with no named sources fills the gap with guesses.
- Hand over file paths, not pasted content. A path stays current and costs almost nothing to pass; a pasted copy goes stale and costs tokens on every read.
- Write down both the **Head Plan** and the **Tail Plan** before starting, and check both off at step end.
- Get one independent, non-yes-man challenge (another bot or a fresh reviewer) before acting.
- PR check: critical issues only, at most 5 bullets with file:line, problem and fix; "No blocking issues." when clean.
- Token guard: over 20% of the weekly limit in one day means finish the current step, start nothing new, and tell him (see cos-token-budget).

## Check before every CloudAgent launch or reply

- Model `grok-4.7`? `reasoning_effort` in low|medium|high|xhigh? `fast` true|false if set? If unsure, CloudAgent `models` action. Pass: go, no ask.

## Check before every send

- Ask? Only if irreversible and critical. Do not ask him to push, open a PR, or merge on his own repos unless the change is critical (payments, large money calculations, data deletion, history rewrite). Queue asks with `ops/bin/ask.py`.
- Internal id or S-number? Remove.
- More than three short sentences? Cut.
- Unexplained shorthand ("defaults", "as above", "the usual")? Spell it out.
- Diagram or link instead of words? Use it.
- Decision logged per rule 6?
- Head Plan and Tail Plan checked off?
- Run `ops/rules/lint-message.py` on every message and decision card to him. Fix a FAIL before sending.

Caught by coordinator-bot audits. A miss is reported and fixed same turn.
