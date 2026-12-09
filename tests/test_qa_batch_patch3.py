"""Targeted unit tests for QA Batch Patch 3 (Layer 1 Close-Out).

Confirms zero 'generic_step_label' ('Step N') findings and valid worked/twin
examples across KP1–KP4 for all 10 patched nodes:
gr9_alg_003, gr9_alg_004, gr9_alg_005, gr9_exp_001, gr9_exp_003,
gr9_exp_004, gr9_fnc_001, gr9_num_004, gr9_pat_002, gr9_pat_003.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from app.api.practice import _notebook_extras
from app.generators.registry import generate_problem_for_node
from scripts.verify_node import (
    check_faded_step_input_guard,
    check_generic_step_labels,
    validate_worked_example_faded_step,
)

PATCH3_NODES: tuple[str, ...] = (
    "gr9_alg_003",
    "gr9_alg_004",
    "gr9_alg_005",
    "gr9_exp_001",
    "gr9_exp_003",
    "gr9_exp_004",
    "gr9_fnc_001",
    "gr9_num_004",
    "gr9_pat_002",
    "gr9_pat_003",
)


@pytest.mark.parametrize("node_id", PATCH3_NODES)
def test_patch3_nodes_have_zero_generic_step_labels_across_all_kps(node_id: str) -> None:
    """All 10 Patch 3 nodes emit descriptive SA CAPS step labels with zero generic 'Step N' fallbacks."""
    node = SimpleNamespace(id=node_id)
    for kp in (1, 2, 3, 4):
        for seed in range(1, 31):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []
            for label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(
                    ex, label=f"{node_id}:KP{kp}:s{seed}:{label}"
                )
                assert (
                    check_faded_step_input_guard(
                        ex, node_id=node_id, tier=kp, seed=seed, label=label
                    )
                    == []
                )
                for step in ex.modelled_steps:
                    assert step.explanation_short.strip(), (
                        f"Empty step explanation in {node_id}:KP{kp}:s{seed}:{label}"
                    )
