"""Wave 9 Transformation Geometry contract tests for gr9_ssg_011, gr9_ssg_012, and gr9_ssg_013.

Covers:
1. Blueprint integrity, ## Key Vocabulary heading, zero Constructions leakage, and valid Cartesian specs.
2. Deterministic seed generation across KP1-KP4, single '=' per line, and <= 95-char mobile lines.
3. South African decimal-comma and semicolon coordinate enforcement + Phase 0 symbolic mapping rules.
4. Non-MCQ answer entropy (<= 12% max single-answer share) across 200 seeds per KP.
5. Term 4 ATP ordering (71..73), strand registration, 73-node compiled graph, and cold-start roots.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import pytest
from app.curriculum.atp import GRADE_9_ATP_METADATA
from app.curriculum.loader import (
    load_and_validate_seed_files,
    load_compiled_blueprints,
    merge_curriculum_records,
)
from app.curriculum.strands import GET_TRIG_ANALYTICAL_NODE_IDS
from app.generators.grading import grade_symbolic_exact
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import load_node_spec
from generators.grade9._cartesian_layout import validate_cartesian_spec
from scripts.lint_blueprint import lint_lesson_md, lint_spec_json

REPO_ROOT = Path(__file__).resolve().parents[1]
WAVE_9_NODES: tuple[str, ...] = ("gr9_ssg_011", "gr9_ssg_012", "gr9_ssg_013")

_CONSTRUCTIONS_LEAK_RE = re.compile(
    r"\b(?:compass|straight\s*edge|protractor|bisect(?:or|ing)?|perpendicular\s+bisector)\b",
    re.IGNORECASE,
)
_US_SPELLING_RE = re.compile(
    r"\b(?:categorize|analyze|recognize|visualize|factorize|organize|summarize|standardize|center|color|meter|centimeter)\b",
    re.IGNORECASE,
)
_DECIMAL_POINT_RE = re.compile(r"\d+\.\d+")


@pytest.mark.parametrize("node_id", WAVE_9_NODES)
def test_wave9_blueprint_lint_vocabulary_and_zero_constructions(node_id: str) -> None:
    """Every Wave 9 blueprint passes lint_blueprint, uses ## Key Vocabulary, and has zero Constructions leaks."""
    bp_dir = REPO_ROOT / "blueprints" / node_id
    lesson_path = bp_dir / "lesson.md"
    spec_path = bp_dir / "spec.json"

    assert lint_lesson_md(lesson_path, node_id=node_id) == []
    assert lint_spec_json(spec_path, node_id) == []

    lesson_text = lesson_path.read_text(encoding="utf-8")
    assert "## Key Vocabulary\n" in lesson_text
    assert "## Key Vocabulary (EFAL Key Cards)" not in lesson_text
    assert _CONSTRUCTIONS_LEAK_RE.findall(lesson_text) == []

    spec_text = spec_path.read_text(encoding="utf-8")
    assert _CONSTRUCTIONS_LEAK_RE.findall(spec_text) == []

    # Every fenced cartesian-diagram block validates cleanly
    blocks = re.findall(r"```cartesian-diagram\s*\n(.*?)\n```", lesson_text, re.DOTALL)
    assert len(blocks) >= 6, f"{node_id}: expected >= 6 cartesian-diagram blocks, found {len(blocks)}"
    for idx, raw_block in enumerate(blocks):
        parsed = json.loads(raw_block)
        assert validate_cartesian_spec(parsed) == [], f"{node_id} lesson diagram[{idx}] invalid"


