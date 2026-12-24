"""Targeted unit & API tests for Wave 3A exponent nodes (gr9_exp_001 – gr9_exp_004).

Covers for all 4 nodes:
- Graph wiring, lesson.md presence, prerequisites, FIRe credit weights, and locked mastery policies.
- Valid learner input variants (SA comma/dot decimals, ×/x/*/\times, LaTeX fractions, implicit multiplication,
  swapped equation sides, newline/semicolon/JSON multi-line steps, bare vs ``x = ...`` final lines).
- False-positive rejections (unnormalized mantissas, standard vs scientific form swaps, fully evaluated powers,
  unsimplified prompt echoes, retained negative exponents, skipped/untransformed multi-line steps).
- Every declared ``trap_id`` in each node's ``spec.json`` (verifying exact spec feedback and zero false triggers on
  canonical answers).
- End-to-end ``/v1/practice/next`` + ``/v1/practice/submit`` grading and live trap diagnostic feedback.
"""

from __future__ import annotations

import json
import math
import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from app.adaptive.perseverance_fsm import MasteryPolicy, get_mastery_policy_for_node
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
)
from app.generators.base import GeneratedProblemBundle
from app.generators.grading import grade_submission
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import (
    evaluate_trap_diagnostics,
    load_node_spec,
)
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

WAVE3A_NODE_IDS = ("gr9_exp_001", "gr9_exp_002", "gr9_exp_003", "gr9_exp_004")


def _find_bundle(
    node_id: str,
    task_id: str,
    *,
    predicate=None,
    kps: tuple[int, ...] = (1, 2, 3, 4),
    max_seed: int = 80,
) -> GeneratedProblemBundle:
    """Deterministically locate a generated bundle matching ``task_id`` and optional ``predicate``."""
    node = SimpleNamespace(id=node_id)
    for kp in kps:
        for seed in range(1, max_seed + 1):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            if bundle.task_id != task_id:
                continue
            if predicate is None or predicate(bundle):
                return bundle
    raise AssertionError(f"Could not generate bundle for {node_id}/{task_id} matching predicate")


def _grade_bundle(bundle: GeneratedProblemBundle, raw_input: str | list[str]):
    """Grade ``raw_input`` against ``bundle`` using the spec grading pipeline."""
    return grade_submission(
        raw_input=raw_input,
        target_answers=bundle.canonical_expr_strings,
        grading_mode=bundle.grading_mode,
        required_form=bundle.required_ast_form,
        rounding=bundle.rounding,
        ui_input_type=bundle.ui_input_type,
        correct_option_id=bundle.correct_option_id,
        part_grading_modes=bundle.part_grading_modes,
        task_id=bundle.task_id,
        seed_parameters=bundle.seed_parameters,
    )


def _expected_trap_feedback(node_id: str, trap_id: str) -> str:
    spec = load_node_spec(node_id)
    for trap in spec["trap_diagnostics"]:
        if trap["trap_id"] == trap_id:
            return str(trap["feedback"])
    raise KeyError(f"trap_id '{trap_id}' not found in {node_id} spec.json")


def _all_spec_trap_ids(node_id: str) -> set[str]:
    return {str(t["trap_id"]) for t in load_node_spec(node_id)["trap_diagnostics"]}


def test_wave3a_nodes_graph_wiring_and_mastery_policies(caps_graph: ImmutableCAPSGraph) -> None:
    """Verify all 4 Wave 3A exponent nodes are wired into the graph with locked mastery rules."""
    expected_policies = {
        "gr9_exp_001": (MasteryPolicy("single_answer", 5, "hard_reset", 2), ("gr9_int_002",), {"gr9_int_002": 0.2}),
        "gr9_exp_002": (MasteryPolicy("single_answer", 5, "hard_reset", 2), ("gr9_int_002",), {"gr9_int_002": 0.3}),
        "gr9_exp_003": (MasteryPolicy("single_answer", 5, "hard_reset", 2), ("gr9_exp_002",), {"gr9_exp_002": 0.4}),
        "gr9_exp_004": (MasteryPolicy("guided_steps", 5, "hard_reset", 2), ("gr9_exp_003",), {"gr9_exp_003": 0.35}),
    }
    for nid, (policy, prereqs, fire_weights) in expected_policies.items():
        assert caps_graph.has_node(nid)
        assert caps_graph.has_blueprint_node(nid)
        assert caps_graph.get_prerequisites(nid) == prereqs
        assert caps_graph.get_fire_credit_weights(nid) == fire_weights
        lesson_md = caps_graph.get_lesson_markdown(nid)
        assert lesson_md is not None and "## Key Vocabulary" in lesson_md
        assert get_mastery_policy_for_node(nid) == policy


