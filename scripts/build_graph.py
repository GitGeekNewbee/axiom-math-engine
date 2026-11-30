#!/usr/bin/env python3
"""
Compiles all validated blueprints/*/spec.json files into curriculum_graph.json
with strict DAG cycle detection and forward-edge indexing.

Run from repo root:
    python scripts/build_graph.py blueprints curriculum_graph.json
"""

import json
import math
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any


def _validate_edge_weight(value: Any, *, context: str) -> float:
    if value is None:
        return 1.0
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{context}: edge weight must be a number in [0.0, 1.0], got {value!r}")
    w = float(value)
    if not math.isfinite(w) or not (0.0 <= w <= 1.0):
        raise ValueError(f"{context}: edge weight {w!r} must be in [0.0, 1.0]")
    return w


def _validate_target_seconds(value: Any, *, context: str) -> int | float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(
            f"{context}: target_seconds_per_item must be a positive number, got {value!r}"
        )
    if not math.isfinite(float(value)) or float(value) <= 0.0:
        raise ValueError(f"{context}: target_seconds_per_item must be > 0, got {value!r}")
    return value


def extract_prerequisite_edges(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """Resolve weighted prerequisite edges (default weight 1.0) from a node spec."""
    nid = str(spec["node_id"])
    prereqs = [str(p) for p in spec.get("prerequisite_ids", [])]
    prereq_set = set(prereqs)

    resolved_weights: dict[str, float] = {}
    raw_pw = spec.get("prerequisite_weights")
    if raw_pw is not None:
        if not isinstance(raw_pw, dict):
            raise ValueError(f"{nid}: prerequisite_weights must be a dict")
        for pid, raw_w in raw_pw.items():
            pid_str = str(pid)
            if pid_str not in prereq_set:
                raise ValueError(
                    f"{nid}: prerequisite_weights key '{pid_str}' is not in prerequisite_ids"
                )
            resolved_weights[pid_str] = _validate_edge_weight(
                raw_w, context=f"{pid_str}->{nid}"
            )

    raw_pe = spec.get("prerequisite_edges")
    if raw_pe is not None:
        if not isinstance(raw_pe, list):
            raise ValueError(f"{nid}: prerequisite_edges must be a list")
        for entry in raw_pe:
            if not isinstance(entry, dict) or "prerequisite_id" not in entry:
                raise ValueError(
                    f"{nid}: prerequisite_edges entries must be objects with 'prerequisite_id'"
                )
            pid_str = str(entry["prerequisite_id"])
            if pid_str not in prereq_set:
                raise ValueError(
                    f"{nid}: prerequisite_edges entry '{pid_str}' is not in prerequisite_ids"
                )
            resolved_weights[pid_str] = _validate_edge_weight(
                entry.get("weight", 1.0),
                context=f"{pid_str}->{nid}",
            )

    return [
        {"prerequisite_id": pid, "weight": resolved_weights.get(pid, 1.0)}
        for pid in prereqs
    ]


def detect_cycles(nodes: dict) -> list[str]:
    in_degree = {nid: 0 for nid in nodes}
    adj = defaultdict(list)

    for nid, data in nodes.items():
        for prereq in data["prerequisite_ids"]:
            if prereq in nodes:
                adj[prereq].append(nid)
                in_degree[nid] += 1

    queue = deque(nid for nid, deg in in_degree.items() if deg == 0)
    visited = 0
    while queue:
        curr = queue.popleft()
        visited += 1
        for nxt in adj[curr]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                queue.append(nxt)

    if visited != len(nodes):
        return [nid for nid, deg in in_degree.items() if deg > 0]
    return []


def build_curriculum_graph(blueprints_dir: Path, output_path: Path) -> int:
    """Compile all blueprints/*/spec.json files into curriculum_graph.json."""
    spec_files = sorted(blueprints_dir.glob("*/spec.json"))
    if not spec_files:
        print(f"No spec.json files found in {blueprints_dir}")
        return 1

    nodes: dict[str, dict] = {}
    unlocks_map: dict[str, list[str]] = defaultdict(list)
    compiled_edges: list[dict[str, Any]] = []

    for spec_file in spec_files:
        spec = json.loads(spec_file.read_text(encoding="utf-8"))
        nid = spec["node_id"]
        prereq_edges = extract_prerequisite_edges(spec)
        target_seconds = _validate_target_seconds(
            spec.get("target_seconds_per_item"),
            context=nid,
        )
        nodes[nid] = {
            "node_id": nid,
            "title": spec["title"],
            "grade": spec["grade"],
            "term": spec["term"],
            "topic": spec["topic"],
            "generator_module": spec["generator_module"],
            "working_mode": spec["working_mode"],
            "calculator_policy": spec["calculator_policy"],
            "mastery_streak_required": spec["mastery_streak_required"],
            "streak_reset_policy": spec["streak_reset_policy"],
            "review_reps_required": spec["review_reps_required"],
            "is_diagnostic_anchor": spec["is_diagnostic_anchor"],
            "target_seconds_per_item": target_seconds,
            "prerequisite_ids": spec["prerequisite_ids"],
            "prerequisite_edges": prereq_edges,
            "fire_credit_weights": spec["fire_credit_weights"],
            "unlocks": [],
        }

    # Check missing prerequisites, build forward unlock edges and top-level weighted edges
    missing_refs = []
    for nid, data in sorted(nodes.items()):
        for edge in data["prerequisite_edges"]:
            prereq = edge["prerequisite_id"]
            if prereq not in nodes:
                missing_refs.append((nid, prereq))
            else:
                unlocks_map[prereq].append(nid)
                compiled_edges.append(
                    {
                        "prerequisite_id": prereq,
                        "target_id": nid,
                        "weight": edge["weight"],
                    }
                )

    for nid, children in unlocks_map.items():
        nodes[nid]["unlocks"] = sorted(children)

    cycle_nodes = detect_cycles(nodes)
    if cycle_nodes:
        print(f"[ERROR] Dependency cycle detected involving nodes: {cycle_nodes}")
        return 1

    if missing_refs:
        print("[WARNING] References to prerequisite nodes not yet in blueprints/:")
        for nid, prereq in missing_refs:
            print(f"  - {nid} depends on missing node '{prereq}'")

    graph_payload = {
        "schema_version": "2.1",
        "node_count": len(nodes),
        "edge_count": len(compiled_edges),
        "edges": compiled_edges,
        "nodes": dict(sorted(nodes.items())),
    }

    output_path.write_text(json.dumps(graph_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Compiled {len(nodes)} nodes and {len(compiled_edges)} weighted edges into {output_path} (0 cycles).")
    return 0


def main() -> int:
    blueprints_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("blueprints")
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("curriculum_graph.json")
    return build_curriculum_graph(blueprints_dir, output_path)


if __name__ == "__main__":
    sys.exit(main())