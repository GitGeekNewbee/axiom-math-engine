"""Process-wide immutable NetworkX DiGraph wrapper for sub-millisecond CAPS graph queries."""

from collections import deque
from collections.abc import Sequence
from pathlib import Path

import networkx as nx

from app.curriculum.atp import get_atp_sort_key
from app.curriculum.loader import (
    BlueprintNodeRecord,
    EdgeRecord,
    NodeRecord,
    load_compiled_blueprints,
    validate_dag_integrity,
)
from app.db.models import MacroStrandEnum


class ImmutableCAPSGraph:
    """Read-only wrapper over the 605-node CAPS curriculum DiGraph and compiled blueprint DAG."""

    def __init__(
        self,
        nodes: Sequence[NodeRecord],
        edges: Sequence[EdgeRecord],
        blueprint_records: Sequence[BlueprintNodeRecord] | None = None,
        blueprint_edges: Sequence[EdgeRecord] | None = None,
        data_dir: Path | None = None,
    ) -> None:
        node_list = list(nodes)
        edge_list = list(edges)
        validate_dag_integrity(node_list, edge_list)

        dg = nx.DiGraph()
        self._nodes: dict[str, NodeRecord] = {}
        for node in node_list:
            self._nodes[node.id] = node
            dg.add_node(node.id, record=node)

        for edge in edge_list:
            dg.add_edge(
                edge.prerequisite_id,
                edge.target_id,
                edge_type=edge.edge_type,
                implicit_weight=edge.implicit_weight,
                weight=edge.implicit_weight,
            )

        self._graph: nx.DiGraph = nx.freeze(dg)
        self._topological_order: tuple[str, ...] = tuple(nx.topological_sort(self._graph))
        self._ancestors_cache: dict[str, frozenset[str]] = {
            nid: frozenset(nx.ancestors(self._graph, nid)) for nid in self._nodes
        }
        self._descendants_cache: dict[str, frozenset[str]] = {
            nid: frozenset(nx.descendants(self._graph, nid)) for nid in self._nodes
        }

        # Load compiled Wave 1+ blueprints (curriculum_graph.json + lesson.md + fire_credit_weights)
        if blueprint_records is None:
            bp_recs, bp_eds = load_compiled_blueprints(data_dir)
        else:
            bp_recs = list(blueprint_records)
            bp_eds = list(blueprint_edges or [])

        bp_dg = nx.DiGraph()
        self._blueprint_records: dict[str, BlueprintNodeRecord] = {}
        for rec in bp_recs:
            self._blueprint_records[rec.node.id] = rec
            bp_dg.add_node(rec.node.id, record=rec)
        for edge in bp_eds:
            if edge.prerequisite_id in self._blueprint_records and edge.target_id in self._blueprint_records:
                bp_dg.add_edge(
                    edge.prerequisite_id,
                    edge.target_id,
                    edge_type=edge.edge_type,
                    implicit_weight=edge.implicit_weight,
                    weight=edge.implicit_weight,
                )
        self._blueprint_graph: nx.DiGraph = nx.freeze(bp_dg)

        def _bp_pedagogical_key(nid: str) -> tuple[int, int, int, str]:
            rec = self._blueprint_records[nid]
            return get_atp_sort_key(
                nid,
                grade=rec.node.grade,
                term=rec.term,
                display_order=rec.display_order,
            )

        self._blueprint_topo_order: tuple[str, ...] = (
            tuple(nx.lexicographical_topological_sort(self._blueprint_graph, key=_bp_pedagogical_key))
            if bp_recs
            else ()
        )

    @classmethod
    def from_records(
        cls,
        nodes: Sequence[NodeRecord],
        edges: Sequence[EdgeRecord],
        data_dir: Path | None = None,
    ) -> "ImmutableCAPSGraph":
        """Construct and validate an ImmutableCAPSGraph from NodeRecord and EdgeRecord lists."""
        return cls(nodes=nodes, edges=edges, data_dir=data_dir)

    @property
    def node_count(self) -> int:
        """Return total number of nodes in the legacy CAPS catalog (605)."""
        return len(self._nodes)

    @property
    def blueprint_node_count(self) -> int:
        """Return total number of compiled blueprint nodes loaded from curriculum_graph.json."""
        return len(self._blueprint_records)

    @property
    def all_blueprint_nodes(self) -> tuple[BlueprintNodeRecord, ...]:
        """Return all registered curriculum blueprint nodes in pedagogical topological order."""
        return tuple(self._blueprint_records[nid] for nid in self._blueprint_topo_order)

    @property
    def compiled_blueprint_nodes(self) -> tuple[BlueprintNodeRecord, ...]:
        """Return only compiled (generator-backed) blueprint nodes in pedagogical topological order."""
        return tuple(
            self._blueprint_records[nid]
            for nid in self._blueprint_topo_order
            if self._blueprint_records[nid].is_compiled
        )

    @property
    def edge_count(self) -> int:
        """Return total number of directed edges in the graph."""
        return self._graph.number_of_edges()

    @property
    def all_nodes(self) -> tuple[NodeRecord, ...]:
        """Return all 605 legacy CAPS NodeRecords in topological order."""
        return tuple(self._nodes[nid] for nid in self._topological_order)

    def has_blueprint_node(self, node_id: str) -> bool:
        """Return True if node_id is a compiled blueprint node in curriculum_graph.json."""
        return node_id in self._blueprint_records

    def get_blueprint_node(self, node_id: str) -> BlueprintNodeRecord:
        """Return the BlueprintNodeRecord for a compiled blueprint node."""
        return self._blueprint_records[node_id]

    def get_lesson_markdown(self, node_id: str) -> str | None:
        """Return the full lesson.md Markdown content for a compiled blueprint node, if available."""
        bp = self._blueprint_records.get(node_id)
        return bp.lesson_markdown if bp is not None else None

    def get_fire_credit_weights(self, node_id: str) -> dict[str, float]:
        """Return explicit FIRe credit weights for a blueprint node (empty dict for legacy nodes)."""
        bp = self._blueprint_records.get(node_id)
        return dict(bp.fire_credit_weights) if bp is not None else {}

    def get_edge_weight(self, prerequisite_id: str, target_id: str) -> float:
        """Return the FIRe encompassing weight in [0.0, 1.0] for edge (prerequisite_id -> target_id)."""
        active_graph = (
            self._blueprint_graph if target_id in self._blueprint_records else self._graph
        )
        if active_graph.has_edge(prerequisite_id, target_id):
            edge_data = active_graph.edges[prerequisite_id, target_id]
            return float(edge_data.get("weight", edge_data.get("implicit_weight", 1.0)))
        bp = self._blueprint_records.get(target_id)
        if bp is not None and prerequisite_id in bp.prerequisite_ids:
            return float(bp.prerequisite_weights.get(prerequisite_id, 1.0))
        raise KeyError(f"Curriculum edge ({prerequisite_id} -> {target_id}) not found")

    def get_prerequisite_weights(self, node_id: str) -> dict[str, float]:
        """Return mapping of direct prerequisite_id -> edge weight in [0.0, 1.0] for node_id."""
        return {
            pid: self.get_edge_weight(pid, node_id)
            for pid in self.get_prerequisites(node_id)
        }

    def get_fire_ancestor_credits(
        self,
        node_id: str,
        gamma: float = 0.5,
        max_hops: int = 3,
    ) -> dict[str, float]:
        """Return weighted FIRe credit per ancestor within 1..max_hops (max over directed paths).

        Each directed path of length d with edge weights w_1..w_d contributes
        ``(gamma ** d) * (w_1 * ... * w_d)``.
        """
        active_graph = (
            self._blueprint_graph if node_id in self._blueprint_records else self._graph
        )
        if node_id not in active_graph or max_hops <= 0:
            return {}

        credits: dict[str, float] = {}
        stack: list[tuple[str, int, float, frozenset[str]]] = [
            (node_id, 0, 1.0, frozenset({node_id}))
        ]

        while stack:
            current_id, depth, cum_weight, path_seen = stack.pop()
            if depth >= max_hops:
                continue
            for prereq_id in active_graph.predecessors(current_id):
                if prereq_id in path_seen:
                    continue
                edge_data = active_graph.edges[prereq_id, current_id]
                edge_w = float(edge_data.get("weight", edge_data.get("implicit_weight", 1.0)))
                next_depth = depth + 1
                next_weight = cum_weight * edge_w
                cand_credit = float((gamma**next_depth) * next_weight)
                if cand_credit > credits.get(prereq_id, -1.0):
                    credits[prereq_id] = cand_credit
                if next_depth < max_hops and next_weight > 0.0:
                    stack.append((prereq_id, next_depth, next_weight, path_seen | {prereq_id}))

        return credits

    def has_node(self, node_id: str) -> bool:
        """Return True if node_id exists in the 605-node catalog or compiled blueprint graph."""
        return node_id in self._nodes or node_id in self._blueprint_records

    def get_node(self, node_id: str) -> NodeRecord:
        """Return the NodeRecord for node_id (legacy or compiled blueprint) or raise KeyError."""
        if node_id in self._nodes:
            return self._nodes[node_id]
        return self._blueprint_records[node_id].node

    def get_prerequisites(self, node_id: str) -> tuple[str, ...]:
        """Return direct prerequisites (predecessors, hop distance d = 1) of node_id."""
        if node_id in self._blueprint_records:
            return self._blueprint_records[node_id].prerequisite_ids
        return tuple(sorted(self._graph.predecessors(node_id)))

    def get_successors(self, node_id: str) -> tuple[str, ...]:
        """Return direct dependents (successors, hop distance d = 1) of node_id."""
        if node_id in self._blueprint_records:
            return self._blueprint_records[node_id].unlocks
        return tuple(sorted(self._graph.successors(node_id)))

    def get_all_ancestors(self, node_id: str) -> frozenset[str]:
        """Return all transitive prerequisite node IDs for node_id."""
        if node_id in self._blueprint_records:
            return frozenset(nx.ancestors(self._blueprint_graph, node_id))
        return self._ancestors_cache[node_id]

    def get_all_descendants(self, node_id: str) -> frozenset[str]:
        """Return all transitive dependent node IDs for node_id."""
        if node_id in self._blueprint_records:
            return frozenset(nx.descendants(self._blueprint_graph, node_id))
        return self._descendants_cache[node_id]

    def get_ancestors_within_hops(self, node_id: str, max_hops: int = 3) -> dict[str, int]:
        """Return mapping of ancestor_id -> shortest hop distance d in 1..max_hops for FIRe."""
        active_graph = (
            self._blueprint_graph if node_id in self._blueprint_records else self._graph
        )
        distances: dict[str, int] = {}
        queue: deque[tuple[str, int]] = deque([(node_id, 0)])
        visited: set[str] = {node_id}

        while queue:
            current_id, dist = queue.popleft()
            if dist >= max_hops:
                continue
            for prereq_id in active_graph.predecessors(current_id):
                if prereq_id not in visited:
                    visited.add(prereq_id)
                    distances[prereq_id] = dist + 1
                    queue.append((prereq_id, dist + 1))

        return distances

    def get_strand_subgraph_nodes(
        self,
        macro_strand: MacroStrandEnum,
        max_grade: int,
    ) -> tuple[str, ...]:
        """Return topologically sorted node IDs in macro_strand with grade <= max_grade."""
        return tuple(
            nid
            for nid in self._topological_order
            if self._nodes[nid].macro_strand == macro_strand
            and self._nodes[nid].grade <= max_grade
        )
