"""Pydantic schemas for procedural problem generation, visual payloads, and Euclidean proofs."""

from abc import ABC, abstractmethod
from typing import Annotated, Any, Literal

from pydantic import BaseModel, Field, field_validator

from app.curriculum.loader import NodeRecord
from app.generators.cartesian_spec import CartesianDiagramSpec
from app.notation.ast_forms import RequiredASTForm


def _validate_optional_diagram_spec(
    value: dict[str, Any] | CartesianDiagramSpec | None,
) -> dict[str, Any] | None:
    """Validate and serialise ``kind='cartesian'`` specs strictly while preserving Euclidean dicts."""
    if value is None:
        return None
    if isinstance(value, CartesianDiagramSpec):
        return value.to_spec_dict()
    if isinstance(value, dict) and value.get("kind") == "cartesian":
        return CartesianDiagramSpec.model_validate(value).to_spec_dict()
    return value


class MultipleChoiceOption(BaseModel):
    """Single option in a 4-option multiple-choice diagnostic or conceptual problem."""

    option_id: str
    label_sa_latex: str


class EuclideanProofLinePrompt(BaseModel):
    """Client-safe prompt for a single-line South African CAPS Euclidean geometry proof step."""

    line_number: int
    statement_template_latex: str
    allowed_reason_bank: list[str]


class VerifiedEuclideanProofLine(BaseModel):
    """Verified single-line Euclidean geometry proof step (statement and reason on same line)."""

    line_number: int
    statement_latex: str
    reason_display_sa: str
    rendered_single_line_latex: str


class CartesianGraphPayload(BaseModel):
    """Parametric JSON payload for Cartesian functions and analytical geometry."""

    visual_type: Literal["CARTESIAN_GRAPH"] = "CARTESIAN_GRAPH"
    x_domain: tuple[float, float] = (-10.0, 10.0)
    y_range: tuple[float, float] = (-10.0, 10.0)
    functions_latex: list[str] = Field(default_factory=list)
    labelled_points_sa: list[str] = Field(default_factory=list)


class EuclideanSVGPayload(BaseModel):
    """Parametric JSON payload for Euclidean geometry diagrams."""

    visual_type: Literal["EUCLIDEAN_SVG"] = "EUCLIDEAN_SVG"
    diagram_type: str
    vertices: dict[str, tuple[float, float]]
    segments: list[tuple[str, str]]
    angle_labels_sa: dict[str, str] = Field(default_factory=dict)
    given_facts_sa: list[str] = Field(default_factory=list)


class StatisticsChartPayload(BaseModel):
    """Parametric JSON payload for Data Handling and Statistics charts."""

    visual_type: Literal["STATISTICS_CHART"] = "STATISTICS_CHART"
    chart_kind: Literal["BAR", "HISTOGRAM", "PIE", "SCATTER", "BOX_AND_WHISKER"]
    categories: list[str]
    values_sa: list[str]


VisualPayload = Annotated[
    CartesianGraphPayload | EuclideanSVGPayload | StatisticsChartPayload,
    Field(discriminator="visual_type"),
]


class SocraticStepServerOnly(BaseModel):
    """Server-side Socratic scaffolding step and sub-question solution."""

    step_index: int
    hint_sa_latex: str
    expected_sub_answer_exprs: list[str]
    expected_arity: int = 1


class StatementReasonRowPrompt(BaseModel):
    """Single client-safe row prompt in a SA CAPS Statement & Reason Picker problem."""

    row_id: str
    part: int = 1
    statement_prefix_latex: str = ""
    statement_placeholder: str = ""
    statement_input_type: Literal["math_input", "fixed_statement", "select_statement"] = (
        "math_input"
    )
    statement_options: list[str] | None = None
    require_reason: bool = True
    unit_suffix: str | None = None
    accepted_reasons: list[str] | None = None
    accepted_setups: list[dict[str, Any]] | None = None


class StatementReasonSpec(BaseModel):
    """Client-safe Wave 5+ SA CAPS Statement & Reason Picker specification."""

    mode: Literal["single_step_reason", "multi_step_reason", "two_part_proof"] = (
        "single_step_reason"
    )
    reason_bank: list[str]
    rows: list[StatementReasonRowPrompt]
    proof_header_latex: str | None = None
    accepted_reasons: list[str] | None = None
    accepted_setups: list[dict[str, Any]] | None = None
    accepted_paths: list[dict[str, Any]] | None = None
    retry_working_spec: dict[str, Any] | None = None
    unordered_proof_groups: list[list[str]] | None = None


