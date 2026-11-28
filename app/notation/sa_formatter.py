"""South African CAPS post-formatter (decimal comma, space thousands, semicolon tuples)."""

from collections.abc import Sequence
from decimal import Decimal

import sympy
from sympy.printing.latex import LatexPrinter


def _group_triads(int_digits: str, sep: str) -> str:
    sign = ""
    digits = int_digits
    if digits.startswith("-"):
        sign = "-"
        digits = digits[1:]
    if len(digits) < 4:
        return f"{sign}{digits}"
    groups: list[str] = []
    while digits:
        groups.append(digits[-3:])
        digits = digits[:-3]
    groups.reverse()
    return f"{sign}{sep.join(groups)}"


def format_sa_number(
    value: int | float | Decimal | sympy.Basic,
    latex: bool = True,
) -> str:
    """Format a scalar number using South African CAPS conventions (3,14 and 10 000)."""
    sep = r"\ " if latex else " "
    dec_mark = "{,}" if latex else ","

    if isinstance(value, (int, sympy.Integer)):
        return _group_triads(str(int(value)), sep)

    if isinstance(value, sympy.Rational) and not isinstance(value, sympy.Integer):
        # Convert terminating decimals or explicit decimals; keep exact fractions in LaTeX if needed
        dec = Decimal(int(value.p)) / Decimal(int(value.q))
        text = format(dec.normalize(), "f")
    elif isinstance(value, Decimal):
        text = format(value.normalize(), "f")
    else:
        text = format(Decimal(str(float(value))).normalize(), "f")

    if "." in text:
        int_part, frac_part = text.split(".", 1)
        return f"{_group_triads(int_part, sep)}{dec_mark}{frac_part}"
    return _group_triads(text, sep)


class SALatexPrinter(LatexPrinter):
    """Custom SymPy LatexPrinter enforcing South African CAPS decimal comma and triad spaces."""

    def _print_Integer(self, expr: sympy.Integer) -> str:  # noqa: N802
        return format_sa_number(int(expr), latex=True)

    def _print_Float(self, expr: sympy.Float) -> str:  # noqa: N802
        return format_sa_number(Decimal(str(expr)), latex=True)

    def _print_Tuple(self, expr: sympy.Tuple) -> str:  # noqa: N802
        items = [self.doprint(item) for item in expr]
        return r"\left(" + r";\ ".join(items) + r"\right)"


def sympy_to_sa_latex(expr: sympy.Basic) -> str:
    """Render any SymPy expression into South African CAPS LaTeX string."""
    printer = SALatexPrinter()
    return printer.doprint(expr)


def format_sa_tuple(
    items: Sequence[sympy.Basic | int | float | Decimal],
    brackets: tuple[str, str] = ("(", ")"),
    latex: bool = True,
) -> str:
    """Format a coordinate pair or interval using mandatory CAPS semicolon delimiters."""
    formatted_items: list[str] = []
    for item in items:
        if isinstance(item, (int, float, Decimal)):
            formatted_items.append(format_sa_number(item, latex=latex))
        elif isinstance(item, sympy.Rational) and not isinstance(item, sympy.Integer):
            # Check if denominator is power of 10 / 2 / 5 for clean decimal tuple display
            q = int(item.q)
            temp = q
            for p in (2, 5):
                while temp % p == 0:
                    temp //= p
            if temp == 1:
                formatted_items.append(format_sa_number(item, latex=latex))
            else:
                formatted_items.append(sympy_to_sa_latex(item) if latex else str(item))
        else:
            formatted_items.append(sympy_to_sa_latex(item) if latex else str(item))

    delim = r";\ " if latex else "; "
    return f"{brackets[0]}{delim.join(formatted_items)}{brackets[1]}"
