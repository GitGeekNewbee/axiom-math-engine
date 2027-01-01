"""Stage 1 South African CAPS Lexer & Unevaluated SymPy AST Builder."""

import ast
import re
from dataclasses import dataclass

import sympy


@dataclass(frozen=True)
class SAParseResult:
    """Result of parsing a raw student string under SA CAPS notation rules."""

    is_format_intercept: bool
    format_hint_message: str | None = None
    parsed_items: tuple[sympy.Expr, ...] | None = None
    normalized_ascii_items: tuple[str, ...] | None = None


_DECIMAL_POINT_RE = re.compile(r"\d+\.\d+")
_THOUSANDS_COMMA_RE = re.compile(r"(?<!\d)\d{1,3}(?:,\d{3})+(?!\d)")
_THOUSANDS_SPACE_RE = re.compile(r"(?<=\d)\s+(?=\d{3}(?:\b|\D))")
_DECIMAL_COMMA_RE = re.compile(r"(?<=\d),(?=\d)")
_LATEX_SPACING_RE = re.compile(r"\\(?:qquad|quad)(?![a-zA-Z])|\\[,; ]")
_SCIENTIFIC_TIMES_RE = re.compile(r"(\\times|\\cdot|[×⋅✕])\s*10\s*(\^|\*\*)")
_LATEX_FRAC_RE = re.compile(
    r"\\d?frac\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}"
)

# Implicit juxtaposed monomial immediately following '/' (e.g. 1/16x**2 -> 1/(16x**2))
_IMPLICIT_DENOM_MONOMIAL_RE = re.compile(
    r"/\s*([0-9a-zA-Z]+(?:\*\*\(?-?\d+\)?[0-9a-zA-Z]*)*)"
)

# Implicit multiplication patterns:
# 1) Digit followed by letter or opening paren: 2x -> 2*x, 2(x+1) -> 2*(x+1)
_IMPLICIT_NUM_VAR_RE = re.compile(r"(?<=\d)\s*(?=[a-zA-Z\(])")
# 2) Closing paren followed by letter, digit, or opening paren: (a)(b) -> (a)*(b), (x)2 -> (x)*2
_IMPLICIT_PAREN_RE = re.compile(r"(?<=\))\s*(?=[a-zA-Z0-9\(])")
# 3) Single variable letter followed by opening paren: x(x+1) -> x*(x+1) (excluding sqrt)
_IMPLICIT_VAR_PAREN_RE = re.compile(r"(?<![a-zA-Z])([a-zA-Z])\s*(?=\()")


class _UnevaluatedSymPyBuilder(ast.NodeVisitor):
    """Build an unevaluated SymPy AST from a Python AST to preserve structural form."""

    def __init__(self, max_exponent_abs: int = 20, max_digits: int = 18) -> None:
        self.max_exponent_abs = max_exponent_abs
        self.max_digits = max_digits

    def build(self, node: ast.AST) -> sympy.Expr:
        if isinstance(node, ast.Expression):
            return self.build(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, int):
                if len(str(abs(node.value))) > self.max_digits:
                    raise ValueError("Integer literal exceeds maximum allowed digits.")
                return sympy.Integer(node.value)
            if isinstance(node.value, float):
                return sympy.Rational(str(node.value))
            raise ValueError(f"Unsupported constant: {node.value!r}")

        if isinstance(node, ast.Name):
            if node.id == "pi":
                return sympy.pi
            if len(node.id) == 1 and node.id.isalpha():
                return sympy.Symbol(node.id)
            if len(node.id) == 2 and node.id[0].isupper() and node.id[1].isdigit():
                return sympy.Symbol(node.id)
            raise ValueError(f"Unsupported identifier '{node.id}'. Use single-letter variables.")

        if isinstance(node, ast.UnaryOp):
            operand = self.build(node.operand)
            if isinstance(node.op, ast.UAdd):
                return operand
            if isinstance(node.op, ast.USub):
                if isinstance(operand, sympy.Number):
                    return -operand
                return sympy.Mul(sympy.Integer(-1), operand, evaluate=False)
            raise ValueError("Unsupported unary operator.")

        if isinstance(node, ast.BinOp):
            left = self.build(node.left)
            right = self.build(node.right)

            if isinstance(node.op, ast.Add):
                return sympy.Add(left, right, evaluate=False)
            if isinstance(node.op, ast.Sub):
                neg_right = (
                    -right
                    if isinstance(right, sympy.Number)
                    else sympy.Mul(sympy.Integer(-1), right, evaluate=False)
                )
                return sympy.Add(left, neg_right, evaluate=False)
            if isinstance(node.op, ast.Mult):
                return sympy.Mul(left, right, evaluate=False)
            if isinstance(node.op, ast.Div):
                if right == 0:
                    raise ValueError("Division by zero is undefined.")
                inv_right = sympy.Pow(right, sympy.Integer(-1), evaluate=False)
                return sympy.Mul(left, inv_right, evaluate=False)
            if isinstance(node.op, ast.Pow):
                if isinstance(right, sympy.Integer):
                    if abs(int(right)) > self.max_exponent_abs:
                        raise ValueError(
                            f"Exponent magnitude |{int(right)}| exceeds maximum of {self.max_exponent_abs}"
                        )
                return sympy.Pow(left, right, evaluate=False)
            raise ValueError("Unsupported binary operator.")

        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "sqrt":
                if len(node.args) != 1:
                    raise ValueError("sqrt() takes exactly 1 argument.")
                arg = self.build(node.args[0])
                return sympy.Pow(arg, sympy.Rational(1, 2), evaluate=False)
            raise ValueError("Unsupported function call.")

        raise ValueError(f"Unsupported syntax element: {type(node).__name__}")


