"""Curriculum JSON validator, set-union edge merger, and PostgreSQL seeder."""

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import networkx as nx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.curriculum.strands import (
    classify_assessment_modality,
    classify_exam_paper,
    classify_macro_strand,
    classify_phase,
    is_circle_geometry_theorem_node,
)
from app.db.models import (
    AssessmentModalityEnum,
    CurriculumEdge,
    CurriculumNode,
    EdgeTypeEnum,
    MacroStrandEnum,
    PhaseEnum,
)


class CurriculumIntegrityError(RuntimeError):
    """Raised when the CAPS curriculum seed corpus fails DAG integrity assertions."""


@dataclass(frozen=True, slots=True)
class NodeRecord:
    """Validated immutable curriculum node record."""

    id: str
    grade: int
    phase: PhaseEnum
    topic: str
    macro_strand: MacroStrandEnum
    exam_paper: int | None
    micro_concept: str
    assessment_modality: AssessmentModalityEnum


def validate_edge_weight(value: Any, *, context: str = "<edge>") -> float:
    """Validate an optional FIRe prerequisite edge weight in [0.0, 1.0] (default 1.0)."""
    if value is None:
        return 1.0
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CurriculumIntegrityError(
            f"Invalid edge weight for {context}: expected float in [0.0, 1.0], got {value!r}"
        )
    weight = float(value)
    if not math.isfinite(weight) or not (0.0 <= weight <= 1.0):
        raise CurriculumIntegrityError(
            f"Edge weight out of range for {context}: {weight!r} must be within [0.0, 1.0]"
        )
    return weight


