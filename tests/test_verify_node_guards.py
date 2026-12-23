"""Focused unit tests for the five Layer 1 deterministic quality guards in verify_node."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    MultipleChoiceOption,
    NotebookStep,
    WorkedExampleStep,
)
from scripts.lint_blueprint import (
    check_no_raw_python_round_in_source as lint_check_no_raw_round,
)
from scripts.lint_blueprint import (
    check_strict_utf8_no_bom_no_mojibake,
)
from scripts.validate_blueprint import validate_spec
from scripts.verify_node import (
    AuditFinding,
    NodeAuditResult,
    check_faded_step_input_guard,
    check_generic_step_labels,
    check_mcq_answer_diversity,
    check_no_raw_python_round_in_source,
    check_prompt_skeleton_diversity,
    check_round_half_up_guard,
    check_rule10_set_notation_spoiler,
    check_worked_example_alignment_and_answer_collision,
    main,
    normalise_prompt_skeleton,
    normalise_set_notation_tokens,
    validate_worked_example_faded_step,
)


def _make_mcq_bundle(
    *,
    correct_label: str,
    correct_id: str = "A",
    ui_input_type: str = "single_select_mcq",
    node_id: str = "gr9_test_001",
    kp: int = 3,
) -> GeneratedProblemBundle:
    options = [
        MultipleChoiceOption(option_id="A", label_sa_latex=correct_label),
        MultipleChoiceOption(option_id="B", label_sa_latex="Distractor 1"),
        MultipleChoiceOption(option_id="C", label_sa_latex="Distractor 2"),
        MultipleChoiceOption(option_id="D", label_sa_latex="Distractor 3"),
    ]
    if correct_id != "A":
        for opt in options:
            if opt.option_id == correct_id:
                opt.label_sa_latex = correct_label
            elif opt.option_id == "A":
                opt.label_sa_latex = "Distractor 0"
    return GeneratedProblemBundle(
        node_id=node_id,
        cognitive_level=kp,
        prompt_sa_latex="Factorise $x^2 + 9$ over the real numbers.",
        ui_input_type=ui_input_type,
        grading_mode="symbolic_exact",
        mc_options=options,
        correct_option_id=correct_id,
        canonical_expr_strings=[correct_label],
    )


def _make_worked_example(
    *,
    faded_prompt: str,
    canonical: str,
    last_step: str = r"$x = 5 - 2$",
    explanation_short: str = "Isolate the variable",
    example_prompt: str = r"Solve $x + 2 = 5$.",
    notebook_steps: list[NotebookStep] | None = None,
    faded_step_choices: list[str] | None = None,
) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex="Test rule summary.",
        example_prompt_sa_latex=example_prompt,
        modelled_steps=[
            WorkedExampleStep(step_latex=last_step, explanation_short=explanation_short)
        ],
        faded_step_prompt_latex=faded_prompt,
        faded_step_canonical_answer=canonical,
        faded_step_choices=faded_step_choices,
        notebook_steps=notebook_steps,
    )


# ---------------------------------------------------------------------------
# Guard 1: MCQ Answer Diversity
# ---------------------------------------------------------------------------


def test_mcq_answer_diversity_flags_identical_correct_option_across_ten_plus_seeds() -> None:
    """Flag when >= 10 MCQ seeds in a tier all resolve to the same normalised option text."""
    bundles = [
        _make_mcq_bundle(
            correct_label="Cannot be factorised over the real numbers"
            if i % 2 == 0
            else "  cannot be factorised   over the real numbers ",
            correct_id=("A", "B", "C", "D")[i % 4],
        )
        for i in range(12)
    ]
    finding = check_mcq_answer_diversity("gr9_alg_008", 3, bundles)
    assert finding is not None
    assert finding.guard == "mcq_answer_diversity"
    assert finding.node_id == "gr9_alg_008"
    assert finding.tier == "KP3"
    assert "12/12" in finding.detail
    assert "Cannot be factorised" in finding.detail


def test_mcq_answer_diversity_allows_diverse_options_small_samples_and_non_mcq() -> None:
    """No false positives when MCQ answers vary, sample size < 10, or modality is not MCQ."""
    varied = [
        _make_mcq_bundle(correct_label="Option A" if i < 6 else "Option B") for i in range(12)
    ]
    assert check_mcq_answer_diversity("gr9_fin_004", 4, varied) is None

    small_sample = [_make_mcq_bundle(correct_label="Option A") for _ in range(9)]
    assert check_mcq_answer_diversity("gr9_fin_004", 4, small_sample) is None

    non_mcq = [
        _make_mcq_bundle(correct_label="Same fallback label", ui_input_type="math_input")
        for _ in range(15)
    ]
    assert check_mcq_answer_diversity("gr9_alg_001", 1, non_mcq) is None


# ---------------------------------------------------------------------------
# Guard 2: Faded-Step Input Guard
# ---------------------------------------------------------------------------


def test_faded_step_input_guard_flags_semicolon_lists_and_prose_with_equals_box() -> None:
    """Flag semicolon multi-token strings and non-numeric prose paired with '= \\square' or '= □'."""
    semi_we = _make_worked_example(
        faded_prompt=r"$\text{Classification sets} = \square$",
        canonical="Z; Q; R",
    )
    errs_semi = check_faded_step_input_guard(semi_we, node_id="gr9_num_001", tier=4, seed=2)
    assert len(errs_semi) == 1
    assert errs_semi[0].guard == "faded_step_input_guard"
    assert "Z; Q; R" in errs_semi[0].detail

    undef_we = _make_worked_example(
        faded_prompt=r"$\dfrac{12}{0} = \square$",
        canonical="Undefined",
    )
    errs_undef = check_faded_step_input_guard(undef_we, node_id="gr9_num_003", tier=3, seed=1)
    assert len(errs_undef) == 1
    assert "Undefined" in errs_undef[0].detail

    nonreal_we = _make_worked_example(
        faded_prompt=r"$\sqrt{-100} = \square$",
        canonical="Non-real",
    )
    errs_nonreal = check_faded_step_input_guard(nonreal_we, node_id="gr9_int_002", tier=4, seed=1)
    assert len(errs_nonreal) == 1
    assert "Non-real" in errs_nonreal[0].detail

    # Also catch Unicode '= □' (using SimpleNamespace since Pydantic requires '\square').
    unicode_box_we = SimpleNamespace(
        faded_step_prompt_latex="Classification = □",
        faded_step_canonical_answer="Undefined",
    )
    errs_unicode = check_faded_step_input_guard(unicode_box_we, node_id="gr9_num_001", tier=3, seed=5)  # type: ignore[arg-type]
    assert len(errs_unicode) == 1


def test_faded_step_input_guard_allows_valid_algebraic_expressions_and_colon_prompts() -> None:
    """Do not false-positive on valid algebraic expressions or colon-delimited prompts."""
    valid_algebraic = [
        (r"$2x + 3 = \square$", "2x + 3"),
        (r"$x^2 - 4 = \square$", "(x - 2)(x + 2)"),
        (r"$\text{Simplified} = \square$", r"\frac{x}{2}"),
        (r"$\text{Simplified} = \square$", r"\dfrac{2x + 1}{x - 3}"),
        (r"$3a^2b + 4ba^2 - ab^2 = \square$", "7a^2b - ab^2"),
        (r"$10a^2b + 4ab^2 = \square$", "2ab(5a + 2b)"),
        (r"$T_5 = \square$", "-21"),
        (r"$\text{Scientific form} = \square$", "3,5*10^4"),
    ]
    for prompt, answer in valid_algebraic:
        we = _make_worked_example(faded_prompt=prompt, canonical=answer)
        assert check_faded_step_input_guard(we, node_id="gr9_alg_001", tier=2, seed=1) == [], (
            f"Unexpected false positive for {prompt!r} -> {answer!r}"
        )

    colon_we_with_choices = _make_worked_example(
        faded_prompt=r"$\text{Classification sets}:\ \square$",
        canonical="Z; Q; R",
        faded_step_choices=["N; N0; Z; Q; R", "Z; Q; R", "Q; R", "Q'; R"],
    )
    assert (
        check_faded_step_input_guard(colon_we_with_choices, node_id="gr9_num_001", tier=1, seed=1)
        == []
    )

    colon_we_without_choices = _make_worked_example(
        faded_prompt=r"$\text{Classification sets}:\ \square$",
        canonical="Z; Q; R",
    )
    errs_missing_choices = check_faded_step_input_guard(
        colon_we_without_choices, node_id="gr9_num_001", tier=1, seed=1
    )
    assert len(errs_missing_choices) == 1
    assert errs_missing_choices[0].guard == "faded_step_input_guard"


# ---------------------------------------------------------------------------
# Guard 3: Generic Step Label Ban
# ---------------------------------------------------------------------------


def test_generic_step_label_flags_step_n_in_modelled_twin_notebook_and_solution_steps() -> None:
    """Flag 'Step 1', 'step 2', etc. with node, tier, seed, and offending step index."""
    we = InteractiveWorkedExample(
        rule_summary_sa_latex="Rule summary.",
        example_prompt_sa_latex="Simplify $2(x + 3)$.",
        modelled_steps=[
            WorkedExampleStep(step_latex="$2x + 6$", explanation_short="Apply distributive law"),
            WorkedExampleStep(step_latex="$2x + 6$", explanation_short="  step 2 "),
        ],
        faded_step_prompt_latex=r"$2(x + 3) = \square$",
        faded_step_canonical_answer="2x + 6",
        notebook_steps=[
            NotebookStep(step_latex="$2x + 6$", explanation_short="STEP 3"),
        ],
    )
    twin = _make_worked_example(
        faded_prompt=r"$3(x + 1) = \square$",
        canonical="3x + 3",
        explanation_short="Step 1",
    )
    bundle = GeneratedProblemBundle(
        node_id="gr9_alg_002",
        cognitive_level=2,
        prompt_sa_latex="Simplify $2(x + 3)$.",
        worked_example=we,
        solution_steps_sa_latex=["Step 1", "Multiply each term inside the bracket by $2$."],
    )

    findings = check_generic_step_labels(bundle, twin_example=twin, seed=7)
    assert len(findings) == 4
    assert all(f.guard == "generic_step_label" for f in findings)
    assert all(f.node_id == "gr9_alg_002" and f.tier == "KP2" and f.seed == 7 for f in findings)
    details = " | ".join(f.detail for f in findings)
    assert "worked_example.modelled_steps[1]" in details
    assert "worked_example.notebook_steps[0]" in details
    assert "twin_example.modelled_steps[0]" in details
    assert "solution_steps_sa_latex[0]" in details


def test_generic_step_label_allows_descriptive_step_explanations() -> None:
    """Descriptive labels (including 'Step 1: Distribute') are not flagged."""
    we = InteractiveWorkedExample(
        rule_summary_sa_latex="Rule summary.",
        example_prompt_sa_latex="Simplify $2(x + 3)$.",
        modelled_steps=[
            WorkedExampleStep(step_latex="$2 \\cdot x + 2 \\cdot 3$", explanation_short="Step 1: Distribute the factor"),
            WorkedExampleStep(step_latex="$2x + 6$", explanation_short="Multiply each pair"),
        ],
        faded_step_prompt_latex=r"$2(x + 3) = \square$",
        faded_step_canonical_answer="2x + 6",
    )
    bundle = GeneratedProblemBundle(
        node_id="gr9_alg_002",
        cognitive_level=2,
        prompt_sa_latex="Simplify $2(x + 3)$.",
        worked_example=we,
        solution_steps_sa_latex=["Multiply $2$ into each term inside the bracket."],
    )
    assert check_generic_step_labels(bundle, twin_example=we, seed=1) == []


# ---------------------------------------------------------------------------
# Guard 4: Rule 10 Set-Notation Spoiler Check
# ---------------------------------------------------------------------------


def test_rule10_set_notation_spoiler_normalises_latex_and_plain_tokens() -> None:
    """Normalise LaTeX and plain set tokens so modelled_steps[-1] leaks are caught."""
    assert normalise_set_notation_tokens(r"$\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{Q}', \mathbb{R}$") == [
        "N",
        "N0",
        "Z",
        "Q",
        "Q'",
        "R",
    ]
    assert normalise_set_notation_tokens("N_0; Z; Q'; R") == ["N0", "Z", "Q'", "R"]

    # Case 1: LaTeX comma list vs semicolon canonical 'Z; Q; R'
    spoiler_zqr = _make_worked_example(
        example_prompt="Classify $-3$ into all applicable number sets.",
        faded_prompt=r"$\text{Classification sets} = \square$",
        canonical="Z; Q; R",
        last_step=r"Since $-3$ is a negative whole number, it belongs to $\mathbb{Z}, \mathbb{Q}, \mathbb{R}$.",
    )
    err = check_rule10_set_notation_spoiler(spoiler_zqr, label="worked_example")
    assert err is not None
    assert "rule10_set_notation_spoiler" in err
    full_errs = validate_worked_example_faded_step(spoiler_zqr, label="worked_example")
    assert any("rule10_set_notation_spoiler" in e for e in full_errs)

    # Case 2: Separate inline math blocks joined by 'and'
    spoiler_qr = _make_worked_example(
        example_prompt=r"Classify $\dfrac{1}{4}$ into all applicable number sets.",
        faded_prompt=r"$\text{Classification sets} = \square$",
        canonical="Q; R",
        last_step=r"Therefore, it belongs to $\mathbb{Q}$ and $\mathbb{R}$.",
    )
    assert check_rule10_set_notation_spoiler(spoiler_qr) is not None

    # Case 3: Plain-text N_0 and Q' tokens
    spoiler_n0 = _make_worked_example(
        example_prompt="Classify $0$ into all applicable number sets.",
        faded_prompt=r"$\text{Classification sets} = \square$",
        canonical="N0; Z; Q; R",
        last_step="It belongs to $N_0, Z, Q, R$.",
    )
    assert check_rule10_set_notation_spoiler(spoiler_n0) is not None

    spoiler_qp = _make_worked_example(
        example_prompt=r"Classify $\sqrt{7}$ into all applicable number sets.",
        faded_prompt=r"$\text{Classification sets} = \square$",
        canonical="Q'; R",
        last_step=r"Since $\sqrt{7}$ is irrational, it belongs to $\mathbb{Q}'$ and $\mathbb{R}$.",
    )
    assert check_rule10_set_notation_spoiler(spoiler_qp) is not None


def test_rule10_set_notation_spoiler_does_not_false_positive_on_non_spoilers() -> None:
    """Non-spoiler hints and non-set canonical answers pass Rule 10 cleanly."""
    hint_only = _make_worked_example(
        example_prompt="Classify $-3$ into all applicable number sets.",
        faded_prompt=r"$\text{Classification sets} = \square$",
        canonical="Z; Q; R",
        last_step="Since $-3$ is a negative integer, identify every rational and real set that contains negative integers.",
    )
    assert check_rule10_set_notation_spoiler(hint_only) is None

    excluded_sets_only = _make_worked_example(
        example_prompt="Classify $-3$ into all applicable number sets.",
        faded_prompt=r"$\text{Classification sets} = \square$",
        canonical="Z; Q; R",
        last_step=r"Because $-3$ is negative, it is excluded from $\mathbb{N}$ and $\mathbb{N}_0$.",
    )
    assert check_rule10_set_notation_spoiler(excluded_sets_only) is None

    numeric_we = _make_worked_example(
        example_prompt="Find the next term in $-9; -12; -15; -18; \\dots$",
        faded_prompt=r"$T_5 = \square$",
        canonical="-21",
        last_step=r"$T_5 = -18 - 3$",
    )
    assert check_rule10_set_notation_spoiler(numeric_we) is None
    assert validate_worked_example_faded_step(numeric_we) == []


# ---------------------------------------------------------------------------
# Guard 5: Prompt-Skeleton Diversity
# ---------------------------------------------------------------------------


def test_prompt_skeleton_normalisation_replaces_sa_and_standard_numeric_literals() -> None:
    """Integers and decimals using '.', ',', and '{,}' all normalise to '<NUM>'."""
    s1 = normalise_prompt_skeleton(r"Calculate $75 \times 3{,}5$  in   $2.5$ hours.")
    s2 = normalise_prompt_skeleton(r"Calculate $120 \times 4,25$ in $10$ hours.")
    assert s1 == r"Calculate $<NUM> \times <NUM>$ in $<NUM>$ hours."
    assert s1 == s2


def test_prompt_skeleton_diversity_flags_low_unique_or_dominant_skeleton() -> None:
    """Flag tiers (seeds >= 20) with < 2 unique skeletons or top share > 85%."""
    identical_prompts = [f"Simplify $x^{i} \\times x^{i + 1}$." for i in range(1, 21)]
    finding_single, stats_single = check_prompt_skeleton_diversity("gr9_exp_001", 1, identical_prompts)
    assert finding_single is not None
    assert finding_single.guard == "prompt_skeleton_diversity"
    assert stats_single["unique_count"] == 1
    assert stats_single["top_share"] == pytest.approx(1.0)
    assert "unique=1" in finding_single.metric
    assert "100.0%" in finding_single.metric

    # 18/20 = 90% > 85% -> flagged
    skewed_prompts = [f"Factorise $x^2 - {i}$." for i in range(1, 19)] + [
        "Expand $2(x + 3)$.",
        "Expand $5(x + 4)$.",
    ]
    finding_skew, stats_skew = check_prompt_skeleton_diversity("gr9_alg_007", 2, skewed_prompts)
    assert finding_skew is not None
    assert stats_skew["unique_count"] == 2
    assert stats_skew["top_share"] == pytest.approx(0.90)


def test_prompt_skeleton_diversity_allows_balanced_tiers_and_small_samples() -> None:
    """No false positives when unique >= 2 and top share <= 85%, or when seeds < 20."""
    # 17/20 = 85.0% (not strictly greater than 85%) -> passes
    boundary_prompts = [f"Factorise $x^2 - {i}$." for i in range(1, 18)] + [
        f"Expand ${i}(x + 1)$." for i in range(1, 4)
    ]
    finding_ok, stats_ok = check_prompt_skeleton_diversity("gr9_alg_007", 2, boundary_prompts)
    assert finding_ok is None
    assert stats_ok["unique_count"] == 2
    assert stats_ok["top_share"] == pytest.approx(0.85)

    # Fewer than 20 seeds -> does not flag
    small_prompts = [f"Simplify $x^{i}$." for i in range(1, 16)]
    finding_small, _ = check_prompt_skeleton_diversity("gr9_exp_001", 1, small_prompts)
    assert finding_small is None


def test_prompt_skeleton_diversity_combines_prompt_text_and_prompt_latex_for_shared_stem() -> None:
    """Shared concise instruction stem flags identical algebraic structure but passes distinct expression structures."""
    # True positive: same instruction stem + same expression skeleton with only swapped numbers (must flag)
    repetitive_items = [
        {
            "prompt_text": "Simplify completely:",
            "prompt_latex": rf"$\dfrac{{{2 * i}x^2 - {3 * i}x}}{{{i}x}}$",
        }
        for i in range(1, 25)
    ]
    finding_tp, stats_tp = check_prompt_skeleton_diversity("gr9_alg_005", 3, repetitive_items)
    assert finding_tp is not None
    assert finding_tp.guard == "prompt_skeleton_diversity"
    assert stats_tp["unique_count"] == 1
    assert stats_tp["top_share"] == pytest.approx(1.0)

    # True negative: same instruction stem + genuinely distinct algebraic expression skeletons (must pass)
    varied_exprs = [
        lambda k: rf"${k}(x + {k + 1}) - {k + 2}(x - 1)$",
        lambda k: rf"$\dfrac{{{2 * k}x^2 - {4 * k}x}}{{{2 * k}x}}$",
        lambda k: rf"$(x + {k})(x - {k + 2})$",
        lambda k: rf"$-({k}x - {k + 1})^2$",
    ]
    varied_items = [
        SimpleNamespace(
            prompt_text="Simplify completely:",
            prompt_latex=varied_exprs[i % len(varied_exprs)](i + 2),
        )
        for i in range(24)
    ]
    finding_tn, stats_tn = check_prompt_skeleton_diversity("gr9_alg_005", 3, varied_items)
    assert finding_tn is None
    assert stats_tn["unique_count"] == 4
    assert stats_tn["top_share"] == pytest.approx(0.25)

    # Also verify direct combined prompt_sa_latex strings with shared stem and varied structures pass
    varied_strings = [
        f"Simplify completely: {varied_exprs[i % len(varied_exprs)](i + 2)}"
        for i in range(24)
    ]
    finding_str_tn, stats_str_tn = check_prompt_skeleton_diversity("gr9_alg_005", 3, varied_strings)
    assert finding_str_tn is None
    assert stats_str_tn["unique_count"] == 4

    # SA thousands separator normalises cleanly to a single '<NUM>' token
    assert normalise_prompt_skeleton(r"Convert $1\,000\text{ m}\ell$") == r"Convert $<NUM>\text{ m}\ell$"
    assert normalise_prompt_skeleton("Simplify completely:", r"$\sqrt[3]{27x^6}$") != normalise_prompt_skeleton(
        "Simplify completely:", r"$\sqrt{16x^4}$"
    )


# ---------------------------------------------------------------------------
# Sweep Execution & Report Generation
# ---------------------------------------------------------------------------


def test_sweep_continues_after_failures_writes_report_and_exits_nonzero(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """CLI sweep runs every target without aborting on first failure and writes Markdown report."""
    import sys

    mod = sys.modules["_root_verify_node"]
    visited: list[str] = []

    def _fake_audit(node_id: str, seeds_per_kp: int = 50) -> NodeAuditResult:
        visited.append(node_id)
        if node_id == "gr9_bad_001":
            return NodeAuditResult(
                node_id=node_id,
                seeds_per_kp=seeds_per_kp,
                total_checked=seeds_per_kp * 4,
                findings=[
                    AuditFinding(
                        node_id=node_id,
                        tier="KP3",
                        guard="mcq_answer_diversity",
                        detail="100% identical option",
                        metric="50/50 identical ('Option A')",
                    )
                ],
            )
        return NodeAuditResult(
            node_id=node_id,
            seeds_per_kp=seeds_per_kp,
            total_checked=seeds_per_kp * 4,
        )

    monkeypatch.setattr(mod, "audit_node", _fake_audit)
    report_file = tmp_path / "layer1_verify_audit.md"

    with pytest.raises(SystemExit) as exc_info:
        main(["gr9_bad_001", "gr9_good_002", "--seeds", "50", "--report", str(report_file)])

    assert exc_info.value.code == 1
    assert visited == ["gr9_bad_001", "gr9_good_002"]
    assert report_file.exists()

    text = report_file.read_text(encoding="utf-8")
    assert "# Layer 1 Verification Audit Report" in text
    assert "## Audit Summary" in text
    assert "## Flagged Nodes Summary" in text
    assert "## Clean Nodes Passing All Gates" in text
    assert "`gr9_bad_001`" in text
    assert "`gr9_good_002`" in text
    assert "`mcq_answer_diversity`" in text
    # Ensure no all-caps Markdown headings appear anywhere in the report.
    for line in text.splitlines():
        if line.startswith("#"):
            heading_text = line.lstrip("#").strip()
            assert heading_text != heading_text.upper(), f"All-caps heading found: {line!r}"


# ---------------------------------------------------------------------------
# Guard 6 & Pre-Flight Layer 1 Guards: UTF-8/BOM/Mojibake & ROUND_HALF_UP
# ---------------------------------------------------------------------------


def test_strict_utf8_bom_and_mojibake_guard_catches_defects_and_passes_clean_utf8(
    tmp_path: Path,
) -> None:
    """Reject UTF-8 BOMs, U+FFFD, and common double-encoded mojibake in lesson.md and spec.json."""
    clean_md = tmp_path / "lesson.md"
    clean_md.write_text("Price: €120, £95 – en-dash — em-dash\n", encoding="utf-8")
    text, errs = check_strict_utf8_no_bom_no_mojibake(clean_md)
    assert text is not None
    assert errs == []

    bom_md = tmp_path / "bom_lesson.md"
    bom_md.write_bytes(b"\xef\xbb\xbf# Clean Title\n")
    _, bom_errs = check_strict_utf8_no_bom_no_mojibake(bom_md)
    assert any("UTF-8 BOM" in err for err in bom_errs)

    moji_md = tmp_path / "moji_lesson.md"
    moji_md.write_text(
        "Bad symbols: \ufffd \u00e2\u201a\u00ac \u00c2\u00a3 \u00e2\u20ac\u201c \u00e2\u20ac\u201d \u00c3\n",
        encoding="utf-8",
    )
    _, moji_errs = check_strict_utf8_no_bom_no_mojibake(moji_md)
    assert len(moji_errs) >= 6

    # validate_blueprint.py also flags BOM and mojibake on spec.json
    node_dir = tmp_path / "gr9_test_001"
    node_dir.mkdir()
    bad_spec = node_dir / "spec.json"
    bad_spec.write_bytes(b'\xef\xbb\xbf{"node_id": "gr9_test_001", "title": "Euro \xc3\xa2\xe2\x80\x9a\xc2\xac"}')
    spec_errors, _ = validate_spec(bad_spec)
    assert any("UTF-8 BOM" in e for e in spec_errors)
    assert any("mojibake" in e.lower() for e in spec_errors)


def test_round_half_up_ast_guard_flags_raw_round_and_allows_spec_helpers() -> None:
    """Flag raw Python round() calls while allowing round_half_up / Decimal ROUND_HALF_UP."""
    bad_src = (
        "def calc(val):\n"
        "    # comment mentioning round(x) is ignored\n"
        "    a = round(val, 2)\n"
        "    b = round(val)\n"
        "    return a + b\n"
    )
    assert check_no_raw_python_round_in_source(bad_src, module_label="bad.py") == [3, 4]
    lint_errs = lint_check_no_raw_round(bad_src, module_label="bad.py")
    assert len(lint_errs) == 2
    assert all("round_half_up" in err for err in lint_errs)

    good_src = (
        "from decimal import Decimal, ROUND_HALF_UP\n"
        "from app.generators.spec_engine import round_half_up, round_half_up_2\n"
        "def calc(val):\n"
        "    a = round_half_up(val, 2)\n"
        "    b = round_half_up_2(val)\n"
        "    c = Decimal(str(val)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)\n"
        "    return a, b, c\n"
    )
    assert check_no_raw_python_round_in_source(good_src, module_label="good.py") == []
    assert lint_check_no_raw_round(good_src, module_label="good.py") == []

    # Real financial and decimal nodes in the repo pass with zero raw round() calls
    for nid in ("gr9_fin_001", "gr9_fin_006", "gr9_rat_001", "gr9_rat_003"):
        assert check_round_half_up_guard(nid) == []


# ---------------------------------------------------------------------------
# Guard 7: Worked-Example Concept Alignment & Answer-Collision Guard
# ---------------------------------------------------------------------------


def test_worked_example_alignment_and_answer_collision_guard() -> None:
    """Catch cross-task worked_example mismatches and identical-answer/prompt spoilers."""
    spec = {
        "difficulty_ladder": {
            "kp1": {
                "tasks": [
                    {
                        "task_id": "calc_vat_inclusive",
                        "prompt_template": "Calculate the VAT-inclusive price of R[[price]].",
                    },
                    {
                        "task_id": "calc_discount_amount",
                        "prompt_template": "Calculate the discount amount on R[[price]].",
                    },
                ]
            }
        }
    }

    active_bundle = GeneratedProblemBundle(
        node_id="gr9_fin_001",
        cognitive_level=1,
        task_id="calc_vat_inclusive",
        prompt_sa_latex="Calculate the VAT-inclusive price of R200.",
        ui_input_type="math_input",
        grading_mode="currency_rounded",
        canonical_expr_strings=["230,00"],
        worked_example=_make_worked_example(
            example_prompt="Calculate the discount amount on R400.",
            faded_prompt=r"$\text{Discount} = \square$",
            canonical="230,00",
        ),
    )

    findings = check_worked_example_alignment_and_answer_collision(
        "gr9_fin_001",
        spec,
        [(1, 1, active_bundle, None)],
    )
    guards_hit = {f.guard for f in findings}
    assert "worked_example_answer_collision" in guards_hit
    assert "worked_example_concept_mismatch" in guards_hit

    # Clean concept-matched example with distinct prompt and distinct answer passes
    clean_bundle = GeneratedProblemBundle(
        node_id="gr9_fin_001",
        cognitive_level=1,
        task_id="calc_vat_inclusive",
        prompt_sa_latex="Calculate the VAT-inclusive price of R200.",
        ui_input_type="math_input",
        grading_mode="currency_rounded",
        canonical_expr_strings=["230,00"],
        worked_example=_make_worked_example(
            example_prompt="Calculate the VAT-inclusive price of R300.",
            faded_prompt=r"$\text{Final price} = \square$",
            canonical="345,00",
        ),
    )
    clean_findings = check_worked_example_alignment_and_answer_collision(
        "gr9_fin_001",
        spec,
        [(1, 1, clean_bundle, None)],
    )
    assert clean_findings == []