def test_gr9_exp_001_valid_variants_rejections_and_all_traps() -> None:
    """gr9_exp_001 (Scientific Notation): valid notation variants, false-positive rejections, and all 3 trap_ids."""
    node_id = "gr9_exp_001"
    tested_traps: set[str] = set()

    # 1. std_to_sci_large
    b_large = _find_bundle(node_id, "std_to_sci_large")
    p = b_large.seed_parameters
    d1, d2, exp_n, std_val = p["d1"], p["d2"], p["exp_n"], p["std_val"]
    for valid in (
        f"{d1},{d2} * 10^{exp_n}",
        f"{d1},{d2} x 10^{exp_n}",
        f"{d1},{d2} × 10^{exp_n}",
        rf"{d1}{{,}}{d2} \times 10^{{{exp_n}}}",
    ):
        res = _grade_bundle(b_large, valid)
        assert res.is_correct, f"Expected valid sci notation {valid!r} to pass: {res.detail_message}"
    # Strict SA CAPS decimal comma: Anglo decimal point must trigger FORMAT_INTERCEPT
    for dot_bad in (f"{d1}.{d2} * 10^{exp_n}", f"{d1}.{d2} x 10^{exp_n}"):
        dot_res = _grade_bundle(b_large, dot_bad)
        assert not dot_res.is_correct and dot_res.reason == "FORMAT_INTERCEPT"
    # Canonical never triggers any trap
    assert (
        evaluate_trap_diagnostics(
            b_large.trap_diagnostics_spec,
            task_id=b_large.task_id,
            raw_input=b_large.canonical_expr_strings[0],
            seed_parameters=p,
            strict=True,
        )
        is None
    )
    # False-positive rejections: ordinary integer, mantissa >= 10, mantissa < 1
    for invalid in (
        str(std_val),
        f"{d1}{d2} * 10^{exp_n - 1}",
        f"0,{d1}{d2} * 10^{exp_n + 1}",
    ):
        res = _grade_bundle(b_large, invalid)
        assert not res.is_correct, f"Expected false positive {invalid!r} to be rejected"
        assert res.reason == "FORM_MISMATCH"
    # Trap: mantissa_outside_one_to_ten (both >= 10 and < 1)
    for bad_mant in (f"{d1}{d2} * 10^{exp_n - 1}", f"0,{d1}{d2} * 10^{exp_n + 1}"):
        fb = evaluate_trap_diagnostics(
            b_large.trap_diagnostics_spec,
            task_id=b_large.task_id,
            raw_input=bad_mant,
            seed_parameters=p,
            strict=True,
        )
        assert fb == _expected_trap_feedback(node_id, "mantissa_outside_one_to_ten")
    tested_traps.add("mantissa_outside_one_to_ten")
    # Trap: off_by_one_comma_shift (large)
    fb_off = evaluate_trap_diagnostics(
        b_large.trap_diagnostics_spec,
        task_id=b_large.task_id,
        raw_input=f"{d1},{d2} * 10^{exp_n - 1}",
        seed_parameters=p,
        strict=True,
    )
    assert fb_off == _expected_trap_feedback(node_id, "off_by_one_comma_shift")
    tested_traps.add("off_by_one_comma_shift")

    # 2. sci_to_std_large
    b_std_lg = _find_bundle(node_id, "sci_to_std_large")
    pl = b_std_lg.seed_parameters
    spaced = f"{pl['std_val']:,}".replace(",", " ")
    for valid in (str(pl["std_val"]), spaced):
        assert _grade_bundle(b_std_lg, valid).is_correct
    # Reject scientific notation echo when standard notation is asked
    sci_echo = _grade_bundle(b_std_lg, f"{pl['d1']},{pl['d2']} * 10^{pl['exp_n']}")
    assert not sci_echo.is_correct and sci_echo.reason == "FORM_MISMATCH"

    # 3. std_to_sci_small_decimal
    b_small = _find_bundle(node_id, "std_to_sci_small_decimal")
    ps = b_small.seed_parameters
    sd1, sd2, neg_n = ps["d1"], ps["d2"], ps["neg_n"]
    for valid in (
        f"{sd1},{sd2} * 10^(-{neg_n})",
        f"{sd1},{sd2} x 10^-{neg_n}",
        rf"{sd1}{{,}}{sd2} \times 10^{{-{neg_n}}}",
        f"{sd1},{sd2} × 10^(-{neg_n})",
    ):
        assert _grade_bundle(b_small, valid).is_correct
    dot_sm = _grade_bundle(b_small, f"{sd1}.{sd2} x 10^-{neg_n}")
    assert not dot_sm.is_correct and dot_sm.reason == "FORMAT_INTERCEPT"
    # Reject standard decimal echo and unnormalized mantissa
    assert not _grade_bundle(b_small, ps["std_sa"]).is_correct
    assert not _grade_bundle(b_small, f"{sd1}{sd2} * 10^(-{neg_n + 1})").is_correct
    # Trap: wrong_exponent_sign_for_small_decimal
    pos_wrong = f"{sd1},{sd2} * 10^{neg_n}"
    assert not _grade_bundle(b_small, pos_wrong).is_correct
    fb_sign = evaluate_trap_diagnostics(
        b_small.trap_diagnostics_spec,
        task_id=b_small.task_id,
        raw_input=pos_wrong,
        seed_parameters=ps,
        strict=True,
    )
    assert fb_sign == _expected_trap_feedback(node_id, "wrong_exponent_sign_for_small_decimal")
    tested_traps.add("wrong_exponent_sign_for_small_decimal")
    # Trap: off_by_one_comma_shift (small decimal)
    fb_off_sm = evaluate_trap_diagnostics(
        b_small.trap_diagnostics_spec,
        task_id=b_small.task_id,
        raw_input=f"{sd1},{sd2} * 10^(-{neg_n - 1})",
        seed_parameters=ps,
        strict=True,
    )
    assert fb_off_sm == _expected_trap_feedback(node_id, "off_by_one_comma_shift")

    # 4. sci_to_std_small_decimal (uses numeric_rounded scalar grader)
    b_std_sm = _find_bundle(node_id, "sci_to_std_small_decimal")
    psm = b_std_sm.seed_parameters
    for valid in (psm["std_sa"], psm["std_latex"]):
        assert _grade_bundle(b_std_sm, valid).is_correct
    dot_std_sm = _grade_bundle(b_std_sm, psm["std_sa"].replace(",", "."))
    assert not dot_std_sm.is_correct and dot_std_sm.reason == "FORMAT_INTERCEPT"
    assert "decimal comma" in (dot_std_sm.detail_message or "").lower()
    assert not _grade_bundle(b_std_sm, f"{psm['d1']},{psm['d2']} * 10^(-{psm['neg_n']})").is_correct

    # 5. std_to_sci_three_sig_figs_or_zero_exp
    b_3sf = _find_bundle(node_id, "std_to_sci_three_sig_figs_or_zero_exp")
    p3 = b_3sf.seed_parameters
    assert _grade_bundle(b_3sf, f"{p3['d1']},{p3['d2']}{p3['d3']} x 10^{p3['exp_n']}").is_correct
    dot_3sf = _grade_bundle(b_3sf, f"{p3['d1']}.{p3['d2']}{p3['d3']} x 10^{p3['exp_n']}")
    assert not dot_3sf.is_correct and dot_3sf.reason == "FORMAT_INTERCEPT"
    assert not _grade_bundle(b_3sf, f"{p3['d1']}{p3['d2']},{p3['d3']} * 10^{p3['exp_n'] - 1}").is_correct
    assert not _grade_bundle(b_3sf, str(p3["std_val"])).is_correct

    # 6. sci_fix_invalid_mantissa (both tens_mantissa and zero_point_mantissa)
    for bad_form in ("tens_mantissa", "zero_point_mantissa"):
        b_fix = _find_bundle(
            node_id,
            "sci_fix_invalid_mantissa",
            predicate=lambda b, bf=bad_form: b.seed_parameters.get("bad_form") == bf,
        )
        pf = b_fix.seed_parameters
        assert _grade_bundle(b_fix, f"{pf['d1']},{pf['d2']} * 10^{pf['exp_n']}").is_correct
        # Prompt echo must be rejected and trigger mantissa_outside_one_to_ten
        echo = (
            f"{pf['d1']}{pf['d2']} * 10^{pf['exp_n'] - 1}"
            if bad_form == "tens_mantissa"
            else f"0,{pf['d1']}{pf['d2']} * 10^{pf['exp_n'] + 1}"
        )
        echo_res = _grade_bundle(b_fix, echo)
        assert not echo_res.is_correct and echo_res.reason == "FORM_MISMATCH"
        assert (
            evaluate_trap_diagnostics(
                b_fix.trap_diagnostics_spec,
                task_id=b_fix.task_id,
                raw_input=echo,
                seed_parameters=pf,
                strict=True,
            )
            == _expected_trap_feedback(node_id, "mantissa_outside_one_to_ten")
        )

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_exp_002_valid_variants_rejections_and_all_traps() -> None:
    """gr9_exp_002 (Laws of Exponents): valid variants, false-positive rejections, and all 3 trap_ids."""
    node_id = "gr9_exp_002"
    tested_traps: set[str] = set()

    # 1. law_product_numeric_base
    b_num = _find_bundle(node_id, "law_product_numeric_base")
    pn = b_num.seed_parameters
    base, m, n, sum_exp = pn["base"], pn["m"], pn["n"], pn["sum_exp"]
    for valid in (f"{base}^{sum_exp}", f"{base}^{{{sum_exp}}}"):
        assert _grade_bundle(b_num, valid).is_correct
    # Reject fully evaluated integer and unsimplified product echo
    eval_res = _grade_bundle(b_num, str(base**sum_exp))
    assert not eval_res.is_correct and eval_res.reason == "FORM_MISMATCH"
    echo_res = _grade_bundle(b_num, f"{base}^{m} * {base}^{n}")
    assert not echo_res.is_correct and echo_res.reason == "FORM_MISMATCH"
    # Trap: multiplied_identical_bases
    mul_base_input = f"{base * base}^{sum_exp}"
    assert not _grade_bundle(b_num, mul_base_input).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_num.trap_diagnostics_spec,
            task_id=b_num.task_id,
            raw_input=mul_base_input,
            seed_parameters=pn,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "multiplied_identical_bases")
    )
    tested_traps.add("multiplied_identical_bases")

    # 2. law_product_algebraic_coeff
    b_alg = _find_bundle(node_id, "law_product_algebraic_coeff")
    pa = b_alg.seed_parameters
    v = pa["var"]
    for valid in (
        f"{pa['prod_c']}*{v}^{pa['sum_exp']}",
        f"{pa['prod_c']}{v}^{pa['sum_exp']}",
        f"{pa['prod_c']}{v}^{{{pa['sum_exp']}}}",
    ):
        assert _grade_bundle(b_alg, valid).is_correct
    # Reject unsimplified product echo
    assert not _grade_bundle(b_alg, f"({pa['c1']}{v}^{pa['m']})({pa['c2']}{v}^{pa['n']})").is_correct

    # 3. law_quotient_algebraic_fraction
    b_quot = _find_bundle(node_id, "law_quotient_algebraic_fraction")
    pq = b_quot.seed_parameters
    k, da, db = pq["k"], pq["diff_a"], pq["diff_b"]
    a_part = "a" if da == 1 else f"a^{da}"
    a_tex = "a" if da == 1 else f"a^{{{da}}}"
    for valid in (
        f"({k}*{a_part})/(b^{db})",
        rf"\dfrac{{{k}{a_tex}}}{{b^{{{db}}}}}",
        f"{k}{a_part}/b^{db}",
    ):
        assert _grade_bundle(b_quot, valid).is_correct
    # Reject negative exponent form
    neg_form = _grade_bundle(b_quot, f"{k}*{a_part}*b^(-{db})")
    assert not neg_form.is_correct and neg_form.reason == "FORM_MISMATCH"

    # 4. law_power_of_product
    b_pow = _find_bundle(node_id, "law_power_of_product")
    pp = b_pow.seed_parameters
    c, pm_m, pm_n, p_exp = pp["c"], pp["m"], pp["n"], pp["p"]
    c_pow, pm, pn_v = pp["c_pow"], pp["pm"], pp["pn"]
    for valid in (
        f"{c_pow}*x^{pm}*y^{pn_v}",
        f"{c_pow}x^{{{pm}}}y^{{{pn_v}}}",
        f"{c_pow}*y^{pn_v}*x^{pm}",
    ):
        assert _grade_bundle(b_pow, valid).is_correct
    # Reject unsimplified prompt echo
    assert not _grade_bundle(b_pow, f"({c}*x^{pm_m}*y^{pm_n})^{p_exp}").is_correct
    # Trap: added_exponents_on_power_of_power (power_of_product branch)
    added_exp_in = f"{c_pow}*x^{pm_m + p_exp}*y^{pm_n + p_exp}"
    assert not _grade_bundle(b_pow, added_exp_in).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_pow.trap_diagnostics_spec,
            task_id=b_pow.task_id,
            raw_input=added_exp_in,
            seed_parameters=pp,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "added_exponents_on_power_of_power")
    )
    tested_traps.add("added_exponents_on_power_of_power")

    # 5. law_zero_exponent_coeff_trap (both bracketed and unbracketed)
    b_zero_nb = _find_bundle(
        node_id,
        "law_zero_exponent_coeff_trap",
        predicate=lambda b: b.seed_parameters.get("has_outer_brackets") is False,
    )
    pz = b_zero_nb.seed_parameters
    assert _grade_bundle(b_zero_nb, str(pz["c"])).is_correct
    assert not _grade_bundle(b_zero_nb, f"{pz['c']}*{pz['var']}^0").is_correct
    # Trap: applied_zero_exponent_to_coefficient
    assert not _grade_bundle(b_zero_nb, "1").is_correct
    assert (
        evaluate_trap_diagnostics(
            b_zero_nb.trap_diagnostics_spec,
            task_id=b_zero_nb.task_id,
            raw_input="1",
            seed_parameters=pz,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "applied_zero_exponent_to_coefficient")
    )
    tested_traps.add("applied_zero_exponent_to_coefficient")

    b_zero_wb = _find_bundle(
        node_id,
        "law_zero_exponent_coeff_trap",
        predicate=lambda b: b.seed_parameters.get("has_outer_brackets") is True,
    )
    assert _grade_bundle(b_zero_wb, "1").is_correct
    assert not _grade_bundle(b_zero_wb, f"({b_zero_wb.seed_parameters['c']}*{b_zero_wb.seed_parameters['var']})^0").is_correct
    # Canonical '1' when bracketed must NOT trigger applied_zero_exponent_to_coefficient
    assert (
        evaluate_trap_diagnostics(
            b_zero_wb.trap_diagnostics_spec,
            task_id=b_zero_wb.task_id,
            raw_input="1",
            seed_parameters=b_zero_wb.seed_parameters,
            strict=True,
        )
        is None
    )

    # 6. law_power_of_power_div_bodmas
    b_div = _find_bundle(node_id, "law_power_of_power_div_bodmas")
    pd = b_div.seed_parameters
    for valid in (
        f"m^{pd['res_a']}*n^{pd['res_b']}",
        f"n^{{{pd['res_b']}}}m^{{{pd['res_a']}}}",
    ):
        assert _grade_bundle(b_div, valid).is_correct
    # Reject unsimplified division echo
    assert not _grade_bundle(
        b_div,
        f"(m^{pd['a1']}*n^{pd['b1']})^{pd['p1']}/(m^{pd['a2']}*n^{pd['b2']})^{pd['p2']}",
    ).is_correct
    # Trap: added_exponents_on_power_of_power (second branch)
    trap_a = (pd["a1"] + pd["p1"]) - (pd["a2"] + pd["p2"])
    trap_b = (pd["b1"] + pd["p1"]) - (pd["b2"] + pd["p2"])
    assert (
        evaluate_trap_diagnostics(
            b_div.trap_diagnostics_spec,
            task_id=b_div.task_id,
            raw_input=f"m^{trap_a}*n^{trap_b}",
            seed_parameters=pd,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "added_exponents_on_power_of_power")
    )

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_exp_003_valid_variants_rejections_and_all_traps() -> None:
    """gr9_exp_003 (Negative Exponents & Roots of Powers): valid variants, rejections, and all 2 trap_ids."""
    node_id = "gr9_exp_003"
    tested_traps: set[str] = set()

    # 1a. neg_exp_coeff_and_reciprocal (in_denom=False: c * var^-n -> c / var^n)
    b_num = _find_bundle(
        node_id,
        "neg_exp_coeff_and_reciprocal",
        predicate=lambda b: b.seed_parameters.get("in_denom") is False,
    )
    pn = b_num.seed_parameters
    c, n, var = pn["c"], pn["n"], pn["var"]
    for valid in (f"{c}/({var}^{n})", f"{c}/{var}^{n}", rf"\dfrac{{{c}}}{{{var}^{{{n}}}}}"):
        assert _grade_bundle(b_num, valid).is_correct
    # Reject retained negative exponent
    neg_echo = _grade_bundle(b_num, f"{c}*{var}^(-{n})")
    assert not neg_echo.is_correct and neg_echo.reason == "FORM_MISMATCH"
    # Trap: moved_coefficient_with_negative_exponent (first branch)
    moved_c = f"1/({c}*{var}^{n})"
    assert not _grade_bundle(b_num, moved_c).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_num.trap_diagnostics_spec,
            task_id=b_num.task_id,
            raw_input=moved_c,
            seed_parameters=pn,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "moved_coefficient_with_negative_exponent")
    )
    tested_traps.add("moved_coefficient_with_negative_exponent")

    # 1b. neg_exp_coeff_and_reciprocal (in_denom=True: c / var^-n -> c * var^n)
    b_den = _find_bundle(
        node_id,
        "neg_exp_coeff_and_reciprocal",
        predicate=lambda b: b.seed_parameters.get("in_denom") is True,
    )
    pd = b_den.seed_parameters
    for valid in (f"{pd['c']}*{pd['var']}^{pd['n']}", f"{pd['c']}{pd['var']}^{{{pd['n']}}}"):
        assert _grade_bundle(b_den, valid).is_correct
    assert not _grade_bundle(b_den, f"{pd['c']}/({pd['var']}^(-{pd['n']}))").is_correct

    # 2. neg_exp_fraction_flip
    b_flip = _find_bundle(node_id, "neg_exp_fraction_flip")
    pf = b_flip.seed_parameters
    for valid in (f"{pf['top_pow']}/{pf['bot_pow']}", rf"\dfrac{{{pf['top_pow']}}}{{{pf['bot_pow']}}}"):
        assert _grade_bundle(b_flip, valid).is_correct
    assert not _grade_bundle(b_flip, f"({pf['num']}/{pf['den']})^(-{pf['n']})").is_correct
    assert not _grade_bundle(b_flip, f"{pf['bot_pow']}/{pf['top_pow']}").is_correct

    # 3. neg_exp_product_simplify
    b_prod = _find_bundle(node_id, "neg_exp_product_simplify")
    pp = b_prod.seed_parameters
    pc, ea, pb = pp["prod_c"], pp["exp_a"], pp["pos_b"]
    a_asc = "a" if ea == 1 else f"a^{ea}"
    b_asc = "b" if pb == 1 else f"b^{pb}"
    for valid in (f"({pc}*{a_asc})/({b_asc})", rf"\dfrac{{{pc}{a_asc}}}{{{b_asc}}}"):
        assert _grade_bundle(b_prod, valid).is_correct
    # Reject retained negative exponent
    assert not _grade_bundle(b_prod, f"{pc}*{a_asc}*b^(-{pb})").is_correct
    # Trap: moved_coefficient_with_negative_exponent (second branch)
    moved_prod = f"({a_asc})/({pc}*{b_asc})"
    assert not _grade_bundle(b_prod, moved_prod).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_prod.trap_diagnostics_spec,
            task_id=b_prod.task_id,
            raw_input=moved_prod,
            seed_parameters=pp,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "moved_coefficient_with_negative_exponent")
    )

    # 4. root_of_algebraic_powers (both sqrt and cbrt)
    for idx in (2, 3):
        b_root = _find_bundle(
            node_id,
            "root_of_algebraic_powers",
            predicate=lambda b, i=idx: b.seed_parameters.get("idx") == i,
        )
        pr = b_root.seed_parameters
        for valid in (
            f"{pr['coeff_root']}*x^{pr['k1']}*y^{pr['k2']}",
            f"{pr['coeff_root']}x^{{{pr['k1']}}}y^{{{pr['k2']}}}",
        ):
            assert _grade_bundle(b_root, valid).is_correct
        if idx == 2:
            assert not _grade_bundle(b_root, f"sqrt({pr['coeff_rad']}*x^{pr['m1']}*y^{pr['m2']})").is_correct

    # 5. neg_exp_quotient_sign_trap
    b_qs = _find_bundle(node_id, "neg_exp_quotient_sign_trap")
    pqs = b_qs.seed_parameters
    for valid in (
        f"({pqs['k']}*y^{pqs['exp_y']})/(x^{pqs['pos_x']})",
        rf"\dfrac{{{pqs['k']}y^{{{pqs['exp_y']}}}}}{{x^{{{pqs['pos_x']}}}}}",
    ):
        assert _grade_bundle(b_qs, valid).is_correct
    assert not _grade_bundle(b_qs, f"{pqs['k']}*x^(-{pqs['pos_x']})*y^{pqs['exp_y']}").is_correct

    # 6. sqrt_square_exponent_trap
    b_sq = _find_bundle(node_id, "sqrt_square_exponent_trap")
    psq = b_sq.seed_parameters
    v_sq = psq["var"]
    for valid in (
        f"{psq['c_root']}*{v_sq}^{psq['half_exp']}",
        f"{psq['c_root']}{v_sq}^{{{psq['half_exp']}}}",
    ):
        assert _grade_bundle(b_sq, valid).is_correct
    assert not _grade_bundle(b_sq, f"sqrt({psq['c_sq']}*{v_sq}^{psq['k_sq_exp']})").is_correct
    # Trap: took_sqrt_of_exponent_instead_of_dividing
    wrong_sqrt_exp = math.isqrt(psq["k_sq_exp"])
    trap_input = f"{psq['c_root']}*{v_sq}^{wrong_sqrt_exp}"
    assert not _grade_bundle(b_sq, trap_input).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_sq.trap_diagnostics_spec,
            task_id=b_sq.task_id,
            raw_input=trap_input,
            seed_parameters=psq,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "took_sqrt_of_exponent_instead_of_dividing")
    )
    tested_traps.add("took_sqrt_of_exponent_instead_of_dividing")
    # Canonical never triggers trap
    assert (
        evaluate_trap_diagnostics(
            b_sq.trap_diagnostics_spec,
            task_id=b_sq.task_id,
            raw_input=b_sq.canonical_expr_strings[0],
            seed_parameters=psq,
            strict=True,
        )
        is None
    )

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_exp_004_valid_variants_rejections_and_all_traps() -> None:
    """gr9_exp_004 (Solving Exponential Equations): dynamic 2/3/4-step multi-line grading, rejections, and all 2 trap_ids."""
    node_id = "gr9_exp_004"
    tested_traps: set[str] = set()

    # 1a. exp_eq_basic_or_linear_exponent (shift == 0 -> strictly 2 steps; never duplicate x = ...)
    b_bare = _find_bundle(
        node_id,
        "exp_eq_basic_or_linear_exponent",
        predicate=lambda b: b.seed_parameters.get("shift") == 0,
    )
    assert b_bare.expected_arity == 2
    assert len(b_bare.canonical_expr_strings) == 2
    pb0 = b_bare.seed_parameters
    b0, e0, rhs0, x0 = pb0["base"], pb0["exp_rhs"], pb0["rhs"], pb0["x_val"]
    for valid in (
        "\n".join([f"{b0}^x = {b0}^{e0}", f"x = {x0}"]),
        "\n".join([f"{b0}^x = {b0}^{e0}", str(x0)]),
        "; ".join([f"{b0}^{e0} = {b0}^x", f"{x0} = x"]),
    ):
        res = _grade_bundle(b_bare, valid)
        assert res.is_correct, f"Expected 2-step bare equation {valid!r} to pass: {res.detail_message}"
    # Must NOT require or accept duplicating x = val into a 3rd line
    assert not _grade_bundle(b_bare, "\n".join([f"{b0}^x = {b0}^{e0}", f"x = {x0}", f"x = {x0}"])).is_correct
    # Reject final answer only (1 line) and un-rewritten RHS prompt echo
    assert not _grade_bundle(b_bare, f"x = {x0}").is_correct
    assert not _grade_bundle(b_bare, "\n".join([f"{b0}^x = {rhs0}", f"x = {x0}"])).is_correct

    # 1b. exp_eq_basic_or_linear_exponent (shift != 0 -> strictly 3 steps)
    b_lin = _find_bundle(
        node_id,
        "exp_eq_basic_or_linear_exponent",
        predicate=lambda b: b.seed_parameters.get("shift", 0) != 0,
    )
    assert b_lin.expected_arity == 3
    assert len(b_lin.canonical_expr_strings) == 3
    pl = b_lin.seed_parameters
    base, lhs_exp, exp_rhs, rhs, x_val = pl["base"], pl["lhs_exp"], pl["exp_rhs"], pl["rhs"], pl["x_val"]
    steps_bare = [f"{base}^({lhs_exp}) = {base}^{exp_rhs}", f"{lhs_exp} = {exp_rhs}", str(x_val)]
    steps_eq = [f"{base}^({lhs_exp}) = {base}^{exp_rhs}", f"{lhs_exp} = {exp_rhs}", f"x = {x_val}"]
    steps_swapped = [f"{base}^{exp_rhs} = {base}^({lhs_exp})", f"{exp_rhs} = {lhs_exp}", f"{x_val} = x"]
    for valid in (
        "\n".join(steps_bare),
        "; ".join(steps_eq),
        json.dumps(steps_swapped),
    ):
        res = _grade_bundle(b_lin, valid)
        assert res.is_correct, f"Expected valid 3-step linear equation {valid!r} to pass: {res.detail_message}"
    # Reject final answer only (missing intermediate working steps) and 2-step skipped middle line
    assert not _grade_bundle(b_lin, f"x = {x_val}").is_correct
    assert not _grade_bundle(b_lin, "\n".join([steps_bare[0], f"x = {x_val}"])).is_correct
    # Reject un-rewritten RHS on step 1 (prompt echo: base^(lhs_exp) = rhs)
    assert not _grade_bundle(b_lin, "\n".join([f"{base}^({lhs_exp}) = {rhs}", f"{lhs_exp} = {exp_rhs}", str(x_val)])).is_correct
    # Reject wrong final value
    assert not _grade_bundle(b_lin, "\n".join([steps_bare[0], steps_bare[1], str(x_val + 1)])).is_correct

    # 2. exp_eq_fraction_negative_exponent (accepts both 2-step and WE2a 3-step progressions)
    b_frac = _find_bundle(node_id, "exp_eq_fraction_negative_exponent")
    assert b_frac.expected_arity == 2
    assert len(b_frac.canonical_expr_strings) == 2
    pf = b_frac.seed_parameters
    fb_base, k, neg_k, rhs_den = pf["base"], pf["k"], pf["neg_k"], pf["rhs_den"]
    for valid_frac_steps in (
        [f"{fb_base}^x = {fb_base}^(-{k})", f"x = {neg_k}"],
        [f"{fb_base}^x = {fb_base}^-{k}", f"x = {neg_k}"],
        [f"{fb_base}^x = {fb_base}^{{{neg_k}}}", str(neg_k)],
    ):
        res = _grade_bundle(b_frac, "\n".join(valid_frac_steps))
        assert res.is_correct, f"Expected 2-step fraction equation {valid_frac_steps!r} to pass: {res.detail_message}"
    # Reject un-rewritten fraction (1/rhs_den) or positive-denominator fraction (1/base^k) without negative exponent
    assert not _grade_bundle(
        b_frac,
        "\n".join([f"{fb_base}^x = 1/{rhs_den}", f"x = {neg_k}"]),
    ).is_correct
    assert not _grade_bundle(
        b_frac,
        "\n".join([f"{fb_base}^x = 1/{fb_base}^{k}", f"x = {neg_k}"]),
    ).is_correct
    # Reject duplicating final line into 3 lines
    assert not _grade_bundle(
        b_frac,
        "\n".join([f"{fb_base}^x = {fb_base}^(-{k})", f"x = {neg_k}", f"x = {neg_k}"]),
    ).is_correct
    # Trap: forgot_negative_exponent_on_fraction
    wrong_pos_steps = "\n".join([f"{fb_base}^x = {fb_base}^{k}", f"x = {k}"])
    assert not _grade_bundle(b_frac, wrong_pos_steps).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_frac.trap_diagnostics_spec,
            task_id=b_frac.task_id,
            raw_input=wrong_pos_steps,
            seed_parameters=pf,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "forgot_negative_exponent_on_fraction")
    )
    tested_traps.add("forgot_negative_exponent_on_fraction")

    # 3a. exp_eq_with_coefficient (shift == 0 -> strictly 3 steps)
    b_coeff = _find_bundle(
        node_id,
        "exp_eq_with_coefficient",
        predicate=lambda b: b.seed_parameters.get("shift") == 0,
    )
    assert b_coeff.expected_arity == 3
    pc = b_coeff.seed_parameters
    coeff, cb, clhs, cexp, cpow, crhs, cx = (
        pc["coeff"],
        pc["base"],
        pc["lhs_exp"],
        pc["exp_rhs"],
        pc["pow_val"],
        pc["rhs"],
        pc["x_val"],
    )
    valid_coeff_steps = [
        f"{cb}^x = {cpow}",
        f"{cb}^x = {cb}^{cexp}",
        f"x = {cx}",
    ]
    assert _grade_bundle(b_coeff, "\n".join(valid_coeff_steps)).is_correct
    # Trap: multiplied_coefficient_into_base
    bad_mul_steps = "\n".join([f"{coeff * cb}^({clhs}) = {crhs}", valid_coeff_steps[1], valid_coeff_steps[2]])
    assert not _grade_bundle(b_coeff, bad_mul_steps).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_coeff.trap_diagnostics_spec,
            task_id=b_coeff.task_id,
            raw_input=bad_mul_steps,
            seed_parameters=pc,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "multiplied_coefficient_into_base")
    )
    tested_traps.add("multiplied_coefficient_into_base")

    # 3b. exp_eq_with_coefficient (shift != 0 -> strictly 4 steps)
    b_coeff_shift = _find_bundle(
        node_id,
        "exp_eq_with_coefficient",
        predicate=lambda b: b.seed_parameters.get("shift", 0) != 0,
    )
    assert b_coeff_shift.expected_arity == 4
    pcs = b_coeff_shift.seed_parameters
    valid_coeff_shift_steps = [
        f"{pcs['base']}^({pcs['lhs_exp']}) = {pcs['pow_val']}",
        f"{pcs['base']}^({pcs['lhs_exp']}) = {pcs['base']}^{pcs['exp_rhs']}",
        f"{pcs['lhs_exp']} = {pcs['exp_rhs']}",
        f"x = {pcs['x_val']}",
    ]
    assert _grade_bundle(b_coeff_shift, "\n".join(valid_coeff_shift_steps)).is_correct
    # Reject skipping the linear exponent-equating step
    assert not _grade_bundle(
        b_coeff_shift,
        "\n".join([valid_coeff_shift_steps[0], valid_coeff_shift_steps[1], valid_coeff_shift_steps[3]]),
    ).is_correct

    # 4. exp_eq_change_both_bases (4 steps)
    b_both = _find_bundle(node_id, "exp_eq_change_both_bases")
    assert b_both.expected_arity == 4
    pb = b_both.seed_parameters
    p_prime, b_lhs_exp, expanded_exp, b_rhs_exp, num = (
        pb["p"],
        pb["lhs_exp"],
        pb["expanded_exp"],
        pb["rhs_exp"],
        pb["num"],
    )
    dec_val = num / 2
    dec_dot = f"{dec_val:.1f}"
    dec_comma = dec_dot.replace(".", ",")
    step1 = f"({p_prime}^2)^({b_lhs_exp}) = {p_prime}^{b_rhs_exp}"
    step2 = f"{p_prime}^({expanded_exp}) = {p_prime}^{b_rhs_exp}"
    step3 = f"{expanded_exp} = {b_rhs_exp}"
    for final_variant in (f"{num}/2", f"x = {num}/2", rf"x = \dfrac{{{num}}}{{2}}", f"x = {dec_comma}", dec_comma):
        res = _grade_bundle(b_both, "\n".join([step1, step2, step3, final_variant]))
        assert res.is_correct, f"Expected valid final variant {final_variant!r} to pass: {res.detail_message}"
    dot_final = _grade_bundle(b_both, "\n".join([step1, step2, step3, dec_dot]))
    assert not dot_final.is_correct and dot_final.reason == "FORMAT_INTERCEPT"
    # Reject repeating unexpanded nested power on step 2
    assert not _grade_bundle(b_both, "\n".join([step1, step1, step3, f"{num}/2"])).is_correct
    # Canonical never triggers any trap
    assert (
        evaluate_trap_diagnostics(
            b_both.trap_diagnostics_spec,
            task_id=b_both.task_id,
            raw_input="\n".join(b_both.canonical_expr_strings),
            seed_parameters=pb,
            strict=True,
        )
        is None
    )

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_exp_004_fraction_negative_exponent_3step_and_2step_regression() -> None:
    """Regression test for gr9_exp_004 KP=2 seeds 1, 15, 29: both 2-step and WE2a 3-step pass while traps/skips fail."""
    node = SimpleNamespace(id="gr9_exp_004")
    expected_trap = _expected_trap_feedback("gr9_exp_004", "forgot_negative_exponent_on_fraction")

    for seed in (1, 15, 29):
        bundle = generate_problem_for_node(node, cognitive_level=2, seed=seed, is_placement_mc=False)
        assert bundle.task_id == "exp_eq_fraction_negative_exponent"
        pf = bundle.seed_parameters
        base, k, neg_k, rhs_den = pf["base"], pf["k"], pf["neg_k"], pf["rhs_den"]

        # Valid 2-step progressions
        for two_step in (
            [f"{base}^x = {base}^(-{k})", f"x = {neg_k}"],
            [f"{base}^x = {base}^(-{k})", str(neg_k)],
            [f"{base}^x = {base}^-{k}", f"x = {neg_k}"],
        ):
            res = _grade_bundle(bundle, "\n".join(two_step))
            assert res.is_correct, f"seed={seed} 2-step {two_step!r} failed: {res.detail_message}"

        # Valid 3-step progressions (as taught in lesson.md WE2a)
        for three_step in (
            [f"{base}^x = 1/{base}^{k}", f"{base}^x = {base}^(-{k})", f"x = {neg_k}"],
            [f"{base}^x = 1/({base}^{k})", f"{base}^x = {base}^(-{k})", str(neg_k)],
            [rf"{base}^x = \frac{{1}}{{{base}^{{{k}}}}}", f"{base}^x = {base}^{{{neg_k}}}", f"x = {neg_k}"],
            [f"1/{base}^{k} = {base}^x", f"{base}^(-{k}) = {base}^x", f"{neg_k} = x"],
        ):
            res = _grade_bundle(bundle, "\n".join(three_step))
            assert res.is_correct, f"seed={seed} 3-step {three_step!r} failed: {res.detail_message}"

        # Invalid / skipped steps MUST fail
        for invalid in (
            [str(neg_k)],
            [f"x = {neg_k}"],
            [f"{base}^x = 1/{base}^{k}", f"x = {neg_k}"],
            [f"{base}^x = 1/{rhs_den}", f"{base}^x = {base}^(-{k})", f"x = {neg_k}"],
            [f"{base}^x = {base}^(-{k})", f"x = {neg_k}", f"x = {neg_k}"],
            [f"{base}^x = 1/{base}^{k}", f"{base}^x = 1/{base}^{k}", f"x = {neg_k}"],
            [f"{base}^x = 1/{rhs_den}", f"{base}^x = 1/{base}^{k}", f"{base}^x = {base}^(-{k})", f"x = {neg_k}"],
        ):
            res = _grade_bundle(bundle, "\n".join(invalid))
            assert not res.is_correct, f"seed={seed} invalid input {invalid!r} unexpectedly passed"

        # Trap inputs (positive exponent instead of negative) MUST fail AND trigger diagnostic
        for trap_lines in (
            [f"{base}^x = {base}^{k}", f"x = {k}"],
            [f"{base}^x = 1/{base}^{k}", f"{base}^x = {base}^{k}", f"x = {k}"],
        ):
            raw_trap = "\n".join(trap_lines)
            assert not _grade_bundle(bundle, raw_trap).is_correct
            fb = evaluate_trap_diagnostics(
                bundle.trap_diagnostics_spec,
                task_id=bundle.task_id,
                raw_input=raw_trap,
                seed_parameters=pf,
                strict=True,
            )
            assert fb == expected_trap

    # Wrong composite base in denominator (e.g. 2^x = 1/4^2 instead of 2^x = 1/2^4) must fail
    wrong_base_res = grade_submission(
        raw_input="\n".join(["2^x = 1/4^2", "2^x = 2^(-4)", "x = -4"]),
        target_answers=["2^x = 2^(-4)", "-4"],
        grading_mode="symbolic_exact",
        ui_input_type="multi_line_steps",
        task_id="exp_eq_fraction_negative_exponent",
        seed_parameters={"base": 2, "k": 4, "rhs_den": 16, "neg_k": -4},
    )
    assert not wrong_base_res.is_correct


