---
name: ui-sdk-react-components
description: Use this with the ui-sdk skill when building React UI with ui-sdk and the project's own node_modules/@ui-sdk/react/docs is missing: offline component definitions (54 components, hooks, core and rendering guides) for @ui-sdk/react 0.1.0-beta.24.
---
# ui-sdk React component definitions

The component pages for `@ui-sdk/react` 0.1.0-beta.24, for use with the `ui-sdk` skill when a project's own `node_modules/@ui-sdk/react/docs/` is missing or isn't installed yet.

## Use

1. If the project has `@ui-sdk/react` installed, read its own `node_modules/@ui-sdk/react/docs/` instead. That copy matches the installed version, and these pages are only a fallback.
2. Otherwise, start at [docs/llms.txt](docs/llms.txt). It indexes every component and explains how React renders a primitive.
3. Read only the pages the task needs, such as [docs/components/select.md](docs/components/select.md). There are 54 component pages in `docs/components/`, and the hooks are in `docs/hooks/`.
4. Search `docs/core.md` by heading only, when building a component ui-sdk doesn't ship. It's 780 KB, so don't read it whole. `docs/rendering.md` sits next to it.
5. Follow the `ui-sdk` skill's rules and finishing steps for everything else.

## Version check

These pages are from 0.1.0-beta.24. If the project pins a different version, its own docs and `.d.ts` types win where they disagree.
