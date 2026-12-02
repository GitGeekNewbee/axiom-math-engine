"""CLI wrapper so ``python scripts/verify_node.py <node_id> --seeds 200`` works from repo root."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

_spec = importlib.util.spec_from_file_location("_root_verify_node", _REPO_ROOT / "verify_node.py")
assert _spec is not None and _spec.loader is not None
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

validate_worked_example_faded_step = _mod.validate_worked_example_faded_step
verify_node = _mod.verify_node
main = _mod.main

if __name__ == "__main__":
    main()
