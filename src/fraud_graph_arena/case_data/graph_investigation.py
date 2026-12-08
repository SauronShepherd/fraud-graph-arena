"""Bounded, renderer-neutral graph investigation operations.

This module deliberately operates on the published graph projection.  It has
no access to evaluator truth and cannot discover records outside its input.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Any, Iterable

MAX_GRAPH_NODES = 300
MAX_GRAPH_EDGES = 700
DEFAULT_INITIAL_NODES = 150
DEFAULT_INITIAL_EDGES = 300


def _plain(value: Any) -> dict[str, Any]:
    return asdict(value) if hasattr(value, "__dataclass_fields__") else dict(value)


def _player_node(value: Any) -> dict[str, Any]:
    """Project a node to the fields allowed by the player graph API.

    ``GraphNode`` also carries ``safe_attributes_json`` for internal analytics
    and Genie qualification.  It is intentionally not part of the REST graph
    contract, so the investigation boundary must remove it rather than rely
    on response-model validation to reject it later.
    """
    node = _plain(value)
    projected = {
        "record_id": node.get("record_id", ""),
        "record_type": node.get("record_type", ""),
        "label": node.get("label", ""),
        "safe_summary": node.get("safe_summary", ""),
        "record_subtype": node.get("record_subtype", ""),
        "source_system_id": node.get("source_system_id", ""),
        "provenance_ref": node.get("provenance_ref", ""),
    }
    if node.get("status") is not None:
        projected["status"] = node["status"]
    return projected


def _player_edge(value: Any) -> dict[str, Any]:
    edge = _plain(value)
    return {
        "relationship_id": edge.get("relationship_id", ""),
        "source_record_id": edge.get("source_record_id", ""),
        "target_record_id": edge.get("target_record_id", ""),
        "relationship_family": edge.get("relationship_family", ""),
        "relationship_type": edge.get("relationship_type", ""),
        "directed": edge.get("directed", False),
        "provenance": edge.get("provenance", ""),
        "player_safe_summary": edge.get("player_safe_summary", ""),
        "event_time": edge.get("event_time", ""),
    }


def _graph(nodes: Iterable[Any], edges: Iterable[Any], *, node_limit: int = MAX_GRAPH_NODES, edge_limit: int = MAX_GRAPH_EDGES, partial: bool = False, omitted_nodes: int = 0, omitted_edges: int = 0, filters: tuple[str, ...] = (), snapshot_version: str = "", pinned_ids: Iterable[str] = ()) -> dict[str, Any]:
    if not 1 <= node_limit <= MAX_GRAPH_NODES:
        raise ValueError(f"node limit must be between 1 and {MAX_GRAPH_NODES}")
    if not 1 <= edge_limit <= MAX_GRAPH_EDGES:
        raise ValueError(f"edge limit must be between 1 and {MAX_GRAPH_EDGES}")
    node_list = sorted((_player_node(node) for node in nodes), key=lambda item: item["record_id"])
    all_ids = {node["record_id"] for node in node_list}
    omitted_nodes += max(0, len(node_list) - node_limit)
    pinned = [node for node in node_list if node["record_id"] in set(pinned_ids)]
    pinned_ids_set = {node["record_id"] for node in pinned}
    node_list = pinned + [node for node in node_list if node["record_id"] not in pinned_ids_set]
    node_list = node_list[:node_limit]
    ids = {node["record_id"] for node in node_list}
    candidates = sorted((_player_edge(edge) for edge in edges if edge["source_record_id"] in all_ids and edge["target_record_id"] in all_ids), key=lambda item: item["relationship_id"])
    edge_list = [edge for edge in candidates if edge["source_record_id"] in ids and edge["target_record_id"] in ids]
    omitted_edges += len(candidates) - len(edge_list)
    omitted_edges += max(0, len(edge_list) - edge_limit)
    edge_list = edge_list[:edge_limit]
    result = {
        "projection_version": "1",
        "nodes": node_list,
        "edges": edge_list,
        "node_count": len(node_list),
        "edge_count": len(edge_list),
        "partial": partial or omitted_nodes > 0 or omitted_edges > 0,
        "omitted_node_count": omitted_nodes,
        "omitted_edge_count": omitted_edges,
        "relationship_filters": list(filters),
    }
    if snapshot_version:
        result["snapshot_version"] = snapshot_version
    return result


def initial_subset(graph: dict[str, Any], *, seeds: Iterable[str] | None = None, limit: int = DEFAULT_INITIAL_NODES, edge_limit: int = DEFAULT_INITIAL_EDGES) -> dict[str, Any]:
    """Return a deterministic bounded view of an already-authorized graph."""
    if not 1 <= limit <= MAX_GRAPH_NODES:
        raise ValueError(f"node limit must be between 1 and {MAX_GRAPH_NODES}")
    nodes = [_plain(node) for node in graph.get("nodes", ())]
    edges = [_plain(edge) for edge in graph.get("edges", ())]
    seed_ids = set(seeds or ())
    if seed_ids:
        known_ids = {node["record_id"] for node in nodes}
        unknown_ids = sorted(seed_ids - known_ids)
        if unknown_ids:
            raise KeyError(unknown_ids[0])
        selected = [node for node in nodes if node["record_id"] in seed_ids]
    else:
        selected = nodes
    selected = sorted(selected, key=lambda item: item["record_id"])
    return _graph(selected, edges, node_limit=limit, edge_limit=edge_limit, snapshot_version=str(graph.get("snapshot_version", "")))


def expand(graph: dict[str, Any], visible: dict[str, Any], node_id: str, *, depth: int = 1, limit: int = MAX_GRAPH_NODES, edge_limit: int = MAX_GRAPH_EDGES) -> dict[str, Any]:
    """Expand only through records already present in the authorized graph."""
    if depth != 1:
        raise ValueError("only one-hop expansion is supported")
    if not 1 <= limit <= MAX_GRAPH_NODES:
        raise ValueError(f"node limit must be between 1 and {MAX_GRAPH_NODES}")
    all_nodes = {_plain(node)["record_id"]: _plain(node) for node in graph.get("nodes", ())}
    requested_filters = tuple(sorted(set(visible.get("relationship_filters", ()))))
    all_edges = [_plain(edge) for edge in graph.get("edges", ())]
    if requested_filters:
        all_edges = [edge for edge in all_edges if edge.get("relationship_family") in requested_filters]
    if node_id not in all_nodes:
        raise KeyError(node_id)
    current = {_plain(node)["record_id"] for node in visible.get("nodes", ())}
    if not current.issubset(all_nodes):
        raise PermissionError("visible graph contains records outside the authorized projection")
    if node_id not in current:
        raise PermissionError("cannot expand a node outside the visible graph")
    neighbours = {edge["target_record_id"] if edge["source_record_id"] == node_id else edge["source_record_id"] for edge in all_edges if node_id in (edge["source_record_id"], edge["target_record_id"])}
    expanded_ids = current | neighbours
    selected = [all_nodes[item] for item in expanded_ids if item in all_nodes]
    preferred = [node_id, *sorted(neighbours)]
    return _graph(selected, all_edges, node_limit=limit, edge_limit=edge_limit, filters=requested_filters, snapshot_version=str(graph.get("snapshot_version", "")), pinned_ids=preferred)


def filter_relationships(graph: dict[str, Any], families: Iterable[str], *, node_ids: Iterable[str] | None = None, edge_limit: int = MAX_GRAPH_EDGES) -> dict[str, Any]:
    """Filter the view without changing the underlying authorized graph."""
    requested = tuple(sorted(set(families)))
    nodes = [_plain(node) for node in graph.get("nodes", ())]
    allowed_ids = set(node_ids) if node_ids is not None else {node["record_id"] for node in nodes}
    unknown_ids = allowed_ids - {node["record_id"] for node in nodes}
    if unknown_ids:
        raise PermissionError("visible graph contains records outside the authorized projection")
    nodes = [node for node in nodes if node["record_id"] in allowed_ids]
    edges = [_plain(edge) for edge in graph.get("edges", ())]
    if requested:
        edges = [edge for edge in edges if edge.get("relationship_family") in requested]
    return _graph(nodes, edges, edge_limit=edge_limit, filters=requested, snapshot_version=str(graph.get("snapshot_version", "")))