class WorkedExampleStep(BaseModel):
    """Single modelled transformation step in a Faded Worked Example lesson."""

    step_latex: str
    explanation_short: str
    active_highlight_ids: list[str] | None = None


class MarginBadge(BaseModel):
    """Short colour-coded teacher cue aligned to a notebook row."""

    text: str
    tone: Literal["green", "pink", "amber", "blue"] = "blue"


class NotebookStep(BaseModel):
    """Optional rich notebook step (superset of WorkedExampleStep)."""

    step_latex: str
    explanation_short: str | None = None
    margin_badge: MarginBadge | None = None
    diagram_anchor: str | None = None  # JSXGraph point name, never pixel coords
    reveal_ms: int | None = None
    active_highlight_ids: list[str] | None = None


class EalToken(BaseModel):
    """Tap-to-define mathematical register word."""

    term: str
    definition: str
    visual_cue_latex: str | None = None


class InteractiveWorkedExample(BaseModel):
    """Faded Worked Example payload powering high-frequency interactive micro-step lessons."""

    rule_summary_sa_latex: str
    example_prompt_sa_latex: str
    modelled_steps: list[WorkedExampleStep] = Field(default_factory=list)
    faded_step_prompt_latex: str
    faded_step_canonical_answer: str
    faded_step_choices: list[str] | None = None
    faded_step_input_type: Literal["numeric", "coordinate", "equation", "mcq"] | None = None
    faded_step_options: list[MultipleChoiceOption] | None = None
    # Additive, optional notebook metadata (older clients/nodes simply omit it).
    notebook_title: str | None = None
    notebook_steps: list["NotebookStep"] | None = None
    diagram_spec: dict[str, Any] | None = None

    @field_validator("diagram_spec", mode="before")
    @classmethod
    def _validate_worked_example_diagram_spec(
        cls, v: dict[str, Any] | CartesianDiagramSpec | None
    ) -> dict[str, Any] | None:
        return _validate_optional_diagram_spec(v)

    @field_validator("faded_step_prompt_latex")
    @classmethod
    def _validate_contains_square(cls, v: str) -> str:
        if r"\square" not in v:
            raise ValueError(r"faded_step_prompt_latex must contain '\square'.")
        return v


class GeneratedProblemBundle(BaseModel):
    """Complete generated problem bundle containing client-safe prompt and server-only solution."""

    node_id: str
    cognitive_level: int
    prompt_sa_latex: str
    required_ast_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT
    expected_arity: int = 1
    expect_integer: bool = False
    visual_payload: VisualPayload | None = None
    diagram_spec: dict[str, Any] | None = None

    @field_validator("diagram_spec", mode="before")
    @classmethod
    def _validate_bundle_diagram_spec(
        cls, v: dict[str, Any] | CartesianDiagramSpec | None
    ) -> dict[str, Any] | None:
        return _validate_optional_diagram_spec(v)
    statement_reason_spec: StatementReasonSpec | None = None
    proof_line_prompt: EuclideanProofLinePrompt | None = None
    mc_options: list[MultipleChoiceOption] | None = None
    worked_example: InteractiveWorkedExample | None = None
    seed_parameters: dict[str, Any] = Field(default_factory=dict)

    # Server-only fields (never serialized directly to client responses)
    canonical_expr_strings: list[str] = Field(default_factory=list)
    misconception_diagnostics: dict[str, str] = Field(default_factory=dict)
    expected_reason_code: str | None = None
    correct_option_id: str | None = None
    socratic_steps: list[SocraticStepServerOnly] = Field(default_factory=list)
    retry_working_spec: dict[str, Any] | None = None
    accepted_setups: list[dict[str, Any]] | None = None
    accepted_reasons: list[str] | None = None

    # Wave 1+ spec.json metadata (additive, optional with legacy-safe defaults)
    grading_mode: str = "symbolic_exact"
    ui_input_type: str = "math_input"
    rounding: dict[str, Any] | None = None
    part_grading_modes: list[str] | None = None
    task_id: str | None = None
    working_mode: str | None = None
    mastery_streak_required: int | None = None
    streak_reset_policy: str | None = None
    calculator_policy: str | None = None
    variable_ledger: list[str] | None = None
    solution_steps_sa_latex: list[str] | None = None
    trap_diagnostics_spec: list[dict[str, Any]] | None = None


class QuestionGenerator(ABC):
    """Abstract base class for deterministic CAPS question generators."""

    @abstractmethod
    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        """Generate a problem instance for node at cognitive_level."""