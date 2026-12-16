#!/usr/bin/env python3
"""
Compiles all validated blueprints/*/spec.json files into curriculum_graph.json
with strict DAG cycle detection and forward-edge indexing.

Run from repo root:
    python scripts/build_graph.py blueprints curriculum_graph.json
"""

import heapq
import json
import math
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

# Phase 2A pedagogical ordering & planned/overridden DAG metadata for Grade 9 Geometry.
# Applied only when compiling the full curriculum (gr9_ssg_008 present) until Phase 2B
# rewrites gr9_ssg_001, gr9_ssg_002, gr9_ssg_005, and gr9_ssg_014 blueprints.
_GR9_GEOMETRY_DISPLAY_ORDER: dict[str, int] = {
    "gr9_ssg_008": 1,
    "gr9_ssg_009": 2,
    "gr9_ssg_010": 3,
    "gr9_ssg_001": 4,
    "gr9_ssg_005": 5,
    "gr9_ssg_002": 6,
    "gr9_ssg_014": 7,
}

_PHASE2A_GEOMETRY_PREREQ_OVERRIDES: dict[str, dict[str, Any]] = {
    "gr9_ssg_001": {
        "prerequisite_ids": ["gr9_ssg_008", "gr9_ssg_009", "gr9_ssg_010"],
        "prerequisite_edges": [
            {"prerequisite_id": "gr9_ssg_008", "weight": 0.4},
            {"prerequisite_id": "gr9_ssg_009", "weight": 0.35},
            {"prerequisite_id": "gr9_ssg_010", "weight": 0.25},
        ],
        "fire_credit_weights": {
            "gr9_ssg_008": 0.25,
            "gr9_ssg_009": 0.2,
            "gr9_ssg_010": 0.15,
        },
    },
    "gr9_ssg_002": {
        "prerequisite_ids": ["gr9_ssg_001", "gr9_ssg_005"],
        "prerequisite_edges": [
            {"prerequisite_id": "gr9_ssg_001", "weight": 0.6},
            {"prerequisite_id": "gr9_ssg_005", "weight": 0.4},
        ],
        "fire_credit_weights": {
            "gr9_ssg_001": 0.35,
            "gr9_ssg_005": 0.25,
        },
    },
    "gr9_ssg_014": {
        "prerequisite_ids": ["gr9_ssg_001", "gr9_ssg_002"],
        "prerequisite_edges": [
            {"prerequisite_id": "gr9_ssg_001", "weight": 0.55},
            {"prerequisite_id": "gr9_ssg_002", "weight": 0.45},
        ],
        "fire_credit_weights": {
            "gr9_ssg_001": 0.35,
            "gr9_ssg_002": 0.25,
        },
    },
}

_PLANNED_GEOMETRY_NODES: dict[str, dict[str, Any]] = {
    "gr9_ssg_005": {
        "node_id": "gr9_ssg_005",
        "title": "Theorem of Pythagoras and Its Converse",
        "grade": 9,
        "term": 2,
        "topic": "Space and Shape (Geometry)",
        "generator_module": None,
        "working_mode": "guided_steps",
        "calculator_policy": "allowed",
        "mastery_streak_required": 5,
        "streak_reset_policy": "hard_reset",
        "review_reps_required": 2,
        "is_diagnostic_anchor": True,
        "target_seconds_per_item": 65,
        "display_order": 5,
        "is_compiled": False,
        "prerequisite_ids": ["gr9_ssg_001"],
        "prerequisite_edges": [
            {"prerequisite_id": "gr9_ssg_001", "weight": 0.65},
        ],
        "fire_credit_weights": {
            "gr9_ssg_001": 0.35,
        },
        "unlocks": [],
    }
}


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