@pytest.mark.parametrize("node_id", WAVE_9_NODES)
def test_wave9_deterministic_generation_notation_and_mobile_width(node_id: str) -> None:
    """Deterministic seeds across KP1-KP4 enforce SA notation, valid diagrams, <=95-char steps, and <=1 '=' per line."""
    node = SimpleNamespace(id=node_id)
    for kp in (1, 2, 3, 4):
        b1 = generate_problem_for_node(node, cognitive_level=kp, seed=7)
        b2 = generate_problem_for_node(node, cognitive_level=kp, seed=7)
        assert b1.prompt_sa_latex == b2.prompt_sa_latex
        assert b1.canonical_expr_strings == b2.canonical_expr_strings

        for seed in range(1, 26):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            if bundle.diagram_spec is not None:
                assert validate_cartesian_spec(bundle.diagram_spec) == []
            if bundle.worked_example and bundle.worked_example.diagram_spec is not None:
                assert validate_cartesian_spec(bundle.worked_example.diagram_spec) == []

            for step in bundle.solution_steps_sa_latex or []:
                assert len(step) <= 95, f"{node_id} KP{kp} s{seed} step > 95 chars ({len(step)}): {step}"
                cleaned_eq = re.sub(r"(==|!=|<=|>=|\\neq|\\leq|\\geq)", "", step)
                assert cleaned_eq.count("=") <= 1, f"{node_id} KP{kp} s{seed} >1 '=': {step}"

            for text in (
                bundle.prompt_sa_latex,
                *(bundle.solution_steps_sa_latex or []),
                *(o.label_sa_latex for o in bundle.mc_options),
                *(h.hint_sa_latex for h in bundle.socratic_steps),
            ):
                assert _US_SPELLING_RE.findall(text) == [], f"{node_id} US spelling: {text!r}"
                assert _DECIMAL_POINT_RE.findall(text) == [], f"{node_id} decimal point: {text!r}"
                assert _CONSTRUCTIONS_LEAK_RE.findall(text) == [], f"{node_id} Constructions leak: {text!r}"


@pytest.mark.parametrize("node_id", WAVE_9_NODES)
def test_wave9_sa_coordinate_and_symbolic_rule_grading(node_id: str) -> None:
    """Typed coordinate & mapping-rule items accept SA notation and reject Anglo decimals/commas."""
    node = SimpleNamespace(id=node_id)
    checked_coords = 0
    checked_rules = 0

    for kp in (1, 2, 3, 4):
        for seed in range(1, 21):
            b = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            if (b.ui_input_type or "math_input") == "single_select_mcq":
                continue

            if b.task_id in ("comb_mapping_rule", "trans_write_mapping_rule", "scale_find_factor_and_rule"):
                ex, ey = b.canonical_expr_strings
                assert grade_symbolic_exact(f"(x ; y) -> ({ex} ; {ey})", [ex, ey]).is_correct
                assert grade_symbolic_exact(rf"(x ; y) \to ({ex} ; {ey})", [ex, ey]).is_correct
                assert grade_symbolic_exact(f"({ex} ; {ey})", [ex, ey]).is_correct
                bad_comma = grade_symbolic_exact(f"(x, y) -> ({ex} ; {ey})", [ex, ey])
                assert not bad_comma.is_correct and bad_comma.reason == "FORMAT_INTERCEPT"
                checked_rules += 1
            elif len(b.canonical_expr_strings) == 2:
                cx, cy = b.canonical_expr_strings
                assert grade_symbolic_exact(f"({cx} ; {cy})", [cx, cy]).is_correct
                assert grade_symbolic_exact(f"A'({cx} ; {cy})", [cx, cy]).is_correct
                bad_comma = grade_symbolic_exact(f"({cx}, {cy})", [cx, cy])
                assert not bad_comma.is_correct and bad_comma.reason == "FORMAT_INTERCEPT"
                if "," in cx or "," in cy:
                    anglo = f"({cx.replace(',', '.')} ; {cy.replace(',', '.')})"
                    bad_dot = grade_symbolic_exact(anglo, [cx, cy])
                    assert not bad_dot.is_correct and bad_dot.reason == "FORMAT_INTERCEPT"
                checked_coords += 1

    assert checked_coords >= 10
    assert checked_rules >= 4


