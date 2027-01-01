"""Zero-fallback three-tier generator registry mapping all 605 CAPS node IDs to QuestionGenerator instances."""

import importlib
from collections.abc import Callable

from app.curriculum.loader import NodeRecord
from app.curriculum.strands import extract_topic_prefix
from app.db.models import AssessmentModalityEnum, MacroStrandEnum
from app.generators.base import GeneratedProblemBundle, QuestionGenerator
from app.generators.spec_engine import load_curriculum_graph

_NODE_GENERATORS: dict[str, QuestionGenerator] = {}
_PROOF_MODALITY_GENERATOR: QuestionGenerator | None = None
_PREFIX_GENERATORS: dict[str, QuestionGenerator] = {}


def register_node_generator(
    *node_ids: str,
) -> Callable[[type[QuestionGenerator]], type[QuestionGenerator]]:
    """Class decorator registering a Tier 1 generator for one or more specific CAPS node IDs."""

    def decorator(cls: type[QuestionGenerator]) -> type[QuestionGenerator]:
        instance = cls()
        for nid in node_ids:
            _NODE_GENERATORS[nid] = instance
        return cls

    return decorator


def register_proof_modality_generator(
    cls: type[QuestionGenerator],
) -> type[QuestionGenerator]:
    """Class decorator registering the Tier 2 generator for EUCLIDEAN_INLINE_PROOF nodes."""
    global _PROOF_MODALITY_GENERATOR
    _PROOF_MODALITY_GENERATOR = cls()
    return cls


def register_modality_generator(
    *modalities: AssessmentModalityEnum,
) -> Callable[[type[QuestionGenerator]], type[QuestionGenerator]]:
    """Class decorator strictly permitting EUCLIDEAN_INLINE_PROOF; rejects generic modality fallbacks."""

    def decorator(cls: type[QuestionGenerator]) -> type[QuestionGenerator]:
        global _PROOF_MODALITY_GENERATOR
        for mod in modalities:
            if mod != AssessmentModalityEnum.EUCLIDEAN_INLINE_PROOF:
                raise NotImplementedError(
                    f"Generic modality fallback registration is forbidden for '{mod}'."
                )
            _PROOF_MODALITY_GENERATOR = cls()
        return cls

    return decorator


def register_strand_generator(
    *strands: MacroStrandEnum,
) -> Callable[[type[QuestionGenerator]], type[QuestionGenerator]]:
    """Disallowed macro-strand fallback decorator retained only for import compatibility."""

    def decorator(cls: type[QuestionGenerator]) -> type[QuestionGenerator]:
        raise NotImplementedError(
            f"Macro-strand fallback registration is forbidden for {strands}; use @register_prefix_generator."
        )

    return decorator


def register_prefix_generator(
    *prefixes: str,
) -> Callable[[type[QuestionGenerator]], type[QuestionGenerator]]:
    """Class decorator registering a Tier 3 domain-specific generator for CAPS topic prefixes."""

    def decorator(cls: type[QuestionGenerator]) -> type[QuestionGenerator]:
        instance = cls()
        for prefix in prefixes:
            _PREFIX_GENERATORS[prefix.lower()] = instance
        return cls

    return decorator


def get_generator_for_node(node: NodeRecord) -> QuestionGenerator:
    """Resolve a QuestionGenerator strictly via Tier 1 (node_id), Tier 2 (proof modality), or Tier 3 (prefix)."""
    # Ensure template modules are imported and registered
    import generators.grade9.gr9_mea_001  # noqa: F401
    import generators.grade9.gr9_mea_002  # noqa: F401
    import generators.grade9.gr9_mea_003  # noqa: F401
    import generators.grade9.gr9_mea_004  # noqa: F401
    import generators.grade9.gr9_mea_005  # noqa: F401
    import generators.grade9.gr9_mea_006  # noqa: F401
    import generators.grade9.gr9_mea_007  # noqa: F401
    import generators.grade9.gr9_mea_008  # noqa: F401
    import generators.grade9.gr9_mea_009  # noqa: F401
    import generators.grade9.gr9_pfa_014  # noqa: F401
    import generators.grade9.gr9_pfa_015  # noqa: F401
    import generators.grade9.gr9_pfa_016  # noqa: F401
    import generators.grade9.gr9_pfa_017  # noqa: F401
    import generators.grade9.gr9_pfa_018  # noqa: F401
    import generators.grade9.gr9_pfa_019  # noqa: F401
    import generators.grade9.gr9_ssg_001  # noqa: F401
    import generators.grade9.gr9_ssg_002  # noqa: F401
    import generators.grade9.gr9_ssg_003  # noqa: F401
    import generators.grade9.gr9_ssg_004  # noqa: F401
    import generators.grade9.gr9_ssg_005  # noqa: F401
    import generators.grade9.gr9_ssg_006  # noqa: F401
    import generators.grade9.gr9_ssg_007  # noqa: F401
    import generators.grade9.gr9_ssg_008  # noqa: F401
    import generators.grade9.gr9_ssg_009  # noqa: F401
    import generators.grade9.gr9_ssg_010  # noqa: F401
    import generators.grade9.gr9_ssg_011  # noqa: F401
    import generators.grade9.gr9_ssg_012  # noqa: F401
    import generators.grade9.gr9_ssg_013  # noqa: F401
    import generators.grade9.gr9_ssg_014  # noqa: F401
    import generators.grade9.gr9_ssg_015  # noqa: F401

    import app.generators.algebraic.exponents_gr8_core  # noqa: F401
    import app.generators.algebraic.exponents_gr9_laws  # noqa: F401
    import app.generators.algebraic.exponents_prototype  # noqa: F401
    import app.generators.algebraic.exponents_scientific  # noqa: F401
    import app.generators.algebraic.templates  # noqa: F401
    import app.generators.geometry_proofs.templates  # noqa: F401
    import app.generators.visual.templates  # noqa: F401

    if node.id not in _NODE_GENERATORS:
        graph_nodes = load_curriculum_graph().get("nodes", {})
        spec_entry = graph_nodes.get(node.id)
        if spec_entry and spec_entry.get("generator_module"):
            importlib.import_module(str(spec_entry["generator_module"]))

    if node.id in _NODE_GENERATORS:
        return _NODE_GENERATORS[node.id]
    modality = getattr(node, "assessment_modality", None)
    if (
        modality == AssessmentModalityEnum.EUCLIDEAN_INLINE_PROOF
        and _PROOF_MODALITY_GENERATOR is not None
    ):
        return _PROOF_MODALITY_GENERATOR
    prefix = extract_topic_prefix(node.id)
    if prefix in _PREFIX_GENERATORS:
        return _PREFIX_GENERATORS[prefix]
    raise NotImplementedError(
        f"No modality-verified generator implemented for node '{node.id}' "
        f"(prefix='{prefix}', modality='{modality}')"
    )


def generate_problem_for_node(
    node: NodeRecord,
    cognitive_level: int = 2,
    seed: int | None = None,
    is_placement_mc: bool = False,
) -> GeneratedProblemBundle:
    """Generate a deterministic problem bundle for any of the 605 CAPS nodes."""
    gen = get_generator_for_node(node)
    return gen.generate(
        node=node,
        cognitive_level=cognitive_level,
        seed=seed,
        is_placement_mc=is_placement_mc,
    )