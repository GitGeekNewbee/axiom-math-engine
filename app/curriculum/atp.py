"""Deterministic South African DBE CAPS Grade 9 Annual Teaching Plan (ATP) metadata and strand labels."""

from __future__ import annotations

from dataclasses import dataclass

from app.db.models import MacroStrandEnum


@dataclass(frozen=True, slots=True)
class CAPSNodeATPMetadata:
    """Official DBE CAPS Annual Teaching Plan pacing metadata for a curriculum node."""

    node_id: str
    atp_term: int
    atp_unit: str
    atp_order: int


# Canonical Grade 9 DBE CAPS Annual Teaching Plan sequence across all 73 compiled nodes.
# Strictly sequential (1..73) and topologically consistent with all compiled edges.
_GRADE_9_ATP_SEQUENCE: tuple[tuple[str, int, str], ...] = (
    # Term 1 — Whole Numbers, Ratio/Rate/Proportion, Financial Mathematics
    ("gr9_num_001", 1, "Whole Numbers"),
    ("gr9_num_002", 1, "Whole Numbers"),
    ("gr9_num_003", 1, "Whole Numbers"),
    ("gr9_num_004", 1, "Whole Numbers"),
    ("gr9_rat_001", 1, "Ratio, Rate and Proportion"),
    ("gr9_rat_002", 1, "Ratio, Rate and Proportion"),
    ("gr9_rat_003", 1, "Ratio, Rate and Proportion"),
    ("gr9_rat_004", 1, "Ratio, Rate and Proportion"),
    ("gr9_fin_001", 1, "Financial Mathematics"),
    ("gr9_fin_002", 1, "Financial Mathematics"),
    ("gr9_fin_003", 1, "Financial Mathematics"),
    ("gr9_fin_004", 1, "Financial Mathematics"),
    ("gr9_fin_005", 1, "Financial Mathematics"),
    ("gr9_fin_006", 1, "Financial Mathematics"),
    # Term 1 — Integers
    ("gr9_int_001", 1, "Integers"),
    ("gr9_int_002", 1, "Integers"),
    # Term 1 — Exponents
    ("gr9_exp_001", 1, "Exponents"),
    ("gr9_exp_002", 1, "Exponents"),
    ("gr9_exp_003", 1, "Exponents"),
    ("gr9_exp_004", 1, "Exponents"),
    # Term 1 — Numeric and Geometric Patterns
    ("gr9_pat_001", 1, "Numeric and Geometric Patterns"),
    ("gr9_pat_002", 1, "Numeric and Geometric Patterns"),
    ("gr9_pat_003", 1, "Numeric and Geometric Patterns"),
    # Term 1 — Functions and Relationships
    ("gr9_fnc_001", 1, "Functions and Relationships"),
    ("gr9_fnc_002", 1, "Functions and Relationships"),
    # Term 1 — Algebraic Expressions (Products & Simplification)
    ("gr9_alg_001", 1, "Algebraic Expressions"),
    ("gr9_alg_002", 1, "Algebraic Expressions"),
    ("gr9_alg_003", 1, "Algebraic Expressions"),
    ("gr9_alg_004", 1, "Algebraic Expressions"),
    ("gr9_alg_005", 1, "Algebraic Expressions"),
    # Term 2 — Factorisation & Algebraic Fractions
    ("gr9_alg_006", 2, "Factorisation"),
    ("gr9_alg_007", 2, "Factorisation"),
    ("gr9_alg_008", 2, "Factorisation"),
    ("gr9_alg_009", 2, "Factorisation"),
    ("gr9_alg_010", 2, "Algebraic Fractions"),
    ("gr9_alg_011", 2, "Algebraic Fractions"),
    ("gr9_alg_012", 2, "Algebraic Fractions"),
    ("gr9_alg_013", 2, "Algebraic Fractions"),
    # Term 2 — Algebraic Equations
    ("gr9_equ_001", 2, "Algebraic Equations"),
    ("gr9_equ_002", 2, "Algebraic Equations"),
    ("gr9_equ_003", 2, "Algebraic Equations"),
    ("gr9_equ_004", 2, "Algebraic Equations"),
    ("gr9_equ_005", 2, "Algebraic Equations"),
    # Term 2 — Geometry of Straight Lines, Geometry of 2D Shapes & Theorem of Pythagoras
    ("gr9_ssg_008", 2, "Geometry of Straight Lines"),
    ("gr9_ssg_009", 2, "Geometry of Straight Lines"),
    ("gr9_ssg_010", 2, "Geometry of Straight Lines"),
    ("gr9_ssg_001", 2, "Geometry of 2D Shapes"),
    ("gr9_ssg_005", 2, "Theorem of Pythagoras"),
    ("gr9_ssg_002", 2, "Geometry of 2D Shapes"),
    ("gr9_ssg_014", 2, "Geometry of 2D Shapes"),
    ("gr9_ssg_003", 2, "Geometry of 2D Shapes"),
    ("gr9_ssg_004", 2, "Geometry of 2D Shapes"),
    ("gr9_ssg_015", 2, "Geometry of 2D Shapes"),
    # Term 3 — Patterns, Functions and Algebra (Linear Graphs: Cartesian Plane & Table Method, Standard Form & Gradient-Intercept Method, The Dual-Intercept Method, Special Lines & Points of Intersection, Parallel/Perpendicular Lines & Testing Points (LHS = RHS), Determining the Equation of a Straight Line)
    ("gr9_pfa_014", 3, "Patterns, Functions and Algebra"),
    ("gr9_pfa_015", 3, "Patterns, Functions and Algebra"),
    ("gr9_pfa_016", 3, "Patterns, Functions and Algebra"),
    ("gr9_pfa_017", 3, "Patterns, Functions and Algebra"),
    ("gr9_pfa_018", 3, "Patterns, Functions and Algebra"),
    ("gr9_pfa_019", 3, "Patterns, Functions and Algebra"),
    # Term 3 — Measurement: Area and Perimeter of 2D Shapes (Wave 7)
    ("gr9_mea_001", 3, "Area and Perimeter of 2D Shapes"),
    ("gr9_mea_002", 3, "Area and Perimeter of 2D Shapes"),
    ("gr9_mea_003", 3, "Area and Perimeter of 2D Shapes"),
    ("gr9_mea_004", 3, "Area and Perimeter of 2D Shapes"),
    ("gr9_mea_005", 3, "Area and Perimeter of 2D Shapes"),
    ("gr9_mea_009", 3, "Area and Perimeter of 2D Shapes"),
    # Term 4 — Geometry of 3D Objects (Wave 8 Batch 8A)
    ("gr9_ssg_006", 4, "Geometry of 3D Objects"),
    ("gr9_ssg_007", 4, "Geometry of 3D Objects"),
    # Term 4 — Surface Area and Volume of 3D Objects (Wave 8 Batch 8B)
    ("gr9_mea_006", 4, "Surface Area and Volume of 3D Objects"),
    ("gr9_mea_007", 4, "Surface Area and Volume of 3D Objects"),
    ("gr9_mea_008", 4, "Surface Area and Volume of 3D Objects"),
    # Term 4 — Transformation Geometry (Wave 9)
    ("gr9_ssg_011", 4, "Transformation Geometry"),
    ("gr9_ssg_012", 4, "Transformation Geometry"),
    ("gr9_ssg_013", 4, "Transformation Geometry"),
)

