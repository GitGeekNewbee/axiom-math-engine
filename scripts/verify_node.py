"""CLI wrapper so ``python scripts/verify_node.py --all --seeds 50`` works from repo root."""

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
sys.modules[_spec.name] = _mod
_spec.loader.exec_module(_mod)

AuditFinding = _mod.AuditFinding
NodeAuditResult = _mod.NodeAuditResult
audit_node = _mod.audit_node
check_caps_reason_bank_parallelogram_notation = _mod.check_caps_reason_bank_parallelogram_notation
check_faded_step_input_guard = _mod.check_faded_step_input_guard
check_generic_step_labels = _mod.check_generic_step_labels
check_geometry_contract_guard = _mod.check_geometry_contract_guard
check_geometry_degree_symbol_grading = _mod.check_geometry_degree_symbol_grading
check_geometry_diagonal_label_placement = _mod.check_geometry_diagonal_label_placement
check_geometry_mandatory_reason_contract = _mod.check_geometry_mandatory_reason_contract
check_geometry_parallelogram_notation = _mod.check_geometry_parallelogram_notation
check_geometry_retry_and_multipath_contract = _mod.check_geometry_retry_and_multipath_contract
check_geometry_unequal_angle_arcs = _mod.check_geometry_unequal_angle_arcs
check_grade9_caps_function_notation_guard = _mod.check_grade9_caps_function_notation_guard
check_lesson_md_grade9_function_notation_guard = _mod.check_lesson_md_grade9_function_notation_guard
check_lesson_md_single_equals_guard = _mod.check_lesson_md_single_equals_guard
check_mcq_answer_diversity = _mod.check_mcq_answer_diversity
check_mcq_end_to_end_grading_guard = _mod.check_mcq_end_to_end_grading_guard
check_mcq_letter_id_guard = _mod.check_mcq_letter_id_guard
check_no_raw_python_round_in_source = _mod.check_no_raw_python_round_in_source
check_prompt_skeleton_diversity = _mod.check_prompt_skeleton_diversity
check_raw_markdown_leak_guard = _mod.check_raw_markdown_leak_guard
check_round_half_up_guard = _mod.check_round_half_up_guard
check_rule10_set_notation_spoiler = _mod.check_rule10_set_notation_spoiler
check_single_equals_per_line_guard = _mod.check_single_equals_per_line_guard
check_sketch_anchor_grading_guard = _mod.check_sketch_anchor_grading_guard
check_sketch_no_pre_submit_spoiler_guard = _mod.check_sketch_no_pre_submit_spoiler_guard
check_sketch_self_check_guard = _mod.check_sketch_self_check_guard
check_worked_example_alignment_and_answer_collision = (
    _mod.check_worked_example_alignment_and_answer_collision
)
main = _mod.main
normalise_prompt_skeleton = _mod.normalise_prompt_skeleton
normalise_set_notation_tokens = _mod.normalise_set_notation_tokens
render_audit_report = _mod.render_audit_report
validate_worked_example_faded_step = _mod.validate_worked_example_faded_step
verify_node = _mod.verify_node

if __name__ == "__main__":
    main()
