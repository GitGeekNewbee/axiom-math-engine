### `gr9_num_001/spec.json`
```json
{
  "node_id": "gr9_num_001",
  "title": "Classifying Real, Irrational, Non-Real and Undefined Numbers",
  "grade": 9,
  "term": 1,
  "topic": "The Real Number System",
  "generator_module": "generators.grade9.real_number_classification",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "set_classification",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "classify_signed_integer",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "n": {"min": -25, "max": 25, "step": 1},
            "expected_sets": {"derived": "['N', 'N0', 'Z', 'Q', 'R'] if n > 0 else (['N0', 'Z', 'Q', 'R'] if n == 0 else ['Z', 'Q', 'R'])"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select all number sets to which $[[n]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check whether $[[n]]$ is positive, zero, or negative.",
            "If $[[n]] > 0$, it belongs to $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            "If $[[n]] = 0$, it starts in Whole Numbers and belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            "If $[[n]] < 0$, it starts in Integers and belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_fraction_or_terminating_decimal",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "num": {"min": 1, "max": 19, "step": 1},
            "den": {"choices": [2, 4, 5, 8, 10, 20, 25]},
            "display_form": {"choices": ["fraction", "terminating_decimal"]},
            "expr_latex": {"derived": "frac_or_sa_decimal(num, den, display_form)"},
            "expected_sets": {"derived": "['Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["gcd(num, den) == 1", "num % den != 0"]
          },
          "prompt_template": "Select all number sets to which $[[expr_latex]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Write the number in fraction form $\\frac{a}{b}$ with integers $a$ and $b$ ($b \\neq 0$).",
            "$[[expr_latex]] = \\frac{[[num]]}{[[den]]}$",
            "Since it is not a whole number, it does not belong to $\\mathbb{N}, \\mathbb{N}_0,$ or $\\mathbb{Z}$.",
            "Therefore, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_basic_irrational_surd",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "n": {"min": 2, "max": 30, "step": 1},
            "expected_sets": {"derived": "[\"Q'\", 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["not is_perfect_square(n)"]
          },
          "prompt_template": "Select all number sets to which $\\sqrt{[[n]]}$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check whether $[[n]]$ is a perfect square.",
            "Since $[[n]]$ is not a perfect square, $\\sqrt{[[n]]}$ is a non-terminating, non-recurring decimal.",
            "Therefore, $\\sqrt{[[n]]}$ belongs to $\\mathbb{Q}'$ and $\\mathbb{R}$."
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "classify_simplifiable_root_quotient",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "k": {"min": 2, "max": 5, "step": 1},
            "s": {"min": 2, "max": 6, "step": 1},
            "num": {"derived": "k * s * s"},
            "expected_sets": {"derived": "['N', 'N0', 'Z', 'Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Simplify first, then select all number sets to which $\\sqrt{\\frac{[[num]]}{[[k]]}}$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Simplify the fraction inside the square root first:",
            "$\\sqrt{\\frac{[[num]]}{[[k]]}} = \\sqrt{[[s]]^2}$",
            "$\\sqrt{[[s]]^2} = [[s]]$",
            "Since $[[s]]$ is a positive counting number, it belongs to $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_root_in_denominator",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "s": {"min": 2, "max": 7, "step": 1},
            "sq": {"derived": "s * s"},
            "expected_sets": {"derived": "['Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Simplify first, then select all number sets to which $\\frac{1}{\\sqrt{[[sq]]}}$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Evaluate the square root in the denominator:",
            "$\\frac{1}{\\sqrt{[[sq]]}} = \\frac{1}{[[s]]}$",
            "Since $\\frac{1}{[[s]]}$ is a simplified fraction of integers with $[[s]] \\neq 0$, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_recurring_decimal_or_zero_numerator",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "whole": {"min": 0, "max": 12, "step": 1},
            "rep": {"min": 12, "max": 89, "step": 1},
            "den": {"min": 2, "max": 19, "step": 1},
            "variant": {"choices": ["recurring_decimal", "zero_over_den"]},
            "expr_latex": {"derived": "f'{whole},\\\\overline{{{rep}}}' if variant == 'recurring_decimal' else f'\\\\frac{{0}}{{{den}}}'"},
            "expected_sets": {"derived": "['Q', 'R'] if variant == 'recurring_decimal' else ['N0', 'Z', 'Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["rep % 11 != 0"]
          },
          "prompt_template": "Select all number sets to which $[[expr_latex]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "For a recurring decimal $[[whole]],\\overline{[[rep]]}$, the repeating pattern means it can be written as $\\frac{a}{b}$, so it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$.",
            "For $\\frac{0}{[[den]]}$, zero divided by any non-zero integer equals $0$.",
            "$\\frac{0}{[[den]]} = 0$",
            "Zero belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$ (and not $\\mathbb{N}$)."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "classify_non_real_vs_odd_root_negative",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "base": {"min": 2, "max": 5, "step": 1},
            "rad_even": {"min": 2, "max": 25, "step": 1},
            "rad_odd": {"derived": "base * base * base"},
            "root_type": {"choices": ["even_square_root", "odd_cube_root"]},
            "expr_latex": {"derived": "f'\\\\sqrt{{-{rad_even}}}' if root_type == 'even_square_root' else f'\\\\sqrt[3]{{-{rad_odd}}}'"},
            "expected_sets": {"derived": "['Non-Real'] if root_type == 'even_square_root' else ['Z', 'Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select the correct classification for $[[expr_latex]]$.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check the root index on $[[expr_latex]]$.",
            "An even root (square root) of a negative number has no real solution because multiplying two negatives gives a positive and multiplying two positives gives a positive, so $\\sqrt{-[[rad_even]]}$ is Non-Real.",
            "An odd root (cube root) of a negative number is real:",
            "$\\sqrt[3]{-[[rad_odd]]} = -[[base]]$",
            "Therefore, $- [[base]]$ belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_division_by_zero",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "num": {"min": 1, "max": 24, "step": 1},
            "expected_sets": {"derived": "['Undefined']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select the correct classification for $\\frac{[[num]]}{0}$.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Inspect the denominator of $\\frac{[[num]]}{0}$.",
            "The denominator is $0$, and division by zero is not permitted in mathematics.",
            "Therefore, $\\frac{[[num]]}{0}$ is Undefined."
          ]
        },
        {
          "task_id": "classify_terminating_pi_lookalike",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "decimal_str": {"choices": ["3,1415", "3,14", "3,142", "3,1416"]},
            "expected_sets": {"derived": "['Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select all number sets to which $[[decimal_str]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check whether $[[decimal_str]]$ continues forever without repeating, or stops.",
            "There are no ellipsis dots ($\\dots$), so $[[decimal_str]]$ is a terminating decimal.",
            "Every terminating decimal can be written as a fraction $\\frac{a}{b}$ with $a, b \\in \\mathbb{Z}$ and $b \\neq 0$.",
            "Therefore, $[[decimal_str]]$ belongs to $\\mathbb{Q}$ and $\\mathbb{R}$ (it is not $\\pi$)."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "zero_numerator_as_undefined",
      "applies_to_tasks": ["classify_recurring_decimal_or_zero_numerator"],
      "trigger_condition": "variant == 'zero_over_den' and 'Undefined' in selected_sets",
      "feedback": "Check where the zero is! Zero divided by a non-zero number equals 0, which belongs to N0, Z, Q, and R. Division is only Undefined when 0 is in the denominator."
    },
    {
      "trap_id": "terminating_decimal_as_irrational",
      "applies_to_tasks": ["classify_terminating_pi_lookalike", "classify_fraction_or_terminating_decimal"],
      "trigger_condition": "\"Q'\" in selected_sets",
      "feedback": "Look closely at the decimal: it stops and has no trailing dots (...). Every terminating decimal can be written as a fraction of integers, so it is Rational (Q), not irrational!"
    },
    {
      "trap_id": "odd_root_negative_as_non_real",
      "applies_to_tasks": ["classify_non_real_vs_odd_root_negative"],
      "trigger_condition": "root_type == 'odd_cube_root' and 'Non-Real' in selected_sets",
      "feedback": "Check the root index! Only even roots (such as square roots) of negative numbers are Non-Real. A cube root of a negative number is negative and Real (Z, Q, R)."
    },
    {
      "trap_id": "zero_included_in_natural_numbers",
      "applies_to_tasks": ["classify_signed_integer", "classify_recurring_decimal_or_zero_numerator"],
      "trigger_condition": "simplified_value == 0 and 'N' in selected_sets",
      "feedback": "Remember that Natural Numbers (N) start at 1: {1; 2; 3; ...}. Zero starts in Whole Numbers (N0) and also belongs to Z, Q, and R, but not N."
    }
  ],
  "prerequisite_ids": [],
  "fire_credit_weights": {},
  "is_diagnostic_anchor": true
}
```