@pytest.mark.asyncio
async def test_wave3a_live_practice_submit_and_trap_feedback(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify live /v1/practice/next + /v1/practice/submit across all 4 Wave 3A nodes."""
    learner_id = uuid.uuid4()
    db_session.add(Profile(id=learner_id, display_name="Kabelo", enrolled_grade=9, total_xp=0))
    for nid in ("gr9_exp_001", "gr9_exp_002", "gr9_exp_003", "gr9_exp_004"):
        db_session.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
            )
        )
    await db_session.commit()

    async def _submit(pid: uuid.UUID, raw_input: str) -> dict:
        resp = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": str(pid),
                "raw_input": raw_input,
                "response_time_ms": 2000,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert resp.status_code == 200
        return resp.json()

    # 1. gr9_exp_001: trigger mantissa_outside_one_to_ten then submit valid dot+x variant
    r1 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_exp_001", "cognitive_level": 1, "seed": 1},
    )
    assert r1.status_code == 200
    d1_resp = r1.json()
    assert d1_resp["task_id"] == "std_to_sci_large"
    pid1 = uuid.UUID(d1_resp["problem_instance_id"])
    sess1 = await db_session.get(ActiveProblemSession, pid1)
    assert sess1 is not None
    sp1 = sess1.seed_parameters

    trap1 = await _submit(pid1, f"{sp1['d1']}{sp1['d2']} * 10^{sp1['exp_n'] - 1}")
    assert trap1["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap1["trap_diagnostic_triggered"] is True
    assert trap1["feedback_sa_latex"] == _expected_trap_feedback("gr9_exp_001", "mantissa_outside_one_to_ten")

    # Strict SA decimal comma: dot variant triggers FORMAT_INTERCEPT; comma+x variant passes
    dot_intercept = await _submit(pid1, f"{sp1['d1']}.{sp1['d2']} x 10^{sp1['exp_n']}")
    assert dot_intercept["evaluation_status"] == EvaluationStatusEnum.FORMAT_INTERCEPT.value
    ok1 = await _submit(pid1, f"{sp1['d1']},{sp1['d2']} x 10^{sp1['exp_n']}")
    assert ok1["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 2. gr9_exp_002: trigger applied_zero_exponent_to_coefficient on KP=3 seed=1 (no_brackets)
    r2 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_exp_002", "cognitive_level": 3, "seed": 1},
    )
    assert r2.status_code == 200
    d2_resp = r2.json()
    assert d2_resp["task_id"] == "law_zero_exponent_coeff_trap"
    pid2 = uuid.UUID(d2_resp["problem_instance_id"])
    sess2 = await db_session.get(ActiveProblemSession, pid2)
    assert sess2 is not None and sess2.seed_parameters["has_outer_brackets"] is False

    trap2 = await _submit(pid2, "1")
    assert trap2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap2["feedback_sa_latex"] == _expected_trap_feedback("gr9_exp_002", "applied_zero_exponent_to_coefficient")

    # 3. gr9_exp_003: trigger took_sqrt_of_exponent_instead_of_dividing on KP=3 seed=2
    r3 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_exp_003", "cognitive_level": 3, "seed": 2},
    )
    assert r3.status_code == 200
    d3_resp = r3.json()
    assert d3_resp["task_id"] == "sqrt_square_exponent_trap"
    pid3 = uuid.UUID(d3_resp["problem_instance_id"])
    sess3 = await db_session.get(ActiveProblemSession, pid3)
    assert sess3 is not None
    sp3 = sess3.seed_parameters

    trap3 = await _submit(pid3, f"{sp3['c_root']}*{sp3['var']}^{math.isqrt(sp3['k_sq_exp'])}")
    assert trap3["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap3["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_exp_003", "took_sqrt_of_exponent_instead_of_dividing"
    )

    # 4. gr9_exp_004: trigger multiplied_coefficient_into_base on KP=2 seed=2 then submit valid multi-line steps
    r4 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_exp_004", "cognitive_level": 2, "seed": 2},
    )
    assert r4.status_code == 200
    d4_resp = r4.json()
    assert d4_resp["task_id"] == "exp_eq_with_coefficient"
    pid4 = uuid.UUID(d4_resp["problem_instance_id"])
    sess4 = await db_session.get(ActiveProblemSession, pid4)
    assert sess4 is not None
    sp4 = sess4.seed_parameters

    trap4 = await _submit(pid4, f"{sp4['coeff'] * sp4['base']}^({sp4['lhs_exp']}) = {sp4['rhs']}")
    assert trap4["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap4["feedback_sa_latex"] == _expected_trap_feedback("gr9_exp_004", "multiplied_coefficient_into_base")

    valid_lines = "\n".join(
        [
            f"{sp4['base']}^({sp4['lhs_exp']}) = {sp4['pow_val']}",
            f"{sp4['base']}^({sp4['lhs_exp']}) = {sp4['base']}^{sp4['exp_rhs']}",
            f"x = {sp4['x_val']}",
        ]
    )
    ok4 = await _submit(pid4, valid_lines)
    assert ok4["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 5. Inspector /answer returns exact 2-step vs 3-step lines on gr9_exp_004 and SA decimal commas on gr9_exp_001
    r_exp1_ans = await async_client.get(
        "/v1/practice/inspector/answer",
        params={"problem_instance_id": str(pid1)},
    )
    assert r_exp1_ans.status_code == 200
    exp1_ans = r_exp1_ans.json()
    assert "," in exp1_ans["raw_input"] and "." not in exp1_ans["raw_input"]

    r_bare = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_exp_004", "cognitive_level": 1, "seed": 1},
    )
    assert r_bare.status_code == 200
    d_bare = r_bare.json()
    assert d_bare["expected_arity"] == 2
    r_bare_ans = await async_client.get(
        "/v1/practice/inspector/answer",
        params={"problem_instance_id": d_bare["problem_instance_id"]},
    )
    assert r_bare_ans.status_code == 200
    bare_ans = r_bare_ans.json()
    assert len(bare_ans["canonical_answers"]) == 2
    assert len(bare_ans["raw_input"].splitlines()) == 2
    ok_bare = await _submit(uuid.UUID(d_bare["problem_instance_id"]), bare_ans["raw_input"])
    assert ok_bare["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    r_shift = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_exp_004", "cognitive_level": 1, "seed": 2},
    )
    assert r_shift.status_code == 200
    d_shift = r_shift.json()
    assert d_shift["expected_arity"] == 3
    r_shift_ans = await async_client.get(
        "/v1/practice/inspector/answer",
        params={"problem_instance_id": d_shift["problem_instance_id"]},
    )
    assert r_shift_ans.status_code == 200
    shift_ans = r_shift_ans.json()
    assert len(shift_ans["canonical_answers"]) == 3
    assert len(shift_ans["raw_input"].splitlines()) == 3
    ok_shift = await _submit(uuid.UUID(d_shift["problem_instance_id"]), shift_ans["raw_input"])
    assert ok_shift["evaluation_status"] == EvaluationStatusEnum.CORRECT.value


@pytest.mark.asyncio
async def test_inspector_instant_master_all_compiled_grade9_blueprints(
    async_client: AsyncClient,
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify God Mode /v1/practice/inspector/master succeeds cleanly for all compiled Grade 9 blueprints."""
    inspector_learner_id = "00000000-0000-4000-8000-000000000099"
    blueprint_ids = [bp.node.id for bp in caps_graph.all_blueprint_nodes]
    assert len(blueprint_ids) >= 20
    assert "gr9_exp_001" in blueprint_ids and "gr9_exp_004" in blueprint_ids

    for nid in blueprint_ids:
        resp = await async_client.post(
            "/v1/practice/inspector/master",
            json={"learner_id": inspector_learner_id, "node_id": nid},
        )
        assert resp.status_code == 200, f"Instant Master failed for {nid}: {resp.text}"
        body = resp.json()
        assert body["node_id"] == nid
        assert body["status"] == "MASTERED"

    # Re-mastering an already mastered node must be idempotent
    repeat = await async_client.post(
        "/v1/practice/inspector/master",
        json={"learner_id": inspector_learner_id, "node_id": "gr9_exp_004"},
    )
    assert repeat.status_code == 200
    assert repeat.json()["status"] == "MASTERED"

    # Dashboard reflects all 4 KPs mastered for every compiled blueprint node
    dash_resp = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": inspector_learner_id},
    )
    assert dash_resp.status_code == 200
    dash = dash_resp.json()
    for nid in blueprint_ids:
        policy = get_mastery_policy_for_node(nid)
        assert policy is not None
        expected_req = policy.mastery_streak_required
        kp_passes = dash["kp_passes_by_node"].get(nid, {})
        for kp in ("1", "2", "3", "4"):
            assert kp_passes.get(kp) == expected_req, (
                f"Expected {nid} KP {kp} to have {expected_req} passes after Instant Master, got {kp_passes}"
            )
