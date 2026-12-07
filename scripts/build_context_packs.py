from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "context_packs"


def parse_h2_sections(markdown_text: str) -> dict[str, str]:
    """Split a Markdown file into a dict keyed by its '## ' heading lines."""
    sections: dict[str, str] = {}
    parts = re.split(r"(?m)^(?=## )", markdown_text)
    for part in parts:
        part = part.strip()
        if not part:
            continue
        first_line = part.splitlines()[0].strip()
        if first_line.startswith("## "):
            sections[first_line] = part
    return sections


def pick_sections(sections: dict[str, str], prefixes: list[str]) -> list[str]:
    matched: list[str] = []
    for heading, body in sections.items():
        if any(heading.startswith(prefix) for prefix in prefixes):
            matched.append(body)
    return matched


def main() -> None:
    agent_rules_path = ROOT / "AGENT_RULES.md"
    playbook_path = ROOT / "BUILD_PLAYBOOK.md"

    if not agent_rules_path.exists() or not playbook_path.exists():
        raise FileNotFoundError("AGENT_RULES.md or BUILD_PLAYBOOK.md not found in repo root.")

    agent_text = agent_rules_path.read_text(encoding="utf-8")
    playbook_text = playbook_path.read_text(encoding="utf-8")

    agent_sections = parse_h2_sections(agent_text)
    playbook_sections = parse_h2_sections(playbook_text)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    OUT_DIR.mkdir(exist_ok=True)

    # 1. Pedagogy Pack for Google AI Studio (no server/shell/repo noise)
    pedagogy_parts = [
        f"# Axiom Context Pack — Pedagogy & Blueprint Design\n_Generated: {timestamp}_\n",
        "## South African CAPS Non-Negotiables\n"
        "- Use a decimal comma (`,`), never a decimal point (`.`), in numeric outputs.\n"
        "- Use one equals sign (`=`) per line, aligned vertically, with explicit `x = ...` final forms.\n"
        "- Write geometric proof reasons on the exact same line as the statement.\n"
        "- Use South African/British English spelling (`factorisation`, `programme`, `analyse`).\n"
        "- Do not use ALL-CAPS headings.\n",
        *pick_sections(agent_sections, ["## 3."]),
        *pick_sections(playbook_sections, ["## 1.", "## 2.", "## 4."]),
    ]
    pedagogy_out = OUT_DIR / "CONTEXT_PEDAGOGY.md"
    pedagogy_out.write_text("\n\n---\n\n".join(pedagogy_parts) + "\n", encoding="utf-8")

    # 2. Engineering Pack for agy / Antigravity
    engineering_parts = [
        f"# Axiom Context Pack — Engineering & Verification\n_Generated: {timestamp}_\n",
        agent_text.strip(),
        *pick_sections(playbook_sections, ["## 2.", "## 4.", "## 5."]),
    ]
    engineering_out = OUT_DIR / "CONTEXT_ENGINEERING.md"
    engineering_out.write_text("\n\n---\n\n".join(engineering_parts) + "\n", encoding="utf-8")

    print(f"[OK] Wrote {pedagogy_out.relative_to(ROOT)} ({pedagogy_out.stat().st_size:,} bytes)")
    print(f"[OK] Wrote {engineering_out.relative_to(ROOT)} ({engineering_out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()