def _split_multi_variable_runs(segment: str) -> str:
    """Split adjacent single-letter variables like 'xy' or 'a^2b^3' into 'x*y' and 'a^2*b^3'."""
    protected = re.sub(r"\bsqrt\b", "\x000\x00", segment, flags=re.IGNORECASE)
    protected = re.sub(r"\bpi\b", "\x001\x00", protected)

    # Split adjacent letters: ab -> a*b
    while re.search(r"([a-zA-Z])([a-zA-Z])", protected):
        protected = re.sub(r"([a-zA-Z])([a-zA-Z])", r"\1*\2", protected)

    protected = protected.replace("\x000\x00", "sqrt").replace("\x001\x00", "pi")
    return protected


def _normalize_single_segment(seg: str) -> str:
    """Normalize a single SA mathematical expression segment into valid Python expression syntax."""
    s = seg.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left[", "(").replace(r"\right]", ")")
    s = s.replace(r"\left", "").replace(r"\right", "")
    s = s.replace("[", "(").replace("]", ")")

    guard = 0
    while _LATEX_FRAC_RE.search(s) and guard < 10:
        s = _LATEX_FRAC_RE.sub(r"((\1)/(\2))", s)
        guard += 1

    # Remove thin spaces / thousands spaces between digits
    s = _LATEX_SPACING_RE.sub(" ", s)
    prev = None
    while prev != s:
        prev = s
        s = _THOUSANDS_SPACE_RE.sub("", s)

    # Convert LaTeX decimal comma braces {,} and decimal commas to decimal points for Python parsing
    s = s.replace("{,}", ",")
    s = _DECIMAL_COMMA_RE.sub(".", s)

    # Replace LaTeX / Unicode operators
    s = _SCIENTIFIC_TIMES_RE.sub(r"*10\2", s)
    s = (
        s.replace(r"\times", "*")
        .replace(r"\cdot", "*")
        .replace(r"\div", "/")
        .replace("×", "*")
        .replace("⋅", "*")
        .replace("÷", "/")
        .replace("−", "-")
    )

    # Replace LaTeX sqrt
    s = re.sub(r"\\sqrt\{([^{}]+)\}", r"sqrt(\1)", s)
    # Replace braces around exponents: x^{12} -> x^(12)
    s = s.replace("{", "(").replace("}", ")")
    # Replace caret with Python power operator
    s = s.replace("^", "**")

    # Group juxtaposed denominator monomials after '/' (e.g. 1/16x**2 -> 1/(16x**2))
    # so implicit multiplication binds tighter than division, matching Live Math Preview.
    s = _IMPLICIT_DENOM_MONOMIAL_RE.sub(r"/(\1)", s)

    # Split multi-letter variable runs (excluding sqrt and pi)
    s = _split_multi_variable_runs(s)

    # Insert explicit multiplication for implicit cases
    s = _IMPLICIT_NUM_VAR_RE.sub("*", s)
    s = _IMPLICIT_PAREN_RE.sub("*", s)
    s = _IMPLICIT_VAR_PAREN_RE.sub(r"\1*", s)

    # Also handle power followed immediately by variable: x**2y -> x**2*y
    s = re.sub(r"(\*\*\s*\(?-?\d+\)?)\s*([a-zA-Z])", r"\1*\2", s)

    return s


