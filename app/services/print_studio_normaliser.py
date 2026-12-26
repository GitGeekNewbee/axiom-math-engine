"""Print Studio print-safe wording normaliser and number-set LaTeX memo standardiser.

Applied strictly to printable worksheet and memorandum outputs in Print Studio.
Never alters interactive practice prompts, grading logic, or blueprint JSON files.
"""

from __future__ import annotations

import re

_NUMBER_SET_LATEX_MAP: dict[str, str] = {
    "N": r"\mathbb{N}",
    "N0": r"\mathbb{N}_0",
    "N_0": r"\mathbb{N}_0",
    "Z": r"\mathbb{Z}",
    "Q": r"\mathbb{Q}",
    "Q'": r"\mathbb{Q}'",
    "Q’": r"\mathbb{Q}'",
    "R": r"\mathbb{R}",
}

_NUMBER_SET_PLAIN_LABELS: dict[str, str] = {
    "NON-REAL": "Non-Real",
    "UNDEFINED": "Undefined",
}

_NUMBER_SET_PROMPT_LIST = (
    r"($\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{Q}', \mathbb{R}$)"
)
_NUMBER_SET_CLASSIFICATION_LIST = (
    r"($\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{Q}', \mathbb{R}$, "
    r"Non-Real, or Undefined)"
)


def _match_case(template: str, replacement: str) -> str:
    """Match leading capitalisation of ``template`` onto ``replacement``."""
    if template and template[0].isupper():
        return replacement[0].upper() + replacement[1:]
    return replacement[0].lower() + replacement[1:]


_RE_SELECT_ALL_NUMBER_SETS = re.compile(
    r"\b(select)\s+all\s+number\s+sets\s+to\s+which\b",
    re.IGNORECASE,
)
_RE_SELECT_ALL = re.compile(r"\b(select)\s+all\b", re.IGNORECASE)
_RE_SELECT_CLASSIFICATION = re.compile(
    r"\b(select)\s+the\s+correct\s+classification\s+for\b",
    re.IGNORECASE,
)
_RE_SELECT_REASON = re.compile(
    r"\b(select)\s+(the|a)\s+((?:(?:final|converse|matching|valid)\s+)*SA\s+CAPS\s+reason)\b",
    re.IGNORECASE,
)
_RE_SELECT_THE = re.compile(r"\b(select)\s+the\b", re.IGNORECASE)
_RE_SELECT_A = re.compile(r"\b(select)\s+a\b", re.IGNORECASE)
_RE_CHOOSE_THE = re.compile(r"\b(choose)\s+the\b", re.IGNORECASE)
_RE_CLICK = re.compile(r"\b(click)\s+(?:on\s+)?", re.IGNORECASE)
_RE_TAP = re.compile(r"\b(tap)\s+(?:on\s+)?", re.IGNORECASE)
_RE_BY_ENTERING = re.compile(r"\bby\s+entering\b", re.IGNORECASE)
_RE_ENTER_COLON = re.compile(r"\b(enter):", re.IGNORECASE)
_RE_ENTER_VERB = re.compile(r"\b(enter)\s+", re.IGNORECASE)

# Inline number-set standardisation patterns (used strictly on set-classification memo outputs)
_RE_INLINE_SET_LIST = re.compile(
    r"(?<!\\)(?<![A-Za-z$])"
    r"((?:N0|N_0|Q'|Q’|[NZQR])(?:\s*;\s*(?:N0|N_0|Q'|Q’|[NZQR]))+)"
    r"(?![A-Za-z0-9_])"
)
_RE_INLINE_PLAIN_N0 = re.compile(r"(?<!\\)(?<![A-Za-z0-9_{])N0(?![A-Za-z0-9_}])")
_RE_INLINE_PLAIN_Q_PRIME = re.compile(r"(?<!\\)(?<![A-Za-z0-9_{])Q['’](?![A-Za-z0-9_}])")


def normalise_print_prompt(
    prompt: str,
    *,
    ui_input_type: str,
    has_printed_mc_options: bool = False,
) -> str:
    """Convert interactive digital prompt wording into print-safe exam wording.

    True ``single_select_mcq`` items with printed multiple-choice options are left untouched.
    """
    if not prompt:
        return prompt
    if ui_input_type == "single_select_mcq" and has_printed_mc_options:
        return prompt

    out = _RE_SELECT_ALL_NUMBER_SETS.sub(
        lambda m: (
            f"{_match_case(m.group(1), 'list')} all the number sets "
            f"{_NUMBER_SET_PROMPT_LIST} to which"
        ),
        prompt,
    )
    out = _RE_SELECT_ALL.sub(
        lambda m: f"{_match_case(m.group(1), 'list')} all",
        out,
    )
    out = _RE_SELECT_CLASSIFICATION.sub(
        lambda m: (
            f"{_match_case(m.group(1), 'state')} the correct classification "
            f"{_NUMBER_SET_CLASSIFICATION_LIST} for"
        ),
        out,
    )
    out = _RE_SELECT_REASON.sub(
        lambda m: f"{_match_case(m.group(1), 'state')} {m.group(2)} {m.group(3)}",
        out,
    )
    out = _RE_SELECT_THE.sub(
        lambda m: f"{_match_case(m.group(1), 'determine')} the",
        out,
    )
    out = _RE_SELECT_A.sub(
        lambda m: f"{_match_case(m.group(1), 'state')} a",
        out,
    )
    out = _RE_CHOOSE_THE.sub(
        lambda m: f"{_match_case(m.group(1), 'determine')} the",
        out,
    )
    out = _RE_CLICK.sub(
        lambda m: f"{_match_case(m.group(1), 'write')} down ",
        out,
    )
    out = _RE_TAP.sub(
        lambda m: f"{_match_case(m.group(1), 'write')} down ",
        out,
    )
    out = _RE_BY_ENTERING.sub("by writing down", out)
    out = _RE_ENTER_COLON.sub(
        lambda m: f"{_match_case(m.group(1), 'write')} down:",
        out,
    )
    out = _RE_ENTER_VERB.sub(
        lambda m: f"{_match_case(m.group(1), 'write')} down ",
        out,
    )
    return out


