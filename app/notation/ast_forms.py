"""Stage 2 structural AST form assertions prior to symbolic equivalence grading."""

import math
from enum import StrEnum

import sympy


class RequiredASTForm(StrEnum):
    """Required structural form for a student's un-simplified SymPy AST."""

    ANY_EQUIVALENT = "ANY_EQUIVALENT"
    FACTORED_PRODUCT = "FACTORED_PRODUCT"
    COMPLETED_SQUARE = "COMPLETED_SQUARE"
    EXPANDED_POLYNOMIAL = "EXPANDED_POLYNOMIAL"
    SIMPLIFIED_RATIONAL = "SIMPLIFIED_RATIONAL"
    EXACT_SURD = "EXACT_SURD"
    POSITIVE_EXPONENTS_ONLY = "POSITIVE_EXPONENTS_ONLY"
    SCIENTIFIC_NOTATION = "SCIENTIFIC_NOTATION"
    STANDARD_DECIMAL_OR_INT = "STANDARD_DECIMAL_OR_INT"
    PRIME_FACTORISATION = "PRIME_FACTORISATION"


def _flatten_add_terms(expr: sympy.Expr) -> list[sympy.Expr]:
    """Recursively flatten nested unevaluated sympy.Add trees into a flat list of additive terms."""
    if isinstance(expr, sympy.Add):
        terms: list[sympy.Expr] = []
        for arg in expr.args:
            terms.extend(_flatten_add_terms(arg))
        return terms
    return [expr]


def _flatten_mul_factors(expr: sympy.Expr) -> list[sympy.Expr]:
    """Recursively flatten nested unevaluated sympy.Mul trees into a flat list of factors."""
    if isinstance(expr, sympy.Mul):
        factors: list[sympy.Expr] = []
        for arg in expr.args:
            factors.extend(_flatten_mul_factors(arg))
        return factors
    if (
        isinstance(expr, sympy.Pow)
        and expr.args[1] == -1
        and isinstance(expr.args[0], sympy.Mul)
    ):
        denom_factors: list[sympy.Expr] = []
        for arg in _flatten_mul_factors(expr.args[0]):
            denom_factors.append(
                sympy.Pow(arg, sympy.Integer(-1), evaluate=False)
            )
        return denom_factors
    return [expr]


def _has_uncollected_or_unexpanded_add(expr: sympy.Add) -> bool:
    """Return True if an Add factor contains unexpanded bracket products or uncollected like terms."""
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Mul):
            if any(isinstance(arg, sympy.Add) and arg.free_symbols for arg in sub.args):
                return True
        if isinstance(sub, sympy.Pow) and isinstance(sub.args[0], sympy.Add):
            if (
                sub.args[0].free_symbols
                and isinstance(sub.args[1], sympy.Integer)
                and int(sub.args[1]) >= 2
            ):
                return True
    seen_sigs: set[sympy.Expr] = set()
    for term in _flatten_add_terms(expr):
        if not term.free_symbols:
            sig: sympy.Expr = sympy.Integer(1)
        else:
            expanded_t = sympy.expand(term.doit())
            if isinstance(expanded_t, sympy.Add):
                return True
            _, rest = expanded_t.as_coeff_mul()
            sig = sympy.Mul(*rest)
        if sig in seen_sigs:
            return True
        seen_sigs.add(sig)
    return False


def _is_irreducible_factor(factor: sympy.Expr) -> bool:
    ok, _ = _check_irreducible_primitive_factor(factor)
    return ok


