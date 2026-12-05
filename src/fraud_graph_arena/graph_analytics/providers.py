from __future__ import annotations

from collections import defaultdict
from importlib.util import find_spec
import re
from typing import Any

from fraud_graph_arena.providers import ProviderStatus, ProviderUnavailableError, ProviderUnsupportedError

from .engine import (
    _COMMON_LIMITATIONS,
    _edge_payload,
    _node_payload,
    _stable_component_id,
)


GRAPHFRAMES_ENGINE = "GRAPHFRAMES_LOCAL"
GRAPHFRAMES_SEMANTICS = "GRAPHFRAMES_NATIVE_ALGORITHM_CONTRACT"
GRAPHFRAMES_GENERATION_MODE = "REAL_GRAPHFRAMES_LOCAL"


def _value(item: Any, key: str, default: Any = "") -> Any:
    if isinstance(item, dict):
        return item.get(key, default)
    return getattr(item, key, default)


def _row_dict(row: Any) -> dict[str, Any]:
    if isinstance(row, dict):
        return row
    return row.asDict(recursive=True)


def _nested_identifier(value: Any) -> str:
    if isinstance(value, dict):
        return str(value.get("id", value.get("record_id", "")))
    return str(getattr(value, "id", getattr(value, "record_id", "")))


def _nested_relationship_id(value: Any) -> str:
    if isinstance(value, dict):
        return str(value.get("relationship_id", ""))
    return str(getattr(value, "relationship_id", ""))


def _filtered_edges(graph: dict[str, Any], request: dict[str, Any]) -> tuple[Any, ...]:
    families = {str(value) for value in request.get("relationship_families", ())}
    types = {str(value) for value in request.get("relationship_types", ())}
    time_from = request.get("time_from")
    time_to = request.get("time_to")
    selected = []
    for edge in graph.get("edges", ()):
        family = str(_value(edge, "relationship_family"))
        relationship_type = str(_value(edge, "relationship_type"))
        event_time = str(_value(edge, "event_time"))
        if families and family not in families:
            continue
        if types and relationship_type not in types:
            continue
        if time_from is not None and (not event_time or event_time < str(time_from)):
            continue
        if time_to is not None and (not event_time or event_time > str(time_to)):
            continue
        selected.append(edge)
    return tuple(sorted(selected, key=lambda edge: str(_value(edge, "relationship_id"))))


def _payload(
    *,
    result_type: str,
    nodes: tuple[dict[str, Any], ...] = (),
    edges: tuple[dict[str, Any], ...] = (),
    paths: tuple[dict[str, Any], ...] = (),
    components: tuple[dict[str, Any], ...] = (),
    ranked_leads: tuple[dict[str, Any], ...] = (),
    motifs: tuple[dict[str, Any], ...] = (),
    supporting_relationship_ids: tuple[str, ...] = (),
    partial: bool = False,
    omitted_result_count: int = 0,
    interpretation: str = "",
) -> dict[str, Any]:
    return {
        "result_type": "CAPPED_RESULT" if partial else result_type,
        "nodes": nodes,
        "edges": edges,
        "paths": paths,
        "components": components,
        "ranked_leads": ranked_leads,
        "motifs": motifs,
        "supporting_relationship_ids": tuple(sorted(set(supporting_relationship_ids))),
        "partial": partial,
        "omitted_result_count": omitted_result_count,
        "interpretation": interpretation,
        "limitations": _COMMON_LIMITATIONS + (
            "The result was produced by the optional local GraphFrames provider.",
        ),
        "generation_mode": GRAPHFRAMES_GENERATION_MODE,
        "graph_engine": GRAPHFRAMES_ENGINE,
        "framework_semantics": GRAPHFRAMES_SEMANTICS,
        "actual_engine_run": True,
    }


