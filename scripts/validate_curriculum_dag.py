#!/usr/bin/env python3
"""Read-only CLI audit of the live PostgreSQL/SQLite curriculum DAG vs curriculum_graph.json.

Strictly read-only: only executes SELECT queries against ``curriculum_nodes`` and
``curriculum_edges`` using SQLAlchemy models from ``app.db.models``. Never creates
tables, runs migrations, or mutates any database state.

Usage:
    .\\.venv\\Scripts\\python.exe scripts/validate_curriculum_dag.py
    .\\.venv\\Scripts\\python.exe scripts/validate_curriculum_dag.py --database-url postgresql://...
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import networkx as nx
from dotenv import load_dotenv
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.curriculum.loader import (  # noqa: E402
    load_and_validate_seed_files,
    load_compiled_blueprints,
    merge_curriculum_records,
)
from app.db.models import CurriculumEdge, CurriculumNode  # noqa: E402

WEIGHT_TOLERANCE = 1e-6


@dataclass
class CheckResult:
    """Pass/fail outcome for a single DAG audit section."""

    name: str
    passed: bool
    summary: str
    details: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _redact_database_url(database_url: str) -> str:
    """Return a credential-free display string for the target database URL."""
    parts = urlsplit(database_url)
    if parts.scheme.startswith("sqlite"):
        return f"{parts.scheme}://{parts.path}"
    host = parts.hostname or "<unknown-host>"
    port_suffix = f":{parts.port}" if parts.port else ""
    db_name = parts.path or ""
    return f"{parts.scheme}://{host}{port_suffix}{db_name}"


def _build_readonly_engine(database_url: str) -> tuple[AsyncEngine, str]:
    """Build a strictly read-only SQLAlchemy async engine supporting Neon PostgreSQL and SQLite."""
    raw = database_url.strip()
    if raw.startswith("sqlite"):
        engine = create_async_engine(
            raw,
            echo=False,
            future=True,
            connect_args={"check_same_thread": False},
        )
        return engine, "sqlite"

    # Normalize sync PostgreSQL / Neon URLs to asyncpg and translate sslmode/channel_binding.
    normalized = raw
    if normalized.startswith("postgres://"):
        normalized = "postgresql+asyncpg://" + normalized[len("postgres://") :]
    elif normalized.startswith("postgresql://"):
        normalized = "postgresql+asyncpg://" + normalized[len("postgresql://") :]

    parts = urlsplit(normalized)
    query_pairs = parse_qsl(parts.query, keep_blank_values=True)
    connect_args: dict[str, Any] = {
        "statement_cache_size": 0,
        "server_settings": {"default_transaction_read_only": "on"},
    }
    filtered_query: list[tuple[str, str]] = []
    for key, val in query_pairs:
        low_key = key.lower()
        if low_key == "sslmode":
            if val.lower() in {"require", "verify-ca", "verify-full", "prefer"}:
                connect_args["ssl"] = True
            elif val.lower() == "disable":
                connect_args["ssl"] = False
            continue
        if low_key == "channel_binding":
            # asyncpg does not accept libpq's channel_binding keyword argument
            continue
        filtered_query.append((key, val))

    clean_url = urlunsplit(
        (
            parts.scheme,
            parts.netloc,
            parts.path,
            urlencode(filtered_query),
            parts.fragment,
        )
    )
    engine = create_async_engine(
        clean_url,
        echo=False,
        future=True,
        pool_pre_ping=True,
        connect_args=connect_args,
    )
    return engine, "postgresql"


async def _fetch_live_db_graph(
    database_url: str,
) -> tuple[dict[str, dict[str, Any]], list[tuple[str, str, float, str]], str]:
    """Read curriculum_nodes and curriculum_edges strictly via read-only SELECT queries."""
    engine, dialect = _build_readonly_engine(database_url)
    try:
        async with engine.connect() as conn:
            if dialect == "sqlite":
                await conn.execute(text("PRAGMA query_only = ON"))
            else:
                await conn.execute(text("SET TRANSACTION READ ONLY"))

            node_rows = (
                await conn.execute(
                    select(
                        CurriculumNode.id,
                        CurriculumNode.grade,
                        CurriculumNode.phase,
                        CurriculumNode.topic,
                        CurriculumNode.macro_strand,
                    )
                )
            ).all()
            edge_rows = (
                await conn.execute(
                    select(
                        CurriculumEdge.prerequisite_id,
                        CurriculumEdge.target_id,
                        CurriculumEdge.implicit_weight,
                        CurriculumEdge.edge_type,
                    )
                )
            ).all()

        db_nodes: dict[str, dict[str, Any]] = {
            str(r.id): {
                "id": str(r.id),
                "grade": int(r.grade),
                "phase": str(r.phase),
                "topic": str(r.topic),
                "macro_strand": str(r.macro_strand),
            }
            for r in node_rows
        }
        db_edges: list[tuple[str, str, float, str]] = [
            (
                str(r.prerequisite_id),
                str(r.target_id),
                float(r.implicit_weight),
                str(r.edge_type),
            )
            for r in edge_rows
        ]
        return db_nodes, db_edges, dialect
    finally:
        await engine.dispose()


def _format_cycle_chain(cycle: list[str]) -> str:
    """Format a cycle node list as an explicit closed chain A -> B -> ... -> A."""
    if not cycle:
        return ""
    return " -> ".join([*cycle, cycle[0]])


def _check_cycles(
    db_nodes: dict[str, dict[str, Any]],
    db_edges: list[tuple[str, str, float, str]],
    json_nodes: dict[str, dict[str, Any]],
    json_edges: list[tuple[str, str, float]],
) -> tuple[CheckResult, nx.DiGraph, nx.DiGraph]:
    """Check 1: Detect directed cycles in both the live DB graph and curriculum_graph.json."""
    db_graph = nx.DiGraph()
    db_graph.add_nodes_from(db_nodes.keys())
    for u, v, w, _ in db_edges:
        if u in db_nodes and v in db_nodes:
            db_graph.add_edge(u, v, weight=w)

    json_graph = nx.DiGraph()
    json_graph.add_nodes_from(json_nodes.keys())
    for u, v, w in json_edges:
        if u in json_nodes and v in json_nodes:
            json_graph.add_edge(u, v, weight=w)

    details: list[str] = []
    db_cycles: list[list[str]] = []
    json_cycles: list[list[str]] = []

    if not nx.is_directed_acyclic_graph(db_graph):
        for idx, cyc in enumerate(nx.simple_cycles(db_graph)):
            db_cycles.append(cyc)
            details.append(f"Live DB cycle #{idx + 1}: {_format_cycle_chain(cyc)}")
            if idx >= 19:
                details.append("... additional live DB cycles truncated after 20")
                break

    if not nx.is_directed_acyclic_graph(json_graph):
        for idx, cyc in enumerate(nx.simple_cycles(json_graph)):
            json_cycles.append(cyc)
            details.append(f"curriculum_graph.json cycle #{idx + 1}: {_format_cycle_chain(cyc)}")
            if idx >= 19:
                details.append("... additional JSON cycles truncated after 20")
                break

    passed = not db_cycles and not json_cycles
    summary = (
        "0 directed cycles in live DB and curriculum_graph.json"
        if passed
        else f"Found {len(db_cycles)} live DB cycle(s) and {len(json_cycles)} JSON cycle(s)"
    )
    return CheckResult("1. Directed Cycles", passed, summary, details), db_graph, json_graph


def _check_edge_integrity(
    db_nodes: dict[str, dict[str, Any]],
    db_edges: list[tuple[str, str, float, str]],
    json_nodes: dict[str, dict[str, Any]],
    json_edges: list[tuple[str, str, float]],
) -> CheckResult:
    """Check 2: Audit self-loops, duplicate edges, dangling endpoints, and invalid weights."""
    details: list[str] = []
    warnings: list[str] = []

    # Live DB checks
    db_self_loops = [(u, v) for u, v, _, _ in db_edges if u == v]
    db_edge_counts = Counter((u, v) for u, v, _, _ in db_edges)
    db_duplicates = [(pair, cnt) for pair, cnt in db_edge_counts.items() if cnt > 1]
    db_dangling = [
        (u, v)
        for u, v, _, _ in db_edges
        if u not in db_nodes or v not in db_nodes
    ]
    db_bad_weights = [
        (u, v, w)
        for u, v, w, _ in db_edges
        if not math.isfinite(w) or not (0.0 <= w <= 1.0)
    ]

    for u, v in db_self_loops:
        details.append(f"Live DB self-loop: {u} -> {v}")
    for (u, v), cnt in db_duplicates:
        details.append(f"Live DB duplicate edge: {u} -> {v} (count={cnt})")
    for u, v in db_dangling:
        missing = [ep for ep in (u, v) if ep not in db_nodes]
        details.append(f"Live DB dangling edge: {u} -> {v} (missing node(s): {missing})")
    for u, v, w in db_bad_weights:
        details.append(f"Live DB out-of-range weight: {u} -> {v} (weight={w!r})")

    # curriculum_graph.json checks
    json_self_loops = [(u, v) for u, v, _ in json_edges if u == v]
    json_edge_counts = Counter((u, v) for u, v, _ in json_edges)
    json_duplicates = [(pair, cnt) for pair, cnt in json_edge_counts.items() if cnt > 1]
    json_dangling = [
        (u, v)
        for u, v, _ in json_edges
        if u not in json_nodes or v not in json_nodes
    ]
    json_bad_weights = [
        (u, v, w)
        for u, v, w in json_edges
        if not math.isfinite(w) or not (0.0 <= w <= 1.0)
    ]

    for u, v in json_self_loops:
        details.append(f"curriculum_graph.json self-loop: {u} -> {v}")
    for (u, v), cnt in json_duplicates:
        details.append(f"curriculum_graph.json duplicate edge: {u} -> {v} (count={cnt})")
    for u, v in json_dangling:
        missing = [ep for ep in (u, v) if ep not in json_nodes]
        details.append(
            f"curriculum_graph.json dangling edge: {u} -> {v} (missing compiled node(s): {missing})"
        )
    for u, v, w in json_bad_weights:
        details.append(f"curriculum_graph.json out-of-range weight: {u} -> {v} (weight={w!r})")

    # Check node-level prerequisite_ids and unlocks references in curriculum_graph.json
    for nid, meta in sorted(json_nodes.items()):
        for pid in meta.get("prerequisite_ids", []):
            if pid == nid:
                details.append(f"curriculum_graph.json node self-prerequisite: {nid}")
            elif pid not in json_nodes:
                if pid not in db_nodes:
                    details.append(
                        f"Dangling prerequisite_id on {nid}: '{pid}' missing from both "
                        "curriculum_graph.json and live DB"
                    )
                else:
                    warnings.append(
                        f"External uncompiled prerequisite: {nid} declares '{pid}' "
                        "(present in live DB CAPS catalog, not yet compiled in curriculum_graph.json)"
                    )
        for child in meta.get("unlocks", []):
            if child not in json_nodes:
                details.append(
                    f"curriculum_graph.json dangling unlocks target on {nid}: '{child}'"
                )

    passed = len(details) == 0
    summary = (
        f"0 self-loops, 0 duplicate edges, 0 dangling edges "
        f"(checked {len(db_edges)} live DB edges and {len(json_edges)} JSON edges)"
        if passed
        else f"Detected {len(details)} edge integrity violation(s)"
    )
    return CheckResult("2. Self-Loops, Duplicate & Dangling Edges", passed, summary, details, warnings)


def _check_json_vs_db_parity(
    db_nodes: dict[str, dict[str, Any]],
    db_edges: list[tuple[str, str, float, str]],
    json_payload: dict[str, Any],
    json_nodes: dict[str, dict[str, Any]],
    json_edges: list[tuple[str, str, float]],
    data_dir: Path,
) -> CheckResult:
    """Check 3: Verify exact node/edge count and topology parity between curriculum_graph.json and DB."""
    details: list[str] = []
    warnings: list[str] = []

    # 3a. Verify curriculum_graph.json header counts match its own payload
    declared_node_count = int(json_payload.get("node_count", -1))
    declared_edge_count = int(json_payload.get("edge_count", -1))
    if declared_node_count != len(json_nodes):
        details.append(
            f"curriculum_graph.json node_count={declared_node_count} != len(nodes)={len(json_nodes)}"
        )
    if declared_edge_count != len(json_edges):
        details.append(
            f"curriculum_graph.json edge_count={declared_edge_count} != len(edges)={len(json_edges)}"
        )

    # 3b. Every compiled blueprint node in curriculum_graph.json must exist in live DB with matching grade
    json_node_ids = set(json_nodes.keys())
    missing_bp_nodes = sorted(json_node_ids - set(db_nodes.keys()))
    for nid in missing_bp_nodes:
        details.append(f"Compiled blueprint node missing from live DB: {nid}")

    for nid in sorted(json_node_ids & set(db_nodes.keys())):
        j_grade = int(json_nodes[nid]["grade"])
        d_grade = int(db_nodes[nid]["grade"])
        if j_grade != d_grade:
            details.append(
                f"Grade mismatch for {nid}: curriculum_graph.json={j_grade}, live DB={d_grade}"
            )

    # 3c. Compiled internal edge subgraph in live DB must match curriculum_graph.json edges 1-to-1
    json_edge_map: dict[tuple[str, str], float] = {(u, v): w for u, v, w in json_edges}
    db_edge_map: dict[tuple[str, str], float] = {(u, v): w for u, v, w, _ in db_edges}
    db_internal_bp_edges: dict[tuple[str, str], float] = {
        (u, v): w
        for (u, v), w in db_edge_map.items()
        if u in json_node_ids and v in json_node_ids
    }

    missing_bp_edges = sorted(set(json_edge_map) - set(db_internal_bp_edges))
    extra_db_bp_edges = sorted(set(db_internal_bp_edges) - set(json_edge_map))

    if len(db_internal_bp_edges) != len(json_edge_map):
        details.append(
            f"Compiled edge count mismatch: curriculum_graph.json={len(json_edge_map)}, "
            f"live DB internal blueprint edges={len(db_internal_bp_edges)}"
        )
    for u, v in missing_bp_edges:
        details.append(f"Edge present in curriculum_graph.json but missing from live DB: {u} -> {v}")
    for u, v in extra_db_bp_edges:
        details.append(f"Stale/extra internal blueprint edge in live DB not in curriculum_graph.json: {u} -> {v}")

    # Weight parity: accept either prerequisite edge weight in curriculum_graph.json["edges"]
    # or canonical fire_credit_weights (reconciled in load_compiled_blueprints / seed_curriculum.py).
    fire_weight_diffs: list[str] = []
    for (u, v), j_weight in sorted(json_edge_map.items()):
        if (u, v) not in db_internal_bp_edges:
            continue
        d_weight = db_internal_bp_edges[(u, v)]
        fire_w_map = json_nodes[v].get("fire_credit_weights") or {}
        fire_w = float(fire_w_map[u]) if u in fire_w_map else None
        matches_json_edge = abs(d_weight - j_weight) <= WEIGHT_TOLERANCE
        matches_fire = fire_w is not None and abs(d_weight - fire_w) <= WEIGHT_TOLERANCE
        if not matches_json_edge and not matches_fire:
            details.append(
                f"Edge weight mismatch on {u} -> {v}: live DB={d_weight}, "
                f"curriculum_graph.json edge={j_weight}, fire_credit_weight={fire_w}"
            )
        elif not matches_json_edge and matches_fire:
            fire_weight_diffs.append(
                f"{u} -> {v} (DB uses fire_credit_weight={d_weight}, JSON edges[]={j_weight})"
            )

    if fire_weight_diffs:
        warnings.append(
            f"{len(fire_weight_diffs)} compiled edge(s) use reconciled fire_credit_weights in DB "
            f"(e.g. {fire_weight_diffs[0]})"
        )

    # 3d. Cross-check full merged CAPS + blueprint catalog counts against live DB
    try:
        caps_nodes, caps_edges = load_and_validate_seed_files(data_dir)
        bp_records, bp_edges = load_compiled_blueprints(data_dir)
        merged_nodes, merged_edges, _ = merge_curriculum_records(
            caps_nodes, caps_edges, bp_records, bp_edges
        )
        expected_total_nodes = {n.id for n in merged_nodes}
        expected_total_edges = {(e.prerequisite_id, e.target_id) for e in merged_edges}

        missing_total_nodes = sorted(expected_total_nodes - set(db_nodes.keys()))
        extra_total_nodes = sorted(set(db_nodes.keys()) - expected_total_nodes)
        missing_total_edges = sorted(expected_total_edges - set(db_edge_map.keys()))
        extra_total_edges = sorted(set(db_edge_map.keys()) - expected_total_edges)

        if missing_total_nodes:
            details.append(
                f"Merged CAPS catalog nodes missing from live DB ({len(missing_total_nodes)}): "
                f"{missing_total_nodes[:10]}"
            )
        if extra_total_nodes:
            details.append(
                f"Unexpected extra nodes in live DB not in merged CAPS catalog ({len(extra_total_nodes)}): "
                f"{extra_total_nodes[:10]}"
            )
        if missing_total_edges:
            details.append(
                f"Merged CAPS catalog edges missing from live DB ({len(missing_total_edges)}): "
                f"{missing_total_edges[:10]}"
            )
        if extra_total_edges:
            details.append(
                f"Unexpected extra edges in live DB not in merged CAPS catalog ({len(extra_total_edges)}): "
                f"{extra_total_edges[:10]}"
            )
        total_note = (
            f"full catalog {len(db_nodes)}/{len(expected_total_nodes)} nodes, "
            f"{len(db_edge_map)}/{len(expected_total_edges)} edges"
        )
    except Exception as exc:
        warnings.append(f"Skipped full 605-node CAPS seed comparison: {exc}")
        total_note = f"live DB has {len(db_nodes)} nodes, {len(db_edge_map)} edges"

    passed = len(details) == 0
    summary = (
        f"Exact parity: {len(json_nodes)}/{len(json_nodes)} compiled nodes and "
        f"{len(db_internal_bp_edges)}/{len(json_edge_map)} compiled edges match ({total_note})"
        if passed
        else f"Found {len(details)} count/edge mismatch(es) between curriculum_graph.json and live DB"
    )
    return CheckResult("3. curriculum_graph.json vs Live DB Parity", passed, summary, details, warnings)


def _check_depth_and_grade9_isolation(
    db_nodes: dict[str, dict[str, Any]],
    db_graph: nx.DiGraph,
    json_nodes: dict[str, dict[str, Any]],
    json_graph: nx.DiGraph,
) -> CheckResult:
    """Check 4: Compute maximum prerequisite depth and flag unexpectedly isolated Grade 9 nodes."""
    details: list[str] = []
    warnings: list[str] = []

    if nx.is_directed_acyclic_graph(db_graph) and db_graph.number_of_nodes() > 0:
        db_longest_path = nx.dag_longest_path(db_graph)
        db_max_depth = max(0, len(db_longest_path) - 1)
    else:
        db_longest_path = []
        db_max_depth = -1
        details.append("Cannot compute live DB prerequisite depth because the DB graph has cycles.")

    if nx.is_directed_acyclic_graph(json_graph) and json_graph.number_of_nodes() > 0:
        json_longest_path = nx.dag_longest_path(json_graph)
        json_max_depth = max(0, len(json_longest_path) - 1)
    else:
        json_longest_path = []
        json_max_depth = -1
        details.append("Cannot compute JSON prerequisite depth because curriculum_graph.json has cycles.")

    # Truly isolated Grade 9 nodes (in_degree == 0 and out_degree == 0)
    db_gr9_isolated = sorted(
        nid
        for nid, meta in db_nodes.items()
        if meta["grade"] == 9
        and db_graph.in_degree(nid) == 0
        and db_graph.out_degree(nid) == 0
    )
    json_gr9_isolated = sorted(
        nid
        for nid, meta in json_nodes.items()
        if int(meta["grade"]) == 9
        and json_graph.in_degree(nid) == 0
        and json_graph.out_degree(nid) == 0
    )

    for nid in db_gr9_isolated:
        details.append(f"Isolated Grade 9 node in live DB (in_degree=0, out_degree=0): {nid}")
    for nid in json_gr9_isolated:
        details.append(
            f"Isolated Grade 9 node in curriculum_graph.json (in_degree=0, out_degree=0): {nid}"
        )

    # Also check Grade 9 root nodes (in_degree == 0, out_degree > 0) for transparency
    db_gr9_roots = sorted(
        (nid, db_graph.out_degree(nid))
        for nid, meta in db_nodes.items()
        if meta["grade"] == 9
        and db_graph.in_degree(nid) == 0
        and db_graph.out_degree(nid) > 0
    )
    for nid, out_deg in db_gr9_roots:
        declared = (
            json_nodes[nid].get("prerequisite_ids", [])
            if nid in json_nodes
            else []
        )
        warnings.append(
            f"Grade 9 entry root in live DB: {nid} (in_degree=0, out_degree={out_deg}, "
            f"declared prerequisite_ids={declared})"
        )

    passed = len(details) == 0
    db_chain_preview = (
        f"{db_longest_path[0]} -> ... -> {db_longest_path[-1]}"
        if len(db_longest_path) > 4
        else " -> ".join(db_longest_path)
    )
    json_chain_preview = (
        f"{json_longest_path[0]} -> ... -> {json_longest_path[-1]}"
        if len(json_longest_path) > 4
        else " -> ".join(json_longest_path)
    )
    summary = (
        f"Max prerequisite depth: live DB={db_max_depth} ({db_chain_preview}), "
        f"curriculum_graph.json={json_max_depth} ({json_chain_preview}); "
        f"isolated Grade 9 nodes: DB={len(db_gr9_isolated)}, JSON={len(json_gr9_isolated)}"
    )
    return CheckResult(
        "4. Max Prerequisite Depth & Grade 9 Isolation",
        passed,
        summary,
        details,
        warnings,
    )


def run_audit(
    *,
    database_url: str,
    graph_path: Path,
    data_dir: Path,
) -> int:
    """Execute all 4 read-only DAG checks and print a structured pass/fail report."""
    if not graph_path.exists():
        print(f"[FAIL] curriculum_graph.json not found at {graph_path}", file=sys.stderr)
        return 1

    json_payload: dict[str, Any] = json.loads(graph_path.read_text(encoding="utf-8"))
    json_nodes: dict[str, dict[str, Any]] = dict(json_payload.get("nodes") or {})
    json_edges: list[tuple[str, str, float]] = [
        (
            str(edge["prerequisite_id"]),
            str(edge["target_id"]),
            float(edge.get("weight", 1.0)),
        )
        for edge in (json_payload.get("edges") or [])
    ]

    try:
        db_nodes, db_edges, dialect = asyncio.run(_fetch_live_db_graph(database_url))
    except Exception as exc:
        print(
            f"[FAIL] Could not connect to database ({_redact_database_url(database_url)}): {exc}",
            file=sys.stderr,
        )
        return 1

    c1, db_graph, json_graph = _check_cycles(db_nodes, db_edges, json_nodes, json_edges)
    c2 = _check_edge_integrity(db_nodes, db_edges, json_nodes, json_edges)
    c3 = _check_json_vs_db_parity(
        db_nodes, db_edges, json_payload, json_nodes, json_edges, data_dir
    )
    c4 = _check_depth_and_grade9_isolation(db_nodes, db_graph, json_nodes, json_graph)
    results = [c1, c2, c3, c4]

    print("=" * 78)
    print("Axiom Curriculum DAG Audit (Read-Only)")
    print(f"Database : {_redact_database_url(database_url)} (dialect={dialect})")
    print(f"Graph    : {graph_path} ({len(json_nodes)} nodes, {len(json_edges)} edges)")
    print(f"Live DB  : {len(db_nodes)} curriculum_nodes, {len(db_edges)} curriculum_edges")
    print("=" * 78)

    for res in results:
        tag = "PASS" if res.passed else "FAIL"
        print(f"[{tag}] {res.name}: {res.summary}")
        for line in res.details:
            print(f"       - ERROR: {line}")
        for warn in res.warnings:
            print(f"       - INFO : {warn}")

    all_passed = all(r.passed for r in results)
    print("=" * 78)
    print(f"OVERALL: {'PASS (exit 0)' if all_passed else 'FAIL (exit 1)'}")
    print("=" * 78)
    return 0 if all_passed else 1


def main() -> int:
    load_dotenv(REPO_ROOT / ".env")
    load_dotenv()

    parser = argparse.ArgumentParser(
        description=(
            "Read-only audit of the live curriculum DAG against curriculum_graph.json."
        )
    )
    parser.add_argument(
        "--database-url",
        default=os.getenv("DATABASE_URL", ""),
        help="Database URL (defaults to DATABASE_URL from .env / environment).",
    )
    parser.add_argument(
        "--graph-path",
        type=Path,
        default=REPO_ROOT / "curriculum_graph.json",
        help="Path to compiled curriculum_graph.json (default: curriculum_graph.json).",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=REPO_ROOT,
        help="Directory containing CAPS seed JSON files (default: repo root).",
    )
    args = parser.parse_args()

    database_url = args.database_url
    if not database_url:
        local_sqlite = REPO_ROOT / "axiom_local.db"
        if local_sqlite.is_file():
            database_url = f"sqlite+aiosqlite:///{local_sqlite.resolve().as_posix()}"

    if not database_url:
        print(
            "[FAIL] DATABASE_URL is not set in .env or environment (pass --database-url).",
            file=sys.stderr,
        )
        return 1

    return run_audit(
        database_url=database_url,
        graph_path=args.graph_path,
        data_dir=args.data_dir,
    )


if __name__ == "__main__":
    sys.exit(main())
