"""Headless, zero-LLM synthetic-student simulator for 14 days of Grade 9 CAPS homework.

Safety guarantees:
- Never modifies ``axiom_local.db``, ``.env``, Neon PostgreSQL, or any curriculum node files.
- Operates exclusively against a disposable SQLite copy at ``qa/sim_artifacts/axiom_sim.db``.
- Uses FastAPI's in-process ``TestClient`` with zero external network or LLM calls.
- Advances simulated dates strictly through the opt-in ``AXIOM_SIM_CLOCK=1`` clock helper.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import shutil
import sqlite3
import sys
import uuid
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

SOURCE_DB_PATH = REPO_ROOT / "axiom_local.db"
ARTIFACTS_DIR = REPO_ROOT / "qa" / "sim_artifacts"
LOGS_DIR = ARTIFACTS_DIR / "logs"
SIM_DB_PATH = ARTIFACTS_DIR / "axiom_sim.db"
SUMMARY_MD_PATH = ARTIFACTS_DIR / "raw_summary.md"

FIXED_SEED = 20270113
SIM_START_DATE = date(2027, 1, 13)
SIM_DAYS = 14
MAX_ATTEMPTS_PER_DAY = 50
READABILITY_WORD_LIMIT = 40
SAST_TZ = timezone(timedelta(hours=2))

# Official DBE CAPS Grade 9 Term 1 Week 1-2 nodes (Whole Numbers + Ratio, Rate & Proportion)
TERM_1_WEEK_1_2_NODES: tuple[str, ...] = (
    "gr9_num_001",
    "gr9_num_002",
    "gr9_num_003",
    "gr9_num_004",
    "gr9_rat_001",
    "gr9_rat_002",
    "gr9_rat_003",
    "gr9_rat_004",
)


@dataclass(frozen=True, slots=True)
class PersonaProfile:
    """Deterministic behavioural configuration for a synthetic Grade 9 learner."""

    key: str
    display_name: str
    first_try_accuracy: float
    retry_recovery_accuracy: float
    slip_rate: float
    daily_completed_target: int
    daily_served_cap: int
    reads_lesson_notes: bool = False
    is_impatient_guesser: bool = False
    skip_days: frozenset[int] = frozenset()
    prefer_step_by_step_prob: float = 0.5
    min_response_ms: int = 12_000
    max_response_ms: int = 45_000


PERSONAS: tuple[PersonaProfile, ...] = (
    PersonaProfile(
        key="careless_slip_maker",
        display_name="Sim Careless Slip Maker",
        first_try_accuracy=0.80,
        retry_recovery_accuracy=0.92,
        slip_rate=0.25,
        daily_completed_target=8,
        daily_served_cap=16,
        prefer_step_by_step_prob=0.15,
        min_response_ms=10_000,
        max_response_ms=32_000,
    ),
    PersonaProfile(
        key="struggling_perseverer",
        display_name="Sim Struggling Perseverer",
        first_try_accuracy=0.50,
        retry_recovery_accuracy=0.72,
        slip_rate=0.0,
        daily_completed_target=6,
        daily_served_cap=16,
        prefer_step_by_step_prob=0.85,
        min_response_ms=22_000,
        max_response_ms=65_000,
    ),
    PersonaProfile(
        key="impatient_guesser",
        display_name="Sim Impatient Guesser",
        first_try_accuracy=0.06,
        retry_recovery_accuracy=0.08,
        slip_rate=0.0,
        daily_completed_target=8,
        daily_served_cap=10,
        is_impatient_guesser=True,
        prefer_step_by_step_prob=0.30,
        min_response_ms=300,
        max_response_ms=1_800,
    ),
    PersonaProfile(
        key="bored_high_flyer",
        display_name="Sim Bored High Flyer",
        first_try_accuracy=0.96,
        retry_recovery_accuracy=0.98,
        slip_rate=0.0,
        daily_completed_target=12,
        daily_served_cap=16,
        prefer_step_by_step_prob=0.10,
        min_response_ms=7_000,
        max_response_ms=20_000,
    ),
    PersonaProfile(
        key="weak_reader",
        display_name="Sim Weak Reader",
        first_try_accuracy=0.65,
        retry_recovery_accuracy=0.78,
        slip_rate=0.0,
        daily_completed_target=7,
        daily_served_cap=15,
        reads_lesson_notes=True,
        prefer_step_by_step_prob=0.75,
        min_response_ms=20_000,
        max_response_ms=58_000,
    ),
    PersonaProfile(
        key="inconsistent_attender",
        display_name="Sim Inconsistent Attender",
        first_try_accuracy=0.72,
        retry_recovery_accuracy=0.80,
        slip_rate=0.05,
        daily_completed_target=8,
        daily_served_cap=15,
        skip_days=frozenset({3, 4, 5, 9, 10}),
        prefer_step_by_step_prob=0.50,
        min_response_ms=14_000,
        max_response_ms=42_000,
    ),
)

_NUMBER_SET_WRONG_POOLS: tuple[str, ...] = (
    "Q; R",
    "Z; Q; R",
    "N; N0; Z; Q; R",
    "Q'; R",
    "N0; Z; Q; R",
    "Non-Real",
    "Undefined",
)

_IMPATIENT_BAD_INPUTS: tuple[str, ...] = (
    "",
    "   ",
    "idk",
    "???",
    "asdf",
    "0",
    "999999",
    "2^^3",
    "((3+2",
    "1/0",
    "10^9999",
    "x ++ = 5",
    "sin(x)",
    "-42",
)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _format_sa_number(value: float, decimals: int = 1) -> str:
    """Format a number with South African decimal comma and space thousands separators."""
    formatted = f"{value:,.{decimals}f}"
    return formatted.replace(",", " ").replace(".", ",")


def _word_count(text: str) -> int:
    return len(text.split())


def _sample_text(text: str, max_chars: int = 140) -> str:
    collapsed = " ".join(text.split())
    if len(collapsed) <= max_chars:
        return collapsed
    return collapsed[: max_chars - 1].rstrip() + "…"


def _deterministic_uuid(rng: random.Random) -> str:
    return str(uuid.UUID(int=rng.getrandbits(128), version=4))


def _persona_learner_id(persona_key: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_DNS, f"axiom-sim.harvestschools.org.za:{persona_key}")


def prepare_sandbox_database() -> tuple[str, str]:
    """Copy axiom_local.db to qa/sim_artifacts/axiom_sim.db and bring the copy to Alembic head."""
    if not SOURCE_DB_PATH.exists():
        raise FileNotFoundError(
            f"Source SQLite database not found at {SOURCE_DB_PATH}. Cannot create sandbox copy."
        )

    source_sha_before = _sha256_file(SOURCE_DB_PATH)
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    for old_log in LOGS_DIR.glob("*.json"):
        old_log.unlink()

    shutil.copy2(SOURCE_DB_PATH, SIM_DB_PATH)

    sim_db_url = f"sqlite+aiosqlite:///{SIM_DB_PATH.as_posix()}"
    os.environ["DATABASE_URL"] = sim_db_url
    os.environ["AXIOM_SIM_CLOCK"] = "1"
    os.environ["APP_ENV"] = "development"
    os.environ["REQUIRE_AUTH"] = "false"
    os.environ["ENABLE_INSPECTOR_ENDPOINTS"] = "true"
    os.environ["ENABLE_DEV_ROUTES"] = "true"

    from alembic import command
    from alembic.config import Config
    from alembic.script import ScriptDirectory

    alembic_cfg = Config(str(REPO_ROOT / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(REPO_ROOT / "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", sim_db_url)
    alembic_cfg.attributes["configure_logger"] = False
    expected_head = ScriptDirectory.from_config(alembic_cfg).get_current_head()
    if not expected_head:
        raise RuntimeError("Could not resolve Alembic head revision.")

    # Inspect disposable copy to see if alembic_version exists yet.
    with sqlite3.connect(SIM_DB_PATH) as conn:
        tables = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        has_alembic_version = "alembic_version" in tables
        has_profiles = "profiles" in tables

    if not has_alembic_version and has_profiles:
        command.stamp(alembic_cfg, "001_initial_schema")
    command.upgrade(alembic_cfg, "head")

    with sqlite3.connect(SIM_DB_PATH) as conn:
        versions = [
            row[0] for row in conn.execute("SELECT version_num FROM alembic_version")
        ]
    if versions != [expected_head]:
        raise RuntimeError(
            f"Disposable database {SIM_DB_PATH} is at Alembic version {versions!r}, "
            f"expected head {expected_head!r}."
        )

    return source_sha_before, expected_head


def seed_synthetic_learners() -> dict[str, uuid.UUID]:
    """Insert the 6 synthetic Grade 9 learner profiles into the disposable axiom_sim.db."""
    seeded_at = datetime(2027, 1, 13, 5, 0, 0, tzinfo=UTC).isoformat()
    learner_ids: dict[str, uuid.UUID] = {}
    with sqlite3.connect(SIM_DB_PATH) as conn:
        cur = conn.cursor()
        for persona in PERSONAS:
            lid = _persona_learner_id(persona.key)
            learner_ids[persona.key] = lid
            email = f"sim.{persona.key}@harvestschools.org.za"
            cur.execute(
                """
                INSERT OR REPLACE INTO profiles (
                    id, display_name, enrolled_grade, total_xp, placement_completed,
                    email, google_sub, role, cohort_key, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    lid.hex,
                    persona.display_name,
                    9,
                    0,
                    0,
                    email,
                    f"sim-sub-{persona.key}",
                    "student",
                    "default",
                    seeded_at,
                    seeded_at,
                ),
            )
        conn.commit()
    return learner_ids


