#!/usr/bin/env python3
"""Stage 2 evidence-locked Gemini Flash critic for synthetic-student QA logs.

Reads the daily JSON transcripts written by ``qa/sim_students.py`` in
``qa/sim_artifacts/logs/``, evaluates each active persona-day with Gemini Flash
using a compact persona card and short rolling multi-day memory, and compiles
an evidence-locked Markdown diagnostic report (defaulting to
``qa/sim_artifacts/sim_report_run1.md``).

Safety guarantees:
- Read-only against ``qa/sim_artifacts/logs/`` and ``.env``.
- Never modifies ``axiom_local.db``, ``.env``, backend ``app/`` files,
  curriculum node files, or ``qa/sim_students.py``.
- Reuses the repository's existing ``google-genai`` SDK, ``GEMINI_API_KEY``,
  Gemini Flash model chain, and retry/backoff patterns from ``scripts/qa_swarm.py``.
- Skips API calls deterministically on ``skipped: true`` days while carrying
  ``"Skipped yesterday"`` into the next active day's rolling context.

Usage:
    python qa/sim_critic.py
    python qa/sim_critic.py --limit-days 1 --output qa/sim_artifacts/sim_report_dryrun.md
    python qa/sim_critic.py --output qa/sim_artifacts/sim_report_run2.md
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Literal

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(REPO_ROOT / ".env")
load_dotenv()

from google import genai  # noqa: E402
from google.genai import types  # noqa: E402
from pydantic import BaseModel, Field, ValidationError  # noqa: E402

# ---------------------------------------------------------------------------
# Constants & Configuration (matching scripts/qa_swarm.py)
# ---------------------------------------------------------------------------

MODEL_NAME = "gemini-3.8-flash"
FALLBACK_MODEL_CHAIN: tuple[str, ...] = (
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
)

DEFAULT_LOGS_DIR = REPO_ROOT / "qa" / "sim_artifacts" / "logs"
DEFAULT_OUTPUT_PATH = REPO_ROOT / "qa" / "sim_artifacts" / "sim_report_run1.md"
READABILITY_WORD_LIMIT = 40
SAST_TZ = timezone(timedelta(hours=2))

PERSONA_ORDER: tuple[str, ...] = (
    "careless_slip_maker",
    "struggling_perseverer",
    "impatient_guesser",
    "bored_high_flyer",
    "weak_reader",
    "inconsistent_attender",
)

# Short behavioural persona cards (strictly < 150 words each; ~55-75 words)
PERSONA_CARDS: dict[str, str] = {
    "careless_slip_maker": (
        "Grade 9 South African learner who understands most CAPS concepts "
        "(80% first-try accuracy; 92% retry recovery) but makes quick sign or "
        "arithmetic slips on roughly 25% of errors. Works fairly briskly "
        "(target 8 completed questions per day) and rarely chooses step-by-step "
        "scaffolding (15%). Easily irritated by repetitive drilling on topics "
        "already understood or repetitive error banners."
    ),
    "struggling_perseverer": (
        "Grade 9 South African learner who finds CAPS maths difficult "
        "(50% first-try accuracy; 72% retry recovery) yet perseveres through "
        "hints and step-by-step scaffolding (chooses step-by-step 85% of the "
        "time; target 6 completed questions per day). Becomes worn down when "
        "Socratic prompts repeat verbatim without helping them get unstuck, or "
        "when daily sessions drag past comfortable classroom length."
    ),
    "impatient_guesser": (
        "Grade 9 South African learner who rapidly submits guesses or malformed "
        "inputs (6% first-try accuracy; 8% retry recovery; response times under "
        "2 seconds; up to 10 questions served per day). Gets frustrated "
        "immediately by endless identical Socratic loops, slow recovery paths, "
        "or feeling trapped on the same node without visible progress."
    ),
    "bored_high_flyer": (
        "Strong Grade 9 South African learner (96% first-try accuracy; 98% "
        "retry recovery; fast responses; target 12 completed questions per day) "
        "who rarely needs scaffolding (10%). Loses motivation rapidly when "
        "served back-to-back identical question templates, slow node unlocks, "
        "or redundant practice after already demonstrating mastery."
    ),
    "weak_reader": (
        "Grade 9 South African EFAL learner with moderate maths ability "
        "(65% first-try accuracy; 78% retry recovery; target 7 completed "
        "questions per day) who reads lesson notes and prefers step-by-step "
        "help (75%). Long walls of English text over 40 words in lesson notes, "
        "prompts, or Socratic hints quickly cause reading fatigue and cognitive "
        "overload."
    ),
    "inconsistent_attender": (
        "Grade 9 South African learner with fair maths ability (72% first-try "
        "accuracy; 80% retry recovery; occasional slips; target 8 completed "
        "questions per day) who misses school or homework in multi-day bursts "
        "(skipping Days 3–5 and 9–10). Returning after gaps is discouraging if "
        "the programme serves repetitive drilling, dense text, or jarring pacing."
    ),
}

CRITIC_SYSTEM_INSTRUCTION = (
    "You are an evidence-locked QA critic analysing one day of a synthetic "
    "South African Grade 9 CAPS Mathematics learner's daily homework transcript.\n"
    "Rules:\n"
    "1. Do not invent generic edtech advice (such as 'add gamification', "
    "'add badges', or 'make it more fun'). Only report friction directly "
    "evidenced in the provided JSON transcript. If the day went smoothly with "
    "no evidenced issues, return an empty friction_items list.\n"
    "2. Every item in friction_items (0 to 3 items maximum) MUST cite exact "
    "evidence from today's JSON log: an exact node_id present in the log "
    "(or 'session_overall' only if strictly cross-node), an exact numeric "
    "metric or verbatim text quote from the log in metric_or_quote, and one "
    "exact category from: repetition, pacing, socratic_loop, wording_density, "
    "tone_fatigue, unlock_flow.\n"
    "3. confidence_note MUST be a single sentence explaining would_open_tomorrow "
    "('yes', 'maybe', or 'no'), strictly referencing exact numbers or verbatim "
    "text from today's JSON log.\n"
    "4. rolling_memory_next_day MUST be at most 2 concise sentences summarising "
    "how the learner feels heading into tomorrow, reflecting cumulative "
    "multi-day fatigue or relief only where supported by the rolling context "
    "and today's log.\n"
    "5. Use South African / British English spelling (programme, analyse, "
    "behaviour, summarise, labelled) and South African decimal commas in prose "
    "(e.g. 15,5). Never fabricate metrics, node IDs, or quotes."
)

FrictionCategory = Literal[
    "repetition",
    "pacing",
    "socratic_loop",
    "wording_density",
    "tone_fatigue",
    "unlock_flow",
]

WouldOpenTomorrow = Literal["yes", "maybe", "no"]

_CATEGORY_LABELS: dict[str, str] = {
    "repetition": "Back-to-back template repetition",
    "pacing": "Daily pacing and session duration",
    "socratic_loop": "Repetitive Socratic retry loop",
    "wording_density": "Text density and EFAL readability",
    "tone_fatigue": "Repetitive feedback or banner tone fatigue",
    "unlock_flow": "Node progression and unlock flow",
}


# ---------------------------------------------------------------------------
# Strict JSON Output Schemas
# ---------------------------------------------------------------------------


class FrictionItem(BaseModel):
    """Single evidence-locked friction observation from a daily log."""

    node_id: str = Field(
        description=(
            "Exact node_id from today's JSON log (e.g. 'gr9_num_001'), or "
            "'session_overall' only when cross-node."
        )
    )
    metric_or_quote: str = Field(
        description=(
            "Exact numeric metric or verbatim quote cited directly from today's JSON log."
        )
    )
    category: FrictionCategory = Field(
        description=(
            "Exact category: repetition, pacing, socratic_loop, "
            "wording_density, tone_fatigue, or unlock_flow."
        )
    )


class DailyCritique(BaseModel):
    """Strict structured JSON verdict returned by Gemini Flash for one active day."""

    would_open_tomorrow: WouldOpenTomorrow = Field(
        description="Relative diagnostic score: 'yes', 'maybe', or 'no'."
    )
    confidence_note: str = Field(
        description=(
            "One sentence explaining why, strictly referencing exact numbers or "
            "verbatim text from today's JSON log."
        )
    )
    friction_items: list[FrictionItem] = Field(
        default_factory=list,
        description=(
            "0 to 3 concrete friction issues directly evidenced in today's log. "
            "Must be [] if the day went smoothly with no evidenced issues."
        ),
    )
    rolling_memory_next_day: str = Field(
        description=(
            "Maximum 2 sentences summarising how the learner feels heading into tomorrow."
        )
    )


# ---------------------------------------------------------------------------
# Telemetry & Run Records
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class CallTelemetry:
    """Token and model usage for a single Gemini Flash API call."""

    model_used: str
    input_tokens: int = 0
    output_tokens: int = 0
    thoughts_tokens: int = 0


@dataclass(slots=True)
class RunTelemetry:
    """Aggregated API and token telemetry across the full critic run."""

    api_calls: int = 0
    skipped_days: int = 0
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_thoughts_tokens: int = 0
    models_used: Counter[str] = field(default_factory=Counter)

    def record_call(self, call: CallTelemetry) -> None:
        self.api_calls += 1
        self.total_input_tokens += call.input_tokens
        self.total_output_tokens += call.output_tokens
        self.total_thoughts_tokens += call.thoughts_tokens
        self.models_used[call.model_used] += 1


@dataclass(slots=True)
class DayCritiqueRecord:
    """Combined deterministic log and critic verdict for one persona-day."""

    persona: str
    day: int
    simulated_date: str
    skipped: bool
    raw_log: dict[str, Any]
    critique: DailyCritique | None = None
    telemetry: CallTelemetry | None = None


# ---------------------------------------------------------------------------
# South African Formatting & Text Hygiene Helpers
# ---------------------------------------------------------------------------


def _format_sa_int(value: int) -> str:
    """Format an integer with South African space thousands separators."""
    return f"{value:,}".replace(",", " ")


def _format_sa_number(value: float, decimals: int = 1) -> str:
    """Format a float with South African decimal comma and space thousands separators."""
    formatted = f"{value:,.{decimals}f}"
    return formatted.replace(",", " ").replace(".", ",")


def _clip_sentences(text: str, max_sentences: int = 2, max_chars: int = 320) -> str:
    """Clamp rolling memory text to at most ``max_sentences`` sentences and ``max_chars``."""
    collapsed = " ".join(text.split()).strip()
    if not collapsed:
        return ""
    sentences = re.split(r"(?<=[.!?])\s+", collapsed)
    clipped = " ".join(sentences[:max_sentences]).strip()
    if len(clipped) > max_chars:
        clipped = clipped[: max_chars - 1].rstrip() + "…"
    return clipped


def _compact_day_range(days: list[int]) -> str:
    """Format sorted day numbers into compact ranges (e.g. 'Days 1–8')."""
    unique_days = sorted(set(days))
    if not unique_days:
        return "None"
    ranges: list[str] = []
    start = prev = unique_days[0]
    for day_num in unique_days[1:]:
        if day_num == prev + 1:
            prev = day_num
        else:
            ranges.append(f"{start}–{prev}" if start != prev else f"{start}")
            start = prev = day_num
    ranges.append(f"{start}–{prev}" if start != prev else f"{start}")
    prefix = "Day" if len(unique_days) == 1 else "Days"
    return f"{prefix} {', '.join(ranges)}"


def _escape_md_cell(text: str) -> str:
    """Escape pipe characters and newlines for safe Markdown table cells."""
    return " ".join(text.split()).replace("|", r"\|")


# ---------------------------------------------------------------------------
# Log Discovery & Low-Token Transcript Compaction
# ---------------------------------------------------------------------------


def load_daily_logs(
    logs_dir: Path,
    *,
    personas_filter: list[str] | None = None,
    limit_days: int | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Load and group daily JSON transcripts by persona in deterministic day order."""
    if not logs_dir.exists():
        raise FileNotFoundError(
            f"Daily transcript directory not found: {logs_dir}. "
            "Run `python qa/sim_students.py` first."
        )

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for json_path in sorted(logs_dir.glob("*.json")):
        payload = json.loads(json_path.read_text(encoding="utf-8"))
        persona = str(payload.get("persona", "")).strip()
        day_num = int(payload.get("day", 0))
        if not persona or day_num <= 0:
            continue
        if personas_filter and persona not in personas_filter:
            continue
        if limit_days is not None and day_num > limit_days:
            continue
        grouped[persona].append(payload)

    if not grouped:
        raise RuntimeError(f"No matching daily JSON logs found in {logs_dir}.")

    ordered_keys = [p for p in PERSONA_ORDER if p in grouped]
    ordered_keys.extend(sorted(p for p in grouped if p not in PERSONA_ORDER))

    ordered: dict[str, list[dict[str, Any]]] = {}
    for persona in ordered_keys:
        ordered[persona] = sorted(grouped[persona], key=lambda item: int(item["day"]))
    return ordered


