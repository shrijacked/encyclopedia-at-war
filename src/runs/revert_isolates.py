"""Prove the undo graph, then count editors with no undo line.

Does not write the edge CSV and does not save the editor map.
An isolate total is written only when the rebuilt graph is the CSV graph.
"""

from __future__ import annotations

import json
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parents[2]
CSV = ROOT / "data/derived/rq1_v2/rq1_v2_revert_edges.csv"
COMPONENTS = ROOT / "data/derived/rq1_v2/network_components_2026-11-19.json"
OUT = ROOT / "data/derived/rq1_v2/revert_isolates_2026-11-19.json"
EXPECTED = (585, 687, 740, 1646)


def judge_revert_graph(
    undirected_nodes: int,
    undirected_edges: int,
    directed_edges: int,
    editors: int,
    degree_zero: int,
    edges_match: bool,
) -> dict:
    """Isolates stay null unless every check matches the picture."""
    counts_match = (undirected_nodes, undirected_edges, directed_edges, editors) == EXPECTED
    same = counts_match and edges_match
    return {
        "same_graph_as_csv": same,
        "isolates": degree_zero if same else None,
        "undirected_nodes": undirected_nodes,
        "undirected_edges": undirected_edges,
        "directed_edges": directed_edges,
        "editors": editors,
        "degree_zero_seen": degree_zero,
    }


def _csv_edges() -> set[frozenset]:
    import pandas as pd

    frame = pd.read_csv(CSV)
    return {frozenset((str(row.source), str(row.target))) for row in frame.itertuples(index=False)}


def prove_revert_graph() -> dict:
    from src.config import EVENT_END_TS, EVENT_START_TS, RAW
    from src.networks import build_en_revert_network
    from src.preprocess import EditorMap
    from src.runs.rq1_rebuild import _core_titles, _load_core_metadata

    map_path = EditorMap().path
    before = map_path.stat().st_mtime if map_path.exists() else None
    bundles = _load_core_metadata()
    tags_by_title = {}
    for title in _core_titles():
        path = RAW / f"tags__en__{title.replace('/', '_')}.json"
        if path.exists():
            tags_by_title[title] = json.loads(path.read_text())
    editor_map = EditorMap()
    revert = build_en_revert_network(
        bundles,
        editor_map,
        edge_csv=None,
        tags_by_title=tags_by_title,
        edge_window=(EVENT_START_TS, EVENT_END_TS),
    )
    after = map_path.stat().st_mtime if map_path.exists() else None
    if before != after:
        raise SystemExit("The editor map was saved. That is not allowed.")
    graph = revert["graph"]
    undirected = nx.Graph(graph)
    undirected.remove_nodes_from(list(nx.isolates(undirected)))
    built_edges = {frozenset(edge) for edge in undirected.edges()}
    degree_zero = sum(1 for _, degree in graph.degree() if degree == 0)
    judged = judge_revert_graph(
        undirected.number_of_nodes(),
        undirected.number_of_edges(),
        graph.number_of_edges(),
        revert["stats"]["nodes"],
        degree_zero,
        built_edges == _csv_edges(),
    )
    payload = {
        "what_this_is": (
            "Undo-graph proof. Isolates are editors on this graph with no undo line. "
            "The total is null when the rebuild is not the CSV picture. "
            "user_verified is false. The editor map was not saved."
        ),
        "user_verified": False,
        **judged,
    }
    if judged["same_graph_as_csv"]:
        payload["density_including_isolates"] = revert["stats"]["density"]
        payload["mean_degree_including_isolates"] = revert["stats"]["mean_degree"]
    else:
        payload["density_including_isolates"] = None
        payload["mean_degree_including_isolates"] = None
        payload["note"] = "The rebuild did not match 585, 687, 740, and 1646, so no isolate total is printed."
    reply = json.loads(COMPONENTS.read_text())["reply_csv"]
    outside = reply.get("commenters_with_no_reply_line")
    if outside is None:
        payload["reply_whole_set"] = None
    else:
        nodes = reply["nodes"] + outside
        edges = reply["edges"]
        payload["reply_whole_set"] = {
            "nodes": nodes,
            "edges": edges,
            "no_reply_line": outside,
            "density": (2 * edges / (nodes * (nodes - 1))) if nodes > 1 else None,
            "mean_degree": (2 * edges / nodes) if nodes else None,
        }
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    return payload


if __name__ == "__main__":
    print(json.dumps({k: prove_revert_graph()[k] for k in (
        "same_graph_as_csv", "isolates", "undirected_nodes", "undirected_edges", "directed_edges", "editors"
    )}, indent=2))