# ---------------------------------------------------------------------------
# TEST-HARNESS ONLY: Deterministic Answer Derivation
# ---------------------------------------------------------------------------

def _perturb_numeric_token(text: str, delta: int = 1) -> str:
    """Perturb the first numeric token in a South African expression string."""
    match = re.search(r"(?<![A-Za-z0-9_])-?\d+(?:,\d+)?", text)
    if not match:
        return "999"
    token = match.group(0)
    if "," in token:
        whole, frac = token.split(",", 1)
        new_whole = str(int(whole) + delta)
        replacement = f"{new_whole},{frac}"
    else:
        replacement = str(int(token) + delta)
    return text[: match.start()] + replacement + text[match.end() :]


def _inject_decimal_point_slip(raw_input: str, ui_input_type: str) -> str | None:
    """Replace a South African decimal comma with a decimal point (or add .0 on a number)."""
    if ui_input_type in {"single_select_mcq", "multi_select_chips", "sketch_with_self_check"}:
        return None
    if re.search(r"\d,\d", raw_input):
        return re.sub(r"(\d),(\d)", r"\1.\2", raw_input, count=1)
    match = re.search(r"(?<![A-Za-z0-9_])-?\d+", raw_input)
    if match:
        return raw_input[: match.end()] + ".0" + raw_input[match.end() :]
    return None


def _inject_sign_error_slip(
    raw_input: str,
    ui_input_type: str,
    problem: dict[str, Any],
    rng: random.Random,
) -> str:
    """Inject a deterministic sign error (or minor wrong selection on chips/MCQ)."""
    if ui_input_type == "single_select_mcq":
        return _make_wrong_mcq_option(raw_input, problem, rng)
    if ui_input_type == "multi_select_chips":
        return _make_wrong_chips_answer(raw_input, rng)
    if ui_input_type == "multi_line_steps":
        lines = [ln for ln in raw_input.splitlines() if ln.strip()]
        if lines:
            lines[-1] = _flip_first_sign(lines[-1])
            return "\n".join(lines)
    return _flip_first_sign(raw_input)


