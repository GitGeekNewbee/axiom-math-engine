"""Locked canonical South African CAPS Euclidean Geometry reason bank and equivalence helpers.

Provides the single authoritative source of SA CAPS / DBE geometric reason strings for
Wave 5+ geometry generators, the ``geometry_statement_reason`` grader, and ``verify_node.py``
validation guards.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

STRAIGHT_AND_PARALLEL_REASONS: tuple[str, ...] = (
    "adj. compl. ∠s",
    "vert. opp. ∠s",
    "∠s on a str. line",
    "∠s around a pt",
    "corr. ∠s; AB // CD",
    "alt. ∠s; AB // CD",
    "co-int. ∠s; AB // CD",
)

TRIANGLE_REASONS: tuple[str, ...] = (
    "sum of ∠s in △",
    "ext. ∠ of △",
    "∠s opp. equal sides",
    "base ∠s of isos. △",
    "sides opp. equal ∠s",
    "equilateral △",
)

QUADRILATERAL_REASONS: tuple[str, ...] = (
    "opp. ∠s of ∥gram",
    "opp. sides of ∥gram",
    "diags of ∥gram bisect",
    "diags of rhombus bisect at 90°",
    "diags of rhombus bisect ∠s",
    "diags of kite ⊥",
    "one pair opp. ∠s of kite =",
    "∠s of rectangle = 90°",
    "diags of rectangle =",
    "diags of square = and ⊥",
)

POLYGON_REASONS: tuple[str, ...] = (
    "sum of int. ∠s of n-gon = (n - 2) × 180°",
    "sum of int. ∠s of quad = 360°",
    "sum of int. ∠s of pentagon = 540°",
    "regular polygon: equal int. ∠s",
)

CONGRUENCY_SIMILARITY_REASONS: tuple[str, ...] = (
    "Given",
    "Common side",
    "Common ∠",
    "3rd ∠ of △",
    "SSS",
    "SAS",
    "AAS",
    "RHS",
    "≡ △s",
    "∠∠∠",
    "sides in prop.",
    "||| △s",
)

CONVERSE_LINE_REASONS: tuple[str, ...] = (
    "adj. ∠s supp.",
    "corr. ∠s =",
    "alt. ∠s =",
    "co-int. ∠s supp.",
)

PYTHAGORAS_REASONS: tuple[str, ...] = (
    "Pythagoras",
    "converse of Pythagoras",
)

ALL_CANONICAL_CAPS_REASONS: tuple[str, ...] = (
    *STRAIGHT_AND_PARALLEL_REASONS,
    *TRIANGLE_REASONS,
    *QUADRILATERAL_REASONS,
    *POLYGON_REASONS,
    *CONGRUENCY_SIMILARITY_REASONS,
)

ISOSCELES_BASE_ANGLE_REASON_PAIR: frozenset[str] = frozenset(
    {
        "∠s opp. equal sides",
        "base ∠s of isos. △",
    }
)

_EQUIVALENT_REASON_GROUPS: tuple[frozenset[str], ...] = (
    ISOSCELES_BASE_ANGLE_REASON_PAIR,
)

_PARALLEL_KIND_MAP: dict[str, str] = {
    "corr": "corr. ∠s",
    "corresponding": "corr. ∠s",
    "corr. ∠s": "corr. ∠s",
    "alt": "alt. ∠s",
    "alternate": "alt. ∠s",
    "alt. ∠s": "alt. ∠s",
    "co-int": "co-int. ∠s",
    "co_int": "co-int. ∠s",
    "coint": "co-int. ∠s",
    "co-interior": "co-int. ∠s",
    "co-int. ∠s": "co-int. ∠s",
}

_LINE_NAME_RE = re.compile(r"^(?:[A-Z]{2}|[a-z][0-9]?)$")
_PARALLEL_REASON_RE = re.compile(
    r"^(corr\. ∠s|alt\. ∠s|co-int\. ∠s);\s*([A-Z]{2}|[a-z][0-9]?)\s*//\s*([A-Z]{2}|[a-z][0-9]?)$"
)
_STATIC_CANONICAL_SET: frozenset[str] = frozenset(
    (*ALL_CANONICAL_CAPS_REASONS, *CONVERSE_LINE_REASONS, *PYTHAGORAS_REASONS)
)
_STATIC_CANONICAL_LOWER_MAP: dict[str, str] = {
    reason.lower(): reason
    for reason in (*ALL_CANONICAL_CAPS_REASONS, *CONVERSE_LINE_REASONS, *PYTHAGORAS_REASONS)
}

_CONVERSE_SYNONYM_MAP: dict[str, str] = {
    "adj. ∠s supp.": "adj. ∠s supp.",
    "adj. ∠s supp": "adj. ∠s supp.",
    "adj ∠s supp.": "adj. ∠s supp.",
    "adj ∠s supp": "adj. ∠s supp.",
    "adj. ∠s = 180°": "adj. ∠s supp.",
    "adj. ∠s add up to 180°": "adj. ∠s supp.",
    "adj. ∠s sum to 180°": "adj. ∠s supp.",
    "adjacent ∠s supp.": "adj. ∠s supp.",
    "adjacent ∠s supplementary": "adj. ∠s supp.",
    "adjacent angles supplementary": "adj. ∠s supp.",
    "converse of ∠s on a str. line": "adj. ∠s supp.",
    "converse: ∠s on a str. line": "adj. ∠s supp.",
    "corr. ∠s =": "corr. ∠s =",
    "corr ∠s =": "corr. ∠s =",
    "corr. ∠s equal": "corr. ∠s =",
    "corr ∠s equal": "corr. ∠s =",
    "corresponding ∠s =": "corr. ∠s =",
    "corresponding ∠s equal": "corr. ∠s =",
    "corresponding angles =": "corr. ∠s =",
    "corresponding angles equal": "corr. ∠s =",
    "converse corr. ∠s": "corr. ∠s =",
    "alt. ∠s =": "alt. ∠s =",
    "alt ∠s =": "alt. ∠s =",
    "alt. ∠s equal": "alt. ∠s =",
    "alt ∠s equal": "alt. ∠s =",
    "alternate ∠s =": "alt. ∠s =",
    "alternate ∠s equal": "alt. ∠s =",
    "alternate angles =": "alt. ∠s =",
    "alternate angles equal": "alt. ∠s =",
    "converse alt. ∠s": "alt. ∠s =",
    "co-int. ∠s supp.": "co-int. ∠s supp.",
    "co-int. ∠s supp": "co-int. ∠s supp.",
    "co-int ∠s supp.": "co-int. ∠s supp.",
    "co-int ∠s supp": "co-int. ∠s supp.",
    "co-int. ∠s = 180°": "co-int. ∠s supp.",
    "co-int. ∠s add up to 180°": "co-int. ∠s supp.",
    "co-int. ∠s sum to 180°": "co-int. ∠s supp.",
    "co-interior ∠s supp.": "co-int. ∠s supp.",
    "co-interior ∠s supplementary": "co-int. ∠s supp.",
    "co-interior angles supplementary": "co-int. ∠s supp.",
    "converse co-int. ∠s": "co-int. ∠s supp.",
    # Pythagoras and converse synonyms
    "pythagoras": "Pythagoras",
    "pythag": "Pythagoras",
    "pythag.": "Pythagoras",
    "theorem of pythagoras": "Pythagoras",
    "pythagoras theorem": "Pythagoras",
    "pythagoras' theorem": "Pythagoras",
    "pythagorean theorem": "Pythagoras",
    "converse of pythagoras": "converse of Pythagoras",
    "converse pythagoras": "converse of Pythagoras",
    "converse pythag": "converse of Pythagoras",
    "converse pythag.": "converse of Pythagoras",
    "converse of pythag": "converse of Pythagoras",
    "converse of pythag.": "converse of Pythagoras",
    "converse: pythagoras": "converse of Pythagoras",
    "converse of theorem of pythagoras": "converse of Pythagoras",
    "converse of pythagoras theorem": "converse of Pythagoras",
    # Isosceles triangle '=' shorthand synonyms
    "∠s opp. = sides": "∠s opp. equal sides",
    "∠s opp = sides": "∠s opp. equal sides",
    "angles opp. = sides": "∠s opp. equal sides",
    "angles opp. equal sides": "∠s opp. equal sides",
    "sides opp. = ∠s": "sides opp. equal ∠s",
    "sides opp = ∠s": "sides opp. equal ∠s",
    "sides opposite equal ∠s": "sides opp. equal ∠s",
    # Congruency & similarity synonyms (Wave 5B)
    "asa": "AAS",
    "a.s.a": "AAS",
    "a.s.a.": "AAS",
    "saa": "AAS",
    "a.a.s": "AAS",
    "a.a.s.": "AAS",
    "90°hs": "RHS",
    "90° hs": "RHS",
    "90 deg hs": "RHS",
    "90deg hs": "RHS",
    "90hs": "RHS",
    "90 hs": "RHS",
    "90° h s": "RHS",
    "r.h.s": "RHS",
    "r.h.s.": "RHS",
    "∠, ∠, ∠": "∠∠∠",
    "∠,∠,∠": "∠∠∠",
    "∠ ∠ ∠": "∠∠∠",
    "aaa": "∠∠∠",
    "a.a.a": "∠∠∠",
    "a.a.a.": "∠∠∠",
    "equiangular △s": "∠∠∠",
    "equiangular triangles": "∠∠∠",
    "equiangular △": "∠∠∠",
    "sides in prop": "sides in prop.",
    "sides in prop.": "sides in prop.",
    "prop. sides": "sides in prop.",
    "prop sides": "sides in prop.",
    "proportional sides": "sides in prop.",
    "sides in proportion": "sides in prop.",
    "corr. sides in prop.": "sides in prop.",
    "corr. sides in prop": "sides in prop.",
    "common angle": "Common ∠",
    "common ∠": "Common ∠",
    "third ∠ of △": "3rd ∠ of △",
    "3rd angle of △": "3rd ∠ of △",
    "third angle of △": "3rd ∠ of △",
    "3rd ∠ of triangle": "3rd ∠ of △",
    "third ∠ of triangle": "3rd ∠ of △",
    "3rd angle of triangle": "3rd ∠ of △",
    "third angle of triangle": "3rd ∠ of △",
    "||| △s": "||| △s",
    "||| triangles": "||| △s",
    "similar △s": "||| △s",
    "similar triangles": "||| △s",
    "≡ △s": "≡ △s",
    "≡ triangles": "≡ △s",
    "congruent △s": "≡ △s",
    "congruent triangles": "≡ △s",
}


def _strip_outer_wrappers(text: str) -> str:
    """Strip matching outer ``$...$`` or ``[...]`` wrappers without touching inner brackets."""
    s = text.strip()
    while len(s) >= 2 and s[0] == "$" and s[-1] == "$":
        s = s[1:-1].strip()
    if len(s) >= 2 and s[0] == "[" and s[-1] == "]":
        s = s[1:-1].strip()
    return s


def normalise_caps_reason(raw: str) -> str:
    """Normalise SA CAPS reason notation (``//`` vs ``∥``, ``∠`` vs ``\\angle``, ``*``/``\\times`` vs ``×``, and whitespace)."""
    if not isinstance(raw, str):
        return ""
    s = _strip_outer_wrappers(raw)
    if not s:
        return ""

    # Normalise LaTeX angle/geometry tokens to canonical Unicode CAPS symbols.
    s = re.sub(r"\\(?:measured)?angles\b", "∠s", s)
    s = re.sub(r"\\(?:measured)?angle\s*\\text\{\s*s\s*\}", "∠s", s)
    s = re.sub(r"\\(?:measured)?angle\s*s\b", "∠s", s)
    s = re.sub(r"\\(?:measured)?angle(?![a-zA-Z])", "∠", s)
    s = re.sub(r"∠\s+s\b", "∠s", s)
    s = re.sub(r"\\triangles\b", "△s", s)
    s = re.sub(r"\\triangle\s*\\text\{\s*s\s*\}", "△s", s)
    s = re.sub(r"\\triangle\s*s\b", "△s", s)
    s = re.sub(r"\\triangle(?![a-zA-Z])", "△", s)
    s = re.sub(r"△\s+s\b", "△s", s)
    s = re.sub(r"\\perp(?![a-zA-Z])", "⊥", s)
    s = re.sub(r"\\equiv(?![a-zA-Z])", "≡", s)
    s = re.sub(r"(?:\\mid\s*){3}|∣\s*∣\s*∣|\|\s*\|\s*\|", "|||", s)
    s = re.sub(r"\|\|\|\s*△s\b", "||| △s", s)
    s = re.sub(r"≡\s*△s\b", "≡ △s", s)
    s = re.sub(r"\s*(?:\\times(?![a-zA-Z])|\*|×)\s*", " × ", s)
    s = re.sub(r"\^\s*\{\s*\\circ\s*\}|\^\s*\\circ|\\degree(?![a-zA-Z])", "°", s)
    s = re.sub(r"°\s*\\text\{\s*HS\s*\}", "°HS", s, flags=re.IGNORECASE)

    # Normalise all parallelogram variants ('∥m', '//m', '//gram', '\parallel gram',
    # '\parallel\text{gram}', '\parallel\text{m}', 'parallelogram') to canonical '∥gram'
    # without touching parallel-line pairs like 'alt. ∠s; l // m'.
    s = re.sub(r"(?:\\parallel|∥|//)\s*\\text\{\s*(?:gram|m)\s*\}", "∥gram", s, flags=re.IGNORECASE)
    s = re.sub(r"(?<!\S)(?:\\parallel|∥|//)\s*gram\b", "∥gram", s, flags=re.IGNORECASE)
    s = re.sub(r"(?<!\S)(?:\\parallel\s*m|∥m|//m)\b", "∥gram", s)
    s = re.sub(r"(?<=\bof\s)(?:\\parallel|∥|//)\s*m\b", "∥gram", s, flags=re.IGNORECASE)
    s = re.sub(r"\bparallelogram\b", "∥gram", s, flags=re.IGNORECASE)

    # Normalise parallel-line separators ('∥', '\parallel', '//') to canonical ' // '.
    s = re.sub(r"\s*(?:\\parallel|∥|//)\s*(?!gram\b)", " // ", s)

    # Normalise semicolon spacing and collapse runs of whitespace.
    s = re.sub(r"\s*;\s*", "; ", s)
    s = re.sub(r"\s+", " ", s).strip()

    # Canonicalise converse straight-line and parallel-line reason synonyms.
    converse_canon = _CONVERSE_SYNONYM_MAP.get(s.lower())
    if converse_canon is not None:
        return converse_canon

    return s


def _validate_line_name(line_name: str) -> str:
    cleaned = line_name.strip()
    if not _LINE_NAME_RE.match(cleaned):
        raise ValueError(
            f"Invalid line label {line_name!r}; expected two uppercase vertices (e.g. 'AB') "
            "or a lowercase line label (e.g. 'l')."
        )
    if len(cleaned) == 2 and cleaned[0] == cleaned[1]:
        raise ValueError(f"Line label {line_name!r} must use two distinct vertex letters.")
    return cleaned


def format_parallel_reason(kind: str, line_a: str, line_b: str) -> str:
    """Format a parameterised SA CAPS parallel-line reason such as ``'alt. ∠s; PQ // RS'``."""
    kind_norm = normalise_caps_reason(kind).lower()
    prefix = _PARALLEL_KIND_MAP.get(kind_norm)
    if prefix is None:
        raise ValueError(
            f"Unsupported parallel reason kind {kind!r}; expected one of 'corr', 'alt', 'co-int'."
        )
    clean_a = _validate_line_name(line_a)
    clean_b = _validate_line_name(line_b)
    if _canonical_line_key(clean_a) == _canonical_line_key(clean_b):
        raise ValueError(
            f"Parallel lines must be distinct, got {clean_a!r} and {clean_b!r}."
        )
    return f"{prefix}; {clean_a} // {clean_b}"


def _canonical_line_key(line_name: str) -> str:
    """Return direction-invariant canonical key for a line name ('BA' -> 'AB')."""
    if len(line_name) == 2:
        return "".join(sorted(line_name))
    return line_name


def _parse_parallel_reason(norm_reason: str) -> tuple[str, str, str] | None:
    match = _PARALLEL_REASON_RE.match(norm_reason)
    if match is None:
        return None
    prefix, line_a, line_b = match.group(1), match.group(2), match.group(3)
    if len(line_a) == 2 and line_a[0] == line_a[1]:
        return None
    if len(line_b) == 2 and line_b[0] == line_b[1]:
        return None
    if _canonical_line_key(line_a) == _canonical_line_key(line_b):
        return None
    return prefix, line_a, line_b


def is_valid_caps_reason(reason: str) -> bool:
    """Return True if ``reason`` is a locked canonical SA CAPS reason or valid parallel reason."""
    norm = normalise_caps_reason(reason)
    if not norm:
        return False
    if norm in _STATIC_CANONICAL_SET:
        return True
    return _parse_parallel_reason(norm) is not None


def reasons_equivalent(submitted: str, expected: str) -> bool:
    """Return True when ``submitted`` and ``expected`` are equivalent SA CAPS geometric reasons.

    Handles:
    - Notation normalisation (``//`` vs ``∥``, ``∠`` vs ``\\angle``, whitespace).
    - Interchangeable isosceles triangle base-angle reasons
      (``"∠s opp. equal sides"`` <-> ``"base ∠s of isos. △"``).
    - Direction/order invariance on parallel-line pairs (``AB // CD`` == ``CD // AB`` == ``BA // DC``).
    """
    norm_sub = normalise_caps_reason(submitted)
    norm_exp = normalise_caps_reason(expected)
    if not norm_sub or not norm_exp:
        return False
    if norm_sub == norm_exp:
        return True

    # Case-insensitive match for static canonical reasons (e.g. 'given' == 'Given').
    canon_sub = _STATIC_CANONICAL_LOWER_MAP.get(norm_sub.lower(), norm_sub)
    canon_exp = _STATIC_CANONICAL_LOWER_MAP.get(norm_exp.lower(), norm_exp)
    if canon_sub == canon_exp:
        return True

    # Interchangeable SA CAPS reason equivalence groups (e.g. isosceles base-angle pair).
    for group in _EQUIVALENT_REASON_GROUPS:
        if canon_sub in group and canon_exp in group:
            return True

    # Parallel-line order and endpoint reversal invariance (AB // CD == CD // AB == BA // DC).
    p_sub = _parse_parallel_reason(norm_sub)
    p_exp = _parse_parallel_reason(norm_exp)
    if p_sub is not None and p_exp is not None:
        return (
            p_sub[0] == p_exp[0]
            and frozenset({_canonical_line_key(p_sub[1]), _canonical_line_key(p_sub[2])})
            == frozenset({_canonical_line_key(p_exp[1]), _canonical_line_key(p_exp[2])})
        )

    return False


def has_competing_isosceles_reasons(reason_bank: Sequence[str]) -> bool:
    """Return True if ``reason_bank`` offers both interchangeable isosceles reasons simultaneously."""
    normalised = {normalise_caps_reason(item) for item in reason_bank if isinstance(item, str)}
    return ISOSCELES_BASE_ANGLE_REASON_PAIR.issubset(normalised)
