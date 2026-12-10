---
name: design-eng-agentic-ui
description: >-
  use this when designing or shipping UI with agents — encode
  hierarchy/constraints/DESIGN.md and ship in-repo, not vibe-only prompts
---
# Design-eng agentic UI

Use when a bot or human needs to **design and ship UI** with agents (Cursor/Claude/cloud agents) instead of “make it prettier” vibes.

## How design eng works now (encode this)
1. **Ship UI in the repo** — screens/components are the artifact; PDF/Figma-only handoff is optional lore when no design MCP is connected.
2. **Constraints beat vibe prompts** — always specify: primary action, information hierarchy, density, spacing system, typography, component style, 1–2 references.
3. **Write a DESIGN.md (or skill)** — tokens, accent semantics, do/don’t, sprite/asset map; agents follow written judgment better than taste adjectives.
4. **Instrument-panel rule** — status must be readable before body text (edge accent / chip / craft icon).
5. **Dynamic HUD** — show only what’s actionable; keep positions stable so experts can skim.
6. **Verify visually** — screenshot after implement; compare to attention order, not to “more cards.”
7. **Empty-first, reveal on intent** — a starting screen holds one input and a set of starter choices, nothing else. Each control appears when the person's last act makes it relevant, and disclosure follows from state already held, not from a second flag. A product with its own rebuild skill (for example `visualizer-starting-screen-rebuild`) wins over this line.

## Agentic checklist before coding
- [ ] Attention order written (what first / second / third)
- [ ] Primary body act named in hire-visitor language
- [ ] Sprite/asset map or token accents listed
- [ ] Non-goals listed (no fan-out screens, no invented data)
- [ ] Domain module seam named (pure classify vs view)
- [ ] Verify runner or static check planned

## Setup gaps to surface (don’t silently skip)
- If Figma MCP isn’t available in this environment, say so and use in-repo DESIGN.md + SVG/CSS.
- If GitHub MCP needs auth but `gh` works, prefer `gh` / cloud agent; don’t block UI on the MCP.
- Prefer Max/high-effort cloud agents for visual redesigns when operator authorizes token spend.

## Anti-patterns
- “Make it look modern/game-like” with no hierarchy
- Equal-weight card walls
- Coach/meta copy on reader surfaces
- Blocking on missing Figma when sprites can ship in-repo