def normalise_print_memo_text(
    text: str,
    *,
    ui_input_type: str,
    has_printed_mc_options: bool = False,
    is_number_set_item: bool = False,
) -> str:
    """Normalise printable memorandum text (steps / hints) so no digital-only phrasing leaks."""
    if not text:
        return text
    out = text
    if not (ui_input_type == "single_select_mcq" and has_printed_mc_options):
        out = _RE_SELECT_ALL_NUMBER_SETS.sub(
            lambda m: (
                f"{_match_case(m.group(1), 'list')} all the number sets "
                f"{_NUMBER_SET_PROMPT_LIST} to which"
            ),
            out,
        )
        out = _RE_SELECT_ALL.sub(
            lambda m: f"{_match_case(m.group(1), 'list')} all",
            out,
        )
        out = _RE_SELECT_REASON.sub(
            lambda m: f"{_match_case(m.group(1), 'state')} {m.group(2)} {m.group(3)}",
            out,
        )
        out = _RE_CLICK.sub(
            lambda m: f"{_match_case(m.group(1), 'write')} down ",
            out,
        )
        out = _RE_TAP.sub(
            lambda m: f"{_match_case(m.group(1), 'write')} down ",
            out,
        )
    if is_number_set_item:
        out = standardise_number_set_inline_text(out)
    return out


def _split_number_set_tokens(raw: str) -> list[str]:
    """Split a raw canonical number-set string (possibly semicolon-separated) into clean tokens."""
    stripped = raw.strip().strip("$")
    if not stripped:
        return []
    return [part.strip() for part in re.split(r"\s*;\s*", stripped) if part.strip()]


def _token_to_number_set_latex(token: str) -> tuple[str, bool] | None:
    """Return ``(rendered_token, is_math_symbol)`` if ``token`` is a CAPS number-set token."""
    cleaned = token.strip().strip("$").strip()
    if cleaned in _NUMBER_SET_LATEX_MAP:
        return _NUMBER_SET_LATEX_MAP[cleaned], True
    upper = cleaned.upper()
    if upper in _NUMBER_SET_LATEX_MAP:
        return _NUMBER_SET_LATEX_MAP[upper], True
    if upper in _NUMBER_SET_PLAIN_LABELS:
        return _NUMBER_SET_PLAIN_LABELS[upper], False
    return None


def is_number_set_classification_item(
    canonical_answers: list[str],
    *,
    grading_mode: str | None = None,
    node_id: str | None = None,
) -> bool:
    """Return True if the item represents a CAPS real-number-set classification question."""
    if grading_mode == "set_classification" or node_id == "gr9_num_001":
        return True
    tokens = [tok for raw in canonical_answers for tok in _split_number_set_tokens(raw)]
    if not tokens:
        return False
    parsed = [_token_to_number_set_latex(tok) for tok in tokens]
    if any(p is None for p in parsed):
        return False
    return any(p is not None and p[1] for p in parsed)


def standardise_number_set_memo_answers(
    canonical_answers: list[str],
    *,
    grading_mode: str | None = None,
    node_id: str | None = None,
) -> tuple[list[str], str] | None:
    """Standardise printable memo answers for number-set items into blackboard-bold LaTeX.

    Returns ``(canonical_answers_sa, final_answer_sa)`` or ``None`` if not a number-set item.
    """
    if not is_number_set_classification_item(
        canonical_answers,
        grading_mode=grading_mode,
        node_id=node_id,
    ):
        return None

    tokens = [tok for raw in canonical_answers for tok in _split_number_set_tokens(raw)]
    if not tokens:
        return None

    parsed: list[tuple[str, bool]] = []
    for tok in tokens:
        mapped = _token_to_number_set_latex(tok)
        if mapped is None:
            return None
        parsed.append(mapped)

    canonical_sa = [
        f"${rendered}$" if is_math else rendered
        for rendered, is_math in parsed
    ]
    if all(is_math for _, is_math in parsed):
        final_answer_sa = f"${'; '.join(rendered for rendered, _ in parsed)}$"
    else:
        final_answer_sa = "; ".join(canonical_sa)
    return canonical_sa, final_answer_sa


def standardise_number_set_inline_text(text: str) -> str:
    """Standardise plain number-set tokens (e.g. ``Q; R``, ``N0``, ``Q'``) inside memo text."""
    if not text:
        return text

    def _replace_set_list(match: re.Match[str]) -> str:
        raw_tokens = _split_number_set_tokens(match.group(1))
        latex_tokens: list[str] = []
        for tok in raw_tokens:
            mapped = _token_to_number_set_latex(tok)
            if mapped is None or not mapped[1]:
                return match.group(0)
            latex_tokens.append(mapped[0])
        return f"${'; '.join(latex_tokens)}$"

    # Protect existing $...$ spans while rewriting plain text outside math delimiters
    segments = text.split("$")
    for idx in range(0, len(segments), 2):
        seg = segments[idx]
        seg = _RE_INLINE_SET_LIST.sub(_replace_set_list, seg)
        seg = _RE_INLINE_PLAIN_N0.sub(r"$\\mathbb{N}_0$", seg)
        seg = _RE_INLINE_PLAIN_Q_PRIME.sub(r"$\\mathbb{Q}'$", seg)
        segments[idx] = seg
    return "$".join(segments)
