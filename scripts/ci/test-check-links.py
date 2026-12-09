#!/usr/bin/env python3
"""The link scan skips vendored third-party docs and still reports other misses."""

import importlib.util
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check-links.py"


def load():
    spec = importlib.util.spec_from_file_location("check_links", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    mod = load()
    docs = "ui-sdk-react-components/skills/ui-sdk-react-components/docs/agents.md"
    skill = "ui-sdk-react-components/skills/ui-sdk-react-components/SKILL.md"
    refs = "ui-sdk/skills/ui-sdk/references/testing.md"
    assert mod.vendored_doc(docs), docs
    assert not mod.vendored_doc(skill), skill
    assert not mod.vendored_doc(refs), refs
    assert not mod.vendored_doc("README.md")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "note.md").write_text("[gone](missing.md)\n", encoding="utf-8")
        vendored = root / "ui-sdk-react-components/skills/ui-sdk-react-components/docs"
        vendored.mkdir(parents=True)
        (vendored / "agents.md").write_text("[gone](missing.md)\n", encoding="utf-8")
        misses = mod.collect_misses(root)
        assert misses == ["note.md:1 missing.md"], misses

    repo = mod.collect_misses(mod.ROOT)
    assert repo == [], repo
    print("ok check-links")
    return 0


if __name__ == "__main__":
    sys.exit(main())
