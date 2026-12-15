# AGENTS.md — plugins (p10ns11y/plugins)

Grok Build / agent **marketplace plugins** — installable skill + command + agent + hook bundles.

**Owner:** product plugins in this repo (`mission-map`, `uncertainty-laws`, `ai-flow-audit`, `pstack-map`, `aihero-map`, `layout-content-view`, `pulse-memory`, `odysseus-navigator`, `eva-emptiness`, `arch-machine`, `premflow`, `intelli-route`, `split-machine`, `trust-stack`, `steer-log`, `steer-accel`, `concordance`, `michelin-kitchen`, `craft`, `si`, `tstack`, `ui-sdk`, `ui-sdk-react-components`).  
**Catalog:** [README.md](README.md) · [.grok-plugin/marketplace.json](.grok-plugin/marketplace.json)

```bash
grok plugin marketplace add https://github.com/p10ns11y/plugins.git
grok plugin install <name> --trust
```

## Bend

From `trust-stack/bend/`:

When using Bend:
- run `bend guide` to learn it
- use `LAWS.bend` to keep important rules
- run `bend PROOF.bend` before committing
- parallelize the code whenever possible

Bend 2 is a new language. Bend 1 and HVM do not carry over. `All terms check.` is the shape layer only. The test, the review, and a person on `guide` still count.

Write a law for a finite claim over `Nat`, `U32`, or `Data` that you can prove by hand. Nothing is inferred. There are no tactics, no `if`, and no type classes. Recursion must shrink. A parallel split has to be balanced. Do not put a law on `F32`. Do not treat the JavaScript target as parallel, and do not `@unsafe` your way around a failed proof.

The checker is young, mostly un-audited, and its Lean model does not match `bend.ts`. A proved law can still be wrong. Report the Bend bug. Keep the other layers.

## In scope

Work inside a plugin directory or shared repo docs. Each plugin owns its `README.md`, `skills/`, `commands/`, optional `.grok/workflows/*.rhai` (copy into a Grok workflows root; plugins do not auto-register Rhai), and optional `workflows/*.js` for Claude Code ([docs/workflows.md](docs/workflows.md)). Shared flow specs and [flows/bend/LAWS.bend](flows/bend/LAWS.bend) sit beside the plugins.

## Out of scope (do not touch from here)

- **collab-finder**, **packedbox**, **kingsparrow** — sibling apps; not this repo.
- **premflow CLI** lives at [thecuriousts/premflow](https://github.com/thecuriousts/premflow); this repo only ships the Grok plugin wrapper.

## Hard nos

1. **No secrets / PII** in commits, fixtures, or docs (tokens, emails, employer names, live hiring state).
2. **No thecuriousts CI burn** — do not open PRs or push churn to `thecuriousts/premflow` from plugin work here.
3. **No Reset** — no `git reset --hard`, no destructive history rewrite, no “reset and redo” that drops operator state without explicit consent.

## Writing

Why this exists: SI readers follow steps, and they still need the reason for a case the steps miss. ASD-STE100 Simplified Technical English keeps each step short and checkable. Plain English, in Orwell's sense, keeps the reason. Use the short form for what to do. Use plain English for why. This is the default for every plugin README, every other plugin doc, and every `SKILL.md`.

1. Open the file with one short paragraph that starts with `Why this exists`.
   Why: The reader needs the intent before the first step.
2. Write each step as one sentence that starts with a verb.
   Why: One action per sentence is easy to check.
3. Keep each step sentence to 20 words or fewer.
   Why: A long sentence hides a second action.
4. Use one word for one meaning.
   Why: Two meanings for one word make the step ambiguous.
5. Use a common concrete word.
   Why: A rare word stops the reader.
6. Do not use an idiom or a code word.
   Why: The step must mean the same thing to every reader.
7. Name the exact file, command, or value.
   Why: The reader must not guess which thing you mean.
8. If the step has a condition, write the condition first.
   Why: The reader decides before acting, as in `If the build fails, stop.`
9. Place one line that starts with `Why:` under each step.
   Why: The reason covers the case the step does not name.
10. Put each warning on its own line before the step it guards.
    Why: A warning after the step comes too late.
11. End with `Done when:` and the checks that show the work is finished.
    Why: The reader stops when those checks pass.
12. Copy [templates/plugin/](templates/plugin/) when you add a plugin.
    Why: The copy already opens, steps, and closes in this shape.
13. If this file already states a rule, keep that wording.
    Why: A second copy of the same rule will drift.

Done when:

- The file opens with `Why this exists`.
- Each numbered step is one sentence, starts with a verb, and has a `Why:` line under it.
- Each warning sits before the step it guards.
- The file ends with `Done when:` and the checks for that work.

## PRs

Use [.github/pull_request_template.md](.github/pull_request_template.md). Tick the harness you used (OpenCode · Grok Build · cursor-agent).
