"""CLI script to validate the 8 CAPS JSON seed files and seed Supabase PostgreSQL."""

import argparse
import asyncio
import sys
from collections import Counter
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from app.config import get_settings
from app.curriculum.loader import (
    EdgeRecord,
    NodeRecord,
    load_and_validate_seed_files,
    load_compiled_blueprints,
    seed_curriculum_to_db,
)
from app.db.session import SessionLocal


def _sql_str(value: str) -> str:
    escaped = value.replace("'", "''")
    return f"'{escaped}'"


def export_curriculum_to_sql(
    nodes: list[NodeRecord],
    edges: list[EdgeRecord],
    output_path: Path,
) -> None:
    """Write idempotent PostgreSQL INSERT statements for all 605 nodes and 932 edges to a .sql file."""
    lines: list[str] = [
        "-- =============================================================================",
        "-- Axiom Adaptive Mathematics Engine — Static Curriculum Seed Data",
        f"-- Generated from validated JSON seed files: {len(nodes)} nodes, {len(edges)} edges",
        "-- =============================================================================",
        "",
        "BEGIN;",
        "",
        "-- 1. Upsert 605 CAPS Curriculum Nodes",
        "INSERT INTO public.curriculum_nodes (",
        "    id, grade, phase, topic, macro_strand, exam_paper, micro_concept, assessment_modality",
        ") VALUES",
    ]

    node_rows: list[str] = []
    for n in nodes:
        exam_paper_sql = "NULL" if n.exam_paper is None else str(n.exam_paper)
        node_rows.append(
            f"    ({_sql_str(n.id)}, {n.grade}, {_sql_str(n.phase.value)}, "
            f"{_sql_str(n.topic)}, {_sql_str(n.macro_strand.value)}, {exam_paper_sql}, "
            f"{_sql_str(n.micro_concept)}, {_sql_str(n.assessment_modality.value)})"
        )
    lines.append(",\n".join(node_rows))
    lines.extend(
        [
            "ON CONFLICT (id) DO UPDATE SET",
            "    grade = EXCLUDED.grade,",
            "    phase = EXCLUDED.phase,",
            "    topic = EXCLUDED.topic,",
            "    macro_strand = EXCLUDED.macro_strand,",
            "    exam_paper = EXCLUDED.exam_paper,",
            "    micro_concept = EXCLUDED.micro_concept,",
            "    assessment_modality = EXCLUDED.assessment_modality;",
            "",
            "-- 2. Replace and Upsert 932 Directed Curriculum Edges",
            "DELETE FROM public.curriculum_edges;",
            "",
            "INSERT INTO public.curriculum_edges (",
            "    prerequisite_id, target_id, edge_type, implicit_weight",
            ") VALUES",
        ]
    )

    edge_rows: list[str] = []
    for e in edges:
        edge_rows.append(
            f"    ({_sql_str(e.prerequisite_id)}, {_sql_str(e.target_id)}, "
            f"{_sql_str(e.edge_type.value)}, {e.implicit_weight})"
        )
    lines.append(",\n".join(edge_rows))
    lines.extend(
        [
            "ON CONFLICT (prerequisite_id, target_id) DO UPDATE SET",
            "    edge_type = EXCLUDED.edge_type,",
            "    implicit_weight = EXCLUDED.implicit_weight;",
            "",
            "COMMIT;",
            "",
        ]
    )

    output_path.write_text("\n".join(lines), encoding="utf-8")


async def _run_seeder(
    data_dir: Path,
    validate_only: bool,
    export_sql_path: Path | None = None,
) -> None:
    nodes, edges = load_and_validate_seed_files(data_dir)
    bp_records, bp_edges = load_compiled_blueprints(data_dir)
    merged_nodes = list({n.id: n for n in [*nodes, *(b.node for b in bp_records)]}.values())
    merged_edges = list(
        {(e.prerequisite_id, e.target_id): e for e in [*edges, *bp_edges]}.values()
    )
    phase_counts = Counter(n.phase.value for n in merged_nodes)
    strand_counts = Counter(n.macro_strand.value for n in merged_nodes)
    partial_weight_edges = sum(1 for e in merged_edges if e.implicit_weight < 1.0)
    full_weight_edges = len(merged_edges) - partial_weight_edges

    print(
        f"Validated {len(nodes)} CAPS nodes + {len(bp_records)} compiled blueprint nodes "
        f"({len(merged_nodes)} total) and {len(merged_edges)} directed edges "
        f"({full_weight_edges} full weight=1.0, {partial_weight_edges} partial weight<1.0)."
    )
    print(f"Phase breakdown: {dict(phase_counts)}")
    print(f"Macro-strand breakdown: {dict(strand_counts)}")

    if export_sql_path is not None:
        export_curriculum_to_sql(merged_nodes, merged_edges, export_sql_path)
        print(f"Exported {len(merged_nodes)} nodes and {len(merged_edges)} edges to {export_sql_path}")
        if validate_only:
            return

    if validate_only:
        print("Validation succeeded (--validate-only). Skipping database upsert.")
        return

    async with SessionLocal() as session:
        await seed_curriculum_to_db(session, nodes, edges, data_dir=data_dir)
        await session.commit()
    print(
        f"Successfully seeded {len(merged_nodes)} nodes ({len(bp_records)} blueprints) and "
        f"{len(merged_edges)} edges into PostgreSQL."
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate and seed the 605-node South African CAPS curriculum graph."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=get_settings().curriculum_data_dir,
        help="Directory containing the 8 CAPS JSON files (default: .)",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate the 605-node DAG without connecting to PostgreSQL.",
    )
    parser.add_argument(
        "--export-sql",
        type=Path,
        default=None,
        help="Optional path to export raw SQL INSERT statements (e.g., seed_data.sql).",
    )
    args = parser.parse_args()
    asyncio.run(_run_seeder(args.data_dir, args.validate_only, args.export_sql))


if __name__ == "__main__":
    main()
