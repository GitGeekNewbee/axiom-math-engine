from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["critical", "high", "medium", "low"]
Verdict = Literal["SHIP", "INSPECT", "BLOCK"]


class IssueItem(BaseModel):
    agent: str = Field(description="Name of the agent raising the issue.")
    severity: Severity
    category: str = Field(description="e.g. grading_leak, efal_jargon, caps_notation, step_gap, low_entropy")
    location: str = Field(description="task_id, seed number, or lesson.md section.")
    summary: str = Field(description="Concise description of the defect.")
    fix_instruction: str = Field(description="Exact, actionable fix for Antigravity.")


class BlindSolveItem(BaseModel):
    seed: int
    task_id: str
    computed_answer: str = Field(description="Independent final answer solved from prompt alone.")
    reasoning_brief: str = Field(description="Short 1-2 line verification.")


class BlindSolverReport(BaseModel):
    solutions: list[BlindSolveItem]


class LearnerAuditReport(BaseModel):
    grade_level_fit: Literal["appropriate", "too_complex", "too_simple"]
    jargon_flags: list[IssueItem]
    instruction_clarity_flags: list[IssueItem]
    cognitive_leap_flags: list[IssueItem]


class ExaminerAuditReport(BaseModel):
    learning_gain_score: int = Field(description="1 to 5 score for mastery progression from Q1 to Q5.")
    caps_notation_flags: list[IssueItem]
    depth_and_scaffolding_flags: list[IssueItem]
    distractor_and_solution_flags: list[IssueItem]


class NodeQAReport(BaseModel):
    node_id: str
    grade: int
    verdict: Verdict
    deterministic_pass: bool
    blind_solver_agreement_pct: float
    unique_answer_ratio: float
    total_critical: int
    total_high: int
    total_medium: int
    issues: list[IssueItem]