### `gr9_num_002/spec.json`
```json
{
  "node_id": "gr9_num_002",
  "title": "Bounding Irrational Surds Between Consecutive Integers",
  "grade": 9,
  "term": 1,
  "topic": "The Real Number System",
  "generator_module": "generators.grade9.surd_bounding",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "bound_small_square_root",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "k": {"min": 1, "max": 6, "step": 1},
            "n": {"min": 2, "max": 48, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Between which two consecutive integers does $\\sqrt{[[n]]}$ lie? Enter the lower and upper integers.",
          "target_answer": ["[[k]]", "[[k_next]]"],
          "solution_steps_template": [
            "Find the nearest perfect squares below and above $[[n]]$, which are $[[low_sq]]$ and $[[high_sq]]$.",
            "Write the square root inequality: $\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$.",
            "Simplify the perfect squares: $[[k]] < \\sqrt{[[n]]} < [[k_next]]$.",
            "Therefore, $\\sqrt{[[n]]}$ lies between $[[k]]$ and $[[k_next]]$."
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "bound_medium_square_root",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "k": {"min": 7, "max": 11, "step": 1},
            "n": {"min": 50, "max": 143, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Determine the two consecutive integers between which $\\sqrt{[[n]]}$ lies.",
          "target_answer": ["[[k]]", "[[k_next]]"],
          "solution_steps_template": [
            "Identify the nearest perfect squares around $[[n]]$:",
            "$[[k]]^2 = [[low_sq]]$",
            "$[[k_next]]^2 = [[high_sq]]$",
            "Write the inequality with square roots: $\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$.",
            "Simplify the outer square roots: $[[k]] < \\sqrt{[[n]]} < [[k_next]]$.",
            "Therefore, $\\sqrt{[[n]]}$ lies between $[[k]]$ and $[[k_next]]$."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "bound_near_boundary_surd",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "boundary": {"min": 3, "max": 13, "step": 1},
            "offset": {"choices": [-2, -1, 1, 2]},
            "n": {"derived": "boundary * boundary + offset"},
            "k": {"derived": "boundary - 1 if offset < 0 else boundary"},
            "k_next": {"derived": "k + 1"},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "constraints": ["not is_perfect_square(n)", "k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Without using a calculator, find the two consecutive integers between which $\\sqrt{[[n]]}$ lies.",
          "target_answer": ["[[k]]", "[[k_next]]"],
          "solution_steps_template": [
            "Notice that $[[n]]$ sits very close to the perfect square $[[boundary]]^2$, so check both sides carefully.",
            "The nearest perfect squares enclosing $[[n]]$ are $[[low_sq]]$ and $[[high_sq]]$.",
            "$\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$",
            "$[[k]] < \\sqrt{[[n]]} < [[k_next]]$"
          ]
        },
        {
          "task_id": "select_correct_surd_inequality",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "k": {"min": 3, "max": 10, "step": 1},
            "n": {"min": 10, "max": 120, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "n_minus_1": {"derived": "n - 1"},
            "n_plus_1": {"derived": "n + 1"},
            "choices": [
              "$[[k]] < \\sqrt{[[n]]} < [[k_next]]$",
              "$[[low_sq]] < \\sqrt{[[n]]} < [[high_sq]]$",
              "$[[n_minus_1]] < \\sqrt{[[n]]} < [[n_plus_1]]$",
              "$[[k]] > \\sqrt{[[n]]} > [[k_next]]$"
            ],
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Which statement correctly shows the two consecutive integers between which $\\sqrt{[[n]]}$ lies?",
          "target_answer": "$[[k]] < \\sqrt{[[n]]} < [[k_next]]$",
          "solution_steps_template": [
            "Bracket $[[n]]$ between the nearest perfect squares: $[[low_sq]] < [[n]] < [[high_sq]]$.",
            "Take the square root of each part: $\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$.",
            "Simplify the perfect squares: $[[k]] < \\sqrt{[[n]]} < [[k_next]]$."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "forgot_to_take_square_root",
      "applies_to_tasks": ["bound_small_square_root", "bound_medium_square_root", "bound_near_boundary_surd", "select_correct_surd_inequality"],
      "trigger_condition": "lower_bound == k*k and upper_bound == (k + 1)*(k + 1)",
      "feedback": "You found the nearest perfect squares, which is Step 1! Now complete Step 3 by taking the square root of both outer numbers to get consecutive integers."
    },
    {
      "trap_id": "bounded_radicand_directly",
      "applies_to_tasks": ["bound_small_square_root", "bound_medium_square_root", "bound_near_boundary_surd", "select_correct_surd_inequality"],
      "trigger_condition": "lower_bound == n - 1 and upper_bound == n + 1",
      "feedback": "Careful: you bounded the number inside the root instead of the square root itself! Bracket the radicand between perfect squares first, then simplify their square roots."
    },
    {
      "trap_id": "reversed_inequality_sign",
      "applies_to_tasks": ["select_correct_surd_inequality"],
      "trigger_condition": "selected_choice == f'${k} > \\\\sqrt{{{n}}} > {k_next}$'",
      "feedback": "Check the direction of the inequality signs! Because the lower integer is smaller than the surd, use the less-than symbol (<) pointing towards the smaller number."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.25
  },
  "is_diagnostic_anchor": false
}
```

