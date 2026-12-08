"""Canonical GET <-> FET macro-strand, exam paper, and assessment modality classifier."""

from app.db.models import AssessmentModalityEnum, MacroStrandEnum, PhaseEnum

GET_TRIG_ANALYTICAL_NODE_IDS: frozenset[str] = frozenset(
    {
        "gr8_pfa_012",
        "gr9_pfa_016",
        "gr8_ssg_011",
        "gr8_ssg_012",
        "gr8_ssg_013",
        "gr9_ssg_009",
        "gr9_ssg_010",
        "gr9_ssg_011",
        "gr9_ssg_012",
        "gr8_mea_007",
        "gr8_mea_008",
        "gr8_mea_009",
        "gr9_mea_009",
    }
)

FINANCE_KEYWORDS: tuple[str, ...] = (
    "profit",
    "loss",
    "discount",
    "budget",
    "account",
    "interest",
    "hire purchase",
    "exchange rate",
    "commission",
    "vat",
    "loan",
    "inflation",
)

FUNCTIONS_PATTERNS_KEYWORDS: tuple[str, ...] = (
    "pattern",
    "sequence",
    "flow diagram",
    "input and output",
    "table",
    "graph",
    "cartesian",
    "gradient",
    "intercept",
    "direct proportion",
    "indirect proportion",
)

PROOF_KEYWORDS: tuple[str, ...] = (
    "prove",
    "rider",
    "concyclic",
    "cyclic quadrilateral",
    "tangent to a circle",
    "tangents drawn to a circle",
    "subtended by an arc",
    "subtended by a chord",
    "subtended by a diameter",
    "perpendicular to a chord",
    "midpoint of a chord",
    "midpoint theorem",
    "proportionality theorem",
    "similarity theorem",
)

CIRCLE_GEOMETRY_KEYWORDS: tuple[str, ...] = (
    "subtended by an arc",
    "subtended by a chord",
    "subtended by a diameter",
    "centre of a circle perpendicular to a chord",
    "centre of a circle to the midpoint of a chord",
    "cyclic quadrilateral",
    "concyclic",
    "tangents drawn to a circle",
    "tan-chord",
)

THREE_D_GEOMETRY_KEYWORDS: tuple[str, ...] = (
    "3d",
    "polyhedr",
    "platonic",
    "euler",
    "prism",
    "pyramid",
    "tetrahedron",
    "octahedron",
    "dodecahedron",
    "icosahedron",
    "sphere",
    "cylinder",
    "cone",
    "cube",
    "cubic",
    "cm^3",
    "m^3",
    "surface area",
    "nets",
    "net ",
    "faces",
    "face area",
    "skeleton",
    "top, side, and plan views",
    "views of single everyday objects",
    "views of composite",
    "volume",
)


def is_3d_geometry_node(node_id: str, micro_concept: str) -> bool:
    """Return True if a geometry or measurement node pertains to 3D objects, volume, or surface area."""
    prefix = extract_topic_prefix(node_id)
    if prefix not in {"ssg", "geo", "mea", "ms"}:
        return False
    concept_lower = " ".join(micro_concept.lower().split())
    return any(kw in concept_lower for kw in THREE_D_GEOMETRY_KEYWORDS)

VISUAL_KEYWORDS: tuple[str, ...] = (
    "sketch",
    "plot",
    "graph",
    "histogram",
    "pie chart",
    "bar graph",
    "scatter",
    "ogive",
    "box-and-whisker",
    "symmetry",
    "transformation",
)

CONCEPTUAL_MC_PREFIXES: tuple[str, ...] = (
    "identify",
    "classify",
    "name",
    "define",
    "state",
    "recognise",
    "recognize",
    "list",
    "distinguish",
)


def is_circle_geometry_theorem_node(node_id: str, micro_concept: str) -> bool:
    """Return True if a node represents a FET Grade 11 Euclidean circle geometry theorem."""
    concept_lower = " ".join(micro_concept.lower().split())
    if node_id.startswith("gr11_geo_"):
        return True
    return any(kw in concept_lower for kw in CIRCLE_GEOMETRY_KEYWORDS)