@pytest.mark.parametrize("node_id", WAVE_9_NODES)
def test_wave9_non_mcq_answer_entropy_below_12_percent(node_id: str) -> None:
    """Non-MCQ single-answer share stays <= 12% across 200 seeds per KP (800 seeds total)."""
    node = SimpleNamespace(id=node_id)
    overall: Counter[str] = Counter()

    for kp in (1, 2, 3, 4):
        kp_counts: Counter[str] = Counter()
        for seed in range(1, 201):
            b = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            if (b.ui_input_type or "math_input") in ("single_select_mcq", "multi_select_chips"):
                continue
            key = " ; ".join(b.canonical_expr_strings).strip()
            overall[key] += 1
            kp_counts[key] += 1
        if kp_counts:
            top_ans, top_cnt = kp_counts.most_common(1)[0]
            share = top_cnt / sum(kp_counts.values())
            assert share <= 0.12, f"{node_id} KP{kp}: max share {share:.3f} > 0.12 ({top_ans!r})"

    assert sum(overall.values()) >= 400
    top_ans, top_cnt = overall.most_common(1)[0]
    assert top_cnt / sum(overall.values()) <= 0.12, (
        f"{node_id}: overall non-MCQ share exceeds 0.12 ({top_ans!r})"
    )


def test_wave9_atp_strands_dag_and_cold_start_root_invariants() -> None:
    """Wave 9 nodes wire into Term 4 ATP 71..73, 73-node graph, and preserve gr9_num_001/gr9_pat_001 roots."""
    graph_json = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    nodes = graph_json["nodes"]
    assert len(nodes) == 73
    assert set(GRADE_9_ATP_METADATA.keys()) == set(nodes.keys())

    # Exact Term 4 Transformation Geometry ATP orders 71..73
    expected_atp = {
        "gr9_ssg_011": (4, "Transformation Geometry", 71),
        "gr9_ssg_012": (4, "Transformation Geometry", 72),
        "gr9_ssg_013": (4, "Transformation Geometry", 73),
    }
    for nid, expected in expected_atp.items():
        assert nid in nodes
        meta = GRADE_9_ATP_METADATA[nid]
        assert (meta.atp_term, meta.atp_unit, meta.atp_order) == expected
        assert nid in GET_TRIG_ANALYTICAL_NODE_IDS
        spec = load_node_spec(nid)
        assert spec["term"] == 4
        assert spec["atp_order"] == expected[2]

    # Compiled prerequisite edges for Wave 9
    compiled_edges = {(e["prerequisite_id"], e["target_id"]) for e in graph_json["edges"]}
    assert ("gr9_pfa_014", "gr9_ssg_011") in compiled_edges
    assert ("gr9_ssg_011", "gr9_ssg_012") in compiled_edges
    assert ("gr9_ssg_011", "gr9_ssg_013") in compiled_edges
    assert ("gr9_ssg_004", "gr9_ssg_013") in compiled_edges

    # Cold-start compiled roots MUST remain strictly gr9_num_001 and gr9_pat_001
    in_deg = {nid: 0 for nid in nodes}
    for e in graph_json["edges"]:
        in_deg[e["target_id"]] += 1
    cold_start_roots = {nid for nid, deg in in_deg.items() if deg == 0}
    assert cold_start_roots == {"gr9_num_001", "gr9_pat_001"}

    # Strict RFC 8259 JSON validity & zero Constructions references in master CAPS metadata
    caps_nodes_raw = json.loads((REPO_ROOT / "caps_nodes_7_9.json").read_text(encoding="utf-8"))
    json.loads((REPO_ROOT / "caps_edges_7_9.json").read_text(encoding="utf-8"))
    by_id = {row["id"]: row for row in caps_nodes_raw}
    for nid in WAVE_9_NODES:
        assert _CONSTRUCTIONS_LEAK_RE.findall(by_id[nid]["micro_concept"]) == []

    # Full merged CAPS catalog remains valid with 0 cycles
    caps_nodes, caps_edges = load_and_validate_seed_files(REPO_ROOT)
    bp_records, bp_edges = load_compiled_blueprints(REPO_ROOT)
    merged_nodes, merged_edges, _ = merge_curriculum_records(
        caps_nodes, caps_edges, bp_records, bp_edges
    )
    assert len(merged_nodes) >= 605
    merged_set = {(e.prerequisite_id, e.target_id) for e in merged_edges}
    assert ("gr9_pfa_014", "gr9_ssg_011") in merged_set
    assert ("gr9_ssg_011", "gr9_ssg_012") in merged_set
    assert ("gr9_ssg_011", "gr9_ssg_013") in merged_set
    assert ("gr9_ssg_004", "gr9_ssg_013") in merged_set