def _validate_optional_target_seconds(value: Any, *, context: str) -> float | None:
    """Validate optional positive target_seconds_per_item metadata (default None)."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CurriculumIntegrityError(
            f"Invalid target_seconds_per_item for {context}: expected positive number, got {value!r}"
        )
    seconds = float(value)
    if not math.isfinite(seconds) or seconds <= 0.0:
        raise CurriculumIntegrityError(
            f"Invalid target_seconds_per_item for {context}: {seconds!r} must be > 0"
        )
    return seconds


@dataclass(frozen=True, slots=True)
class EdgeRecord:
    """Validated immutable directed curriculum edge record (prerequisite_id -> target_id)."""

    prerequisite_id: str
    target_id: str
    edge_type: EdgeTypeEnum
    implicit_weight: float = 1.0

    def __post_init__(self) -> None:
        validated = validate_edge_weight(
            self.implicit_weight,
            context=f"{self.prerequisite_id}->{self.target_id}",
        )
        object.__setattr__(self, "implicit_weight", validated)

    @property
    def weight(self) -> float:
        """Canonical FIRe prerequisite edge weight in [0.0, 1.0]."""
        return self.implicit_weight


@dataclass(frozen=True, slots=True)
class BlueprintNodeRecord:
    """Compiled Wave 1+ curriculum node from curriculum_graph.json with full lesson.md."""

    node: NodeRecord
    title: str
    term: int
    generator_module: str
    working_mode: str
    calculator_policy: str
    mastery_streak_required: int
    streak_reset_policy: str
    review_reps_required: int
    is_diagnostic_anchor: bool
    prerequisite_ids: tuple[str, ...]
    fire_credit_weights: dict[str, float]
    unlocks: tuple[str, ...]
    lesson_markdown: str | None = None
    prerequisite_weights: dict[str, float] = field(default_factory=dict)
    target_seconds_per_item: float | None = None
    display_order: int | None = None
    is_compiled: bool = True


NODE_SEED_FILES: tuple[str, ...] = (
    "caps_nodes_4_6.json",
    "caps_nodes_7_9.json",
    "caps_nodes_10_12.json",
)

INTRA_PHASE_EDGE_FILES: tuple[str, ...] = (
    "caps_edges_4_6.json",
    "caps_edges_7_9.json",
    "caps_edges_10_12.json",
)

BRIDGE_EDGE_FILES: tuple[str, ...] = (
    "bridge_edges_6_7.json",
    "bridge_edges_9_10.json",
)

FALLBACK_CANONICAL_NODES: dict[str, dict[str, Any]] = {
    "gr11_fin_005": {
        "id": "gr11_fin_005",
        "grade": 11,
        "topic": "Finance, growth and decay",
        "micro_concept": (
            "Construct and interpret timelines to solve compound interest problems "
            "involving multiple interest rate changes and interim deposits or withdrawals."
        ),
    }
}

CANONICAL_SUPPLEMENTAL_EDGES: tuple[tuple[str, str, EdgeTypeEnum], ...] = (
    ("gr4_ssg_002", "gr5_ssg_003", EdgeTypeEnum.INTRA_PHASE),
    ("gr4_mea_008", "gr5_mea_014", EdgeTypeEnum.INTRA_PHASE),
    ("gr7_nor_018", "gr8_nor_001", EdgeTypeEnum.INTRA_PHASE),
    ("gr9_pfa_016", "gr10_ana_004", EdgeTypeEnum.BRIDGE),
    ("gr11_prb_001", "gr12_prb_001", EdgeTypeEnum.INTRA_PHASE),
)


def _read_json_list(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise CurriculumIntegrityError(f"Missing required CAPS seed file: {path}")
    with path.open("r", encoding="utf-8") as fh:
        data = json.loads(fh.read(), strict=False)
    if not isinstance(data, list):
        raise CurriculumIntegrityError(f"Expected JSON array in {path}")
    return data


def _parse_seed_item_prereq_weights(
    item: dict[str, Any], target_id: str
) -> list[tuple[str, float]]:
    """Parse prerequisite IDs and optional [0.0, 1.0] weights (default 1.0) from a seed edge item."""
    explicit_weights: dict[str, float] = {}
    raw_pw = item.get("prerequisite_weights")
    if isinstance(raw_pw, dict):
        for k, v in raw_pw.items():
            pid = str(k).strip()
            explicit_weights[pid] = validate_edge_weight(v, context=f"{pid}->{target_id}")

    raw_pe = item.get("prerequisite_edges")
    if isinstance(raw_pe, list):
        for entry in raw_pe:
            if isinstance(entry, dict):
                pid = str(entry.get("prerequisite_id", entry.get("id", ""))).strip()
                if pid:
                    explicit_weights[pid] = validate_edge_weight(
                        entry.get("weight", 1.0),
                        context=f"{pid}->{target_id}",
                    )

    parsed: list[tuple[str, float]] = []
    seen: set[str] = set()
    for prereq in item.get("prerequisite_ids", []):
        if isinstance(prereq, dict):
            pid = str(prereq.get("prerequisite_id", prereq.get("id", ""))).strip()
            weight = validate_edge_weight(
                prereq.get("weight", explicit_weights.get(pid, 1.0)),
                context=f"{pid}->{target_id}",
            )
        else:
            pid = str(prereq).strip()
            weight = explicit_weights.get(pid, 1.0)
        if pid and pid not in seen:
            seen.add(pid)
            parsed.append((pid, weight))

    for pid, weight in explicit_weights.items():
        if pid not in seen:
            seen.add(pid)
            parsed.append((pid, weight))
    return parsed


def load_and_validate_seed_files(
    data_dir: Path,
) -> tuple[list[NodeRecord], list[EdgeRecord]]:
    """Load the 8 CAPS JSON seed files, enforce the 605-node contract, and validate the DAG."""
    # 1. Collect the 605 canonical target_id keys from the 3 intra-phase edge files
    canonical_target_ids: set[str] = set()
    edge_map: dict[tuple[str, str], tuple[EdgeTypeEnum, float]] = {}

    for edge_filename in INTRA_PHASE_EDGE_FILES:
        entries = _read_json_list(data_dir / edge_filename)
        for item in entries:
            target_id = str(item["target_id"]).strip()
            canonical_target_ids.add(target_id)
            for prereq_id, weight in _parse_seed_item_prereq_weights(item, target_id):
                edge_map[(prereq_id, target_id)] = (EdgeTypeEnum.INTRA_PHASE, weight)

    if len(canonical_target_ids) != 605:
        raise CurriculumIntegrityError(
            f"Expected 605 canonical target IDs across intra-phase edge files, "
            f"got {len(canonical_target_ids)}"
        )

    # 2. Merge cross-phase bridge edges via set union (BRIDGE overrides INTRA_PHASE label)
    for bridge_filename in BRIDGE_EDGE_FILES:
        entries = _read_json_list(data_dir / bridge_filename)
        for item in entries:
            target_id = str(item["target_id"]).strip()
            for prereq_id, weight in _parse_seed_item_prereq_weights(item, target_id):
                edge_map[(prereq_id, target_id)] = (EdgeTypeEnum.BRIDGE, weight)

    # 3. Inject the 5 canonical supplemental continuity edges
    for prereq_id, target_id, edge_type in CANONICAL_SUPPLEMENTAL_EDGES:
        edge_map[(prereq_id, target_id)] = (edge_type, 1.0)

    # 4. Load raw node metadata and filter strictly to the 605 canonical target IDs
    raw_nodes_by_id: dict[str, dict[str, Any]] = dict(FALLBACK_CANONICAL_NODES)
    for node_filename in NODE_SEED_FILES:
        entries = _read_json_list(data_dir / node_filename)
        for item in entries:
            node_id = str(item["id"]).strip()
            if node_id in canonical_target_ids:
                raw_nodes_by_id[node_id] = item

    missing_node_ids = canonical_target_ids - set(raw_nodes_by_id.keys())
    if missing_node_ids:
        raise CurriculumIntegrityError(
            f"Canonical target IDs missing from node metadata files: {sorted(missing_node_ids)}"
        )

    nodes: list[NodeRecord] = []
    for node_id in sorted(canonical_target_ids):
        raw = raw_nodes_by_id[node_id]
        grade = int(raw["grade"])
        topic = " ".join(str(raw["topic"]).split())
        micro_concept = " ".join(str(raw["micro_concept"]).split())
        if is_circle_geometry_theorem_node(node_id, micro_concept):
            grade = 11
        nodes.append(
            NodeRecord(
                id=node_id,
                grade=grade,
                phase=classify_phase(grade),
                topic=topic,
                macro_strand=classify_macro_strand(node_id, grade, topic, micro_concept),
                exam_paper=classify_exam_paper(node_id, grade),
                micro_concept=micro_concept,
                assessment_modality=classify_assessment_modality(
                    node_id, micro_concept, grade=grade
                ),
            )
        )

    edges: list[EdgeRecord] = [
        EdgeRecord(
            prerequisite_id=u,
            target_id=v,
            edge_type=etype,
            implicit_weight=weight,
        )
        for (u, v), (etype, weight) in sorted(edge_map.items())
    ]

    # 5. Validate NetworkX DiGraph invariants
    validate_dag_integrity(nodes, edges)
    return nodes, edges


def validate_dag_integrity(nodes: list[NodeRecord], edges: list[EdgeRecord]) -> None:
    """Enforce the 4 startup DAG invariants on the 605-node CAPS curriculum graph."""
    if len(nodes) != 605:
        raise CurriculumIntegrityError(f"Expected 605 nodes, found {len(nodes)}")

    graph = nx.DiGraph()
    node_by_id: dict[str, NodeRecord] = {}
    for node in nodes:
        graph.add_node(node.id, grade=node.grade, macro_strand=node.macro_strand.value)
        node_by_id[node.id] = node

    for edge in edges:
        if edge.prerequisite_id == edge.target_id:
            raise CurriculumIntegrityError(f"Self-loop detected on node {edge.target_id}")
        if edge.prerequisite_id not in node_by_id:
            raise CurriculumIntegrityError(
                f"Edge ({edge.prerequisite_id} -> {edge.target_id}) references unknown "
                f"prerequisite_id '{edge.prerequisite_id}'"
            )
        if edge.target_id not in node_by_id:
            raise CurriculumIntegrityError(
                f"Edge ({edge.prerequisite_id} -> {edge.target_id}) references unknown "
                f"target_id '{edge.target_id}'"
            )
        graph.add_edge(edge.prerequisite_id, edge.target_id, edge_type=edge.edge_type.value)

    if not nx.is_directed_acyclic_graph(graph):
        cycles = list(nx.simple_cycles(graph))
        raise CurriculumIntegrityError(f"Curriculum graph contains directed cycles: {cycles[:3]}")

    orphan_grade5_plus = [
        n.id for n in nodes if n.grade >= 5 and graph.in_degree(n.id) == 0
    ]
    if orphan_grade5_plus:
        raise CurriculumIntegrityError(
            f"Grade 5-12 nodes have in_degree == 0: {orphan_grade5_plus}"
        )


def _classify_blueprint_strand(node_id: str, topic: str) -> MacroStrandEnum:
    prefix = node_id.split("_")[1].lower()
    if prefix == "fin" or "financial" in topic.lower():
        return MacroStrandEnum.FINANCE
    if prefix in {"num", "rat", "int", "alg", "exp", "equ"}:
        return MacroStrandEnum.NUMBERS_ALGEBRA
    if prefix == "ssg" or "geometry" in topic.lower():
        return MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT
    return classify_macro_strand(node_id, 9, topic, topic)


def load_compiled_blueprints(
    data_dir: Path | None = None,
) -> tuple[list[BlueprintNodeRecord], list[EdgeRecord]]:
    """Load all compiled Wave 1+ nodes from ``curriculum_graph.json`` and their ``lesson.md`` files."""
    base_dir = data_dir if data_dir is not None else Path(".")
    graph_path = base_dir / "curriculum_graph.json"
    if not graph_path.exists():
        # Fall back to repository root relative to this module
        repo_root = Path(__file__).resolve().parents[2]
        graph_path = repo_root / "curriculum_graph.json"
        base_dir = repo_root
    if not graph_path.exists():
        return [], []

    payload = json.loads(graph_path.read_text(encoding="utf-8"))
    raw_nodes: dict[str, dict[str, Any]] = payload.get("nodes", {})

    top_level_edge_weights: dict[tuple[str, str], float] = {}
    for raw_edge in payload.get("edges") or []:
        if not isinstance(raw_edge, dict):
            continue
        u = str(raw_edge.get("prerequisite_id", "")).strip()
        v = str(raw_edge.get("target_id", "")).strip()
        if u and v:
            top_level_edge_weights[(u, v)] = validate_edge_weight(
                raw_edge.get("weight", 1.0),
                context=f"{u}->{v}",
            )

    blueprint_records: list[BlueprintNodeRecord] = []
    blueprint_edges: list[EdgeRecord] = []

    for node_id, meta in raw_nodes.items():
        grade = int(meta["grade"])
        topic = str(meta["topic"])
        title = str(meta["title"])
        prereqs = tuple(str(p) for p in meta.get("prerequisite_ids", []))
        weights: dict[str, float] = {}
        for k, v in (meta.get("fire_credit_weights") or {}).items():
            pid = str(k).strip()
            if pid:
                weights[pid] = validate_edge_weight(v, context=f"{pid}->{node_id}")
        unlocks = tuple(str(u) for u in meta.get("unlocks", []))
        raw_display_order = meta.get("display_order")
        display_order = (
            int(raw_display_order)
            if isinstance(raw_display_order, int) and not isinstance(raw_display_order, bool)
            else None
        )
        is_compiled = bool(meta.get("is_compiled", True))

        prereq_weights_map: dict[str, float] = {}
        raw_pw = meta.get("prerequisite_weights")
        if isinstance(raw_pw, dict):
            for k, v in raw_pw.items():
                pid = str(k).strip()
                if pid:
                    prereq_weights_map[pid] = validate_edge_weight(
                        v, context=f"{pid}->{node_id}"
                    )

        prereq_edges_map: dict[str, float] = {}
        raw_pe = meta.get("prerequisite_edges")
        if isinstance(raw_pe, list):
            for entry in raw_pe:
                if isinstance(entry, dict):
                    pid = str(entry.get("prerequisite_id", entry.get("id", ""))).strip()
                    if pid:
                        prereq_edges_map[pid] = validate_edge_weight(
                            entry.get("weight", 1.0),
                            context=f"{pid}->{node_id}",
                        )

        resolved_prereq_weights: dict[str, float] = {}
        for pid in prereqs:
            if pid in weights:
                resolved_prereq_weights[pid] = weights[pid]
            elif pid in prereq_weights_map:
                resolved_prereq_weights[pid] = prereq_weights_map[pid]
            elif pid in prereq_edges_map:
                resolved_prereq_weights[pid] = prereq_edges_map[pid]
            elif (pid, node_id) in top_level_edge_weights:
                resolved_prereq_weights[pid] = top_level_edge_weights[(pid, node_id)]
            else:
                resolved_prereq_weights[pid] = 1.0

        target_seconds = _validate_optional_target_seconds(
            meta.get("target_seconds_per_item"),
            context=node_id,
        )

        lesson_path = base_dir / "blueprints" / node_id / "lesson.md"
        lesson_md = (
            lesson_path.read_text(encoding="utf-8")
            if is_compiled and lesson_path.exists()
            else None
        )

        node_rec = NodeRecord(
            id=node_id,
            grade=grade,
            phase=classify_phase(grade),
            topic=topic,
            macro_strand=_classify_blueprint_strand(node_id, topic),
            exam_paper=classify_exam_paper(node_id, grade),
            micro_concept=title,
            assessment_modality=AssessmentModalityEnum.SYMPY_NUMERIC,
        )
        blueprint_records.append(
            BlueprintNodeRecord(
                node=node_rec,
                title=title,
                term=int(meta.get("term", 1)),
                generator_module=str(meta.get("generator_module") or ""),
                working_mode=str(meta["working_mode"]),
                calculator_policy=str(meta["calculator_policy"]),
                mastery_streak_required=int(meta["mastery_streak_required"]),
                streak_reset_policy=str(meta["streak_reset_policy"]),
                review_reps_required=int(meta.get("review_reps_required", 2)),
                is_diagnostic_anchor=bool(meta.get("is_diagnostic_anchor", False)),
                prerequisite_ids=prereqs,
                fire_credit_weights=weights,
                unlocks=unlocks,
                lesson_markdown=lesson_md,
                prerequisite_weights=resolved_prereq_weights,
                target_seconds_per_item=target_seconds,
                display_order=display_order,
                is_compiled=is_compiled,
            )
        )
        for pid in prereqs:
            if pid in raw_nodes:
                blueprint_edges.append(
                    EdgeRecord(
                        prerequisite_id=pid,
                        target_id=node_id,
                        edge_type=EdgeTypeEnum.INTRA_PHASE,
                        implicit_weight=resolved_prereq_weights.get(pid, 1.0),
                    )
                )

    return blueprint_records, blueprint_edges


def merge_curriculum_records(
    nodes: list[NodeRecord],
    edges: list[EdgeRecord],
    bp_records: list[BlueprintNodeRecord],
    bp_edges: list[EdgeRecord],
) -> tuple[list[NodeRecord], list[EdgeRecord], list[tuple[str, str]]]:
    """Merge base 605 CAPS records with compiled blueprints without wiping uncompiled nodes or creating cycles.

    Returns ``(merged_nodes, merged_edges, stale_compiled_internal_edges)``.
    Any legacy CAPS edge whose *both* endpoints are compiled blueprint nodes and which is absent
    from ``bp_edges`` (for example, the superseded ``gr9_ssg_002 -> gr9_ssg_005`` edge after
    reordering Geometry to ``gr9_ssg_005 -> gr9_ssg_002``) is pruned so the merged graph remains
    a strict DAG while all edges touching uncompiled CAPS nodes are preserved intact.
    """
    all_nodes: dict[str, NodeRecord] = {n.id: n for n in nodes}
    for bp in bp_records:
        all_nodes[bp.node.id] = bp.node

    bp_node_ids: set[str] = {bp.node.id for bp in bp_records}
    bp_edge_keys: set[tuple[str, str]] = {
        (be.prerequisite_id, be.target_id) for be in bp_edges
    }

    all_edges: dict[tuple[str, str], EdgeRecord] = {}
    stale_compiled_edges: list[tuple[str, str]] = []
    for edge in edges:
        key = (edge.prerequisite_id, edge.target_id)
        if (
            edge.prerequisite_id in bp_node_ids
            and edge.target_id in bp_node_ids
            and key not in bp_edge_keys
        ):
            stale_compiled_edges.append(key)
            continue
        all_edges[key] = edge

    for be in bp_edges:
        all_edges[(be.prerequisite_id, be.target_id)] = be

    merged_graph = nx.DiGraph()
    for nid in all_nodes:
        merged_graph.add_node(nid)
    for u, v in all_edges:
        merged_graph.add_edge(u, v)
    if not nx.is_directed_acyclic_graph(merged_graph):
        cycles = list(nx.simple_cycles(merged_graph))
        raise CurriculumIntegrityError(
            f"Merged CAPS + blueprint curriculum graph contains directed cycles: {cycles[:3]}"
        )

    return list(all_nodes.values()), list(all_edges.values()), sorted(stale_compiled_edges)


async def seed_curriculum_to_db(
    session: AsyncSession,
    nodes: list[NodeRecord],
    edges: list[EdgeRecord],
    data_dir: Path | None = None,
) -> None:
    """Safely upsert all 605 CAPS nodes plus compiled blueprints while preserving uncompiled rows."""
    bp_records, bp_edges = load_compiled_blueprints(data_dir)
    merged_nodes, merged_edges, _ = merge_curriculum_records(
        nodes, edges, bp_records, bp_edges
    )

    bp_node_ids: set[str] = {bp.node.id for bp in bp_records}
    bp_edge_keys: set[tuple[str, str]] = {
        (be.prerequisite_id, be.target_id) for be in bp_edges
    }

    # Never truncate curriculum_nodes or curriculum_edges; remove only stale internal edges
    # between two compiled blueprint nodes that are superseded by curriculum_graph.json.
    if bp_node_ids:
        existing_bp_edges_res = await session.execute(
            select(CurriculumEdge).where(
                CurriculumEdge.prerequisite_id.in_(bp_node_ids),
                CurriculumEdge.target_id.in_(bp_node_ids),
            )
        )
        for existing_edge in existing_bp_edges_res.scalars().all():
            if (existing_edge.prerequisite_id, existing_edge.target_id) not in bp_edge_keys:
                await session.delete(existing_edge)
        await session.flush()

    for node in merged_nodes:
        await session.merge(
            CurriculumNode(
                id=node.id,
                grade=node.grade,
                phase=node.phase.value,
                topic=node.topic,
                macro_strand=node.macro_strand.value,
                exam_paper=node.exam_paper,
                micro_concept=node.micro_concept,
                assessment_modality=node.assessment_modality.value,
            )
        )
    await session.flush()

    for edge in merged_edges:
        await session.merge(
            CurriculumEdge(
                prerequisite_id=edge.prerequisite_id,
                target_id=edge.target_id,
                edge_type=edge.edge_type.value,
                implicit_weight=edge.implicit_weight,
            )
        )
    await session.flush()