def _check_irreducible_primitive_factor(factor: sympy.Expr) -> tuple[bool, str | None]:
    """Verify a single factor (or Pow base) is primitive and irreducible over ZZ."""
    base = factor.args[0] if isinstance(factor, sympy.Pow) else factor
    if not base.free_symbols:
        return True, None
    if isinstance(base, sympy.Symbol):
        return True, None
    if isinstance(base, sympy.Add) and _has_uncollected_or_unexpanded_add(base):
        return False, "Simplify and collect like terms inside each bracket."
    try:
        expanded = sympy.expand(base.doit())
        if not expanded.free_symbols:
            return False, "Simplify each factor inside brackets."
        syms = sorted(expanded.free_symbols, key=lambda s: s.name)
        poly = sympy.Poly(expanded, *syms, domain="ZZ")
    except (
        sympy.PolificationFailed,
        sympy.CoercionFailed,
        sympy.GeneratorsNeeded,
        sympy.PolynomialError,
    ):
        return False, "Use simplified integer coefficients inside each factor bracket."
    content, factors = poly.factor_list()
    if abs(int(content)) > 1:
        return (
            False,
            "A common numerical factor still remains inside a bracket. Extract the highest common factor completely.",
        )
    total_multiplicity = sum(int(exp) for _, exp in factors)
    if total_multiplicity > 1:
        return False, "One or more factors can be factorised further."
    return True, None


def is_completely_factored_ast(expr: sympy.Expr) -> tuple[bool, str | None]:
    """Verify an unevaluated SymPy AST is completely factorised over ZZ."""
    if isinstance(expr, sympy.Add):
        return (
            False,
            "Expression must be written as a factorised product, not an expanded sum.",
        )
    if isinstance(expr, sympy.Pow):
        if not (isinstance(expr.args[1], sympy.Integer) and int(expr.args[1]) >= 2):
            return False, "Power expression is not a valid factorised product."
        if not expr.args[0].free_symbols:
            return False, "Expression does not contain algebraic factors."
        ok, msg = _check_irreducible_primitive_factor(expr.args[0])
        if not ok:
            return False, msg or "Factor inside power can be factorised further."
        return True, None
    if isinstance(expr, sympy.Mul):
        flat_factors = _flatten_mul_factors(expr)
        non_numeric_factors = [f for f in flat_factors if f.free_symbols]
        if not non_numeric_factors:
            return False, "Expression does not contain algebraic factors."

        neg_one_count = 0
        non_unit_ints: list[int] = []
        meaningful_count = 0

        for factor in flat_factors:
            if isinstance(factor, sympy.Integer):
                val = int(factor)
                if val == 1:
                    return False, "Omit trivial factor 1 from your factorised product."
                if val == -1:
                    neg_one_count += 1
                    if neg_one_count > 1:
                        return False, "Simplify the negative signs in your factorised product."
                else:
                    non_unit_ints.append(val)
                    meaningful_count += 1
            elif isinstance(factor, sympy.Number) or (
                isinstance(factor, sympy.Pow) and factor.args[1] == -1
            ):
                return False, "Factorise using integer factors without fractions."
            elif factor.free_symbols:
                if isinstance(factor, sympy.Pow):
                    if not (isinstance(factor.args[1], sympy.Integer) and int(factor.args[1]) >= 1):
                        return False, "Use positive whole-number exponents in factorised products."
                    meaningful_count += int(factor.args[1])
                else:
                    meaningful_count += 1
                ok, msg = _check_irreducible_primitive_factor(factor)
                if not ok:
                    return False, msg or "One or more factors can be factorised further."
            else:
                return False, "Write the expression as a clean product of factors."

        if len(non_unit_ints) > 1 or (neg_one_count >= 1 and any(v < 0 for v in non_unit_ints)):
            return False, "Combine numerical factors into a single simplified HCF coefficient."
        if meaningful_count < 2:
            return False, "Expression is not yet factorised into a product of factors."
        return True, None

    return False, "Expression is not in factorised product form."


