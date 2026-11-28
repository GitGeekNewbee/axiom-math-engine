"""Two-tier numeric probe + bounded 100 ms symbolic equivalence verifier."""

from concurrent.futures import ThreadPoolExecutor, TimeoutError
from dataclasses import dataclass

import sympy

from app.config import get_settings
from app.notation.ast_forms import RequiredASTForm, validate_ast_form

_PROBE_POINTS: tuple[float, ...] = (-2.3, -0.7, 0.5, 1.7, 3.1)


@dataclass(frozen=True, slots=True)
class GradingOutcome:
    """Result of Stage 2 structural AST + symbolic equivalence evaluation."""

    is_correct: bool
    reason: str  # "MATCH", "FORM_MISMATCH", "VALUE_MISMATCH", "TIMEOUT"
    detail_message: str | None = None


def _numeric_probe_matches(user_expr: sympy.Expr, target_expr: sympy.Expr) -> bool:
    symbols = sorted(user_expr.free_symbols | target_expr.free_symbols, key=lambda s: s.name)
    if not symbols:
        try:
            diff_val = abs(complex(sympy.N(user_expr - target_expr)))
            return diff_val <= 1e-7
        except Exception:
            return True

    valid_probes = 0
    for base_pt in _PROBE_POINTS:
        subs_map = {sym: base_pt + 0.31 * i for i, sym in enumerate(symbols)}
        try:
            u_val = complex(user_expr.subs(subs_map).evalf())
            t_val = complex(target_expr.subs(subs_map).evalf())
            if any(
                v != v or abs(v) > 1e12 for v in (u_val.real, u_val.imag, t_val.real, t_val.imag)
            ):
                continue
            valid_probes += 1
            if abs(u_val - t_val) > 1e-6:
                return False
        except (ZeroDivisionError, TypeError, ValueError, ArithmeticError):
            continue
    return True


def _symbolic_zero_check(user_expr: sympy.Expr, target_expr: sympy.Expr) -> bool:
    diff = sympy.simplify(sympy.expand(user_expr - target_expr))
    return bool(diff == 0)


def verify_symbolic_equivalence(
    user_exprs: tuple[sympy.Expr, ...],
    target_exprs: tuple[sympy.Expr, ...],
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    timeout_ms: int | None = None,
) -> GradingOutcome:
    """Verify AST structural form, 5-point numeric probe, and bounded symbolic equivalence."""
    if len(user_exprs) != len(target_exprs):
        return GradingOutcome(
            is_correct=False,
            reason="VALUE_MISMATCH",
            detail_message=f"Expected {len(target_exprs)} item(s), got {len(user_exprs)}.",
        )

    settings = get_settings()
    effective_timeout_s = (timeout_ms or settings.sympy_timeout_ms) / 1000.0

    # 1. Stage 2 structural AST form check on un-simplified expression
    for u_expr in user_exprs:
        form_ok, form_msg = validate_ast_form(u_expr, required_form)
        if not form_ok:
            return GradingOutcome(
                is_correct=False,
                reason="FORM_MISMATCH",
                detail_message=form_msg,
            )

    # 2. Tier 1 fast 5-point numeric probe (< 2 ms)
    for u_expr, t_expr in zip(user_exprs, target_exprs, strict=True):
        if not _numeric_probe_matches(u_expr, t_expr):
            return GradingOutcome(
                is_correct=False,
                reason="VALUE_MISMATCH",
                detail_message="Expression is not mathematically equivalent to the solution.",
            )

    # 3. Bounded symbolic equivalence check
    executor = ThreadPoolExecutor(max_workers=1)
    try:
        for u_expr, t_expr in zip(user_exprs, target_exprs, strict=True):
            future = executor.submit(_symbolic_zero_check, u_expr, t_expr)
            is_zero = future.result(timeout=effective_timeout_s)
            if not is_zero:
                return GradingOutcome(
                    is_correct=False,
                    reason="VALUE_MISMATCH",
                    detail_message="Expression is not symbolically equivalent to the solution.",
                )
    except TimeoutError:
        executor.shutdown(wait=False, cancel_futures=True)
        return GradingOutcome(
            is_correct=False,
            reason="TIMEOUT",
            detail_message="Symbolic verification timed out (100 ms complexity bound).",
        )
    finally:
        executor.shutdown(wait=False)

    return GradingOutcome(is_correct=True, reason="MATCH")
