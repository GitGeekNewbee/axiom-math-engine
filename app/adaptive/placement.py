"""Multi-strand diagnostic placement engine re-exporting strict Prerequisite Descent & Cognitive Scaling."""

from app.services.placement import (
    MAX_DIAGNOSTIC_COGNITIVE_LEVEL,
    ROUTINE_COGNITIVE_LEVEL,
    PlacementPriorsDict,
    build_initial_learner_states_from_priors,
    get_diagnostic_cognitive_level,
    initialize_placement_priors,
    select_next_placement_node,
    select_next_placement_step,
    update_placement_priors,
)

__all__ = [
    "MAX_DIAGNOSTIC_COGNITIVE_LEVEL",
    "ROUTINE_COGNITIVE_LEVEL",
    "PlacementPriorsDict",
    "build_initial_learner_states_from_priors",
    "get_diagnostic_cognitive_level",
    "initialize_placement_priors",
    "select_next_placement_node",
    "select_next_placement_step",
    "update_placement_priors",
]
