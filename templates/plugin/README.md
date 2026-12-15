# plugin-name

Why this exists: A new plugin should open, step, and close in the repo writing shape. Copy this folder, then replace `plugin-name` with the real name. The steps below are the start. The reasons say why each one is here.

1. Copy this folder to the repository root.
   Why: The catalog reads a plugin only as a direct child of the root.
2. Rename the copy to the plugin name.
   Why: `plugin.json` `name` must match the folder name.
3. Replace each `plugin-name` in `plugin.json`, `commands/plugin-name.md`, and `skills/plugin-name/SKILL.md`.
   Why: The install name, the slash command, and the skill name must be the same name.
4. Rename `commands/plugin-name.md` and `skills/plugin-name/` to that same name.
   Why: The file path is the name a host loads.
5. Run `python3 scripts/gen-catalogs.py`.
   Why: That command writes the marketplace files and `.cursor-plugin/plugin.json`.
6. Copy the repository LICENSE into the plugin folder.
   Why: The marketplace entry needs a license file.
7. Run `bash <plugin-name>/test/test-thin.sh`.
   Why: The test checks that the skill still has this shape.

Done when:

- The folder name matches `name` in `plugin.json`.
- `skills/<plugin-name>/SKILL.md` opens with `Why this exists`, has a `Why:` line under each numbered step, and ends with `Done when:`.
- `python3 scripts/gen-catalogs.py --check` prints that the catalogs match.
