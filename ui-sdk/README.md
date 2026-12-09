# ui-sdk

Vendored copy of the Vercel **ui-sdk** skill so Cursor and Grok agents can load it from this marketplace. The skill text matches upstream commit `c0159a7b85296523d00d1b33225af871ec8062c1`.

When a React project has no installed `@ui-sdk/react` docs, load the companion plugin `ui-sdk-react-components` (pages for 0.1.0-beta.24).

Source, commit, and licence: [NOTICE.md](NOTICE.md).

```bash
grok plugin marketplace add https://github.com/p10ns11y/plugins.git
grok plugin install ui-sdk --trust
```

Cursor: install **ui-sdk** from this marketplace. `scripts/copy-cursor-skills.sh` copies `skills/ui-sdk` into the Cursor skills directory.

Upstream installer, for the skills CLI:

```bash
npx skills@latest add vercel-labs/ui --skill ui-sdk
```

Slash: `/ui-sdk`.

## Layout

```text
skills/ui-sdk/SKILL.md
skills/ui-sdk/references/
commands/ui-sdk.md
LICENSE          # Apache-2.0, Copyright 2026 Vercel, Inc.
NOTICE.md
```

## Verify

```bash
./test/test-thin.sh
```