_COORD_PREFIX_RE = re.compile(
    r"^[A-Za-z](?:(?:'|’|\\prime|\^\{\s*\\prime\s*\})+|_\{?[0-9]+\}?)?\s*(?=\()"
)


def _has_matching_outer_parens(text: str) -> bool:
    """Return True if ``text`` is wrapped in a single matching outer ``(...)`` pair."""
    if len(text) < 2 or not (text.startswith("(") and text.endswith(")")):
        return False
    depth = 0
    for idx, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0 and idx < len(text) - 1:
                return False
            if depth < 0:
                return False
    return depth == 0


def _strip_coord_tuple_wrappers(text: str) -> str:
    """Strip outer ``$``, ``\\left(``/``\\right)``, optional point prefixes (``A'``, ``B''``, ``P``), and matching ``(...)``."""
    s = re.sub(r"^\$+|\$+$", "", text.strip()).strip()
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left[", "(").replace(r"\right]", ")")
    m_pref = _COORD_PREFIX_RE.match(s)
    if m_pref:
        candidate = s[m_pref.end() :].strip()
        if _has_matching_outer_parens(candidate):
            s = candidate
    if _has_matching_outer_parens(s):
        s = s[1:-1].strip()
    return s


def parse_sa_input(
    raw_input: str,
    expected_arity: int = 1,
    expect_integer: bool = False,
    allow_decimal_point: bool = False,
) -> SAParseResult:
    """Parse raw student input according to South African CAPS conventions."""
    if not raw_input or not raw_input.strip():
        raise ValueError("Input cannot be empty.")

    cleaned = _LATEX_SPACING_RE.sub(" ", raw_input.strip()).strip()

    # Stage 1 Format Intercept A: Decimal point used instead of South African decimal comma
    if not allow_decimal_point and _DECIMAL_POINT_RE.search(cleaned):
        return SAParseResult(
            is_format_intercept=True,
            format_hint_message=(
                "In South African CAPS notation, use a decimal comma (,) instead of a decimal point (.)."
            ),
        )

    # Stage 1 Format Intercept B: Comma used as a list separator when multiple values are expected
    if expected_arity > 1 and ";" not in cleaned and "," in cleaned:
        return SAParseResult(
            is_format_intercept=True,
            format_hint_message=(
                "Use a semicolon (;) to separate multiple values so it is not confused with a decimal comma (,)."
            ),
        )

    # Stage 1 Format Intercept C: Anglo comma thousands separator (e.g. 10,000)
    if _THOUSANDS_COMMA_RE.search(cleaned) and expect_integer:
        return SAParseResult(
            is_format_intercept=True,
            format_hint_message=(
                "In South African CAPS notation, separate thousands with spaces (e.g. 10 000), not commas."
            ),
        )

    # Stage 1 Format Intercept D: Decimal comma or point used inside an integer-only answer
    if expect_integer and ("," in cleaned or "." in cleaned):
        return SAParseResult(
            is_format_intercept=True,
            format_hint_message=(
                "This question expects an integer (whole number) answer without a decimal comma or point."
            ),
        )

    # Strip outer '$', '\left('/'\right)', optional point prefixes (e.g. "A'(3 ; -2)"),
    # and balanced outer parentheses around multi-value coordinate tuples like '(2,5; -1,25)'
    tuple_body = cleaned
    if expected_arity > 1:
        tuple_body = _strip_coord_tuple_wrappers(tuple_body)

    raw_segments = [seg.strip() for seg in tuple_body.split(";") if seg.strip()]
    if len(raw_segments) != expected_arity:
        if expected_arity == 1:
            return SAParseResult(
                is_format_intercept=True,
                format_hint_message="Please enter a single mathematical expression (do not use ';').",
            )
        return SAParseResult(
            is_format_intercept=True,
            format_hint_message=(
                f"Expected {expected_arity} values separated by a semicolon (;), but received {len(raw_segments)}."
            ),
        )

    builder = _UnevaluatedSymPyBuilder()
    parsed_exprs: list[sympy.Expr] = []
    normalized_strs: list[str] = []

    for seg in raw_segments:
        norm = _normalize_single_segment(seg)
        normalized_strs.append(norm)
        try:
            tree = ast.parse(norm, mode="eval")
        except SyntaxError as exc:
            raise ValueError(f"Could not parse mathematical expression '{seg}'.") from exc
        parsed_exprs.append(builder.build(tree))

    return SAParseResult(
        is_format_intercept=False,
        format_hint_message=None,
        parsed_items=tuple(parsed_exprs),
        normalized_ascii_items=tuple(normalized_strs),
    )