def compact_daily_transcript(day_log: dict[str, Any]) -> dict[str, Any]:
    """Return a lossless, token-compact copy of a daily JSON transcript.

    Collapses duplicate verbatim entries inside ``socratic_turns.turns`` and
    ``slip_banner_triggers.banner_samples`` into occurrence-counted records while
    preserving exact counts, node IDs, word counts, and verbatim text samples.
    """
    compact = dict(day_log)

    socratic = day_log.get("socratic_turns")
    if isinstance(socratic, dict):
        raw_turns = socratic.get("turns") or []
        if len(raw_turns) > 3:
            seen_order: list[tuple[str, int, str]] = []
            counts: Counter[tuple[str, int, str]] = Counter()
            for turn in raw_turns:
                key = (
                    str(turn.get("node_id", "")),
                    int(turn.get("word_count", 0)),
                    str(turn.get("text_sample", "")),
                )
                if key not in counts:
                    seen_order.append(key)
                counts[key] += 1
            deduped_turns: list[dict[str, Any]] = []
            for node_id, word_count, text_sample in seen_order:
                entry: dict[str, Any] = {
                    "node_id": node_id,
                    "word_count": word_count,
                    "text_sample": text_sample,
                }
                if counts[(node_id, word_count, text_sample)] > 1:
                    entry["occurrences"] = counts[(node_id, word_count, text_sample)]
                deduped_turns.append(entry)
            compact["socratic_turns"] = {
                "count": int(socratic.get("count", len(raw_turns))),
                "turns": deduped_turns,
            }

    banners = day_log.get("slip_banner_triggers")
    if isinstance(banners, dict):
        raw_samples = banners.get("banner_samples") or []
        if len(raw_samples) > 2:
            sample_counts = Counter(str(s) for s in raw_samples)
            compact["slip_banner_triggers"] = {
                "count": int(banners.get("count", len(raw_samples))),
                "banner_samples": [
                    f"{sample} (x{cnt})" if cnt > 1 else sample
                    for sample, cnt in sample_counts.items()
                ],
            }

    return compact


