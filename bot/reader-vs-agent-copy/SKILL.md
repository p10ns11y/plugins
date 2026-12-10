---
name: reader-vs-agent-copy
description: >-
  use this when writing or editing any user-facing page, README, PRODUCT.md,
  marketing, or shipped walkthrough — and when prompting cloud agents to do the
  same; before publishing copy that might mix agent advice with reader content,
  leak internal code words into public git, or default to vague
  placeholder words instead of precise ones
---
# Reader-facing vs agent copy

## Rules
1. **No agent meta on reader surfaces.** Coach notes, critic asides, process instructions and replies to the operator never go on websites, public README or PRODUCT sections, shipped walkthroughs, product posts or outsider one-pagers. They belong in chat, in internal notes labelled operator-only, or in PR text addressed to the operator.
2. **State product truth in product voice.** Third person, mechanisms and comparisons, no imperatives to the pitcher.
3. **No private shorthand in public git.** Internal plate or life-area slang stays out of public repos, PRs, issues and docs unless the page genuinely needs it. Use ordinary English.
4. **Precise words over the banned g-word.** Use the banned g-word only when it is literally the right term. Otherwise say what you mean: required check, precondition, filter, hold, approval step, allowlist check. Rename existing identifiers only when already touching that code.
5. **The rules bind prompts too.** When asking another agent to write copy, put reader sentences under PAGE COPY and any warnings under OPERATOR-ONLY, and require the smell test on the diff.

## Smell test (reject the diff if any match)
- Instructions to the reader or pitcher ("Do not pitch…").
- Process aimed at the operator ("for your review", "say if you want to merge").
- Agent identity in product voice ("as your critic", "in this chat").
- Prompt residue (names of review passes or prompt techniques).
- Private shorthand in a public diff.
- Vague placeholder words.

## Before opening or merging a content PR
1. Read the diff as a stranger with no chat history; delete any sentence that only makes sense as agent-to-operator talk.
2. Keep mechanisms, links and comparisons; move preserved advice to chat or a labelled internal doc.
3. Re-read your own prompt to the coding agent; amend it if it asked for coach-speak on the page.
4. Search the public diff for private shorthand and for the banned g-word; replace unless literally correct.
