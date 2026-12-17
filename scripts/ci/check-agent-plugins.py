#!/usr/bin/env python3
"""Check Agent Plugins 1.1 manifests and root hooks."""

import json
import os
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = Path(__file__).resolve().parent / "schemas" / "agent-plugins-1.1.0"
LEGACY_KEYS = {"matcher", "type", "timeout", "failClosed", "version"}
TOKEN = re.compile(r"^[A-Za-z0-9._+-]+$")


def load_schema(name):
    return json.loads((SCHEMA_DIR / name).read_text(encoding="utf-8"))


PLUGIN_SCHEMA = load_schema("plugin.schema.json")
HOOKS_SCHEMA = load_schema("hooks.schema.json")
PLUGIN_VALIDATOR = Draft202012Validator(PLUGIN_SCHEMA)
HOOKS_VALIDATOR = Draft202012Validator(HOOKS_SCHEMA)
KNOWN_PLUGIN_KEYS = set(PLUGIN_SCHEMA["properties"])


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except json.JSONDecodeError as exc:
        return None, f"{path.name}: invalid json ({exc})"


def schema_version(value):
    if not isinstance(value, str) or "/schemas/" not in value:
        return ""
    return value.split("/schemas/", 1)[1].split("/", 1)[0]


def schema_problems(validator, instance, label):
    found = []
    for error in sorted(validator.iter_errors(instance), key=lambda item: list(item.path)):
        where = error.json_path or "$"
        found.append(f"{label}: schema {where} {error.message}")
    return found


def legacy_keys(value, found):
    if isinstance(value, dict):
        for key, item in value.items():
            if key in LEGACY_KEYS:
                found.append(key)
            legacy_keys(item, found)
    elif isinstance(value, list):
        for item in value:
            legacy_keys(item, found)


def command_problem(command, plugin_root):
    if not isinstance(command, str) or command == "":
        return "missing command"
    if any(char.isspace() for char in command) or any(char in command for char in "|&;<>`$"):
        return "shell-string command"
    if command.startswith("./"):
        relative = command[2:]
        parts = Path(relative).parts
        if not relative or ".." in parts:
            return "command escapes plugin"
        target = plugin_root / relative
        try:
            target.resolve().relative_to(plugin_root.resolve())
        except ValueError:
            return "command escapes plugin"
        if not target.is_file():
            return "command file missing"
        if not os.access(target, os.X_OK):
            return "command is not executable"
        return None
    if "/" in command or not TOKEN.fullmatch(command):
        return "command is not a bare name or ./ path"
    return None


def check_manifest(path, label):
    problems = []
    notes = []
    data, error = read_json(path)
    if error:
        return [f"{label}: {error}"], notes
    if not isinstance(data, dict):
        return [f"{label}: manifest is not an object"], notes
    if next(iter(data), None) != "$schema":
        problems.append(f"{label}: $schema is not the first key")
    unknown = sorted(key for key in data if key not in KNOWN_PLUGIN_KEYS)
    if unknown:
        notes.append(f"{label}: ignored {', '.join(unknown)}")
    cleaned = {key: value for key, value in data.items() if key in KNOWN_PLUGIN_KEYS}
    problems.extend(schema_problems(PLUGIN_VALIDATOR, cleaned, label))
    return problems, notes


def check_hooks(path, plugin_root, plugin_schema):
    if path.parent == plugin_root:
        label = plugin_root.name + "/hooks.json"
    else:
        label = path.name
    problems = []
    data, error = read_json(path)
    if error:
        return [f"{label}: {error}"]
    if not isinstance(data, dict):
        return [f"{label}: hooks file is not an object"]
    if next(iter(data), None) != "$schema":
        problems.append(f"{label}: $schema is not the first key")
    found = []
    legacy_keys(data, found)
    for key in found:
        problems.append(f"{label}: legacy key {key}")
    plugin_version = schema_version(plugin_schema)
    hooks_version = schema_version(data.get("$schema"))
    if plugin_version != hooks_version:
        problems.append(
            f"{label}: schema version mismatch: hooks {hooks_version or 'missing'} plugin {plugin_version or 'missing'}"
        )
    problems.extend(schema_problems(HOOKS_VALIDATOR, data, label))
    hooks = data.get("hooks")
    if isinstance(hooks, dict):
        for event, handlers in hooks.items():
            if isinstance(handlers, list) and len(handlers) == 0:
                problems.append(f"{label}: empty handler array for {event}")
            if not isinstance(handlers, list):
                continue
            for handler in handlers:
                if isinstance(handler, dict) and "command" in handler:
                    problem = command_problem(handler.get("command"), plugin_root)
                    if problem:
                        problems.append(f"{label}: {problem}")
    return problems


def plugin_dirs(root):
    if (root / "plugin.json").is_file():
        return [root]
    found = []
    for path in sorted(root.iterdir()):
        if path.is_dir() and (path / "plugin.json").is_file():
            found.append(path)
    return found


def scan(root):
    problems = []
    notes = []
    directories = plugin_dirs(root)
    for directory in directories:
        manifest = directory / "plugin.json"
        label = manifest.name if directory == root else directory.name + "/plugin.json"
        manifest_problems, manifest_notes = check_manifest(manifest, label)
        problems.extend(manifest_problems)
        notes.extend(manifest_notes)
        plugin_schema = ""
        data, error = read_json(manifest)
        if error is None and isinstance(data, dict):
            plugin_schema = data.get("$schema") or ""
        hooks = directory / "hooks.json"
        if hooks.is_file():
            problems.extend(check_hooks(hooks, directory, plugin_schema))
    if not (root / "plugin.json").is_file():
        template = root / "templates" / "plugin" / "plugin.json"
        if template.is_file():
            template_problems, template_notes = check_manifest(template, "templates/plugin/plugin.json")
            problems.extend(template_problems)
            notes.extend(template_notes)
    return problems, notes, len(directories)


def main(argv):
    root = Path(argv[1]).resolve() if len(argv) > 1 else ROOT
    if not root.is_dir():
        print(f"missing root {root}", file=sys.stderr)
        return 1
    problems, notes, count = scan(root)
    for note in notes:
        print(note)
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    print(f"agent plugins 1.1: {count} manifests ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