def _flip_first_sign(text: str) -> str:
    """Flip the sign of the first signed/unsigned numeric value in text."""
    neg_match = re.search(r"-\s*(\d+(?:,\d+)?)", text)
    if neg_match:
        cand = text[: neg_match.start()] + neg_match.group(1) + text[neg_match.end() :]
        if cand != text:
            return cand
    pos_match = re.search(r"(?<![A-Za-z0-9_])([1-9]\d*(?:,\d+)?)", text)
    if pos_match:
        return text[: pos_match.start()] + "-" + pos_match.group(1) + text[pos_match.end() :]
    return _perturb_numeric_token(text, delta=2)


def _make_wrong_mcq_option(
    correct_raw_input: str,
    problem: dict[str, Any],
    rng: random.Random,
) -> str:
    options = problem.get("mc_options") or []
    wrong_ids = [
        str(opt.get("option_id", "")).strip()
        for opt in options
        if str(opt.get("option_id", "")).strip().upper() != correct_raw_input.strip().upper()
    ]
    if wrong_ids:
        return rng.choice(wrong_ids)
    return "D" if correct_raw_input.strip().upper() != "D" else "A"


def _make_wrong_chips_answer(correct_raw_input: str, rng: random.Random) -> str:
    canonical_tokens = {
        tok.strip().lower() for tok in correct_raw_input.split(";") if tok.strip()
    }
    candidates = [
        cand
        for cand in _NUMBER_SET_WRONG_POOLS
        if {tok.strip().lower() for tok in cand.split(";")} != canonical_tokens
    ]
    if candidates:
        return rng.choice(candidates)
    return "Non-Real"


def _make_conceptual_wrong_answer(
    correct_raw_input: str,
    ui_input_type: str,
    problem: dict[str, Any],
    rng: random.Random,
) -> str:
    """Derive a plausible, well-formed wrong answer for the question's input type."""
    if ui_input_type == "single_select_mcq":
        return _make_wrong_mcq_option(correct_raw_input, problem, rng)
    if ui_input_type == "multi_select_chips":
        return _make_wrong_chips_answer(correct_raw_input, rng)
    if ui_input_type == "two_box_bounds":
        parts = [p.strip() for p in correct_raw_input.split(";")]
        if len(parts) == 2 and all(re.fullmatch(r"-?\d+", p) for p in parts):
            shift = rng.choice((-1, 1, 2))
            return f"{int(parts[0]) + shift}; {int(parts[1]) + shift}"
    if ui_input_type == "multi_part_inputs":
        parts = [p.strip() for p in correct_raw_input.split(";")]
        if parts:
            parts[0] = _perturb_numeric_token(parts[0], delta=rng.choice((-2, -1, 1, 2)))
            return "; ".join(parts)
    if ui_input_type == "multi_line_steps":
        lines = [ln for ln in correct_raw_input.splitlines() if ln.strip()]
        if lines:
            lines[-1] = _perturb_numeric_token(lines[-1], delta=rng.choice((-2, 1, 3)))
            return "\n".join(lines)
    delta = rng.choice((-3, -1, 1, 2, 4))
    wrong = _perturb_numeric_token(correct_raw_input, delta=delta)
    if wrong.strip() == correct_raw_input.strip():
        return "-999"
    return wrong


def _make_impatient_guess(
    ui_input_type: str,
    problem: dict[str, Any],
    rng: random.Random,
    intercept_count_on_question: int,
) -> str:
    """Generate rapid blank, random, or malformed inputs for the impatient_guesser persona."""
    if intercept_count_on_question >= 2:
        # After two format warnings, an impatient learner slams a plain number or option.
        if ui_input_type == "single_select_mcq":
            return _make_wrong_mcq_option("", problem, rng)
        return rng.choice(("0", "1", "999", "-5"))
    if ui_input_type == "single_select_mcq" and rng.random() < 0.45:
        options = problem.get("mc_options") or []
        if options:
            return str(rng.choice(options).get("option_id", "A"))
    return rng.choice(_IMPATIENT_BAD_INPUTS)


def _build_anchor_answers(
    canonical_anchors: list[dict[str, Any]] | None,
    *,
    is_correct: bool,
) -> list[dict[str, str]] | None:
    if not canonical_anchors:
        return None
    answers: list[dict[str, str]] = []
    for idx, anchor in enumerate(canonical_anchors):
        x_val = str(anchor["canonical_x"]).replace(".", ",")
        y_val = str(anchor["canonical_y"]).replace(".", ",")
        if not is_correct and idx == 0:
            y_val = _perturb_numeric_token(y_val, delta=2)
        answers.append(
            {
                "anchor_id": str(anchor["anchor_id"]),
                "x": x_val,
                "y": y_val,
            }
        )
    return answers


def _template_identifier(problem: dict[str, Any]) -> str:
    node_id = str(problem.get("node_id") or "unknown")
    task_id = problem.get("task_id")
    sub_variant = problem.get("sub_variant")
    if task_id:
        base = f"{node_id}:{task_id}"
        return f"{base}:{sub_variant}" if sub_variant else base
    kp = problem.get("cognitive_level", 1)
    return f"{node_id}:kp{kp}"


def _first_unmastered_kp_from_dashboard(
    dashboard: dict[str, Any],
    node_id: str,
) -> int:
    passes_by_kp = (dashboard.get("kp_passes_by_node") or {}).get(node_id) or {}
    targets_by_kp = (dashboard.get("kp_targets_by_node") or {}).get(node_id) or {}
    for kp in (1, 2, 3, 4):
        kp_key = str(kp)
        passed = int(passes_by_kp.get(kp_key, passes_by_kp.get(kp, 0)) or 0)
        target = int(targets_by_kp.get(kp_key, targets_by_kp.get(kp, 5)) or 5)
        if passed < target:
            return kp
    return 4