def topological_order_nodes(nodes: dict[str, dict[str, Any]]) -> list[str]:
    """Return all node IDs in deterministic pedagogical topological order.

    Strictly satisfies every directed prerequisite edge, breaking ties by
    ``(grade, term, display_order_or_inf, node_id)`` so Space & Shape (Geometry)
    and all other strands never fall back to alphabetical node_id order.
    """
    in_degree = {nid: 0 for nid in nodes}
    adj: dict[str, list[str]] = defaultdict(list)

    for nid, data in nodes.items():
        for prereq in data["prerequisite_ids"]:
            if prereq in nodes:
                adj[prereq].append(nid)
                in_degree[nid] += 1

    def _sort_key(nid: str) -> tuple[int, int, int, str]:
        meta = nodes[nid]
        raw_order = meta.get("display_order")
        order_val = int(raw_order) if isinstance(raw_order, int) else 10_000
        return (int(meta.get("grade", 9)), int(meta.get("term", 1)), order_val, nid)

    heap: list[tuple[tuple[int, int, int, str], str]] = [
        (_sort_key(nid), nid) for nid, deg in in_degree.items() if deg == 0
    ]
    heapq.heapify(heap)

    ordered: list[str] = []
    while heap:
        _, curr = heapq.heappop(heap)
        ordered.append(curr)
        for nxt in adj[curr]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                heapq.heappush(heap, (_sort_key(nxt), nxt))

    if len(ordered) != len(nodes):
        return list(nodes.keys())
    return ordered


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
        raw_display_order = spec.get("display_order")
        if raw_display_order is None and nid in _GR9_GEOMETRY_DISPLAY_ORDER:
            raw_display_order = _GR9_GEOMETRY_DISPLAY_ORDER[nid]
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
            "display_order": int(raw_display_order) if raw_display_order is not None else None,
            "is_compiled": True,
            "prerequisite_ids": spec["prerequisite_ids"],
            "prerequisite_edges": prereq_edges,
            "fire_credit_weights": spec["fire_credit_weights"],
            "unlocks": [],
        }

    # Wire Phase 2A Grade 9 Geometry DAG metadata & planned gr9_ssg_005 node
    # only when compiling the real curriculum containing gr9_ssg_008.
    if "gr9_ssg_008" in nodes:
        for planned_id, planned_meta in _PLANNED_GEOMETRY_NODES.items():
            if planned_id not in nodes:
                nodes[planned_id] = dict(planned_meta)
        for target_id, override in _PHASE2A_GEOMETRY_PREREQ_OVERRIDES.items():
            if target_id in nodes:
                nodes[target_id]["prerequisite_ids"] = list(override["prerequisite_ids"])
                nodes[target_id]["prerequisite_edges"] = [
                    dict(e) for e in override["prerequisite_edges"]
                ]
                nodes[target_id]["fire_credit_weights"] = dict(override["fire_credit_weights"])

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

    cycle_nodes = detect_cycles(nodes)
    if cycle_nodes:
        print(f"[ERROR] Dependency cycle detected involving nodes: {cycle_nodes}")
        return 1

    ordered_ids = topological_order_nodes(nodes)
    order_rank = {nid: idx for idx, nid in enumerate(ordered_ids)}

    for nid, children in unlocks_map.items():
        nodes[nid]["unlocks"] = sorted(children, key=lambda c: order_rank.get(c, 10_000))

    if missing_refs:
        print("[WARNING] References to prerequisite nodes not yet in blueprints/:")
        for nid, prereq in missing_refs:
            print(f"  - {nid} depends on missing node '{prereq}'")

    ordered_nodes = {nid: nodes[nid] for nid in ordered_ids}

    graph_payload = {
        "schema_version": "2.1",
        "node_count": len(ordered_nodes),
        "edge_count": len(compiled_edges),
        "edges": compiled_edges,
        "nodes": ordered_nodes,
    }

    output_path.write_text(json.dumps(graph_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Compiled {len(ordered_nodes)} nodes and {len(compiled_edges)} weighted edges into {output_path} (0 cycles).")
    return 0


def main() -> int:
    blueprints_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("blueprints")
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("curriculum_graph.json")
    return build_curriculum_graph(blueprints_dir, output_path)


if __name__ == "__main__":
    sys.exit(main())