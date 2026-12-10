---
name: approval-carry-over
description: >-
  use this before asking the owner to re-approve a PR, branch or plan after a
  rebase, force-push, or new commit
---
# Approval carry-over

A yes is keyed to the PR number (or plan id) plus the approved scope, not the commit SHA. Scope is the files or areas and the intent the owner already agreed to.

## Carry

The same yes still holds after a rebase, force-push, conflict fix, CI fix, or review fix, as long as the change stays inside that scope. Independent review and green CI rules still apply before any merge.

## Re-ask only when scope grows

Ask again only if the work adds a new area, a new dependency, a new external action, or an irreversible or public step. Say in one line what grew. Do not re-ask for the same scope after a rebase or a new commit that does not grow it.

## Log

Record the approval in the PR body or the decision record, with the date and the scope. Later agents read that log before asking again.