### `gr9_num_003/spec.json`
```json
{
  "node_id": "gr9_num_003",
  "title": "Number Properties and Distributive Bracket Traps",
  "grade": 9,
  "term": 1,
  "topic": "Properties of Real Numbers",
  "generator_module": "generators.grade9.number_properties_and_distribution",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "evaluate_identity_or_zero_rule",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 95, "step": 1},
            "rule_type": {"choices": ["plus_zero", "times_one", "times_zero"]},
            "expr_latex": {"derived": "f'{a} + 0' if rule_type == 'plus_zero' else (f'{a} \\\\times 1' if rule_type == 'times_one' else f'{a} \\\\times 0')"},
            "expected": {"derived": "a if rule_type in ['plus_zero', 'times_one'] else 0"},
            "constraints": []
          },
          "prompt_template": "Evaluate: $[[expr_latex]]$",
          "target_answer": "[[expected]]",
          "solution_steps_template": [
            "Check the operation and whether $0$ or $1$ is used.",
            "$[[expr_latex]] = [[expected]]$"
          ]
        },
        {
          "task_id": "identify_number_property",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 12, "step": 1},
            "b": {"min": 2, "max": 12, "step": 1},
            "c": {"min": 2, "max": 12, "step": 1},
            "target_property": {"choices": ["Commutative Property", "Associative Property", "Distributive Property", "Identity Element for Addition"]},
            "statement_latex": {"derived": "f'{a} + {b} = {b} + {a}' if target_property == 'Commutative Property' else (f'({a} + {b}) + {c} = {a} + ({b} + {c})' if target_property == 'Associative Property' else (f'{a}({b} + {c}) = {a}({b}) + {a}({c})' if target_property == 'Distributive Property' else f'{a} + 0 = {a}'))"},
            "choices": ["Commutative Property", "Associative Property", "Distributive Property", "Identity Element for Addition"],
            "constraints": ["a != b", "b != c", "a != c"]
          },
          "prompt_template": "Which number property is illustrated by $[[statement_latex]]$?",
          "target_answer": "[[target_property]]",
          "solution_steps_template": [
            "Compare the left-hand side and right-hand side to see whether order changed (Commutative), grouping brackets moved (Associative), a bracket was multiplied out (Distributive), or $0$ was added (Identity).",
            "The property shown is [[target_property]]."
          ]
        },
        {
          "task_id": "expand_left_distribution",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 9, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "m", "p"]},
            "prod": {"derived": "a * b"},
            "constraints": []
          },
          "prompt_template": "Expand using the distributive property: $[[a]]([[var]] + [[b]])$",
          "target_answer": "[[a]][[var]] + [[prod]]",
          "solution_steps_template": [
            "Multiply every term inside the bracket by $[[a]]$:",
            "$[[a]]([[var]] + [[b]]) = [[a]] \\times [[var]] + [[a]] \\times [[b]]$",
            "$[[a]]([[var]] + [[b]]) = [[a]][[var]] + [[prod]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "expand_right_distribution",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 9, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "a", "k"]},
            "prod": {"derived": "a * b"},
            "constraints": ["var != 'a' or a != 1"]
          },
          "prompt_template": "Expand using the distributive property: $([[var]] + [[b]])[[a]]$",
          "target_answer": "[[a]][[var]] + [[prod]]",
          "solution_steps_template": [
            "Even when $[[a]]$ is written on the right of the bracket, multiply every term inside by $[[a]]$:",
            "$([[var]] + [[b]])[[a]] = [[var]] \\times [[a]] + [[b]] \\times [[a]]$",
            "$([[var]] + [[b]])[[a]] = [[a]][[var]] + [[prod]]$"
          ]
        },
        {
          "task_id": "expand_and_collect_like_terms",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 7, "step": 1},
            "b": {"min": 1, "max": 9, "step": 1},
            "c": {"min": 1, "max": 15, "step": 1},
            "var": {"choices": ["x", "y", "n"]},
            "ab": {"derived": "a * b"},
            "const_sum": {"derived": "a * b + c"},
            "constraints": []
          },
          "prompt_template": "Expand and simplify: $[[a]]([[var]] + [[b]]) + [[c]]$",
          "target_answer": "[[a]][[var]] + [[const_sum]]",
          "solution_steps_template": [
            "First multiply $[[a]]$ into the bracket:",
            "$[[a]]([[var]] + [[b]]) + [[c]] = [[a]][[var]] + [[ab]] + [[c]]$",
            "Collect the constant like terms:",
            "$[[a]]([[var]] + [[b]]) + [[c]] = [[a]][[var]] + [[const_sum]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "simplify_addition_outside_bracket",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 12, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "m"]},
            "const_sum": {"derived": "a + b"},
            "constraints": []
          },
          "prompt_template": "Simplify carefully: $[[a]] + ([[var]] + [[b]])$",
          "target_answer": "[[var]] + [[const_sum]]",
          "solution_steps_template": [
            "Notice the $+$ sign between $[[a]]$ and the bracket, so $[[a]]$ does not multiply the bracket.",
            "$[[a]] + ([[var]] + [[b]]) = [[a]] + [[var]] + [[b]]$",
            "$[[a]] + ([[var]] + [[b]]) = [[var]] + [[const_sum]]$"
          ]
        },
        {
          "task_id": "evaluate_zero_division_contrast",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 25, "step": 1},
            "form": {"choices": ["zero_over_a", "a_over_zero"]},
            "expr_latex": {"derived": "f'\\\\frac{{0}}{{{a}}}' if form == 'zero_over_a' else f'\\\\frac{{{a}}}{{0}}'"},
            "expected_choice": {"derived": "'$0$' if form == 'zero_over_a' else 'Undefined'"},
            "choices": ["$0$", "$[[a]]$", "Undefined", "$1$"],
            "constraints": []
          },
          "prompt_template": "Evaluate $[[expr_latex]]$.",
          "target_answer": "[[expected_choice]]",
          "solution_steps_template": [
            "Check whether $0$ is in the numerator or the denominator.",
            "Zero divided by a non-zero number equals $0$, whereas any number divided by $0$ is Undefined."
          ]
        },
        {
          "task_id": "expand_coefficient_inside_bracket",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 8, "step": 1},
            "coeff": {"min": 2, "max": 5, "step": 1},
            "b": {"min": 1, "max": 9, "step": 1},
            "var": {"choices": ["x", "y"]},
            "first_coeff": {"derived": "a * coeff"},
            "second_const": {"derived": "a * b"},
            "constraints": []
          },
          "prompt_template": "Expand and simplify: $[[a]]([[coeff]][[var]] + [[b]])$",
          "target_answer": "[[first_coeff]][[var]] + [[second_const]]",
          "solution_steps_template": [
            "Multiply both $[[coeff]][[var]]$ and $[[b]]$ by $[[a]]$:",
            "$[[a]]([[coeff]][[var]] + [[b]]) = [[a]] \\times [[coeff]][[var]] + [[a]] \\times [[b]]$",
            "$[[a]]([[coeff]][[var]] + [[b]]) = [[first_coeff]][[var]] + [[second_const]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "distributed_across_plus_sign",
      "applies_to_tasks": ["simplify_addition_outside_bracket"],
      "trigger_condition": "submitted_expr == a * var + a * b",
      "feedback": "Check the sign in front of the bracket! In a + (x + b), there is a '+' sign between a and the bracket, so you are adding, not multiplying by a."
    },
    {
      "trap_id": "dropped_second_term_distribution",
      "applies_to_tasks": ["expand_left_distribution", "expand_right_distribution", "expand_coefficient_inside_bracket"],
      "trigger_condition": "submitted_expr == a * coeff * var + b (or a * var + b)",
      "feedback": "You multiplied the first term inside the bracket, but forgot to multiply the second term! Multiply every term inside the bracket by the number outside."
    },
    {
      "trap_id": "zero_identity_confusion",
      "applies_to_tasks": ["evaluate_identity_or_zero_rule"],
      "trigger_condition": "(rule_type == 'plus_zero' and submitted_expr == 0) or (rule_type == 'times_zero' and submitted_expr == a)",
      "feedback": "Check the operation sign! Adding 0 keeps a number the same (a + 0 = a), while multiplying by 0 always produces 0 (a x 0 = 0)."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.2
  },
  "is_diagnostic_anchor": false
}
```

