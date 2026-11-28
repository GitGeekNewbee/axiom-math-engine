# Axiom Adaptive Mathematics Engine Backend

Axiom is an adaptive mathematics learning backend for South African school learners in Grades 4 through 12, aligned with the Department of Basic Education (DBE) Curriculum and Assessment Policy Statement (CAPS).

## Architectural Highlights

- **605-Node Continuous CAPS Knowledge Graph:** Consolidates `259` Intermediate Phase nodes (Grades 4–6), `194` Senior Phase nodes (Grades 7–9), and `152` FET Phase nodes (Grades 10–12) and their set-union merged prerequisite edges in Supabase PostgreSQL, loading an immutable `NetworkX` `DiGraph` into FastAPI memory at startup.
- **Multi-Strand Entropy-Minimizing Placement:** Bisects six canonical macro-strands (`NUMBERS_ALGEBRA`, `FUNCTIONS_PATTERNS_CALCULUS`, `FINANCE`, `EUCLIDEAN_GEOMETRY_MEASUREMENT`, `TRIGONOMETRY_ANALYTICAL`, `DATA_STATISTICS_PROBABILITY`) independently up to the learner's enrolled grade in $\le 24$ questions.
- **Enrolled Grade Ceiling with Teacher Override:** Caps progression per strand at the learner's `enrolled_grade` (`GRADE_CEILING_REACHED`) and redirects practice to unmastered strands within their school grade unless a teacher sets `override_max_grade` via `/v1/teacher/learners/{learner_id}/grade-override`.
- **24-Hour-Gated FIRe over FSRS v5:** Propagates fractional implicit repetition credit (`0.5^d`) backward to ancestors while gating stability increases behind `implicit_credit_buffer >= 1.0` and a $\ge 24\text{-hour}$ elapsed window.
- **Productive Perseverance FSM (`S0..S5`):** Holds learners on the active problem instance on medium-order errors, provides Socratic hints, and requires passing an unscaffolded sibling transfer problem before marking a node mastered.
- **South African CAPS Notation & Single-Line Euclidean Proofs:** Enforces decimal commas (`3,14`), space thousand separators (`10 000`), semicolon coordinate delimiters (`(2,5; -1,25)`), non-penalizing `FORMAT_INTERCEPT` syntax coaching, Stage 2 structural AST form checks (`evaluate=False`), and single-line Euclidean geometry proof statements paired with their bracketed CAPS reason on the same line.

## Repository Structure

```text
axiom-math-engine/
├── app/
│   ├── main.py                      # FastAPI lifespan loader & router registration
│   ├── config.py                    # Pydantic Settings & mathematical/routing constants
│   ├── db/                          # Async SQLAlchemy 2.0 session & 8 ORM models
│   ├── curriculum/                  # 605-node CAPS loader, strand classifier & NetworkX wrapper
│   ├── notation/                    # SA CAPS FORMAT_INTERCEPT lexer, formatter & AST validators
│   ├── adaptive/                    # Multi-strand placement, FSRS/FIRe, FSM & Grade Ceiling router
│   ├── generators/                  # SymPy pool + algebraic, visual & single-line proof templates
│   └── api/                         # REST endpoints (/v1/placement, /v1/practice, /v1/sync, etc.)
├── alembic/                         # Async Alembic migrations (001_initial_schema.py)
├── supabase/migrations/             # Native Supabase PostgreSQL DDL & RLS migration
├── scripts/seed_curriculum.py       # CLI curriculum DAG validator & database seeder
├── tests/                           # Unit & integration test suite
└── docs/designs/                    # Approved architecture specification
```

## Setup & Commands

1. **Install dependencies:**
   ```bash
   pip install -e ".[dev]"
   ```

2. **Validate the 605-node CAPS curriculum DAG:**
   ```bash
   python -m scripts.seed_curriculum --validate-only
   ```

3. **Run database migrations and seed Supabase PostgreSQL:**
   ```bash
   alembic upgrade head
   python -m scripts.seed_curriculum
   ```

4. **Run the FastAPI server:**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Run linting and automated tests:**
   ```bash
   ruff check app scripts tests
   pytest -v --cov=app --cov-report=term-missing
   ```
