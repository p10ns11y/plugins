# ui-sdk-react-components

Offline component pages for `@ui-sdk/react` 0.1.0-beta.24, for the `ui-sdk` skill when a project has no `node_modules/@ui-sdk/react/docs/`.

The pages are the `package/docs` folder from npm `@ui-sdk/react@0.1.0-beta.24` (vercel-labs/ui, Apache-2.0).

Source and licence: [NOTICE.md](NOTICE.md).

```bash
grok plugin marketplace add https://github.com/p10ns11y/plugins.git
grok plugin install ui-sdk-react-components --trust
```

Cursor: install **ui-sdk-react-components** from this marketplace. `scripts/copy-cursor-skills.sh` copies `skills/ui-sdk-react-components` into the Cursor skills directory.

Slash: `/ui-sdk-react-components`.

## Layout

```text
skills/ui-sdk-react-components/SKILL.md
skills/ui-sdk-react-components/docs/
commands/ui-sdk-react-components.md
LICENSE          # Apache-2.0, Copyright 2026 Vercel, Inc.
NOTICE.md
```

## Verify

```bash
./test/test-thin.sh
```