GRADE_9_ATP_METADATA: dict[str, CAPSNodeATPMetadata] = {
    node_id: CAPSNodeATPMetadata(
        node_id=node_id,
        atp_term=atp_term,
        atp_unit=atp_unit,
        atp_order=idx,
    )
    for idx, (node_id, atp_term, atp_unit) in enumerate(_GRADE_9_ATP_SEQUENCE, start=1)
}

# Senior Phase / GET (Grades 4-9) strand labels — never expose "Calculus" in Grade 9.
GET_MACRO_STRAND_LABELS: dict[str, str] = {
    MacroStrandEnum.NUMBERS_ALGEBRA.value: "Numbers and Algebra",
    MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS.value: "Patterns, Functions and Algebra",
    MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT.value: "Euclidean Geometry and Measurement",
    MacroStrandEnum.TRIGONOMETRY_ANALYTICAL.value: "Trigonometry and Analytical Geometry",
    MacroStrandEnum.FINANCE.value: "Finance",
    MacroStrandEnum.DATA_STATISTICS_PROBABILITY.value: "Data, Statistics and Probability",
}

# FET Phase (Grades 10-12) strand labels.
FET_MACRO_STRAND_LABELS: dict[str, str] = {
    **GET_MACRO_STRAND_LABELS,
    MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS.value: "Functions, Patterns and Calculus",
}


def get_atp_metadata(node_id: str) -> CAPSNodeATPMetadata | None:
    """Return official DBE CAPS ATP metadata for a node, or None if not mapped."""
    return GRADE_9_ATP_METADATA.get(node_id)


def get_atp_sort_key(
    node_id: str,
    *,
    grade: int | None = None,
    term: int | None = None,
    display_order: int | None = None,
) -> tuple[int, int, int, str]:
    """Return deterministic CAPS ATP sort key, never falling back to alphabetical order for mapped nodes."""
    atp = GRADE_9_ATP_METADATA.get(node_id)
    if atp is not None:
        return (grade if grade is not None else 9, atp.atp_term, atp.atp_order, node_id)
    return (
        grade if grade is not None else 99,
        term if term is not None else 99,
        10_000 + (display_order if display_order is not None else 10_000),
        node_id,
    )


def get_strand_label(
    macro_strand: MacroStrandEnum | str,
    *,
    grade: int | None = None,
) -> str:
    """Return the human-readable CAPS strand label for a macro-strand and grade.

    For Grade 4-9 (or when grade is omitted), ``FUNCTIONS_PATTERNS_CALCULUS`` is always
    rendered as ``"Patterns, Functions and Algebra"`` (never ``"Calculus"``).
    """
    raw_value = (
        macro_strand.value
        if isinstance(macro_strand, MacroStrandEnum)
        else str(macro_strand)
    )
    if grade is not None and grade >= 10:
        return FET_MACRO_STRAND_LABELS.get(raw_value, raw_value)
    return GET_MACRO_STRAND_LABELS.get(raw_value, raw_value)
