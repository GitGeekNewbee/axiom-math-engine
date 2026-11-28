#!/usr/bin/env python3
"""
Compiles all validated blueprints/*/spec.json files into curriculum_graph.json
with strict DAG cycle detection and forward-edge indexing.

Run from repo root:
    python scripts/build_graph.py blueprints curriculum_graph.json
"""

import json
import sys
from collections import defaultdict, deque
from pathlib import Path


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


def main() -> int:
    blueprints_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("blueprints")
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("curriculum_graph.json")

    spec_files = sorted(blueprints_dir.glob("*/spec.json"))
    if not spec_files:
        print(f"No spec.json files found in {blueprints_dir}")
        return 1

    nodes: dict[str, dict] = {}
    unlocks_map: dict[str, list[str]] = defaultdict(list)

    for spec_file in spec_files:
        spec = json.loads(spec_file.read_text(encoding="utf-8"))
        nid = spec["node_id"]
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
            "prerequisite_ids": spec["prerequisite_ids"],
            "fire_credit_weights": spec["fire_credit_weights"],
            "unlocks": [],
        }

    # Check missing prerequisites and build forward unlock edges
    missing_refs = []
    for nid, data in nodes.items():
        for prereq in data["prerequisite_ids"]:
            if prereq not in nodes:
                missing_refs.append((nid, prereq))
            else:
                unlocks_map[prereq].append(nid)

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
        "schema_version": "2.0",
        "node_count": len(nodes),
        "nodes": dict(sorted(nodes.items())),
    }

    output_path.write_text(json.dumps(graph_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Compiled {len(nodes)} nodes into {output_path} (0 cycles).")
    return 0


if __name__ == "__main__":
    sys.exit(main())