def _pick_next_request_params(
    *,
    persona: PersonaProfile,
    day: int,
    questions_served_today: int,
    dashboard: dict[str, Any],
    learner_id: uuid.UUID,
    seed: int,
) -> dict[str, Any]:
    """Choose the next /v1/practice/next query parameters for a realistic homework flow."""
    base_params: dict[str, Any] = {
        "learner_id": str(learner_id),
        "seed": seed,
    }

    # Priority 1: Due FSRS spaced repetition reviews take precedence.
    due_reviews = dashboard.get("due_review_node_ids") or []
    if due_reviews:
        return base_params

    lessons = dashboard.get("lessons") or []
    lesson_by_id = {str(card["node_id"]): card for card in lessons}

    # Special re-entry check for inconsistent_attender on return days (Day 6 and Day 11):
    # jump directly into a class-unlocked topic ahead of unmastered prerequisites.
    if persona.key == "inconsistent_attender" and day in {6, 11} and questions_served_today < 3:
        reentry_candidates = (
            ("gr9_num_003", "gr9_num_004", "gr9_rat_001")
            if day == 6
            else ("gr9_rat_001", "gr9_rat_002", "gr9_num_004")
        )
        for nid in reentry_candidates:
            card = lesson_by_id.get(nid)
            if card and card.get("teacher_unlocked") and card.get("status") != "MASTERED":
                kp = _first_unmastered_kp_from_dashboard(dashboard, nid)
                return {**base_params, "node_id": nid, "cognitive_level": kp}

    # Priority 2: Work in CAPS ATP order through Term 1 Week 1-2 class-unlocked topics.
    for nid in TERM_1_WEEK_1_2_NODES:
        card = lesson_by_id.get(nid)
        if card and card.get("status") != "MASTERED":
            kp = _first_unmastered_kp_from_dashboard(dashboard, nid)
            return {**base_params, "node_id": nid, "cognitive_level": kp}

    # Priority 3: Once all Week 1-2 topics are mastered, follow the adaptive DAG router.
    return base_params


def _record_readability_if_over_limit(
    flags: list[dict[str, Any]],
    *,
    node_id: str,
    source: str,
    text: str | None,
) -> None:
    if not text or not text.strip():
        return
    wc = _word_count(text)
    if wc > READABILITY_WORD_LIMIT:
        flags.append(
            {
                "node_id": node_id,
                "source": source,
                "word_count": wc,
                "text_sample": _sample_text(text),
            }
        )


def _record_http_error(
    errors: list[dict[str, Any]],
    *,
    status_code: int,
    endpoint: str,
    response_text: str,
) -> None:
    errors.append(
        {
            "status_code": status_code,
            "endpoint": endpoint,
            "response_excerpt": _sample_text(response_text, max_chars=180),
        }
    )