def _contains_fraction_denominator(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` contains any negative power or non-integer rational denominator."""
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Pow) and sub.args[1].is_number:
            try:
                if float(sub.args[1]) < 0:
                    return True
            except Exception:
                continue
        if isinstance(sub, sympy.Rational) and not isinstance(sub, sympy.Integer):
            return True
    return False


def _split_unevaluated_fraction(
    expr: sympy.Expr,
) -> tuple[list[sympy.Expr], list[sympy.Expr]]:
    """Split an unevaluated non-Add expression into flat numerator and denominator factor lists."""
    flat = _flatten_mul_factors(expr)
    num_factors: list[sympy.Expr] = []
    den_factors: list[sympy.Expr] = []
    for factor in flat:
        if isinstance(factor, sympy.Pow) and factor.args[1].is_number:
            try:
                exp_val = float(factor.args[1])
            except Exception:
                exp_val = 0.0
            if exp_val < 0:
                if factor.args[1] == -1:
                    den_factors.append(factor.args[0])
                else:
                    den_factors.append(
                        sympy.Pow(factor.args[0], -factor.args[1], evaluate=False)
                    )
                continue
        if isinstance(factor, sympy.Rational) and not isinstance(factor, sympy.Integer):
            if int(factor.p) != 1:
                num_factors.append(sympy.Integer(int(factor.p)))
            den_factors.append(sympy.Integer(int(factor.q)))
            continue
        num_factors.append(factor)
    return num_factors, den_factors


def _check_flat_product_simplified(
    factors: list[sympy.Expr],
    *,
    is_numerator: bool = True,
) -> tuple[bool, str | None]:
    """Verify a flat product of numerator or denominator factors has no uncombined numbers or bases."""
    if not factors:
        return True, None
    non_unit_ints: list[int] = []
    pos_one_count = 0
    neg_one_count = 0
    has_symbolic_factor = any(f.free_symbols for f in factors)
    seen_sym_bases: set[sympy.Symbol] = set()
    for factor in factors:
        if isinstance(factor, sympy.Integer):
            val = int(factor)
            if val == 1:
                pos_one_count += 1
            elif val == -1:
                neg_one_count += 1
                if neg_one_count > 1:
                    return False, "Simplify multiple negative signs in your expression."
            else:
                non_unit_ints.append(val)
        elif isinstance(factor, sympy.Symbol):
            if factor in seen_sym_bases:
                return False, "Combine repeated variable factors using exponents."
            seen_sym_bases.add(factor)
        elif (
            isinstance(factor, sympy.Pow)
            and isinstance(factor.args[0], sympy.Symbol)
            and isinstance(factor.args[1], sympy.Integer)
        ):
            if int(factor.args[1]) in (0, 1):
                return False, "Simplify trivial exponents (0 or 1) completely."
            if factor.args[0] in seen_sym_bases:
                return False, "Combine powers with the same variable base."
            seen_sym_bases.add(factor.args[0])
    if pos_one_count > 1:
        return False, "Omit trivial factor 1 from your simplified expression."
    if pos_one_count == 1:
        if len(factors) == 1:
            if not is_numerator:
                return False, "Omit trivial factor 1 from your simplified expression."
        elif not (has_symbolic_factor and not non_unit_ints):
            return False, "Omit trivial factor 1 from your simplified expression."
    if len(non_unit_ints) > 1 or (neg_one_count >= 1 and any(v < 0 for v in non_unit_ints)):
        return False, "Multiply numerical coefficients together completely."
    return True, None


def _check_expanded_poly_terms_simplified(expr: sympy.Expr) -> tuple[bool, str | None]:
    """Verify an additive polynomial has no unexpanded brackets, uncollected like terms, or unmultiplied coefficients."""
    ok, msg = validate_ast_form(expr, RequiredASTForm.EXPANDED_POLYNOMIAL)
    if not ok:
        return False, msg
    for term in _flatten_add_terms(expr):
        if isinstance(term, sympy.Mul):
            term_ok, term_msg = _check_flat_product_simplified(
                _flatten_mul_factors(term), is_numerator=True
            )
            if not term_ok:
                return False, term_msg
    return True, None


def is_simplified_rational_ast(
    expr: sympy.Expr,
    *,
    require_expanded_numerator: bool = False,
) -> tuple[bool, str | None]:
    """Verify an unevaluated SymPy AST is a single fully simplified rational expression (or polynomial)."""
    # 1. Reject explicit division by 1 or -1 anywhere in the AST
    for sub in sympy.preorder_traversal(expr):
        if (
            isinstance(sub, sympy.Pow)
            and sub.args[1] == -1
            and isinstance(sub.args[0], sympy.Integer)
            and abs(int(sub.args[0])) == 1
        ):
            return False, "Simplify the denominator completely (omit division by 1 or -1)."

    # 2. Top-level sum: reject uncombined sums of fractions; validate pure polynomials
    if isinstance(expr, sympy.Add):
        if _contains_fraction_denominator(expr):
            return False, "Combine all terms into a single simplified algebraic fraction."
        return _check_expanded_poly_terms_simplified(expr)

    # 3. Split unevaluated numerator and denominator factors
    num_factors, den_factors = _split_unevaluated_fraction(expr)

    # Reject nested/compound fractions inside numerator or denominator factors
    for factor in num_factors + den_factors:
        if _contains_fraction_denominator(factor):
            return False, "Simplify compound fractions into a single fraction."

    num_ok, num_msg = _check_flat_product_simplified(num_factors, is_numerator=True)
    if not num_ok:
        return False, num_msg
    den_ok, den_msg = _check_flat_product_simplified(den_factors, is_numerator=False)
    if not den_ok:
        return False, den_msg

    num_expr = (
        sympy.Integer(1)
        if not num_factors
        else (num_factors[0] if len(num_factors) == 1 else sympy.Mul(*num_factors, evaluate=False))
    )
    den_expr = (
        sympy.Integer(1)
        if not den_factors
        else (den_factors[0] if len(den_factors) == 1 else sympy.Mul(*den_factors, evaluate=False))
    )

    if require_expanded_numerator:
        num_to_check = num_expr
        if (
            len(num_factors) == 2
            and isinstance(num_factors[0], sympy.Integer)
            and int(num_factors[0]) == -1
            and isinstance(num_factors[1], sympy.Add)
        ):
            num_to_check = num_factors[1]
        elif (
            len(num_factors) == 2
            and isinstance(num_factors[1], sympy.Integer)
            and int(num_factors[1]) == -1
            and isinstance(num_factors[0], sympy.Add)
        ):
            num_to_check = num_factors[0]
        exp_ok, exp_msg = _check_expanded_poly_terms_simplified(num_to_check)
        if not exp_ok:
            return False, exp_msg
    else:
        non_unit_num = [
            f
            for f in num_factors
            if not (isinstance(f, sympy.Integer) and abs(int(f)) == 1)
        ]
        if len(non_unit_num) == 1 and isinstance(non_unit_num[0], sympy.Add):
            exp_ok, exp_msg = _check_expanded_poly_terms_simplified(non_unit_num[0])
            if not exp_ok:
                return False, exp_msg

    # 4. Check for remaining common numerical or polynomial factors between numerator and denominator
    if den_factors:
        try:
            exp_num = sympy.expand(num_expr.doit())
            exp_den = sympy.expand(den_expr.doit())
        except Exception:
            return False, "Enter a valid simplified algebraic fraction."
        if exp_den == 0:
            return False, "Denominator cannot be zero."
        if not exp_num.free_symbols and not exp_den.free_symbols:
            if isinstance(exp_num, sympy.Integer) and isinstance(exp_den, sympy.Integer):
                if abs(int(exp_den)) <= 1:
                    return False, "Simplify the fraction completely."
                if math.gcd(abs(int(exp_num)), abs(int(exp_den))) > 1:
                    return False, "Fraction is not in lowest terms (common factor remains)."
        else:
            try:
                gcd_expr = sympy.gcd(exp_num, exp_den)
            except Exception:
                gcd_expr = sympy.Integer(1)
            if gcd_expr.free_symbols or (
                isinstance(gcd_expr, sympy.Integer) and abs(int(gcd_expr)) > 1
            ):
                return (
                    False,
                    "Algebraic fraction is not fully simplified (common factors remain).",
                )
    return True, None


def validate_ast_form(
    expr: sympy.Expr,
    required_form: RequiredASTForm,
) -> tuple[bool, str | None]:
    """Verify whether the student's un-simplified SymPy AST satisfies required_form."""
    if required_form == RequiredASTForm.ANY_EQUIVALENT:
        return True, None

    if required_form == RequiredASTForm.FACTORED_PRODUCT:
        return is_completely_factored_ast(expr)

    if required_form == RequiredASTForm.COMPLETED_SQUARE:
        terms = list(expr.args) if isinstance(expr, sympy.Add) else [expr]
        if len(terms) > 2:
            return (
                False,
                "Expression must be in completed-square form a(x + p)^2 + q.",
            )
        square_terms = []
        const_terms = []
        for term in terms:
            if not term.free_symbols:
                const_terms.append(term)
            elif isinstance(term, sympy.Pow) and term.args[1] == 2:
                square_terms.append(term.args[0])
            elif isinstance(term, sympy.Mul):
                flat_factors = _flatten_mul_factors(term)
                pow_parts = [
                    a for a in flat_factors if isinstance(a, sympy.Pow) and a.args[1] == 2
                ]
                other_syms = [
                    a
                    for a in flat_factors
                    if a not in pow_parts and a.free_symbols
                ]
                if len(pow_parts) == 1 and not other_syms:
                    square_terms.append(pow_parts[0].args[0])
                else:
                    return (
                        False,
                        "Expression must be in completed-square form a(x + p)^2 + q.",
                    )
            else:
                return (
                    False,
                    "Expression must be in completed-square form a(x + p)^2 + q.",
                )
        if len(square_terms) != 1 or len(const_terms) > 1:
            return (
                False,
                "Expression must be in completed-square form a(x + p)^2 + q.",
            )
        inner_poly = sympy.Poly(sympy.expand(square_terms[0]))
        if inner_poly.total_degree() != 1:
            return False, "Base inside square must be linear in the variable."
        return True, None

    if required_form == RequiredASTForm.EXPANDED_POLYNOMIAL:
        for sub in sympy.preorder_traversal(expr):
            if isinstance(sub, sympy.Mul):
                if any(isinstance(arg, sympy.Add) and arg.free_symbols for arg in sub.args):
                    return False, "Expression must be fully expanded (remove brackets)."
            if isinstance(sub, sympy.Pow) and isinstance(sub.args[0], sympy.Add):
                if sub.args[0].free_symbols and int(sub.args[1]) >= 2:
                    return False, "Expression must be fully expanded (expand powers of sums)."
        # Also verify like terms have been collected (e.g. reject '4 + (y + 11)' or '4 + y + 11')
        flat_terms = _flatten_add_terms(expr)
        seen_term_sigs: set[sympy.Expr] = set()
        for term in flat_terms:
            if not term.free_symbols:
                sig: sympy.Expr = sympy.Integer(1)
            else:
                expanded_t = sympy.expand(term)
                if isinstance(expanded_t, sympy.Add):
                    return False, "Expression must be fully expanded (remove brackets)."
                _, rest = expanded_t.as_coeff_mul()
                sig = sympy.Mul(*rest)
            if sig in seen_term_sigs:
                return False, "Collect all like terms in your simplified expression."
            seen_term_sigs.add(sig)
        return True, None

    if required_form == RequiredASTForm.SIMPLIFIED_RATIONAL:
        return is_simplified_rational_ast(expr)

    if required_form == RequiredASTForm.EXACT_SURD:
        if any(isinstance(sub, sympy.Float) for sub in sympy.preorder_traversal(expr)):
            return False, "Answer must be given in exact surd form, not a decimal approximation."
        _, den = sympy.fraction(expr)
        for sub in sympy.preorder_traversal(den):
            if isinstance(sub, sympy.Pow) and isinstance(sub.args[1], sympy.Rational):
                if not isinstance(sub.args[1], sympy.Integer):
                    return False, "Denominator must be rationalised."
        return True, None

    if required_form == RequiredASTForm.POSITIVE_EXPONENTS_ONLY:
        if isinstance(expr, sympy.Pow) and expr.args[1] == -1:
            return False, "Write the answer with positive exponents only (e.g. as a fraction 1/...)."

        for sub in sympy.preorder_traversal(expr):
            if isinstance(sub, sympy.Pow):
                base_arg, exp_arg = sub.args[0], sub.args[1]
                if isinstance(exp_arg, (sympy.Add, sympy.Mul)):
                    return False, "Simplify the exponent expression completely."
                if isinstance(base_arg, (sympy.Mul, sympy.Pow)) and exp_arg != -1:
                    return False, "Apply the power rule to remove brackets."
                if exp_arg.is_number:
                    exp_val = float(exp_arg)
                    if exp_val == 0:
                        return False, "Evaluate any base raised to the power of 0 (a^0 = 1)."
                    if exp_val == 1:
                        return False, "Omit the exponent 1 in your final simplified answer."
                    if exp_val < 0 and exp_val != -1:
                        return False, "Write the answer with positive exponents only."

            if isinstance(sub, sympy.Mul):
                flat_factors = _flatten_mul_factors(sub)
                seen_bases = set()
                num_constants: list[int] = []
                den_constants: list[int] = []
                neg_one_count = 0

                for factor in flat_factors:
                    if isinstance(factor, sympy.Integer):
                        val = int(factor)
                        if val == -1:
                            neg_one_count += 1
                            if neg_one_count > 1:
                                return False, "Multiply the negative signs/coefficients together."
                        elif val == 1:
                            has_denom = any(
                                isinstance(f, sympy.Pow) and f.args[1] == -1
                                for f in flat_factors
                            )
                            if not has_denom or len(num_constants) > 0:
                                return False, "Simplify multiplication by 1."
                        else:
                            if val < 0 and neg_one_count >= 1:
                                return False, "Simplify the numerical coefficients completely."
                            num_constants.append(val)
                            abs_base = abs(val)
                            if abs_base > 1:
                                if abs_base in seen_bases:
                                    return False, "Combine powers with the same base."
                                seen_bases.add(abs_base)
                    elif (
                        isinstance(factor, sympy.Pow)
                        and factor.args[1] == -1
                        and isinstance(factor.args[0], sympy.Integer)
                    ):
                        d_val = int(factor.args[0])
                        if d_val <= 1:
                            return False, "Simplify the denominator completely."
                        den_constants.append(d_val)
                        abs_base = abs(d_val)
                        if abs_base in seen_bases:
                            return False, "Combine powers with the same base."
                        seen_bases.add(abs_base)
                    else:
                        if (
                            isinstance(factor, sympy.Pow)
                            and factor.args[1] == -1
                            and isinstance(factor.args[0], (sympy.Pow, sympy.Symbol))
                        ):
                            inner = factor.args[0]
                            base = inner.args[0] if isinstance(inner, sympy.Pow) else inner
                        else:
                            base = factor.args[0] if isinstance(factor, sympy.Pow) else factor
                        if base in seen_bases:
                            return False, "Combine powers with the same base."
                        seen_bases.add(base)

                if len(num_constants) > 1 or len(den_constants) > 1:
                    return False, "Simplify the numerical coefficients completely."
                if len(num_constants) == 1 and len(den_constants) == 1:
                    if math.gcd(abs(num_constants[0]), abs(den_constants[0])) > 1:
                        return False, "Simplify the numerical fraction completely."

        return True, None

    if required_form == RequiredASTForm.SCIENTIFIC_NOTATION:
        if not isinstance(expr, sympy.Mul):
            return (
                False,
                "Write your answer in scientific notation: a * 10^n where 1 <= |a| < 10.",
            )
        flat_factors = _flatten_mul_factors(expr)
        pow10 = [
            f
            for f in flat_factors
            if isinstance(f, sympy.Pow)
            and f.args[0] == 10
            and isinstance(f.args[1], sympy.Integer)
        ]
        coeff_factors = [f for f in flat_factors if f not in pow10]
        if len(pow10) != 1 or not coeff_factors:
            return (
                False,
                "Write your answer in scientific notation: a * 10^n where 1 <= |a| < 10.",
            )
        # Ensure coeff_factors is a single simplified number (or -1 * number), not an unmultiplied product like 2 * 3
        non_sign_coeffs = [
            f for f in coeff_factors if not (isinstance(f, sympy.Integer) and int(f) == -1)
        ]
        if len(non_sign_coeffs) != 1 or not isinstance(non_sign_coeffs[0], sympy.Number):
            return (
                False,
                "Multiply or divide the numerical coefficients completely so there is a single coefficient 'a' in a * 10^n.",
            )
        try:
            coeff_val = float(sympy.N(sympy.Mul(*coeff_factors)))
        except Exception:
            return False, "Invalid coefficient in scientific notation."
        if not (1.0 <= abs(coeff_val) < 10.0):
            return (
                False,
                "In scientific notation a * 10^n, the coefficient 'a' must satisfy 1 <= |a| < 10.",
            )
        return True, None

    if required_form == RequiredASTForm.STANDARD_DECIMAL_OR_INT:
        if any(
            isinstance(sub, (sympy.Add, sympy.Pow, sympy.Mul))
            for sub in sympy.preorder_traversal(expr)
        ):
            return (
                False,
                "Write your answer as an ordinary number (decimal or whole number), fully evaluated.",
            )
        return True, None

    if required_form == RequiredASTForm.PRIME_FACTORISATION:
        if not isinstance(expr, (sympy.Mul, sympy.Pow)):
            return (
                False,
                "Write the number as a product of its prime factors in exponential form (e.g. 2^2 * 3 * 5), not as a single composite integer.",
            )
        flat_factors = _flatten_mul_factors(expr)
        seen_primes: set[int] = set()
        for factor in flat_factors:
            if isinstance(factor, sympy.Integer):
                base_val = int(factor)
                if not sympy.isprime(base_val):
                    return (
                        False,
                        "In prime factorisation, every base must be a prime number (2, 3, 5, 7, 11, 13, ...). Break down any composite bases further, and never include 1 as a prime factor.",
                    )
            elif isinstance(factor, sympy.Pow):
                base_node, exp_node = factor.args[0], factor.args[1]
                if not (
                    isinstance(base_node, sympy.Integer)
                    and isinstance(exp_node, sympy.Integer)
                ):
                    return (
                        False,
                        "Write each prime factor as a prime number or a prime raised to a positive whole-number exponent.",
                    )
                base_val = int(base_node)
                exp_val = int(exp_node)
                if not sympy.isprime(base_val):
                    return (
                        False,
                        "In prime factorisation, every base must be a prime number (2, 3, 5, 7, 11, 13, ...). Break down any composite bases further, and never include 1 as a prime factor.",
                    )
                if exp_val < 1:
                    return (
                        False,
                        "Use positive whole-number exponents in your prime factorisation.",
                    )
            else:
                return (
                    False,
                    "Write the number as a product of its prime factors in exponential form (e.g. 2^2 * 3 * 5).",
                )
            if base_val in seen_primes:
                return (
                    False,
                    "Group repeated prime factors using exponents (exponential form, e.g. write 3^2 instead of 3 * 3).",
                )
            seen_primes.add(base_val)
        return True, None

    return True, None