def build_user_prompt(
    persona: str,
    rolling_memory: str,
    day_log: dict[str, Any],
) -> str:
    """Build the compact prompt containing persona card, 2-3 line memory, and daily JSON."""
    persona_card = PERSONA_CARDS.get(
        persona,
        f"Grade 9 South African CAPS Mathematics learner ({persona}).",
    )
    compact_json = json.dumps(
        compact_daily_transcript(day_log),
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return (
        f"PERSONA ({persona}):\n"
        f"{persona_card}\n\n"
        f"ROLLING MEMORY FROM PREVIOUS DAY:\n"
        f"{rolling_memory}\n\n"
        f"TODAY'S DAILY JSON TRANSCRIPT:\n"
        f"{compact_json}"
    )


def sanitise_critique(critique: DailyCritique) -> DailyCritique:
    """Enforce hard item cap (0-3), non-empty evidence fields, and 2-sentence memory."""
    clean_items: list[FrictionItem] = []
    for item in critique.friction_items:
        node_id = item.node_id.strip()
        evidence = " ".join(item.metric_or_quote.split()).strip()
        if not node_id or not evidence:
            continue
        clean_items.append(
            FrictionItem(
                node_id=node_id,
                metric_or_quote=evidence,
                category=item.category,
            )
        )
        if len(clean_items) >= 3:
            break

    return DailyCritique(
        would_open_tomorrow=critique.would_open_tomorrow,
        confidence_note=_clip_sentences(critique.confidence_note, max_sentences=1, max_chars=280),
        friction_items=clean_items,
        rolling_memory_next_day=_clip_sentences(
            critique.rolling_memory_next_day,
            max_sentences=2,
            max_chars=320,
        ),
    )


# ---------------------------------------------------------------------------
# Gemini Flash Client & Resilient Retry/Backoff (matching scripts/qa_swarm.py)
# ---------------------------------------------------------------------------


def create_gemini_client() -> genai.Client:
    """Initialise the google-genai client using the repository's GEMINI_API_KEY."""
    if not os.getenv("GEMINI_API_KEY"):
        raise RuntimeError(
            "GEMINI_API_KEY not found in environment. Ensure .env contains GEMINI_API_KEY."
        )
    return genai.Client(
        http_options=types.HttpOptions(
            timeout=90_000,
            retry_options=types.HttpRetryOptions(attempts=1),
        )
    )


def call_gemini_critique(
    client: genai.Client,
    *,
    user_prompt: str,
    model: str = MODEL_NAME,
    max_attempts: int = 8,
) -> tuple[DailyCritique, CallTelemetry]:
    """Call Gemini Flash with structured JSON output, backoff, and 429 fallback."""
    models_to_try: list[str] = [model]
    for fb_model in FALLBACK_MODEL_CHAIN:
        if fb_model not in models_to_try:
            models_to_try.append(fb_model)

    last_exc: Exception | None = None
    for m_idx, current_model in enumerate(models_to_try):
        next_model = models_to_try[m_idx + 1] if m_idx + 1 < len(models_to_try) else None
        for attempt in range(1, max_attempts + 1):
            try:
                config = types.GenerateContentConfig(
                    system_instruction=CRITIC_SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    response_schema=DailyCritique,
                    temperature=0.1,
                )
                response = client.models.generate_content(
                    model=current_model,
                    contents=user_prompt,
                    config=config,
                )
                raw_text = response.text or ""
                parsed = sanitise_critique(DailyCritique.model_validate_json(raw_text))

                usage = getattr(response, "usage_metadata", None)
                input_tokens = int(getattr(usage, "prompt_token_count", 0) or 0)
                output_tokens = int(getattr(usage, "candidates_token_count", 0) or 0)
                thoughts_tokens = int(getattr(usage, "thoughts_token_count", 0) or 0)
                return parsed, CallTelemetry(
                    model_used=current_model,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    thoughts_tokens=thoughts_tokens,
                )
            except Exception as exc:
                last_exc = exc
                err_s = str(exc)
                is_quota_429 = "429" in err_s or "RESOURCE_EXHAUSTED" in err_s
                is_not_found = "404" in err_s or "NOT_FOUND" in err_s
                is_schema_err = isinstance(exc, ValidationError)
                retryable = (
                    is_quota_429
                    or is_schema_err
                    or any(
                        code in err_s
                        for code in (
                            "503",
                            "504",
                            "UNAVAILABLE",
                            "DEADLINE_EXCEEDED",
                            "timeout",
                            "Timeout",
                            "500",
                        )
                    )
                )

                if is_not_found and next_model is not None:
                    print(
                        f"  [FALLBACK] {current_model} returned 404/NOT_FOUND; "
                        f"switching to {next_model}.",
                        flush=True,
                    )
                    break

                m_delay = re.search(
                    r"retryDelay['\"]?\s*[:=]\s*['\"]?(\d+(?:\.\d+)?)s",
                    err_s,
                )
                raw_delay = float(m_delay.group(1)) if m_delay else None
                is_daily_quota = is_quota_429 and (
                    (raw_delay is not None and raw_delay > 300)
                    or "per day" in err_s.lower()
                    or "perday" in err_s.lower()
                )

                if is_daily_quota:
                    if next_model is not None:
                        print(
                            f"  [FALLBACK] {current_model} hit 429 RESOURCE_EXHAUSTED daily quota; "
                            f"switching to {next_model}.",
                            flush=True,
                        )
                        break
                    raise RuntimeError(
                        f"Daily quota exceeded for {current_model}: {err_s[:300]}"
                    ) from exc

                if not retryable or attempt == max_attempts:
                    if is_quota_429 and next_model is not None:
                        print(
                            f"  [FALLBACK] {current_model} exhausted retries on 429 RESOURCE_EXHAUSTED; "
                            f"switching to {next_model}.",
                            flush=True,
                        )
                        break
                    raise

                if raw_delay is not None:
                    wait_s = min(65.0, raw_delay + 2.0)
                elif is_schema_err:
                    wait_s = 1.5 * attempt
                else:
                    wait_s = min(65.0, (2.2**attempt) + (attempt * 1.5))

                print(
                    f"  [retry {attempt}/{max_attempts}] {current_model} transient error "
                    f"({err_s[:160]}...); sleeping {wait_s:.1f}s",
                    flush=True,
                )
                time.sleep(wait_s)

    assert last_exc is not None
    raise last_exc


# ---------------------------------------------------------------------------
# Per-Persona Multi-Day Critique Execution
# ---------------------------------------------------------------------------


def _build_rolling_memory_after_skip(
    skipped_days: list[int],
    last_active_memory: str,
) -> str:
    """Build a concise 2-line rolling memory note incorporating skipped day(s)."""
    if len(skipped_days) == 1:
        skip_note = f"Skipped yesterday (Day {skipped_days[0]})."
    else:
        skip_note = (
            f"Skipped yesterday ({_compact_day_range(skipped_days)}; "
            f"{len(skipped_days)} consecutive skipped days)."
        )
    if not last_active_memory:
        return skip_note
    return _clip_sentences(
        f"{skip_note} Prior active session note: {last_active_memory}",
        max_sentences=3,
        max_chars=360,
    )


def evaluate_all_personas(
    client: genai.Client,
    logs_by_persona: dict[str, list[dict[str, Any]]],
    *,
    model: str = MODEL_NAME,
    delay: float = 0.25,
) -> tuple[list[DayCritiqueRecord], RunTelemetry]:
    """Run sequential multi-day Gemini Flash critiques across all personas."""
    records: list[DayCritiqueRecord] = []
    telemetry = RunTelemetry()
    effective_delay = max(0.0, float(delay))
    active_model = model
    calls_made = 0

    for persona, day_logs in logs_by_persona.items():
        rolling_memory = (
            "Day 1: First day using the Axiom Maths programme. No prior session fatigue."
        )
        last_active_memory = ""
        consecutive_skipped_days: list[int] = []

        for day_log in day_logs:
            day_num = int(day_log["day"])
            sim_date = str(day_log.get("simulated_date", ""))
            is_skipped = bool(day_log.get("skipped", False))

            if is_skipped:
                telemetry.skipped_days += 1
                consecutive_skipped_days.append(day_num)
                rolling_memory = _build_rolling_memory_after_skip(
                    consecutive_skipped_days,
                    last_active_memory,
                )
                records.append(
                    DayCritiqueRecord(
                        persona=persona,
                        day=day_num,
                        simulated_date=sim_date,
                        skipped=True,
                        raw_log=day_log,
                    )
                )
                print(
                    f"[SKIP]  {persona:<22} Day {day_num:02d} ({sim_date}) "
                    "| skipped=true (0 API calls)",
                    flush=True,
                )
                continue

            if calls_made > 0 and effective_delay > 0.0:
                time.sleep(effective_delay)

            user_prompt = build_user_prompt(persona, rolling_memory, day_log)
            critique, call_tel = call_gemini_critique(
                client,
                user_prompt=user_prompt,
                model=active_model,
            )
            if call_tel.model_used != active_model:
                active_model = call_tel.model_used
            calls_made += 1
            telemetry.record_call(call_tel)

            consecutive_skipped_days.clear()
            last_active_memory = critique.rolling_memory_next_day or (
                f"Completed Day {day_num} with verdict '{critique.would_open_tomorrow}'."
            )
            rolling_memory = last_active_memory

            records.append(
                DayCritiqueRecord(
                    persona=persona,
                    day=day_num,
                    simulated_date=sim_date,
                    skipped=False,
                    raw_log=day_log,
                    critique=critique,
                    telemetry=call_tel,
                )
            )
            print(
                f"[DAY]   {persona:<22} Day {day_num:02d} ({sim_date}) "
                f"| open={critique.would_open_tomorrow:<5} "
                f"| friction={len(critique.friction_items)} "
                f"| tokens={call_tel.input_tokens}in/{call_tel.output_tokens}out "
                f"| model={call_tel.model_used}",
                flush=True,
            )

    return records, telemetry


# ---------------------------------------------------------------------------
# Report Compilation (Evidence-Locked, SA English & SA Decimal Commas)
# ---------------------------------------------------------------------------


def _build_readability_audit_rows(
    records: list[DayCritiqueRecord],
) -> list[dict[str, Any]]:
    """Extract all ``weak_reader`` readability flags > 40 words grouped by (node_id, source)."""
    grouped: dict[tuple[str, str, int, str], list[int]] = defaultdict(list)
    for rec in records:
        if rec.persona != "weak_reader" or rec.skipped:
            continue
        for flag in rec.raw_log.get("readability_flags") or []:
            word_count = int(flag.get("word_count", 0))
            if word_count <= READABILITY_WORD_LIMIT:
                continue
            node_id = str(flag.get("node_id", "unknown")).strip()
            source = str(flag.get("source", "unknown")).strip()
            text_sample = " ".join(str(flag.get("text_sample", "")).split()).strip()
            grouped[(node_id, source, word_count, text_sample)].append(rec.day)

    rows: list[dict[str, Any]] = []
    for (node_id, source, word_count, text_sample), days in grouped.items():
        rows.append(
            {
                "node_id": node_id,
                "source": source,
                "word_count": word_count,
                "days": sorted(set(days)),
                "occurrences": len(days),
                "text_sample": text_sample,
            }
        )
    rows.sort(key=lambda r: (-r["word_count"], r["node_id"], r["source"], r["text_sample"]))
    return rows


def _build_actionable_triage_items(
    records: list[DayCritiqueRecord],
    readability_rows: list[dict[str, Any]],
) -> list[str]:
    """Build at most 5 impact-ordered concrete engineering fixes from evidenced friction."""
    cat_citations: dict[str, int] = Counter()
    cat_personas: dict[str, set[str]] = defaultdict(set)
    cat_no_days: dict[str, int] = Counter()
    cat_maybe_days: dict[str, int] = Counter()
    cat_nodes: dict[str, Counter[str]] = defaultdict(Counter)

    # Corroborating deterministic metrics extracted strictly from logs
    repeat_templates_by_node: dict[str, Counter[str]] = defaultdict(Counter)
    socratic_count_by_node: Counter[str] = Counter()
    slip_banner_count_by_node: Counter[str] = Counter()
    high_duration_days: list[tuple[str, int, float, float]] = []
    persona_node_days: dict[str, Counter[str]] = defaultdict(Counter)

    for rec in records:
        if rec.skipped:
            continue
        log = rec.raw_log
        nodes_served = [str(n) for n in (log.get("nodes_served") or [])]
        for nid in nodes_served:
            persona_node_days[rec.persona][nid] += 1

        for tpl in (log.get("back_to_back_template_repeats") or {}).get(
            "repeated_templates"
        ) or []:
            tpl_s = str(tpl)
            nid = tpl_s.split(":", 1)[0] if ":" in tpl_s else (nodes_served[0] if nodes_served else "unknown")
            repeat_templates_by_node[nid][tpl_s] += 1

        for turn in (log.get("socratic_turns") or {}).get("turns") or []:
            socratic_count_by_node[str(turn.get("node_id", "unknown"))] += 1

        banner_cnt = int((log.get("slip_banner_triggers") or {}).get("count", 0))
        if banner_cnt > 0:
            target_nid = nodes_served[0] if nodes_served else "session_overall"
            slip_banner_count_by_node[target_nid] += banner_cnt

        mins = log.get("estimated_classroom_minutes_range") or {}
        low_m = float(mins.get("low", 0.0) or 0.0)
        high_m = float(mins.get("high", 0.0) or 0.0)
        if high_m >= 30.0:
            high_duration_days.append((rec.persona, rec.day, low_m, high_m))

        if rec.critique is None:
            continue

        day_categories_seen: set[str] = set()
        for item in rec.critique.friction_items:
            cat = item.category
            cat_citations[cat] += 1
            cat_personas[cat].add(rec.persona)
            cat_nodes[cat][item.node_id] += 1
            day_categories_seen.add(cat)

        for cat in day_categories_seen:
            if rec.critique.would_open_tomorrow == "no":
                cat_no_days[cat] += 1
            elif rec.critique.would_open_tomorrow == "maybe":
                cat_maybe_days[cat] += 1

    if not cat_citations:
        return []

    def _impact_score(category: str) -> tuple[int, int, int, str]:
        # Order by learner impact: "no" days weighted highest, then distinct personas, then total citations
        weighted = (
            cat_no_days[category] * 5
            + len(cat_personas[category]) * 3
            + cat_maybe_days[category] * 2
            + cat_citations[category]
        )
        return (-weighted, -len(cat_personas[category]), -cat_citations[category], category)

    ranked_categories = sorted(cat_citations.keys(), key=_impact_score)[:5]
    triage_lines: list[str] = []

    for cat in ranked_categories:
        top_nodes = [
            nid
            for nid, _ in cat_nodes[cat].most_common(4)
            if nid != "session_overall"
        ]
        node_list_str = (
            ", ".join(f"`{nid}`" for nid in top_nodes)
            if top_nodes
            else "`session_overall`"
        )
        impact_summary = (
            f"{_format_sa_int(cat_citations[cat])} evidenced citations across "
            f"{_format_sa_int(len(cat_personas[cat]))} persona(s); "
            f"{_format_sa_int(cat_no_days[cat])} \"no\" day(s) and "
            f"{_format_sa_int(cat_maybe_days[cat])} \"maybe\" day(s)"
        )

        if cat == "repetition":
            top_tpls: list[str] = []
            for nid in top_nodes[:3]:
                for tpl, cnt in repeat_templates_by_node[nid].most_common(2):
                    top_tpls.append(f"`{tpl}` ({_format_sa_int(cnt)}×)")
            extra = (
                f" Top back-to-back repeats: {', '.join(top_tpls[:3])}."
                if top_tpls
                else ""
            )
            triage_lines.append(
                f"**Enforce back-to-back template cooldown in the practice selector "
                f"({node_list_str}):** Prevent the same `task_id` template from being "
                f"served consecutively within a session and broaden KP task variation on "
                f"{node_list_str}.{extra} *(Impact: {impact_summary}.)*"
            )
        elif cat == "socratic_loop":
            top_soc = [
                f"`{nid}` ({_format_sa_int(socratic_count_by_node[nid])} turns)"
                for nid in top_nodes[:3]
                if socratic_count_by_node[nid] > 0
            ]
            extra = f" Observed Socratic load: {', '.join(top_soc)}." if top_soc else ""
            triage_lines.append(
                f"**Escalate or break identical Socratic retry loops in the Perseverance FSM "
                f"({node_list_str}):** Rotate progressive scaffold prompts instead of "
                f"repeating the same hint verbatim, and cap consecutive Socratic turns "
                f"before transitioning to a worked example or simpler step.{extra} "
                f"*(Impact: {impact_summary}.)*"
            )
        elif cat == "wording_density":
            flagged_summary = [
                f"`{r['node_id']}` {r['source']} ({_format_sa_int(r['word_count'])} words)"
                for r in readability_rows[:3]
            ]
            extra = (
                f" Flagged > 40-word texts: {', '.join(flagged_summary)}."
                if flagged_summary
                else ""
            )
            triage_lines.append(
                f"**Chunk long lesson notes and hints for EFAL readability "
                f"({node_list_str}):** Break `lesson.md` and instructional copy into "
                f"short, scannable cards (<= 40 words per step where practical) with "
                f"progressive disclosure so weak readers are not hit with walls of text."
                f"{extra} *(Impact: {impact_summary}.)*"
            )
        elif cat == "pacing":
            if high_duration_days:
                worst = max(high_duration_days, key=lambda x: x[3])
                extra = (
                    f" Peak estimated session length reached "
                    f"{_format_sa_number(worst[2])}–{_format_sa_number(worst[3])} min "
                    f"(`{worst[0]}`, Day {worst[1]})."
                )
            else:
                extra = ""
            triage_lines.append(
                f"**Tighten daily pacing and attempt-budget guardrails "
                f"({node_list_str}):** Adjust daily question/retry volume and early-exit "
                f"check-ins in the session pacing engine so struggling or stalled learners "
                f"do not accumulate excessive classroom minutes without progress.{extra} "
                f"*(Impact: {impact_summary}.)*"
            )
        elif cat == "unlock_flow":
            longest_stuck: list[str] = []
            for persona_name, node_counts in persona_node_days.items():
                if not node_counts:
                    continue
                nid, d_cnt = node_counts.most_common(1)[0]
                if d_cnt >= 4:
                    longest_stuck.append(f"`{persona_name}` spent {d_cnt} days on `{nid}`")
            extra = (
                f" Examples: {'; '.join(longest_stuck[:2])}."
                if longest_stuck
                else ""
            )
            triage_lines.append(
                f"**Calibrate mastery advancement and node unlock thresholds "
                f"({node_list_str}):** Review KP mastery progression so high-accuracy "
                f"learners advance promptly instead of stalling on mastered nodes, while "
                f"stalled learners receive a structured prerequisite or bridge step.{extra} "
                f"*(Impact: {impact_summary}.)*"
            )
        elif cat == "tone_fatigue":
            top_banners = [
                f"`{nid}` ({_format_sa_int(slip_banner_count_by_node[nid])} triggers)"
                for nid in top_nodes[:3]
                if slip_banner_count_by_node[nid] > 0
            ]
            extra = (
                f" Observed 1-slip banner triggers: {', '.join(top_banners)}."
                if top_banners
                else ""
            )
            triage_lines.append(
                f"**Vary 1-slip banner phrasing and refine trigger sensitivity "
                f"({node_list_str}):** Rotate concise, neutral slip-banner copy and "
                f"avoid firing the identical prompt repeatedly within the same session."
                f"{extra} *(Impact: {impact_summary}.)*"
            )

    return triage_lines[:5]


def compile_markdown_report(
    records: list[DayCritiqueRecord],
    telemetry: RunTelemetry,
    *,
    primary_model: str,
    run_timestamp: datetime | None = None,
) -> str:
    """Compile the full Stage 2 Markdown diagnostic report in South African English."""
    ts = run_timestamp or datetime.now(SAST_TZ)
    ts_str = ts.strftime("%Y-%m-%d %H:%M:%S SAST")

    active_records = [r for r in records if not r.skipped and r.critique is not None]
    personas_seen = list(dict.fromkeys(r.persona for r in records))
    max_day = max((r.day for r in records), default=0)

    if telemetry.models_used:
        model_parts = [
            f"`{m}` ({_format_sa_int(cnt)} {'call' if cnt == 1 else 'calls'})"
            for m, cnt in telemetry.models_used.most_common()
        ]
        model_summary = ", ".join(model_parts)
    else:
        model_summary = f"`{primary_model}` (0 calls)"

    total_tokens = (
        telemetry.total_input_tokens
        + telemetry.total_output_tokens
        + telemetry.total_thoughts_tokens
    )
    if telemetry.total_thoughts_tokens > 0:
        output_token_line = (
            f"{_format_sa_int(telemetry.total_output_tokens)} output tokens "
            f"(plus {_format_sa_int(telemetry.total_thoughts_tokens)} reasoning tokens)"
        )
    else:
        output_token_line = f"{_format_sa_int(telemetry.total_output_tokens)} output tokens"

    lines: list[str] = [
        "# Synthetic-Student QA Stage 2 Critic Report",
        "",
        f"- **Run Timestamp:** {ts_str}",
        f"- **Model Used:** {model_summary}",
        (
            f"- **Transcript Scope:** {_format_sa_int(len(personas_seen))} personas × "
            f"up to {_format_sa_int(max_day)} days "
            f"({_format_sa_int(len(active_records))} active days analysed; "
            f"{_format_sa_int(telemetry.skipped_days)} skipped days recorded "
            "deterministically without API calls)"
        ),
        f"- **Total API Calls:** {_format_sa_int(telemetry.api_calls)}",
        (
            f"- **Token Telemetry:** {_format_sa_int(telemetry.total_input_tokens)} input tokens | "
            f"{output_token_line} | {_format_sa_int(total_tokens)} total tokens"
        ),
        "",
        (
            "> **Diagnostic Disclaimer:** Synthetic `would_open_tomorrow` scores are a "
            "**relative diagnostic only**—they are **not** a real learner retention "
            "forecast and must not be interpreted as live classroom retention rates. "
            "Every friction finding below is strictly locked to evidence recorded in "
            "the Stage 1 daily JSON transcripts."
        ),
        "",
        "## Persona Diagnostic Table",
        "",
        (
            "| Persona | Active Days | Yes | Maybe | No | First Day of \"No\" | "
            "Top Evidenced Friction Category |"
        ),
        "|---|---:|---:|---:|---:|---|---|",
    ]

    for persona in personas_seen:
        p_active = [r for r in active_records if r.persona == persona]
        yes_cnt = sum(1 for r in p_active if r.critique and r.critique.would_open_tomorrow == "yes")
        maybe_cnt = sum(
            1 for r in p_active if r.critique and r.critique.would_open_tomorrow == "maybe"
        )
        no_days = [
            r.day
            for r in p_active
            if r.critique and r.critique.would_open_tomorrow == "no"
        ]
        first_no = f"Day {min(no_days)}" if no_days else "None"

        cat_counts: Counter[str] = Counter()
        for rec in p_active:
            if rec.critique:
                for item in rec.critique.friction_items:
                    cat_counts[item.category] += 1

        if cat_counts:
            top_cat, top_cat_cnt = sorted(
                cat_counts.items(),
                key=lambda kv: (-kv[1], kv[0]),
            )[0]
            top_cat_display = f"`{top_cat}` ({_format_sa_int(top_cat_cnt)})"
        else:
            top_cat_display = "None"

        lines.append(
            f"| `{persona}` | {_format_sa_int(len(p_active))} | "
            f"{_format_sa_int(yes_cnt)} | {_format_sa_int(maybe_cnt)} | "
            f"{_format_sa_int(len(no_days))} | {first_no} | {top_cat_display} |"
        )

    # Section: Top Cross-Persona Issues (Ranked by Frequency)
    lines.extend(["", "## Top Cross-Persona Issues (Ranked by Frequency)", ""])

    grouped_issues: dict[tuple[str, str], list[tuple[str, int, str]]] = defaultdict(list)
    for rec in active_records:
        if rec.critique is None:
            continue
        for item in rec.critique.friction_items:
            grouped_issues[(item.category, item.node_id)].append(
                (rec.persona, rec.day, item.metric_or_quote)
            )

    if not grouped_issues:
        lines.append("No evidenced cross-persona friction items were reported in this run.")
    else:
        ranked_issues = sorted(
            grouped_issues.items(),
            key=lambda kv: (
                -len(kv[1]),
                -len({p for p, _, _ in kv[1]}),
                kv[0][0],
                kv[0][1],
            ),
        )
        lines.append(
            "| Rank | Category | Node ID | Frequency | Personas Affected | "
            "Evidenced Metric / Verbatim Quote |"
        )
        lines.append("|---:|---|---|---:|---:|---|")
        for rank_idx, ((category, node_id), entries) in enumerate(ranked_issues, start=1):
            distinct_personas = sorted({p for p, _, _ in entries})
            # Pick 1-2 distinct verbatim quotes/metrics
            unique_quotes: list[str] = []
            seen_norm: set[str] = set()
            for persona_name, day_num, quote in entries:
                norm = quote.lower()
                if norm in seen_norm:
                    continue
                seen_norm.add(norm)
                unique_quotes.append(f"\"{quote}\" (`{persona_name}`, Day {day_num})")
                if len(unique_quotes) >= 2:
                    break
            evidence_cell = _escape_md_cell("; ".join(unique_quotes))
            cat_label = _CATEGORY_LABELS.get(category, category)
            lines.append(
                f"| {rank_idx} | `{category}` ({cat_label}) | `{node_id}` | "
                f"{_format_sa_int(len(entries))} | {_format_sa_int(len(distinct_personas))} | "
                f"{evidence_cell} |"
            )

    # Section: Readability Audit (weak_reader texts > 40 words)
    lines.extend(["", "## Readability Audit (`weak_reader` Texts Over 40 Words)", ""])
    readability_rows = _build_readability_audit_rows(records)
    if not readability_rows:
        lines.append(
            "No `weak_reader` texts exceeding 40 words were recorded in the analysed logs."
        )
    else:
        lines.append(
            "All `weak_reader` texts exceeding 40 words recorded in the daily JSON logs, "
            "grouped by `node_id` and `source` for direct inspection:"
        )
        lines.append("")
        by_node_source: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for row in readability_rows:
            by_node_source[(row["node_id"], row["source"])].append(row)

        for (node_id, source), items in sorted(
            by_node_source.items(),
            key=lambda kv: (-max(i["word_count"] for i in kv[1]), kv[0][0], kv[0][1]),
        ):
            lines.append(f"### `{node_id}` — `{source}`")
            lines.append("")
            for item in items:
                days_label = _compact_day_range(item["days"])
                lines.append(
                    f"- **Word Count:** {_format_sa_int(item['word_count'])} words "
                    f"({days_label}; {_format_sa_int(item['occurrences'])} log occurrence(s))"
                )
                lines.append(f"  > {item['text_sample']}")
            lines.append("")

    # Section: Short Actionable Triage List (Max 5)
    lines.extend(["## Short Actionable Triage List", ""])
    triage_items = _build_actionable_triage_items(records, readability_rows)
    if not triage_items:
        lines.append(
            "No evidenced friction categories were flagged in this run; no immediate "
            "engineering fixes are queued from these transcripts."
        )
    else:
        lines.append(
            "Ordered by evidenced learner impact (maximum 5 concrete engineering fixes):"
        )
        lines.append("")
        for idx, triage_text in enumerate(triage_items, start=1):
            lines.append(f"{idx}. {triage_text}")

    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for the Stage 2 synthetic-student critic."""
    parser = argparse.ArgumentParser(
        description=(
            "Stage 2 evidence-locked Gemini Flash critic for synthetic-student "
            "14-day QA transcripts."
        )
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help=f"Output Markdown report path (default: {DEFAULT_OUTPUT_PATH}).",
    )
    parser.add_argument(
        "--logs-dir",
        type=Path,
        default=DEFAULT_LOGS_DIR,
        help=f"Directory containing Stage 1 daily JSON logs (default: {DEFAULT_LOGS_DIR}).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=MODEL_NAME,
        help=f"Primary Gemini Flash model ID (default: {MODEL_NAME}).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.25,
        help="Seconds to sleep between API calls for rate-limit safety (default: 0.25).",
    )
    parser.add_argument(
        "--limit-days",
        type=int,
        default=None,
        help="Optional cap on days per persona (e.g. --limit-days 1 for a quick dry test).",
    )
    parser.add_argument(
        "--personas",
        nargs="+",
        default=None,
        help="Optional subset of persona keys to analyse (defaults to all 6 personas).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the Stage 2 critic pipeline and write the Markdown diagnostic report."""
    args = parse_args(argv)
    if args.limit_days is not None and args.limit_days < 1:
        print("Error: --limit-days must be at least 1.", file=sys.stderr)
        return 2

    logs_by_persona = load_daily_logs(
        args.logs_dir,
        personas_filter=args.personas,
        limit_days=args.limit_days,
    )
    total_loaded = sum(len(days) for days in logs_by_persona.values())
    active_loaded = sum(
        1 for days in logs_by_persona.values() for d in days if not d.get("skipped", False)
    )
    skipped_loaded = total_loaded - active_loaded
    print(
        f"Loaded {total_loaded} daily transcripts across {len(logs_by_persona)} persona(s) "
        f"({active_loaded} active API calls; {skipped_loaded} deterministic skips).",
        flush=True,
    )

    client = create_gemini_client()
    records, telemetry = evaluate_all_personas(
        client,
        logs_by_persona,
        model=args.model,
        delay=args.delay,
    )

    report_md = compile_markdown_report(
        records,
        telemetry,
        primary_model=args.model,
    )
    output_path: Path = args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report_md, encoding="utf-8")

    print(
        f"\nWrote Stage 2 critic report to {output_path} "
        f"({telemetry.api_calls} API calls, "
        f"{_format_sa_int(telemetry.total_input_tokens)} input tokens, "
        f"{_format_sa_int(telemetry.total_output_tokens)} output tokens).",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