def _write_day_log(day_record: dict[str, Any]) -> Path:
    persona_key = str(day_record["persona"])
    day_num = int(day_record["day"])
    out_path = LOGS_DIR / f"{persona_key}_day_{day_num:02d}.json"
    out_path.write_text(
        json.dumps(day_record, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return out_path


def _build_skipped_day_record(persona: PersonaProfile, day: int, sim_date: date) -> dict[str, Any]:
    return {
        "persona": persona.key,
        "day": day,
        "simulated_date": sim_date.isoformat(),
        "skipped": True,
        "nodes_served": [],
        "questions_served": 0,
        "questions_attempted": 0,
        "questions_completed": 0,
        "first_try_correct": 0,
        "back_to_back_template_repeats": {"count": 0, "repeated_templates": []},
        "slip_banner_triggers": {"count": 0, "banner_samples": []},
        "socratic_turns": {"count": 0, "turns": []},
        "readability_flags": [],
        "http_errors": [],
        "hit_loop_cap": False,
        "estimated_classroom_minutes_range": {"low": 0.0, "high": 0.0},
    }


def _simulate_persona_day(
    *,
    client: Any,
    set_sim_now: Any,
    persona: PersonaProfile,
    persona_index: int,
    learner_id: uuid.UUID,
    day: int,
    sim_date: date,
    rng: random.Random,
) -> dict[str, Any]:
    if day in persona.skip_days:
        return _build_skipped_day_record(persona, day, sim_date)

    # Start homework at 15:30 SAST (staggered by 10 min per learner)
    current_utc = datetime(
        sim_date.year,
        sim_date.month,
        sim_date.day,
        15,
        30,
        0,
        tzinfo=SAST_TZ,
    ).astimezone(UTC) + timedelta(minutes=persona_index * 10)
    set_sim_now(current_utc)

    nodes_served: list[str] = []
    questions_served = 0
    questions_attempted = 0
    questions_completed = 0
    first_try_correct = 0
    submit_attempts = 0
    hit_loop_cap = False

    repeated_templates: list[str] = []
    prev_fresh_template_id: str | None = None

    slip_banner_count = 0
    slip_banner_samples: list[str] = []
    socratic_turns: list[dict[str, Any]] = []
    readability_flags: list[dict[str, Any]] = []
    http_errors: list[dict[str, Any]] = []
    lesson_notes_checked_today: set[str] = set()

    def _fetch_dashboard() -> dict[str, Any] | None:
        set_sim_now(current_utc)
        resp = client.get(
            "/v1/practice/dashboard",
            params={"learner_id": str(learner_id)},
        )
        if resp.status_code >= 400:
            _record_http_error(
                http_errors,
                status_code=resp.status_code,
                endpoint="GET /v1/practice/dashboard",
                response_text=resp.text,
            )
            return None
        return resp.json()

    dashboard = _fetch_dashboard()
    if dashboard is None:
        return {
            "persona": persona.key,
            "day": day,
            "simulated_date": sim_date.isoformat(),
            "skipped": False,
            "nodes_served": [],
            "questions_served": 0,
            "questions_attempted": 0,
            "questions_completed": 0,
            "first_try_correct": 0,
            "back_to_back_template_repeats": {"count": 0, "repeated_templates": []},
            "slip_banner_triggers": {"count": 0, "banner_samples": []},
            "socratic_turns": {"count": 0, "turns": []},
            "readability_flags": [],
            "http_errors": http_errors,
            "hit_loop_cap": False,
            "estimated_classroom_minutes_range": {"low": 0.0, "high": 0.0},
        }

    pending_next_problem: dict[str, Any] | None = None
    seed_counter = (day * 1_000) + (persona_index * 100) + 1

    while (
        questions_completed < persona.daily_completed_target
        and questions_served < persona.daily_served_cap
        and submit_attempts < MAX_ATTEMPTS_PER_DAY
    ):
        if pending_next_problem is not None:
            problem = pending_next_problem
            pending_next_problem = None
            is_fresh_lesson_question = problem.get("fsm_state") == "S0_ACTIVE"
        else:
            dashboard = _fetch_dashboard()
            if dashboard is None:
                break
            seed_counter += 1
            next_params = _pick_next_request_params(
                persona=persona,
                day=day,
                questions_served_today=questions_served,
                dashboard=dashboard,
                learner_id=learner_id,
                seed=seed_counter,
            )
            set_sim_now(current_utc)
            next_resp = client.get("/v1/practice/next", params=next_params)
            if next_resp.status_code >= 400:
                _record_http_error(
                    http_errors,
                    status_code=next_resp.status_code,
                    endpoint="GET /v1/practice/next",
                    response_text=next_resp.text,
                )
                break
            problem = next_resp.json()
            is_fresh_lesson_question = True

        problem_instance_id = problem.get("problem_instance_id")
        node_id = problem.get("node_id")
        if not problem_instance_id or not node_id:
            break

        questions_served += 1
        if node_id not in nodes_served:
            nodes_served.append(node_id)

        template_id = _template_identifier(problem)
        if is_fresh_lesson_question:
            if prev_fresh_template_id is not None and template_id == prev_fresh_template_id:
                repeated_templates.append(template_id)
            prev_fresh_template_id = template_id

        # Weak reader explicitly opens the node lesson note once per node per day
        if persona.reads_lesson_notes and node_id not in lesson_notes_checked_today:
            lesson_notes_checked_today.add(node_id)
            set_sim_now(current_utc)
            lesson_resp = client.get(f"/v1/curriculum/nodes/{node_id}/lesson")
            if lesson_resp.status_code >= 400:
                _record_http_error(
                    http_errors,
                    status_code=lesson_resp.status_code,
                    endpoint=f"GET /v1/curriculum/nodes/{node_id}/lesson",
                    response_text=lesson_resp.text,
                )
            else:
                lesson_md = lesson_resp.json().get("lesson_markdown") or ""
                _record_readability_if_over_limit(
                    readability_flags,
                    node_id=node_id,
                    source="lesson_note",
                    text=lesson_md,
                )

        # TEST-HARNESS ONLY: Fetch server canonical answer for deterministic right/wrong crafting
        set_sim_now(current_utc)
        insp_resp = client.get(
            "/v1/practice/inspector/answer",
            params={"problem_instance_id": str(problem_instance_id)},
        )
        if insp_resp.status_code >= 400:
            _record_http_error(
                http_errors,
                status_code=insp_resp.status_code,
                endpoint="GET /v1/practice/inspector/answer",
                response_text=insp_resp.text,
            )
            break
        inspector_data = insp_resp.json()
        ui_input_type = str(
            inspector_data.get("ui_input_type") or problem.get("ui_input_type") or "math_input"
        )
        correct_raw_input = str(inspector_data.get("raw_input") or "")
        expected_reason_code = inspector_data.get("expected_reason_code")
        canonical_anchors = inspector_data.get("canonical_anchors")

        # Per-problem attempt loop
        attempt_index = 0
        intercept_count_on_question = 0
        question_was_attempted = False
        had_decimal_slip_on_attempt1 = False
        had_sign_slip_on_attempt1 = False
        retry_fork_active = False
        slip_retry_available = False
        current_fsm_state = str(problem.get("fsm_state") or "S0_ACTIVE")

        while True:
            if submit_attempts >= MAX_ATTEMPTS_PER_DAY:
                hit_loop_cap = True
                break

            attempt_index += 1
            think_ms = rng.randint(persona.min_response_ms, persona.max_response_ms)
            current_utc = current_utc + timedelta(milliseconds=think_ms)
            set_sim_now(current_utc)

            use_slip_retry_flag = False
            send_reason_code = expected_reason_code
            send_anchor_answers: list[dict[str, str]] | None = None

            if persona.is_impatient_guesser:
                if retry_fork_active and slip_retry_available and rng.random() < 0.5:
                    use_slip_retry_flag = True
                if rng.random() < persona.first_try_accuracy:
                    raw_answer = correct_raw_input
                    send_anchor_answers = _build_anchor_answers(canonical_anchors, is_correct=True)
                else:
                    raw_answer = _make_impatient_guess(
                        ui_input_type, problem, rng, intercept_count_on_question
                    )
                    send_anchor_answers = _build_anchor_answers(canonical_anchors, is_correct=False)
            elif attempt_index == 1:
                # Attempt 1: check careless slip injection first, then conceptual accuracy
                if persona.slip_rate > 0.0 and rng.random() < persona.slip_rate:
                    decimal_slip = _inject_decimal_point_slip(correct_raw_input, ui_input_type)
                    if decimal_slip is not None and rng.random() < 0.45:
                        raw_answer = decimal_slip
                        had_decimal_slip_on_attempt1 = True
                        send_anchor_answers = _build_anchor_answers(
                            canonical_anchors, is_correct=True
                        )
                    else:
                        raw_answer = _inject_sign_error_slip(
                            correct_raw_input, ui_input_type, problem, rng
                        )
                        had_sign_slip_on_attempt1 = True
                        send_anchor_answers = _build_anchor_answers(
                            canonical_anchors, is_correct=False
                        )
                else:
                    kp = int(problem.get("cognitive_level") or 1)
                    # Slight accuracy gradient on higher cognitive levels for struggling_perseverer
                    eff_acc = persona.first_try_accuracy
                    if persona.key == "struggling_perseverer":
                        eff_acc = {1: 0.53, 2: 0.50, 3: 0.48, 4: 0.46}.get(kp, 0.50)
                    if rng.random() < eff_acc:
                        raw_answer = correct_raw_input
                        send_anchor_answers = _build_anchor_answers(
                            canonical_anchors, is_correct=True
                        )
                    else:
                        raw_answer = _make_conceptual_wrong_answer(
                            correct_raw_input, ui_input_type, problem, rng
                        )
                        send_anchor_answers = _build_anchor_answers(
                            canonical_anchors, is_correct=False
                        )
            elif had_decimal_slip_on_attempt1 and intercept_count_on_question > 0:
                # Learner immediately fixes the decimal point to a South African comma
                had_decimal_slip_on_attempt1 = False
                raw_answer = correct_raw_input
                send_anchor_answers = _build_anchor_answers(canonical_anchors, is_correct=True)
            else:
                # Retry after a miss: decide between 1-slip retry fork (Path B) and step-by-step (Path A)
                if retry_fork_active and slip_retry_available:
                    choose_step_by_step = (
                        not had_sign_slip_on_attempt1
                        and rng.random() < persona.prefer_step_by_step_prob
                    )
                    if choose_step_by_step:
                        set_sim_now(current_utc)
                        rc_resp = client.post(
                            "/v1/practice/retry-choice",
                            json={
                                "learner_id": str(learner_id),
                                "problem_instance_id": str(problem_instance_id),
                                "choice": "step_by_step",
                            },
                        )
                        if rc_resp.status_code >= 400:
                            _record_http_error(
                                http_errors,
                                status_code=rc_resp.status_code,
                                endpoint="POST /v1/practice/retry-choice",
                                response_text=rc_resp.text,
                            )
                        else:
                            rc_data = rc_resp.json()
                            current_fsm_state = str(
                                rc_data.get("fsm_state") or "S1_SOCRATIC_RETRY"
                            )
                            retry_fork_active = False
                            slip_retry_available = False
                            rc_prompt = rc_data.get("socratic_prompt")
                            if rc_prompt:
                                wc = _word_count(rc_prompt)
                                socratic_turns.append(
                                    {
                                        "node_id": node_id,
                                        "word_count": wc,
                                        "text_sample": _sample_text(rc_prompt),
                                    }
                                )
                                _record_readability_if_over_limit(
                                    readability_flags,
                                    node_id=node_id,
                                    source="socratic_prompt",
                                    text=rc_prompt,
                                )
                    else:
                        use_slip_retry_flag = True

                recover_prob = 0.96 if had_sign_slip_on_attempt1 else persona.retry_recovery_accuracy
                had_sign_slip_on_attempt1 = False
                if rng.random() < recover_prob:
                    raw_answer = correct_raw_input
                    send_anchor_answers = _build_anchor_answers(canonical_anchors, is_correct=True)
                else:
                    raw_answer = _make_conceptual_wrong_answer(
                        correct_raw_input, ui_input_type, problem, rng
                    )
                    send_anchor_answers = _build_anchor_answers(canonical_anchors, is_correct=False)

            submit_payload: dict[str, Any] = {
                "learner_id": str(learner_id),
                "problem_instance_id": str(problem_instance_id),
                "raw_input": raw_answer,
                "is_slip_retry": use_slip_retry_flag,
                "retry_mode": "slip_retry" if use_slip_retry_flag else "default",
                "response_time_ms": think_ms,
                "event_id": _deterministic_uuid(rng),
                "client_timestamp": current_utc.isoformat(),
            }
            if send_reason_code:
                submit_payload["reason_code"] = send_reason_code
            if send_anchor_answers is not None:
                submit_payload["anchor_answers"] = send_anchor_answers

            submit_attempts += 1
            if not question_was_attempted:
                questions_attempted += 1
                question_was_attempted = True

            set_sim_now(current_utc)
            sub_resp = client.post("/v1/practice/submit", json=submit_payload)
            if sub_resp.status_code >= 400:
                _record_http_error(
                    http_errors,
                    status_code=sub_resp.status_code,
                    endpoint="POST /v1/practice/submit",
                    response_text=sub_resp.text,
                )
                break

            sub_data = sub_resp.json()
            eval_status = str(sub_data.get("evaluation_status") or "")
            is_correct = bool(sub_data.get("is_correct"))
            current_fsm_state = str(sub_data.get("fsm_state") or current_fsm_state)
            retry_fork_active = bool(sub_data.get("retry_fork_active"))
            slip_retry_available = bool(sub_data.get("slip_retry_available"))

            # Track 1-slip retry banner triggers
            banner_text = sub_data.get("slip_retry_banner")
            if banner_text:
                slip_banner_count += 1
                if banner_text not in slip_banner_samples and len(slip_banner_samples) < 5:
                    slip_banner_samples.append(banner_text)
                _record_readability_if_over_limit(
                    readability_flags,
                    node_id=node_id,
                    source="slip_retry_banner",
                    text=banner_text,
                )

            # Track feedback readability
            feedback_text = sub_data.get("feedback_sa_latex")
            _record_readability_if_over_limit(
                readability_flags,
                node_id=node_id,
                source="feedback_banner",
                text=feedback_text,
            )

            # Track Socratic prompts surfaced by /submit
            soc_prompt = sub_data.get("socratic_prompt")
            if soc_prompt:
                wc = _word_count(soc_prompt)
                socratic_turns.append(
                    {
                        "node_id": node_id,
                        "word_count": wc,
                        "text_sample": _sample_text(soc_prompt),
                    }
                )
                _record_readability_if_over_limit(
                    readability_flags,
                    node_id=node_id,
                    source="socratic_prompt",
                    text=soc_prompt,
                )

            if eval_status == "FORMAT_INTERCEPT":
                intercept_count_on_question += 1
                continue

            if is_correct and attempt_index == 1 and intercept_count_on_question == 0:
                first_try_correct += 1

            # Complete Option B pen-and-paper sketch self-check when prompted
            if sub_data.get("awaiting_self_check"):
                self_check_items = sub_data.get("self_check_items") or []
                check_ids = [str(item["check_id"]) for item in self_check_items if "check_id" in item]
                matched = persona.key != "struggling_perseverer" or rng.random() < 0.7
                sc_resp = client.post(
                    "/v1/practice/sketch-self-check",
                    json={
                        "session_id": str(problem_instance_id),
                        "attempt_id": str(sub_data["event_id"]),
                        "outcome": "matched" if matched else "mismatch",
                        "checked_ids": check_ids if matched else check_ids[:1],
                        "failed_check_ids": [] if matched else check_ids[1:],
                        "learner_id": str(learner_id),
                    },
                )
                if sc_resp.status_code >= 400:
                    _record_http_error(
                        http_errors,
                        status_code=sc_resp.status_code,
                        endpoint="POST /v1/practice/sketch-self-check",
                        response_text=sc_resp.text,
                    )
                else:
                    sc_data = sc_resp.json()
                    if sc_data.get("next_problem"):
                        pending_next_problem = sc_data["next_problem"]

            next_prob = sub_data.get("next_problem")
            if next_prob is not None:
                if is_correct:
                    questions_completed += 1
                pending_next_problem = next_prob
                break

            if current_fsm_state == "COMPLETED":
                if is_correct:
                    questions_completed += 1
                break

        if hit_loop_cap:
            break

    socratic_count = len(socratic_turns)
    est_low = round(questions_served * 1.5 + socratic_count * 0.75, 2)
    est_high = round(questions_served * 2.5 + socratic_count * 1.25, 2)

    return {
        "persona": persona.key,
        "day": day,
        "simulated_date": sim_date.isoformat(),
        "skipped": False,
        "nodes_served": nodes_served,
        "questions_served": questions_served,
        "questions_attempted": questions_attempted,
        "questions_completed": questions_completed,
        "first_try_correct": first_try_correct,
        "back_to_back_template_repeats": {
            "count": len(repeated_templates),
            "repeated_templates": repeated_templates,
        },
        "slip_banner_triggers": {
            "count": slip_banner_count,
            "banner_samples": slip_banner_samples,
        },
        "socratic_turns": {
            "count": socratic_count,
            "turns": socratic_turns,
        },
        "readability_flags": readability_flags,
        "http_errors": http_errors,
        "hit_loop_cap": hit_loop_cap,
        "estimated_classroom_minutes_range": {
            "low": est_low,
            "high": est_high,
        },
    }


def _generate_raw_summary_markdown(
    all_logs: dict[str, list[dict[str, Any]]],
    *,
    alembic_head: str,
) -> str:
    """Build qa/sim_artifacts/raw_summary.md in South African / British English with decimal commas."""
    lines: list[str] = [
        "# Synthetic-Student 14-Day Simulation Summary (Pre-Pilot Estimate)",
        "",
        f"- **Simulated Window:** {SIM_START_DATE.isoformat()} to "
        f"{(SIM_START_DATE + timedelta(days=SIM_DAYS - 1)).isoformat()} ({SIM_DAYS} days)",
        f"- **Fixed Seed:** `{FIXED_SEED}` (100% deterministic, zero LLM tokens)",
        f"- **Sandbox Database:** `qa/sim_artifacts/axiom_sim.db` (Alembic head `{alembic_head}`)",
        f"- **Term 1 Week 1–2 Class Unlocks Enabled:** {', '.join(f'`{nid}`' for nid in TERM_1_WEEK_1_2_NODES)}",
        "- **Important Note:** Estimated daily classroom minutes are a **provisional pre-pilot estimate** "
        "computed strictly from workload counts (`low = questions_served × 1,5 + socratic_turns × 0,75`; "
        "`high = questions_served × 2,5 + socratic_turns × 1,25`) and have not yet been calibrated against live classroom timings.",
        "",
        "## Workload & Telemetry Summary Across 6 Synthetic Personas",
        "",
        "| Persona | Active Days | Questions Completed | Avg Daily Questions Served | "
        "Est. Daily Classroom Minutes (Pre-Pilot Estimate) | HTTP Errors | Loop-Cap Hits | "
        "Back-to-Back Repeats | 1-Slip Banner Triggers | Socratic Turns | Readability Flags (>40 words) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    all_http_errors: list[str] = []
    all_loop_caps: list[str] = []
    repeat_counts_by_template: dict[str, int] = {}

    for persona in PERSONAS:
        days = all_logs[persona.key]
        active_days = [d for d in days if not d["skipped"]]
        active_count = len(active_days)
        total_completed = sum(d["questions_completed"] for d in active_days)
        total_served = sum(d["questions_served"] for d in active_days)
        avg_served = total_served / active_count if active_count else 0.0
        avg_low = (
            sum(d["estimated_classroom_minutes_range"]["low"] for d in active_days) / active_count
            if active_count
            else 0.0
        )
        avg_high = (
            sum(d["estimated_classroom_minutes_range"]["high"] for d in active_days) / active_count
            if active_count
            else 0.0
        )
        http_err_count = sum(len(d["http_errors"]) for d in days)
        loop_cap_count = sum(1 for d in days if d["hit_loop_cap"])
        repeat_count = sum(d["back_to_back_template_repeats"]["count"] for d in days)
        slip_count = sum(d["slip_banner_triggers"]["count"] for d in days)
        socratic_count = sum(d["socratic_turns"]["count"] for d in days)
        readability_count = sum(len(d["readability_flags"]) for d in days)

        est_range_str = f"{_format_sa_number(avg_low, 1)}–{_format_sa_number(avg_high, 1)} min"
        lines.append(
            f"| `{persona.key}` | {active_count} | {total_completed} | "
            f"{_format_sa_number(avg_served, 1)} | {est_range_str} | {http_err_count} | "
            f"{loop_cap_count} | {repeat_count} | {slip_count} | {socratic_count} | {readability_count} |"
        )

        for d in days:
            for err in d["http_errors"]:
                all_http_errors.append(
                    f"`{persona.key}` Day {d['day']:02d} ({d['simulated_date']}): "
                    f"HTTP {err['status_code']} on `{err['endpoint']}` — {err['response_excerpt']}"
                )
            if d["hit_loop_cap"]:
                nodes_str = ", ".join(f"`{n}`" for n in d["nodes_served"]) or "none"
                all_loop_caps.append(
                    f"`{persona.key}` Day {d['day']:02d} ({d['simulated_date']}): "
                    f"hit 50-attempt cap on nodes {nodes_str}"
                )
            for tpl in d["back_to_back_template_repeats"]["repeated_templates"]:
                repeat_counts_by_template[tpl] = repeat_counts_by_template.get(tpl, 0) + 1

    lines.extend(["", "## Immediate Engineering Flags", ""])

    if all_http_errors:
        lines.append(f"- **HTTP Errors ({len(all_http_errors)}):**")
        for item in all_http_errors[:15]:
            lines.append(f"  - {item}")
        if len(all_http_errors) > 15:
            lines.append(f"  - … and {len(all_http_errors) - 15} more (see daily JSON logs).")
    else:
        lines.append("- **HTTP Errors:** None (0 errors across all 6 personas × 14 days).")

    if all_loop_caps:
        lines.append(f"- **Loop-Cap Hits ({len(all_loop_caps)}):**")
        for item in all_loop_caps:
            lines.append(f"  - {item}")
    else:
        lines.append("- **Loop-Cap Hits:** None (0 hits on the 50-attempt daily safety cap).")

    if repeat_counts_by_template:
        sorted_repeats = sorted(
            repeat_counts_by_template.items(), key=lambda kv: (-kv[1], kv[0])
        )
        total_repeats = sum(repeat_counts_by_template.values())
        lines.append(
            f"- **Back-to-Back Template Repeats ({total_repeats} total across "
            f"{len(sorted_repeats)} templates):**"
        )
        for tpl, count in sorted_repeats:
            node_id = tpl.split(":", maxsplit=1)[0]
            lines.append(f"  - `{node_id}` (`{tpl}`): {count} back-to-back repeat(s)")
    else:
        lines.append("- **Back-to-Back Template Repeats:** None detected.")

    lines.append("")
    return "\n".join(lines)


def run_simulation() -> None:
    """Execute the full 6-persona × 14-day synthetic-student simulation against axiom_sim.db."""
    source_sha_before, alembic_head = prepare_sandbox_database()
    learner_ids = seed_synthetic_learners()

    from app.config import get_settings
    from app.core.clock import set_sim_now
    from app.main import app
    from fastapi.testclient import TestClient

    get_settings.cache_clear()
    settings = get_settings()
    if SIM_DB_PATH.as_posix() not in settings.database_url:
        raise RuntimeError(
            f"Safety abort: DATABASE_URL ({settings.database_url!r}) does not point to {SIM_DB_PATH}."
        )
    if "axiom_local.db" in settings.database_url or "postgresql" in settings.database_url.lower():
        raise RuntimeError(
            f"Safety abort: DATABASE_URL ({settings.database_url!r}) points to a protected database."
        )

    # Create one isolated RNG per persona derived deterministically from FIXED_SEED
    master_rng = random.Random(FIXED_SEED)
    persona_rngs = {
        persona.key: random.Random(master_rng.randint(1, 2**31 - 1))
        for persona in PERSONAS
    }

    all_logs: dict[str, list[dict[str, Any]]] = {p.key: [] for p in PERSONAS}

    try:
        # Set clock to Day 1 morning before starting FastAPI lifespan & enabling class unlocks
        set_sim_now(datetime(2027, 1, 13, 5, 30, 0, tzinfo=UTC))
        with TestClient(app) as client:
            for nid in TERM_1_WEEK_1_2_NODES:
                unlock_resp = client.put(
                    f"/v1/teacher/class-unlocks/{nid}",
                    json={"unlocked": True, "grade": 9, "cohort_key": "default"},
                )
                if unlock_resp.status_code != 200:
                    raise RuntimeError(
                        f"Failed to enable class unlock for {nid}: "
                        f"HTTP {unlock_resp.status_code} {unlock_resp.text}"
                    )

            for day in range(1, SIM_DAYS + 1):
                sim_date = SIM_START_DATE + timedelta(days=day - 1)
                for idx, persona in enumerate(PERSONAS):
                    day_record = _simulate_persona_day(
                        client=client,
                        set_sim_now=set_sim_now,
                        persona=persona,
                        persona_index=idx,
                        learner_id=learner_ids[persona.key],
                        day=day,
                        sim_date=sim_date,
                        rng=persona_rngs[persona.key],
                    )
                    all_logs[persona.key].append(day_record)
                    _write_day_log(day_record)
    finally:
        set_sim_now(None)

    summary_md = _generate_raw_summary_markdown(all_logs, alembic_head=alembic_head)
    SUMMARY_MD_PATH.write_text(summary_md, encoding="utf-8")

    # Safety assertion: confirm axiom_local.db was never modified
    source_sha_after = _sha256_file(SOURCE_DB_PATH)
    if source_sha_after != source_sha_before:
        raise RuntimeError("Safety violation: axiom_local.db checksum changed during simulation!")

    print(
        f"Simulation complete: {len(PERSONAS)} personas x {SIM_DAYS} days -> "
        f"{SUMMARY_MD_PATH.relative_to(REPO_ROOT)}"
    )


if __name__ == "__main__":
    run_simulation()
