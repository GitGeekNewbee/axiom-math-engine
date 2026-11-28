"""Problem generator service factory and registry exports."""

from app.generators.geometry_proofs.templates import (
    EuclideanCircleRiderGenerator,
    EuclideanStraightLinePolygonProofGenerator,
    SeniorPhaseStraightLineGeometryGenerator,
)
from app.generators.registry import (
    generate_problem_for_node,
    get_generator_for_node,
    register_modality_generator,
    register_node_generator,
    register_prefix_generator,
    register_strand_generator,
)

__all__ = [
    "EuclideanCircleRiderGenerator",
    "EuclideanStraightLinePolygonProofGenerator",
    "SeniorPhaseStraightLineGeometryGenerator",
    "generate_problem_for_node",
    "get_generator_for_node",
    "register_modality_generator",
    "register_node_generator",
    "register_prefix_generator",
    "register_strand_generator",
]