### `gr9_num_004/spec.json`
```json
{
  "node_id": "gr9_num_004",
  "title": "Prime Factorisation (Ladder Method), HCF and LCM",
  "grade": 9,
  "term": 1,
  "topic": "Whole Numbers, Factors and Multiples",
  "generator_module": "generators.grade9.prime_factorisation_hcf_lcm",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "prime_factorise_exponential",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "e2": {"min": 1, "max": 3, "step": 1},
            "e3": {"min": 0, "max": 2, "step": 1},
            "e5": {"min": 0, "max": 2, "step": 1},
            "e7": {"min": 0, "max": 1, "step": 1},
            "n": {"derived": "(2 ** e2) * (3 ** e3) * (5 ** e5) * (7 ** e7)"},
            "expected_factorisation": {"derived": "format_prime_factorisation_latex(e2, e3, e5, e7)"},
            "constraints": ["24 <= n <= 360", "e2 + e3 + e5 + e7 >= 3"]
          },
          "prompt_template": "Use the Ladder Method to write $[[n]]$ as a product of its prime factors in exponential form.",
          "target_answer": "[[expected_factorisation]]",
          "solution_steps_template": [
            "Start dividing $[[n]]$ by the smallest prime factor ($2$, then $3$, then $5$, then $7$) until you reach $1$.",
            "Group repeated prime factors using exponents.",
            "$[[n]] = [[expected_factorisation]]$"
          ]
        },
        {
          "task_id": "hcf_two_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 12, "max": 120, "step": 1},
            "b": {"min": 12, "max": 120, "step": 1},
            "hcf": {"derived": "gcd(a, b)"},
            "constraints": ["a != b", "gcd(a, b) > 1", "max_prime_factor(a) <= 7", "max_prime_factor(b) <= 7"]
          },
          "prompt_template": "Find the HCF of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[hcf]]",
          "solution_steps_template": [
            "Write $[[a]]$ and $[[b]]$ in prime factor exponential form using the Ladder Method.",
            "Apply the HCF rule: common factors, smallest power.",
            "$\\text{HCF} = [[hcf]]$"
          ]
        },
        {
          "task_id": "lcm_two_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 10, "max": 60, "step": 1},
            "b": {"min": 10, "max": 60, "step": 1},
            "lcm_val": {"derived": "lcm(a, b)"},
            "constraints": ["a != b", "lcm(a, b) <= 240", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5"]
          },
          "prompt_template": "Find the LCM of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[lcm_val]]",
          "solution_steps_template": [
            "Write $[[a]]$ and $[[b]]$ in prime factor exponential form using the Ladder Method.",
            "Apply the LCM rule: all unique factors, highest powers.",
            "$\\text{LCM} = [[lcm_val]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "hcf_three_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 20, "max": 150, "step": 5},
            "b": {"min": 20, "max": 150, "step": 5},
            "c": {"min": 20, "max": 150, "step": 5},
            "hcf": {"derived": "gcd(gcd(a, b), c)"},
            "constraints": ["len({a, b, c}) == 3", "gcd(gcd(a, b), c) >= 5", "max_prime_factor(a) <= 7", "max_prime_factor(b) <= 7", "max_prime_factor(c) <= 7"]
          },
          "prompt_template": "Find the HCF of $[[a]]$, $[[b]]$, and $[[c]]$ using prime factorisation.",
          "target_answer": "[[hcf]]",
          "solution_steps_template": [
            "Use the Ladder Method to write $[[a]]$, $[[b]]$, and $[[c]]$ as products of prime factors in exponential form.",
            "Identify only the prime bases that appear in all three numbers and pick the smallest exponent of each.",
            "$\\text{HCF} = [[hcf]]$"
          ]
        },
        {
          "task_id": "lcm_three_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 10, "max": 45, "step": 5},
            "b": {"min": 10, "max": 45, "step": 5},
            "c": {"min": 10, "max": 45, "step": 5},
            "lcm_val": {"derived": "lcm(lcm(a, b), c)"},
            "constraints": ["len({a, b, c}) == 3", "lcm(lcm(a, b), c) <= 360", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5", "max_prime_factor(c) <= 5"]
          },
          "prompt_template": "Find the LCM of $[[a]]$, $[[b]]$, and $[[c]]$ using prime factorisation.",
          "target_answer": "[[lcm_val]]",
          "solution_steps_template": [
            "Use the Ladder Method to write $[[a]]$, $[[b]]$, and $[[c]]$ as products of prime factors in exponential form.",
            "List every unique prime factor and choose the highest exponent for each.",
            "$\\text{LCM} = [[lcm_val]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "lcm_asymmetric_unique_factors",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 15, "max": 90, "step": 5},
            "b": {"min": 16, "max": 96, "step": 4},
            "lcm_val": {"derived": "lcm(a, b)"},
            "constraints": ["a != b", "a % 3 == 0", "b % 3 != 0", "v2(b) > v2(a)", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5"]
          },
          "prompt_template": "Calculate the LCM of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[lcm_val]]",
          "solution_steps_template": [
            "Prime factorise $[[a]]$ and $[[b]]$ into exponential form.",
            "Include every unique prime factor (even $3$, which appears only in $[[a]]$) and take the highest exponent of each.",
            "$\\text{LCM} = [[lcm_val]]$"
          ]
        },
        {
          "task_id": "hcf_single_common_prime",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "p_common": {"choices": [2, 3, 5]},
            "q1": {"choices": [3, 7]},
            "q2": {"choices": [2, 5]},
            "e1": {"min": 1, "max": 2, "step": 1},
            "e2": {"min": 2, "max": 3, "step": 1},
            "a": {"derived": "p_common * (q1 ** e1)"},
            "b": {"derived": "p_common * (q2 ** e2)"},
            "constraints": ["q1 != q2", "p_common != q1", "p_common != q2"]
          },
          "prompt_template": "Find the HCF of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[p_common]]",
          "solution_steps_template": [
            "Prime factorise $[[a]]$ and $[[b]]$ using the Ladder Method.",
            "Select only the common prime factor $[[p_common]]$ with its smallest exponent ($1$).",
            "$\\text{HCF} = [[p_common]]$"
          ]
        },
        {
          "task_id": "prime_factorise_with_larger_primes",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "p1": {"choices": [2, 3]},
            "p2": {"choices": [3, 5, 7]},
            "p3": {"choices": [11, 13]},
            "n": {"derived": "p1 * p2 * p3"},
            "constraints": ["p1 < p2", "p2 < p3"]
          },
          "prompt_template": "Write $[[n]]$ as a product of its prime factors using the Ladder Method.",
          "target_answer": "[[p1]] \\times [[p2]] \\times [[p3]]",
          "solution_steps_template": [
            "Divide $[[n]]$ by the smallest prime factor $[[p1]]$, then $[[p2]]$, and finally $[[p3]]$.",
            "$[[n]] = [[p1]] \\times [[p2]] \\times [[p3]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "swapped_hcf_and_lcm_rules",
      "applies_to_tasks": ["hcf_two_numbers", "lcm_two_numbers", "hcf_three_numbers", "lcm_three_numbers", "hcf_single_common_prime"],
      "trigger_condition": "(asked_metric == 'HCF' and submitted_val == lcm(inputs)) or (asked_metric == 'LCM' and submitted_val == gcd(inputs))",
      "feedback": "Check which one was asked! HCF uses 'Common factors, smallest power' (at most the smallest given number). LCM uses 'All unique factors, highest powers' (at least the largest given number)."
    },
    {
      "trap_id": "dropped_non_common_factor_in_lcm",
      "applies_to_tasks": ["lcm_two_numbers", "lcm_three_numbers", "lcm_asymmetric_unique_factors"],
      "trigger_condition": "submitted_val < max(inputs) or (submitted_val % a != 0 or submitted_val % b != 0)",
      "feedback": "Remember the LCM rule: 'All unique factors, highest powers'. You must include prime factors that appear in only one number and take the highest exponent of every prime."
    },
    {
      "trap_id": "used_composite_or_one_in_prime_factorisation",
      "applies_to_tasks": ["prime_factorise_exponential", "prime_factorise_with_larger_primes"],
      "trigger_condition": "product_equals_n and contains_non_prime_base(submitted_expr)",
      "feedback": "In prime factorisation, every base must be a prime number (2, 3, 5, 7, 11, 13, ...). Break down any composite bases further, and never include 1 as a prime factor."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.15
  },
  "is_diagnostic_anchor": true
}
```

