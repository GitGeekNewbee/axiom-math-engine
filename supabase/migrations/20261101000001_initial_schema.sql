-- =============================================================================
-- Axiom Adaptive Mathematics Engine — Supabase PostgreSQL Initial Schema & RLS
-- =============================================================================

BEGIN;

-- 1. Learner Profiles (includes enrolled_grade for Enrolled Grade Ceiling enforcement)
CREATE TABLE IF NOT EXISTS public.profiles (
    id UUID PRIMARY KEY,
    display_name TEXT NOT NULL,
    enrolled_grade SMALLINT NOT NULL CHECK (enrolled_grade BETWEEN 4 AND 12),
    total_xp INTEGER NOT NULL DEFAULT 0 CHECK (total_xp >= 0),
    placement_completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Conditionally attach auth.users foreign key when running inside Supabase
DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = 'auth' AND table_name = 'users'
    ) THEN
        IF NOT EXISTS (
            SELECT 1
            FROM information_schema.table_constraints
            WHERE constraint_name = 'fk_profiles_auth_users'
        ) THEN
            ALTER TABLE public.profiles
                ADD CONSTRAINT fk_profiles_auth_users
                FOREIGN KEY (id) REFERENCES auth.users(id) ON DELETE CASCADE;
        END IF;
    END IF;
END $$;

-- 2. Static 605-Node Curriculum Catalog
CREATE TABLE IF NOT EXISTS public.curriculum_nodes (
    id TEXT PRIMARY KEY,
    grade SMALLINT NOT NULL CHECK (grade BETWEEN 4 AND 12),
    phase TEXT NOT NULL CHECK (phase IN ('INTERMEDIATE', 'SENIOR', 'FET')),
    topic TEXT NOT NULL,
    macro_strand TEXT NOT NULL CHECK (macro_strand IN (
        'NUMBERS_ALGEBRA',
        'FUNCTIONS_PATTERNS_CALCULUS',
        'EUCLIDEAN_GEOMETRY_MEASUREMENT',
        'TRIGONOMETRY_ANALYTICAL',
        'FINANCE',
        'DATA_STATISTICS_PROBABILITY'
    )),
    exam_paper SMALLINT NULL CHECK (exam_paper IN (1, 2)),
    micro_concept TEXT NOT NULL,
    assessment_modality TEXT NOT NULL CHECK (assessment_modality IN (
        'SYMPY_SYMBOLIC',
        'SYMPY_NUMERIC',
        'VISUAL_PARAMETRIC_JSON',
        'EUCLIDEAN_INLINE_PROOF',
        'CONCEPTUAL_MC'
    ))
);

-- 3. Normalized Directed Curriculum Edges (Merged via Set Union of Intra-Phase + Bridge Files)
CREATE TABLE IF NOT EXISTS public.curriculum_edges (
    prerequisite_id TEXT NOT NULL REFERENCES public.curriculum_nodes(id) ON DELETE CASCADE,
    target_id TEXT NOT NULL REFERENCES public.curriculum_nodes(id) ON DELETE CASCADE,
    edge_type TEXT NOT NULL CHECK (edge_type IN ('INTRA_PHASE', 'BRIDGE')),
    implicit_weight REAL NOT NULL DEFAULT 0.5 CHECK (implicit_weight > 0.0 AND implicit_weight <= 1.0),
    PRIMARY KEY (prerequisite_id, target_id),
    CHECK (prerequisite_id <> target_id)
);

-- 4. Teacher Grade-Ceiling Overrides (Per Learner and Macro-Strand)
CREATE TABLE IF NOT EXISTS public.learner_strand_overrides (
    learner_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    macro_strand TEXT NOT NULL CHECK (macro_strand IN (
        'NUMBERS_ALGEBRA',
        'FUNCTIONS_PATTERNS_CALCULUS',
        'EUCLIDEAN_GEOMETRY_MEASUREMENT',
        'TRIGONOMETRY_ANALYTICAL',
        'FINANCE',
        'DATA_STATISTICS_PROBABILITY'
    )),
    override_max_grade SMALLINT NOT NULL CHECK (override_max_grade BETWEEN 4 AND 12),
    granted_by_teacher_id UUID NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (learner_id, macro_strand)
);

