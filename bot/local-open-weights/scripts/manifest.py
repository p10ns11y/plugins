"""Write the machine-local MANIFEST.md. This file is not a repo path."""

from __future__ import annotations


POLICY = (
    "A cloud model needs a yes for that call.",
    "OCR of a letter stays on this machine unless the user says yes for that letter.",
    "MiniCPM requests send chat_template_kwargs with enable_thinking false.",
    "Servers bind to 127.0.0.1. Another machine uses a tailnet port forward only.",
)


def render(header: dict, files: list[dict], checks: list[str]) -> str:
    lines = [
        "# MANIFEST",
        "",
        f"Target alias: {header['target']}",
        f"Profile: {header['profile']}",
        f"Torch: {header['torch']}",
        "",
        "Weights are read-only after the hash and format checks.",
        "",
        "| Model | File | Size | sha256 | Check | Scan | Verify | Seconds |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for row in files:
        lines.append(
            "| {model} | {path} | {size} | {sha256} | {check} | {scan} | {verify} | {seconds} |".format(
                **row
            )
        )
    lines.extend(["", "## Checks", ""])
    for item in checks:
        lines.append(f"- {item}")
    lines.extend(["", "## Callers", ""])
    for line in POLICY:
        lines.append(f"- {line}")
    if header.get("notes"):
        lines.extend(["", "## Notes", ""])
        for note in header["notes"]:
            lines.append(f"- {note}")
    lines.append("")
    return "\n".join(lines)