### `gr9_rat_001/spec.json`
```json
{
  "node_id": "gr9_rat_001",
  "title": "Dividing and Scaling Quantities in a Given Ratio",
  "grade": 9,
  "term": 1,
  "topic": "Ratio, Rate and Proportion",
  "generator_module": "generators.grade9.ratios_divide_and_scale",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "divide_amount_two_part_ratio",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "a": {"min": 2, "max": 7, "step": 1},
            "b": {"min": 2, "max": 7, "step": 1},
            "unit_val": {"min": 5, "max": 25, "step": 1},
            "total_parts": {"derived": "a + b"},
            "total": {"derived": "unit_val * (a + b)"},
            "share_1": {"derived": "a * unit_val"},
            "share_2": {"derived": "b * unit_val"},
            "constraints": ["gcd(a, b) == 1", "a != b", "total % (a + b) == 0"]
          },
          "prompt_template": "Divide $\\text{R}[[total]]$ in the ratio $[[a]] : [[b]]$. Enter the first and second shares in Rands.",
          "target_answer": ["[[share_1]]", "[[share_2]]"],
          "variable_ledger_template": [
            "Total amount = R[[total]]",
            "Ratio = [[a]] : [[b]]",
            "Total parts = [[total_parts]]",
            "Value of 1 part = ?",
            "First share = ?",
            "Second share = ?"
          ],
          "solution_steps_template": [
            "$\\text{Total parts} = [[a]] + [[b]]$",
            "$\\text{Total parts} = [[total_parts]]$",
            "$\\text{Value of } 1 \\text{ part} = \\frac{[[total]]}{[[total_parts]]}$",
            "$\\text{Value of } 1 \\text{ part} = \\text{R}[[unit_val]]$",
            "$\\text{First share} = [[a]] \\times [[unit_val]]$",
            "$\\text{First share} = \\text{R}[[share_1]]$",
            "$\\text{Second share} = [[b]] \\times [[unit_val]]$",
            "$\\text{Second share} = \\text{R}[[share_2]]$",
            "$\\text{Check: } [[share_1]] + [[share_2]] = [[total]]$"
          ]
        },
        {
          "task_id": "scale_integer_in_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "small": {"min": 2, "max": 7, "step": 1},
            "large": {"min": 3, "max": 9, "step": 1},
            "k": {"min": 4, "max": 20, "step": 1},
            "original": {"derived": "small * k if direction == 'increase' else large * k"},
            "num": {"derived": "large if direction == 'increase' else small"},
            "den": {"derived": "small if direction == 'increase' else large"},
            "ratio_str": {"derived": "f'{small}:{large}'"},
            "result": {"derived": "(num * original) // den"},
            "constraints": ["gcd(small, large) == 1", "small < large"]
          },
          "prompt_template": "Calculate the result when $[[original]]$ undergoes a [[direction]] in the ratio $[[ratio_str]]$.",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Because we must [[direction]] the value, place $[[num]]$ in the numerator and $[[den]]$ in the denominator.",
            "$\\text{New value} = \\frac{[[num]]}{[[den]]} \\times [[original]]$",
            "$\\text{New value} = [[result]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "share_three_part_ratio",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "a": {"min": 3, "max": 15, "step": 1},
            "b": {"min": 2, "max": 9, "step": 1},
            "c": {"min": 2, "max": 7, "step": 1},
            "unit_val": {"min": 2, "max": 12, "step": 1},
            "total_parts": {"derived": "a + b + c"},
            "total": {"derived": "unit_val * (a + b + c)"},
            "share_a": {"derived": "a * unit_val"},
            "share_b": {"derived": "b * unit_val"},
            "share_c": {"derived": "c * unit_val"},
            "constraints": ["gcd(gcd(a, b), c) == 1", "total % (a + b + c) == 0"]
          },
          "prompt_template": "Share $[[total]]$ apples between three groups in the ratio $[[a]] : [[b]] : [[c]]$. Enter the three shares in order.",
          "target_answer": ["[[share_a]]", "[[share_b]]", "[[share_c]]"],
          "variable_ledger_template": [
            "Total apples = [[total]]",
            "Ratio = [[a]] : [[b]] : [[c]]",
            "Total parts = [[total_parts]]",
            "Value of 1 part = ?",
            "Shares = ?, ?, ?"
          ],
          "solution_steps_template": [
            "$\\text{Total parts} = [[a]] + [[b]] + [[c]]$",
            "$\\text{Total parts} = [[total_parts]]$",
            "$\\text{Value of } 1 \\text{ part} = \\frac{[[total]]}{[[total_parts]]}$",
            "$\\text{Value of } 1 \\text{ part} = [[unit_val]]$",
            "$\\text{First share} = [[a]] \\times [[unit_val]]$",
            "$\\text{First share} = [[share_a]]$",
            "$\\text{Second share} = [[b]] \\times [[unit_val]]$",
            "$\\text{Second share} = [[share_b]]$",
            "$\\text{Third share} = [[c]] \\times [[unit_val]]$",
            "$\\text{Third share} = [[share_c]]$",
            "$\\text{Check: } [[share_a]] + [[share_b]] + [[share_c]] = [[total]]$"
          ]
        },
        {
          "task_id": "scale_decimal_price_in_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "r_first": {"min": 2, "max": 9, "step": 1},
            "r_second": {"min": 2, "max": 9, "step": 1},
            "price_cents": {"min": 850, "max": 4550, "step": 10},
            "price_sa": {"derived": "format_sa_decimal(price_cents / 100, 2)"},
            "num": {"derived": "max(r_first, r_second) if direction == 'increase' else min(r_first, r_second)"},
            "den": {"derived": "min(r_first, r_second) if direction == 'increase' else max(r_first, r_second)"},
            "new_price_sa": {"derived": "format_sa_decimal(round((num * price_cents / 100) / den, 2), 2)"},
            "constraints": ["gcd(r_first, r_second) == 1", "r_first != r_second"]
          },
          "prompt_template": "The current price of fuel is $\\text{R}[[price_sa]]$ per litre. If the price undergoes a [[direction]] in the ratio $[[r_first]] : [[r_second]]$, calculate the new price per litre in Rands.",
          "target_answer": "[[new_price_sa]]",
          "variable_ledger_template": [
            "Current price = R[[price_sa]] per litre",
            "Ratio = [[r_first]] : [[r_second]]",
            "Direction = [[direction]]",
            "New price = ?"
          ],
          "solution_steps_template": [
            "To [[direction]] the price, use the ratio fraction $\\frac{[[num]]}{[[den]]}$.",
            "$\\text{New price} = \\frac{[[num]]}{[[den]]} \\times [[price_sa]]$",
            "$\\text{New price} = \\text{R}[[new_price_sa]]$"
          ]
        },
        {
          "task_id": "simplify_fraction_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "ratio_exact",
          "rounding": null,
          "parameters": {
            "n1": {"min": 1, "max": 5, "step": 1},
            "d1": {"min": 2, "max": 6, "step": 1},
            "n2": {"min": 1, "max": 7, "step": 1},
            "d2": {"min": 3, "max": 9, "step": 1},
            "lcd": {"derived": "lcm(d1, d2)"},
            "raw_a": {"derived": "n1 * (lcd // d1)"},
            "raw_b": {"derived": "n2 * (lcd // d2)"},
            "hcf": {"derived": "gcd(raw_a, raw_b)"},
            "simp_a": {"derived": "raw_a // hcf"},
            "simp_b": {"derived": "raw_b // hcf"},
            "constraints": ["gcd(n1, d1) == 1", "gcd(n2, d2) == 1", "d1 != d2", "n1 < d1", "n2 < d2", "n1 * d2 != n2 * d1"]
          },
          "prompt_template": "Write the ratio $\\frac{[[n1]]}{[[d1]]} : \\frac{[[n2]]}{[[d2]]}$ in simplest whole-number form.",
          "target_answer": "[[simp_a]]:[[simp_b]]",
          "solution_steps_template": [
            "Find the LCD of $[[d1]]$ and $[[d2]]$, which is $[[lcd]]$.",
            "Multiply both sides by $[[lcd]]$: $[[raw_a]] : [[raw_b]]$.",
            "Divide both numbers by their HCF ($[[hcf]]$): $[[simp_a]] : [[simp_b]]$."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "simplify_mixed_number_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "ratio_exact",
          "rounding": null,
          "parameters": {
            "w1": {"min": 1, "max": 3, "step": 1},
            "n1": {"min": 1, "max": 3, "step": 1},
            "d1": {"choices": [2, 3, 4]},
            "w2": {"min": 1, "max": 4, "step": 1},
            "n2": {"min": 1, "max": 3, "step": 1},
            "d2": {"choices": [3, 4, 5, 6]},
            "imp1": {"derived": "w1 * d1 + n1"},
            "imp2": {"derived": "w2 * d2 + n2"},
            "lcd": {"derived": "lcm(d1, d2)"},
            "raw_a": {"derived": "imp1 * (lcd // d1)"},
            "raw_b": {"derived": "imp2 * (lcd // d2)"},
            "hcf": {"derived": "gcd(raw_a, raw_b)"},
            "simp_a": {"derived": "raw_a // hcf"},
            "simp_b": {"derived": "raw_b // hcf"},
            "constraints": ["gcd(n1, d1) == 1", "gcd(n2, d2) == 1", "n1 < d1", "n2 < d2", "gcd(raw_a, raw_b) > 1", "simp_a != simp_b"]
          },
          "prompt_template": "Simplify the ratio $[[w1]]\\frac{[[n1]]}{[[d1]]} : [[w2]]\\frac{[[n2]]}{[[d2]]}$ to its simplest whole-number form.",
          "target_answer": "[[simp_a]]:[[simp_b]]",
          "solution_steps_template": [
            "Convert both mixed numbers to improper fractions: $\\frac{[[imp1]]}{[[d1]]} : \\frac{[[imp2]]}{[[d2]]}$.",
            "Multiply both sides by the LCD ($[[lcd]]$): $[[raw_a]] : [[raw_b]]$.",
            "Divide both whole numbers by their HCF ($[[hcf]]$): $[[simp_a]] : [[simp_b]]$."
          ]
        },
        {
          "task_id": "scale_trap_ascending_or_rounded",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "small": {"min": 2, "max": 6, "step": 1},
            "large": {"min": 3, "max": 7, "step": 1},
            "value": {"min": 25, "max": 95, "step": 1},
            "num": {"derived": "large if direction == 'increase' else small"},
            "den": {"derived": "small if direction == 'increase' else large"},
            "ratio_str": {"derived": "f'{small}:{large}' if direction == 'increase' else f'{large}:{small}'"},
            "result_sa": {"derived": "format_sa_decimal(round((num * value) / den, 2), 2)"},
            "constraints": ["gcd(small, large) == 1", "small < large", "(direction == 'increase' and value % small != 0) or (direction == 'decrease' and value % large != 0)"]
          },
          "prompt_template": "Calculate the result when $[[value]]$ undergoes a [[direction]] in the ratio $[[ratio_str]]$. Round your answer to two decimal places if necessary.",
          "target_answer": "[[result_sa]]",
          "variable_ledger_template": [
            "Original value = [[value]]",
            "Ratio = [[ratio_str]]",
            "Direction = [[direction]]",
            "New value = ?"
          ],
          "solution_steps_template": [
            "Identify the correct fraction to [[direction]] the value: $\\frac{[[num]]}{[[den]]}$.",
            "$\\text{New value} = \\frac{[[num]]}{[[den]]} \\times [[value]]$",
            "$\\text{New value} = [[result_sa]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "inverted_scale_fraction",
      "applies_to_tasks": ["scale_integer_in_ratio", "scale_decimal_price_in_ratio", "scale_trap_ascending_or_rounded"],
      "trigger_condition": "abs(submitted_value - (den / num) * original_value) <= 0.05",
      "feedback": "Check whether the question asked for an increase or a decrease! To increase, put the larger number on top (Large / Small). To decrease, put the smaller number on top (Small / Large)."
    },
    {
      "trap_id": "divided_by_single_part_instead_of_total",
      "applies_to_tasks": ["divide_amount_two_part_ratio", "share_three_part_ratio"],
      "trigger_condition": "submitted_share_1 == total / a or submitted_share_2 == total / b",
      "feedback": "Before dividing the total quantity, add all the parts in the ratio together to get the total number of parts. Always perform a sum-back check to confirm your shares add back up to the original total."
    },
    {
      "trap_id": "unreduced_ratio_after_lcd",
      "applies_to_tasks": ["simplify_fraction_ratio", "simplify_mixed_number_ratio"],
      "trigger_condition": "submitted_ratio == f'{raw_a}:{raw_b}' and gcd(raw_a, raw_b) > 1",
      "feedback": "You cleared the fractions correctly using the LCD, but your ratio is not yet in simplest form! Divide both numbers by their HCF to reduce the ratio completely."
    }
  ],
  "prerequisite_ids": ["gr9_num_004"],
  "fire_credit_weights": {
    "gr9_num_004": 0.35
  },
  "is_diagnostic_anchor": true
}
```