-- 5. Multi-Strand Diagnostic Placement Sessions
CREATE TABLE IF NOT EXISTS public.placement_sessions (
    session_id UUID PRIMARY KEY,
    learner_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'IN_PROGRESS' CHECK (status IN ('IN_PROGRESS', 'COMPLETED')),
    questions_asked SMALLINT NOT NULL DEFAULT 0 CHECK (questions_asked BETWEEN 0 AND 24),
    node_priors JSONB NOT NULL,
    current_pivot_node_id TEXT NULL REFERENCES public.curriculum_nodes(id),
    current_question_payload JSONB NULL,
    current_correct_option_id TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 6. Dynamic Learner Node Mastery & FSRS/FIRe State
CREATE TABLE IF NOT EXISTS public.learner_node_states (
    learner_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    node_id TEXT NOT NULL REFERENCES public.curriculum_nodes(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'LOCKED' CHECK (status IN ('LOCKED', 'UNLOCKED', 'IN_PROGRESS', 'MASTERED')),
    fsrs_stability REAL NOT NULL DEFAULT 0.0,
    fsrs_difficulty REAL NOT NULL DEFAULT 5.0 CHECK (fsrs_difficulty BETWEEN 1.0 AND 10.0),
    last_reviewed_at TIMESTAMPTZ NULL,
    next_due_at TIMESTAMPTZ NULL,
    implicit_credit_buffer REAL NOT NULL DEFAULT 0.0 CHECK (implicit_credit_buffer >= 0.0),
    consecutive_unassisted_passes SMALLINT NOT NULL DEFAULT 0,
    PRIMARY KEY (learner_id, node_id)
);

CREATE INDEX IF NOT EXISTS idx_learner_due
    ON public.learner_node_states (learner_id, status, next_due_at);

-- 7. Server-Side Active Problem Sessions (Zero Client Answer Exposure + Perseverance FSM State)
CREATE TABLE IF NOT EXISTS public.active_problem_sessions (
    problem_instance_id UUID PRIMARY KEY,
    learner_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    node_id TEXT NOT NULL REFERENCES public.curriculum_nodes(id),
    cognitive_level SMALLINT NOT NULL CHECK (cognitive_level BETWEEN 1 AND 4),
    fsm_state TEXT NOT NULL DEFAULT 'S0_ACTIVE' CHECK (fsm_state IN (
        'S0_ACTIVE',
        'S1_SOCRATIC_RETRY',
        'S2_SOCRATIC_GUIDED',
        'S3_TRANSFER_PROBLEM',
        'S4_DOWNGRADE_L1',
        'S5_PREREQ_REGRESS',
        'COMPLETED'
    )),
    socratic_step_index SMALLINT NOT NULL DEFAULT 0,
    error_count_in_state SMALLINT NOT NULL DEFAULT 0,
    seed_parameters JSONB NOT NULL,
    canonical_solution_server_only JSONB NOT NULL,
    required_ast_form TEXT NOT NULL,
    parent_problem_id UUID NULL REFERENCES public.active_problem_sessions(problem_instance_id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL DEFAULT (NOW() + INTERVAL '24 hours')
);

-- 8. Immutable Append-Only FSRS Review & Telemetry Log
CREATE TABLE IF NOT EXISTS public.fsrs_review_events (
    event_id UUID PRIMARY KEY,
    learner_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    node_id TEXT NOT NULL REFERENCES public.curriculum_nodes(id),
    problem_instance_id UUID NOT NULL,
    cognitive_level SMALLINT NOT NULL CHECK (cognitive_level BETWEEN 1 AND 4),
    fsm_state TEXT NOT NULL,
    raw_input TEXT NOT NULL,
    evaluation_status TEXT NOT NULL CHECK (evaluation_status IN ('CORRECT', 'INCORRECT', 'FORMAT_INTERCEPT')),
    fsrs_rating SMALLINT NULL CHECK (fsrs_rating IN (1, 2, 3, 4)),
    xp_awarded SMALLINT NOT NULL DEFAULT 0,
    response_time_ms INTEGER NOT NULL CHECK (response_time_ms >= 0),
    client_timestamp TIMESTAMPTZ NOT NULL,
    server_received_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_review_events_learner_time
    ON public.fsrs_review_events (learner_id, client_timestamp);

-- =============================================================================
-- Row-Level Security (RLS) Policies (Server-Side Solution Isolation)
-- =============================================================================
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_nodes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_edges ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.learner_strand_overrides ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.placement_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.learner_node_states ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.active_problem_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.fsrs_review_events ENABLE ROW LEVEL SECURITY;

-- Note: active_problem_sessions and placement_sessions have NO direct client
-- SELECT policies so canonical_solution_server_only and current_correct_option_id
-- can only be accessed by the FastAPI backend service role.

COMMIT;
