#!/usr/bin/env python3
"""
Automatically splits a pasted Google AI Studio batch response into
blueprints/<node_id>/lesson.md and blueprints/<node_id>/spec.json files.

Run from repo root:
    python scripts/unpack_batch.py raw_batch.md blueprints
"""

import re
import sys
from pathlib import Path

FILE_PATTERN = re.compile(r"(gr\d+_[a-z]+_\d+)[/\\](lesson\.md|spec\.json)", re.IGNORECASE)


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python scripts/unpack_batch.py <raw_batch_file.md> [blueprints_dir]")
        return 1

    raw_path = Path(sys.argv[1])
    out_root = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("blueprints")

    if not raw_path.exists():
        print(f"File not found: {raw_path}")
        return 1

    lines = raw_path.read_text(encoding="utf-8").splitlines()
    pending_target: tuple[str, str] | None = None
    in_fence = False
    fence_marker = ""
    buffer: list[str] = []
    written: list[Path] = []

    for line in lines:
        stripped = line.strip()

        if not in_fence:
            match = FILE_PATTERN.search(line)
            if match:
                pending_target = (match.group(1).lower(), match.group(2).lower())

            if stripped.startswith("```") and pending_target is not None:
                in_fence = True
                # Capture exact backtick count (handles ``` or ````)
                fence_marker = stripped[: len(stripped) - len(stripped.lstrip("`"))]
                buffer = []
                continue
        else:
            if stripped == fence_marker:
                node_id, filename = pending_target
                dest_dir = out_root / node_id
                dest_dir.mkdir(parents=True, exist_ok=True)
                dest_file = dest_dir / filename
                dest_file.write_text("\n".join(buffer).rstrip() + "\n", encoding="utf-8")
                written.append(dest_file)
                in_fence = False
                pending_target = None
                buffer = []
            else:
                buffer.append(line)

    if not written:
        print("[WARNING] No node files detected. Ensure each code block has a header like 'gr9_num_001/lesson.md' right above it.")
        return 1

    print(f"[OK] Unpacked {len(written)} files into {out_root}:")
    for p in written:
        print(f"  - {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())