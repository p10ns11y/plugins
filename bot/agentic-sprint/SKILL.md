---
name: agentic-sprint
description: >-
  use this when a product or UI problem needs a fast, structured decision and a
  tested preview in about four hours instead of open-ended iteration; adapts a
  five-day design sprint to agents with the owner as Decider
---
# Agentic sprint

A design sprint compressed from five days to about four hours. Each block has one engine, one output, and a hard time limit. The owner is the Decider: agents prepare, the owner votes and calls the next move.

## Before you start
- Name the one thing being built (a screen, a flow, a seam). One per sprint.
- Check the spec for open gaps that would change the build. List them as sprint inputs. Close each one during Map or Prototype, never silently.
- Budget tokens up front. Use one live working set and no extra specialists beyond the ones named below.

## Blocks

| Block | Time limit | Engine | Produces |
|---|---|---|---|
| Map | 0:00–0:30 | stellar-spacemap, then eva-emptiness | Goal, sprint questions, target card; knowns, unknowns, and the single biggest "I don't know" (this stands in for asking the experts) |
| Sketch | 0:30–1:15 | 3 agents in parallel with different priors: causal, conservative, generative; each pulls quick references (Refero, Mobbin) | 3 competing sketches with a short rationale each |
| Decide | 1:15–1:45 | odysseus-navigator flags the traps on each sketch (Circe: comfortable detour, Sirens: shiny distraction, Scylla: the risk you trade for another) | Owner's supervote: one chosen direction plus a storyboard of the critical path |
| Prototype | 1:45–3:00 | architecture-synthesis picks one core seam; build a facade around it at production quality, not throwaway code | A preview deploy (for example a Vercel preview URL) |
| Test | 3:00–4:00 | A design reviewer plus 2 persona agents, plus 1–2 real people | Findings ordered by severity: what worked, what broke, what people actually wanted |
| Next move | after Test | Owner | One call: continue, switch (back to Sketch with the findings), or ask (a question only the owner or a user can answer) |

```mermaid
flowchart LR
  M[Map] --> S[Sketch] --> D[Decide] --> P[Prototype] --> T[Test] --> N{Next move}
  N -- switch --> S
```

## Definition of done
The sprint is done when both exist:
1. A tested preview of the thing being built: a working preview link plus the Test findings.
2. The owner's call on what comes next: continue, switch or ask.

Artifacts to leave behind: target card, unknowns list, the 3 sketches, the vote and storyboard, the preview link, the findings, and the next-move call. Keep them in the project's docs, not only in chat.

## Rules
- Real human testing cannot shrink. Agent testers catch design flaws; only people show what they want. Keep at least one live person in Test.
- One problem per sprint. A second problem found mid-sprint goes on the list for the next one.
- Don't run it on the owner's attention: agents prepare every block; the owner only votes in Decide and calls the next move.
- Treat the build as production quality. Structure and verification carry most of the way; the remaining risk is a specification gap, which is why Map runs the emptiness check first.

## Reference dry run: a canvas app's starting-screen rebuild
Target: the first screen a user lands on (prompt onto a near-empty canvas).
- Map: target card for the first prompt-to-canvas moment; unknowns from the handoff spec.
- Spec gaps closed as sprint inputs (example): a hand-written component registry listed as dropped is re-marked as kept, as the starting A2UI component catalog; leftover "stage" wording in the acceptance criteria and app sheet is replaced with "board chrome".
- Sketch: three takes on the empty-canvas start; Decide picks one; Prototype ships a preview; Test with the design reviewer, two personas and one real person.
- Done: preview link plus findings plus the owner's next-move call.

## Credit
The five-day sprint shape is adapted from *Sprint* by Jake Knapp (with John Zeratsky and Braden Kowitz). Ideas and structure only, no text reused.
