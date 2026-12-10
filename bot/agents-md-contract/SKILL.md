---
name: agents-md-contract
description: >-
  use this when launching a cloud agent, replying to one, or setting up
  AGENTS.md in any repo — enforces a model self-check (grok-4.7, valid params,
  no approval wait), upfront Head + Tail plans, and PR contracts
---
# Steps
1. **Model self-check (mandatory before every `CloudAgent` launch or reply, no approval wait):**
   - `model` is `"grok-4.7"`. Never unset (defaults to Composer 2.5), never a third-party model unless the owner explicitly asks.
   - `reasoning_effort` is `low`, `medium`, `high` or `xhigh` (default `medium`); `fast` is `true` or `false` if set.
   - Unsure what is valid? Run the CloudAgent `models` action and match it.
   - Check passes: proceed without asking the owner to approve the model (owner instruction, 28 Nov 2026). System approval cards and saved Allow rules still apply.
   - For serious build work, check whether the repo already uses `pstack` / `flowingstack` or belongs in a Cursor Project so plugins are properly loaded.
2. **Head Plan + Tail Plan upfront (mandatory before every step of work):**
   - Before writing code or starting any step (on `visualizer` and every other repo), write two plans at step start and check both off at step end:
     - **Head Plan:** the real work itself.
     - **Tail Plan:** (a) anticipated end-stage chores listing what to do and when (architecture diagrams, READMEs, decision logs, docs, label sheets, critical-flow specs, and other housekeeping); and (b) anticipated back-and-forth time sinks (rework, clarification loops, review cycles, dependency waits, and anything likely to bounce between people or tools), naming each friction point and how to reduce it upfront.
3. Read `ops/agents-md/AGENTS-BLOCK.md`. It's the canonical copy, so edit it there and never edit a pasted copy instead.
4. For a new repo, make the block the first section of the root `AGENTS.md`. Then add the repo's own commands under it (lint, tests, CI, host-alias scanner).
5. For an existing repo, merge the block into the root `AGENTS.md` as its own section. Leave the existing repo content untouched. Where a rule already exists, keep the repo's wording and drop the duplicate line.
6. In a cloud-agent prompt, attach the block file or paste it under a "Working agreement" heading, and require both the Head Plan and Tail Plan upfront. Ask for the PR body in the block's report format: read only, ran locally, tests and CI, not run.
7. Before opening or handing off any PR (required): the body carries `skill: <name>` and `proof: <https link or existing path>`; run `python3 ops/audits/skill-cite/check_skill_cite.py <body.md>`. Exit 1 = don't open it.
8. Before any public PR, run the public-host-alias preflight on the diff, title and body.

# Block
See `ops/agents-md/AGENTS-BLOCK.md` for the current text. Its sections are: before you act (including upfront Head Plan + Tail Plan), a six-step workflow, the report format, a never list, stop and ask first, and code style.