def classify_phase(grade: int) -> PhaseEnum:
    """Return the official DBE CAPS schooling phase for a grade (4-12)."""
    if 4 <= grade <= 6:
        return PhaseEnum.INTERMEDIATE
    if 7 <= grade <= 9:
        return PhaseEnum.SENIOR
    if 10 <= grade <= 12:
        return PhaseEnum.FET
    raise ValueError(f"Unsupported CAPS grade: {grade}")


def extract_topic_prefix(node_id: str) -> str:
    """Extract the 3-letter topic prefix from a canonical node ID (e.g. 'gr10_alg_011' -> 'alg')."""
    parts = node_id.split("_")
    if len(parts) < 3:
        raise ValueError(f"Malformed CAPS node_id '{node_id}'")
    return parts[1].lower()


def classify_macro_strand(
    node_id: str,
    grade: int,
    topic: str,
    micro_concept: str,
) -> MacroStrandEnum:
    """Map any GET (Grades 4-9) or FET (Grades 10-12) node into one of 6 canonical macro-strands."""
    prefix = extract_topic_prefix(node_id)
    text_lower = f"{topic} {micro_concept}".lower()

    if prefix in {"alg", "exp", "equ"}:
        return MacroStrandEnum.NUMBERS_ALGEBRA
    if prefix in {"pat", "fnc", "cal"}:
        return MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    if prefix == "fin":
        return MacroStrandEnum.FINANCE
    if prefix in {"trg", "ana"} or node_id in GET_TRIG_ANALYTICAL_NODE_IDS:
        return MacroStrandEnum.TRIGONOMETRY_ANALYTICAL
    if prefix in {"geo", "ssg", "mea"}:
        return MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT
    if prefix in {"sta", "prb", "dth"}:
        return MacroStrandEnum.DATA_STATISTICS_PROBABILITY
    if prefix == "nor":
        if any(kw in text_lower for kw in FINANCE_KEYWORDS):
            return MacroStrandEnum.FINANCE
        return MacroStrandEnum.NUMBERS_ALGEBRA
    if prefix == "pfa":
        if any(kw in text_lower for kw in FUNCTIONS_PATTERNS_KEYWORDS):
            return MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
        return MacroStrandEnum.NUMBERS_ALGEBRA

    raise ValueError(f"Unrecognized CAPS topic prefix '{prefix}' in node '{node_id}'")


def classify_exam_paper(node_id: str, grade: int) -> int | None:
    """Return FET Matric Exam Paper number (1 or 2) for Grades 10-12, or None for Grades 4-9."""
    if grade < 10:
        return None
    prefix = extract_topic_prefix(node_id)
    if prefix in {"alg", "equ", "pat", "fnc", "fin", "cal", "prb"}:
        return 1
    if prefix in {"sta", "ana", "trg", "geo"}:
        return 2
    return None


def extract_grade_from_node_id(node_id: str) -> int:
    """Extract the integer grade from a canonical node ID (e.g. 'gr11_geo_004' -> 11)."""
    parts = node_id.split("_")
    if not parts or not parts[0].lower().startswith("gr"):
        raise ValueError(f"Malformed CAPS node_id '{node_id}'")
    return int(parts[0][2:])


def classify_assessment_modality(
    node_id: str,
    micro_concept: str,
    grade: int | None = None,
) -> AssessmentModalityEnum:
    """Determine the primary assessment generation and grading modality for a CAPS node."""
    prefix = extract_topic_prefix(node_id)
    effective_grade = grade if grade is not None else extract_grade_from_node_id(node_id)
    concept_lower = " ".join(micro_concept.strip().lower().split())

    if any(concept_lower.startswith(verb) for verb in CONCEPTUAL_MC_PREFIXES):
        return AssessmentModalityEnum.CONCEPTUAL_MC
    if (
        prefix in {"geo", "ssg"}
        and effective_grade >= 9
        and any(kw in concept_lower for kw in PROOF_KEYWORDS)
    ):
        return AssessmentModalityEnum.EUCLIDEAN_INLINE_PROOF
    if prefix in {"fnc", "ana", "trg", "dth", "sta"} and any(
        kw in concept_lower for kw in VISUAL_KEYWORDS
    ):
        return AssessmentModalityEnum.VISUAL_PARAMETRIC_JSON
    if prefix in {"alg", "equ", "pfa", "cal"}:
        return AssessmentModalityEnum.SYMPY_SYMBOLIC
    return AssessmentModalityEnum.SYMPY_NUMERIC