class LocalGraphFramesProvider:
    """Optional local GraphFrames adapter with no dependency at import time."""

    def __init__(self, *, master: str, app_name: str) -> None:
        self.master = master
        self.app_name = app_name

    def status(self) -> ProviderStatus:
        missing = []
        if find_spec("pyspark") is None:
            missing.append("pyspark")
        if find_spec("graphframes") is None:
            missing.append("graphframes")
        if missing:
            return ProviderStatus(
                GRAPHFRAMES_ENGINE,
                False,
                "Missing local dependencies: " + ", ".join(missing),
                self.capabilities(),
            )
        return ProviderStatus(GRAPHFRAMES_ENGINE, True, capabilities=self.capabilities())

    @staticmethod
    def capabilities() -> tuple[str, ...]:
        return (
            "NEIGHBOURHOOD",
            "SHORTEST_PATH",
            "CONNECTED_COMPONENTS",
            "CENTRALITY:degree",
            "CENTRALITY:pagerank",
            "MOTIF:directed-cycle-3-to-6",
            "CIRCULAR_FLOW:directed-cycle-3-to-6",
        )

    def analyze(self, graph: dict[str, Any], request: dict[str, Any]) -> dict[str, Any]:
        try:
            from graphframes import GraphFrame
        except ImportError as error:
            raise ProviderUnavailableError(
                "The REAL GraphFrames provider requires local pyspark and graphframes packages."
            ) from error

        algorithm = str(request.get("algorithm", "")).upper()
        if algorithm not in {
            "NEIGHBOURHOOD",
            "SHORTEST_PATH",
            "CONNECTED_COMPONENTS",
            "CENTRALITY",
            "MOTIF",
            "CIRCULAR_FLOW",
        }:
            raise ProviderUnsupportedError(f"GraphFrames does not expose the requested algorithm: {algorithm}")
        edges = _filtered_edges(graph, request)
        spark = self._spark_session()
        try:
            graph_frame = self._build_graph_frame(spark, GraphFrame, graph, edges)
            directed = bool(request.get("directed", True))
            effective = graph_frame if directed else graph_frame.as_undirected()
            nodes = {str(_value(node, "record_id")): node for node in graph.get("nodes", ())}
            edge_lookup = {str(_value(edge, "relationship_id")): edge for edge in edges}
            result_limit = self._bounded_int(request.get("result_limit", 10), 1, 20, "result_limit")
            if algorithm == "NEIGHBOURHOOD":
                return self._neighbourhood(effective, nodes, edge_lookup, request, result_limit)
            if algorithm == "SHORTEST_PATH":
                return self._shortest_path(effective, nodes, edge_lookup, request, result_limit)
            if algorithm == "CONNECTED_COMPONENTS":
                return self._components(effective, nodes, edge_lookup, result_limit)
            if algorithm == "CENTRALITY":
                return self._centrality(effective, nodes, edge_lookup, request, directed, result_limit)
            if algorithm == "MOTIF":
                return self._cycles(effective, nodes, edge_lookup, request, result_limit, "MOTIF_CANDIDATE", directed)
            return self._cycles(effective, nodes, edge_lookup, request, result_limit, "CIRCULAR_FLOW", directed)
        except ProviderUnsupportedError:
            raise
        except ValueError:
            raise
        except Exception as error:
            raise RuntimeError("The local GraphFrames operation failed after provider startup.") from error
        finally:
            spark.stop()

    def _spark_session(self) -> Any:
        if find_spec("pyspark") is None:
            raise ProviderUnavailableError("The REAL GraphFrames provider requires local pyspark.")
        from pyspark.sql import SparkSession

        return SparkSession.builder.master(self.master).appName(self.app_name).getOrCreate()

    @staticmethod
    def _build_graph_frame(spark: Any, graph_frame_type: Any, graph: dict[str, Any], edges: tuple[Any, ...]) -> Any:
        from pyspark.sql.types import BooleanType, StringType, StructField, StructType

        vertex_schema = StructType(
            [
                StructField("id", StringType(), False),
                StructField("record_type", StringType(), True),
                StructField("label", StringType(), True),
                StructField("safe_summary", StringType(), True),
                StructField("record_subtype", StringType(), True),
                StructField("source_system_id", StringType(), True),
                StructField("provenance_ref", StringType(), True),
            ]
        )
        edge_schema = StructType(
            [
                StructField("src", StringType(), False),
                StructField("dst", StringType(), False),
                StructField("relationship_id", StringType(), False),
                StructField("relationship_family", StringType(), True),
                StructField("relationship_type", StringType(), True),
                StructField("directed", BooleanType(), True),
                StructField("provenance", StringType(), True),
                StructField("player_safe_summary", StringType(), True),
                StructField("event_time", StringType(), True),
            ]
        )
        vertex_rows = [
            (
                str(_value(node, "record_id")),
                str(_value(node, "record_type")),
                str(_value(node, "label")),
                str(_value(node, "safe_summary")),
                str(_value(node, "record_subtype")),
                str(_value(node, "source_system_id")),
                str(_value(node, "provenance_ref")),
            )
            for node in graph.get("nodes", ())
        ]
        edge_rows = [
            (
                str(_value(edge, "source_record_id")),
                str(_value(edge, "target_record_id")),
                str(_value(edge, "relationship_id")),
                str(_value(edge, "relationship_family")),
                str(_value(edge, "relationship_type")),
                bool(_value(edge, "directed")),
                str(_value(edge, "provenance")),
                str(_value(edge, "player_safe_summary")),
                str(_value(edge, "event_time")),
            )
            for edge in edges
        ]
        vertices = spark.createDataFrame(vertex_rows, vertex_schema)
        spark_edges = spark.createDataFrame(edge_rows, edge_schema)
        try:
            return graph_frame_type(vertices, spark_edges)
        except Exception as error:
            raise ProviderUnavailableError(
                "GraphFrames is installed but its Spark JVM package is not available locally."
            ) from error

    @staticmethod
    def _bounded_int(value: Any, minimum: int, maximum: int, label: str) -> int:
        try:
            integer = int(value)
        except (TypeError, ValueError) as error:
            raise ValueError(f"{label} must be an integer") from error
        if not minimum <= integer <= maximum:
            raise ValueError(f"{label} must be between {minimum} and {maximum}")
        return integer

    @staticmethod
    def _neighbourhood(graph_frame: Any, nodes: dict[str, Any], edge_lookup: dict[str, Any], request: dict[str, Any], result_limit: int) -> dict[str, Any]:
        from pyspark.sql import functions as F

        seed = str(request.get("seed_record_id") or "")
        if seed not in nodes:
            raise ValueError("seed_record_id must reference a visible node")
        max_hops = LocalGraphFramesProvider._bounded_int(request.get("max_hops", 1), 1, 3, "max_hops")
        distance = {seed: 0}
        frontier = {seed}
        pattern = graph_frame.find("(a)-[ab]->(b)")
        for hop in range(1, max_hops + 1):
            if not frontier:
                break
            rows = (
                pattern.filter(F.col("a.id").isin(sorted(frontier)))
                .select(F.col("b.id").alias("record_id"))
                .distinct()
                .collect()
            )
            next_frontier = {str(row["record_id"]) for row in rows} - set(distance)
            for identifier in next_frontier:
                distance[identifier] = hop
            frontier = next_frontier
        ordered_ids = sorted(distance, key=lambda identifier: (distance[identifier], identifier))
        selected_ids = ordered_ids[:result_limit]
        selected_set = set(selected_ids)
        selected_edges = tuple(
            edge for identifier, edge in edge_lookup.items()
            if str(_value(edge, "source_record_id")) in selected_set and str(_value(edge, "target_record_id")) in selected_set
        )
        return _payload(
            result_type="NEIGHBOURHOOD_FOUND" if len(selected_ids) > 1 else "NO_QUALIFYING_STRUCTURE",
            nodes=tuple(_node_payload(nodes[identifier]) for identifier in selected_ids),
            edges=tuple(_edge_payload(edge) for edge in selected_edges),
            supporting_relationship_ids=tuple(str(_value(edge, "relationship_id")) for edge in selected_edges),
            partial=len(ordered_ids) > len(selected_ids),
            omitted_result_count=max(0, len(ordered_ids) - len(selected_ids)),
            interpretation=f"The bounded neighbourhood contains {len(selected_ids)} visible node(s) from {seed} within {max_hops} hop(s).",
        )

    @staticmethod
    def _shortest_path(graph_frame: Any, nodes: dict[str, Any], edge_lookup: dict[str, Any], request: dict[str, Any], result_limit: int) -> dict[str, Any]:
        source = str(request.get("source_record_id") or "")
        target = str(request.get("target_record_id") or "")
        if source not in nodes or target not in nodes or source == target:
            raise ValueError("source_record_id and target_record_id must reference different visible nodes")
        max_path_length = LocalGraphFramesProvider._bounded_int(request.get("max_path_length", 4), 1, 6, "max_path_length")
        rows = graph_frame.bfs(
            fromExpr=f"id = '{source.replace(chr(39), chr(39) + chr(39))}'",
            toExpr=f"id = '{target.replace(chr(39), chr(39) + chr(39))}'",
            maxPathLength=max_path_length,
        ).collect()
        paths = []
        for row in rows:
            raw = _row_dict(row)
            node_values = []
            if "from" in raw:
                node_values.append(_nested_identifier(raw["from"]))
            for key in sorted((key for key in raw if re.fullmatch(r"v\d+", key)), key=lambda key: int(key[1:])):
                identifier = _nested_identifier(raw[key])
                if identifier and identifier != node_values[-1]:
                    node_values.append(identifier)
            if "to" in raw:
                identifier = _nested_identifier(raw["to"])
                if identifier and identifier != node_values[-1]:
                    node_values.append(identifier)
            relationship_ids = tuple(
                _nested_relationship_id(raw[key])
                for key in sorted((key for key in raw if re.fullmatch(r"e\d+", key)), key=lambda key: int(key[1:]))
                if _nested_relationship_id(raw[key])
            )
            if node_values and node_values[-1] == target and relationship_ids:
                paths.append((tuple(node_values), relationship_ids))
        paths.sort(key=lambda item: (len(item[1]), item[0], item[1]))
        selected = paths[:result_limit]
        selected_node_ids = sorted({identifier for path, _ in selected for identifier in path})
        selected_edge_ids = sorted({identifier for _, path_edges in selected for identifier in path_edges})
        return _payload(
            result_type="PATH_FOUND" if selected else "NO_QUALIFYING_STRUCTURE",
            nodes=tuple(_node_payload(nodes[identifier]) for identifier in selected_node_ids),
            edges=tuple(_edge_payload(edge_lookup[identifier]) for identifier in selected_edge_ids),
            paths=tuple({"record_ids": list(path), "relationship_ids": list(relationship_ids), "length": len(relationship_ids)} for path, relationship_ids in selected),
            supporting_relationship_ids=tuple(selected_edge_ids),
            partial=len(paths) > len(selected),
            omitted_result_count=max(0, len(paths) - len(selected)),
            interpretation="A shortest path is a route under these direction, family, time and length constraints; it is not a causal explanation.",
        )

    @staticmethod
    def _components(graph_frame: Any, nodes: dict[str, Any], edge_lookup: dict[str, Any], result_limit: int) -> dict[str, Any]:
        try:
            rows = graph_frame.connectedComponents(use_local_checkpoints=True).select("id", "component").collect()
        except TypeError:
            rows = graph_frame.connectedComponents().select("id", "component").collect()
        grouped: dict[str, list[str]] = defaultdict(list)
        for row in rows:
            grouped[str(row["component"])].append(str(row["id"]))
        ordered = sorted((tuple(sorted(members)) for members in grouped.values()), key=lambda member: (-len(member), member))
        selected = ordered[:result_limit]
        selected_set = {identifier for component in selected for identifier in component}
        selected_edges = tuple(
            edge for edge in edge_lookup.values()
            if str(_value(edge, "source_record_id")) in selected_set and str(_value(edge, "target_record_id")) in selected_set
        )
        component_payload = tuple(
            {
                "component_id": _stable_component_id(component),
                "record_ids": list(component),
                "node_count": len(component),
                "edge_count": sum(1 for edge in selected_edges if str(_value(edge, "source_record_id")) in component and str(_value(edge, "target_record_id")) in component),
                "relationship_ids": sorted(
                    str(_value(edge, "relationship_id"))
                    for edge in selected_edges
                    if str(_value(edge, "source_record_id")) in component and str(_value(edge, "target_record_id")) in component
                ),
            }
            for component in selected
        )
        return _payload(
            result_type="COMPONENT" if selected else "NO_QUALIFYING_STRUCTURE",
            nodes=tuple(_node_payload(nodes[identifier]) for identifier in sorted(selected_set)),
            edges=tuple(_edge_payload(edge) for edge in selected_edges),
            components=component_payload,
            supporting_relationship_ids=tuple(str(_value(edge, "relationship_id")) for edge in selected_edges),
            partial=len(ordered) > len(selected),
            omitted_result_count=max(0, len(ordered) - len(selected)),
            interpretation="A connected component is structural grouping. It does not establish common control, identity or wrongdoing.",
        )

    @staticmethod
    def _centrality(graph_frame: Any, nodes: dict[str, Any], edge_lookup: dict[str, Any], request: dict[str, Any], directed: bool, result_limit: int) -> dict[str, Any]:
        from pyspark.sql import functions as F

        metric = str(request.get("centrality_metric", "degree")).lower()
        if metric == "betweenness":
            raise ProviderUnsupportedError("The local GraphFrames provider does not expose betweenness centrality.")
        if metric not in {"degree", "pagerank"}:
            raise ValueError("centrality_metric must be degree, pagerank or betweenness")
        if metric == "degree":
            frame = graph_frame.outDegrees() if directed else graph_frame.degrees()
            rows = frame.select("id", F.col("degree").cast("double").alias("score")).collect()
        else:
            result = graph_frame.pageRank(resetProbability=0.15, maxIter=24)
            rows = result.vertices.select("id", F.col("pagerank").cast("double").alias("score")).collect()
        supporting: dict[str, list[str]] = defaultdict(list)
        for edge in edge_lookup.values():
            supporting[str(_value(edge, "source_record_id"))].append(str(_value(edge, "relationship_id")))
            supporting[str(_value(edge, "target_record_id"))].append(str(_value(edge, "relationship_id")))
        ranked = sorted(
            (
                (str(row["id"]), float(row["score"]))
                for row in rows
                if supporting[str(row["id"])]
            ),
            key=lambda item: (-item[1], item[0]),
        )
        selected = ranked[:result_limit]
        leads = tuple(
            {
                "rank": index,
                "record_id": identifier,
                "metric": metric,
                "score": round(score, 6),
                "supporting_relationship_ids": sorted(set(supporting[identifier])),
            }
            for index, (identifier, score) in enumerate(selected, start=1)
        )
        selected_edge_ids = sorted({edge_id for lead in leads for edge_id in lead["supporting_relationship_ids"]})
        return _payload(
            result_type="RANKED_LEAD" if leads else "NO_QUALIFYING_STRUCTURE",
            nodes=tuple(_node_payload(nodes[identifier]) for identifier, _ in selected),
            edges=tuple(_edge_payload(edge_lookup[identifier]) for identifier in selected_edge_ids),
            ranked_leads=leads,
            supporting_relationship_ids=tuple(selected_edge_ids),
            partial=len(ranked) > len(selected),
            omitted_result_count=max(0, len(ranked) - len(selected)),
            interpretation=f"{metric} ranks structural position in this bounded graph. A high rank can identify a bank, platform or auditor; it is not a conviction.",
        )

    @staticmethod
    def _cycles(
        graph_frame: Any,
        nodes: dict[str, Any],
        edge_lookup: dict[str, Any],
        request: dict[str, Any],
        result_limit: int,
        result_type: str,
        directed: bool,
    ) -> dict[str, Any]:
        from pyspark.sql import functions as F

        max_path_length = LocalGraphFramesProvider._bounded_int(request.get("max_path_length", 4), 1, 6, "max_path_length")
        if max_path_length < 3:
            raise ValueError("max_path_length must be at least 3 for motif analysis")
        cycles: dict[tuple[str, ...], tuple[tuple[str, ...], tuple[str, ...]]] = {}
        for cycle_length in range(3, max_path_length + 1):
            node_aliases = tuple(f"a{index}" for index in range(cycle_length))
            edge_aliases = tuple(f"e{index}" for index in range(cycle_length))
            pattern = "; ".join(
                f"({node_aliases[index]})-[{edge_aliases[index]}]->({node_aliases[(index + 1) % cycle_length]})"
                for index in range(cycle_length)
            )
            distinct_conditions = [
                F.col(f"{node_aliases[left]}.id") != F.col(f"{node_aliases[right]}.id")
                for left in range(cycle_length)
                for right in range(left + 1, cycle_length)
            ]
            distinct = distinct_conditions[0]
            for condition in distinct_conditions[1:]:
                distinct = distinct & condition
            for row in graph_frame.find(pattern).filter(distinct).collect():
                raw = _row_dict(row)
                record_ids = tuple(_nested_identifier(raw[alias]) for alias in node_aliases)
                relationship_ids = tuple(_nested_relationship_id(raw[alias]) for alias in edge_aliases)
                rotations = [
                    (record_ids[index:] + record_ids[:index], relationship_ids[index:] + relationship_ids[:index])
                    for index in range(cycle_length)
                ]
                if not directed:
                    reverse_nodes = tuple(reversed(record_ids))
                    reverse_edges = tuple(reversed(relationship_ids))
                    rotations.extend(
                        (reverse_nodes[index:] + reverse_nodes[:index], reverse_edges[index:] + reverse_edges[:index])
                        for index in range(cycle_length)
                    )
                key = min(rotations, key=lambda item: (item[0], item[1]))
                cycles[key[0]] = key
        ordered = sorted(cycles.values(), key=lambda item: (len(item[0]), item[0], item[1]))
        selected = ordered[:result_limit]
        selected_nodes = sorted({identifier for record_ids, _ in selected for identifier in record_ids})
        selected_edges = sorted({identifier for _, relationship_ids in selected for identifier in relationship_ids})
        motifs = []
        for record_ids, relationship_ids in selected:
            event_times = [str(_value(edge_lookup[identifier], "event_time")) for identifier in relationship_ids]
            present_times = [event_time for event_time in event_times if event_time]
            time_span = None
            if len(present_times) >= 2:
                time_span = present_times[-1] + " to " + present_times[0] if present_times[-1] != present_times[0] else present_times[0]
            elif present_times:
                time_span = present_times[0]
            motifs.append(
                {
                    "motif_type": "DIRECTED_CYCLE" if directed else "CYCLE",
                    "record_ids": list(record_ids),
                    "relationship_ids": list(relationship_ids),
                    "length": len(relationship_ids),
                    "event_times": event_times,
                    "time_span": time_span,
                    "chronology_observed": bool(present_times) and present_times == sorted(present_times),
                }
            )
        return _payload(
            result_type=result_type if motifs else "NO_QUALIFYING_STRUCTURE",
            nodes=tuple(_node_payload(nodes[identifier]) for identifier in selected_nodes),
            edges=tuple(_edge_payload(edge_lookup[identifier]) for identifier in selected_edges),
            motifs=tuple(motifs),
            supporting_relationship_ids=tuple(selected_edges),
            partial=len(ordered) > len(selected),
            omitted_result_count=max(0, len(ordered) - len(selected)),
            interpretation="A cycle or motif is a structure worth inspecting. It is not, by itself, proof that every participant shares control or intent.",
        )
