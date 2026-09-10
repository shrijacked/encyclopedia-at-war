"""English revert network + descriptives (RQ1 mini-result)."""

from __future__ import annotations

from collections import Counter

import networkx as nx
import pandas as pd

from src.config import DERIVED, FIGURES
from src.preprocess import (
    EditorMap,
    is_revert_summary,
    looks_like_bot_name,
    sha1_identity_reverts,
)


def build_en_revert_network(bundles: list[dict], editor_map: EditorMap) -> dict:
    nodes_users = set()
    edges_raw = []
    summary_reverts = 0
    sha_reverts = 0

    for bundle in bundles:
        if bundle.get("edition") != "en" or bundle.get("missing"):
            continue
        revs = [r for r in bundle.get("revisions", []) if not looks_like_bot_name(r.get("user"))]
        for r in revs:
            if r.get("user"):
                nodes_users.add(r["user"])
            if is_revert_summary(r.get("comment")):
                summary_reverts += 1
        sha_edges = sha1_identity_reverts(revs)
        sha_reverts += len(sha_edges)
        for e in sha_edges:
            if e.get("reverter") and e.get("reverted") and e["reverter"] != e["reverted"]:
                if looks_like_bot_name(e["reverter"]) or looks_like_bot_name(e["reverted"]):
                    continue
                edges_raw.append(e)

    G = nx.DiGraph()
    counts: Counter = Counter()
    for e in edges_raw:
        a = editor_map.get(e["reverter"])
        b = editor_map.get(e["reverted"])
        counts[(a, b)] += 1
    for (a, b), w in counts.items():
        G.add_edge(a, b, weight=w, sign=-1)

    for u in nodes_users:
        G.add_node(editor_map.get(u))

    n_nodes = G.number_of_nodes()
    n_edges = G.number_of_edges()
    degrees = [d for _, d in G.degree()]
    weakly = nx.number_weakly_connected_components(G) if n_nodes else 0
    density = nx.density(G) if n_nodes else 0

    betweenness = {}
    if n_nodes and n_edges:
        betweenness = nx.betweenness_centrality(G)
    top_brokers = sorted(betweenness.items(), key=lambda x: x[1], reverse=True)[:8]

    edge_rows = [
        {"source": a, "target": b, "weight": w, "sign": -1}
        for (a, b), w in counts.items()
    ]
    pd.DataFrame(edge_rows).to_csv(DERIVED / "pilot_en_revert_edges.csv", index=False)

    stats = {
        "editors_nonbot": len(nodes_users),
        "nodes": n_nodes,
        "signed_revert_edges": n_edges,
        "sha1_reverts": sha_reverts,
        "summary_reverts": summary_reverts,
        "weakly_connected_components": weakly,
        "density": density,
        "mean_degree": (sum(degrees) / len(degrees)) if degrees else 0,
        "max_degree": max(degrees) if degrees else 0,
        "top_betweenness": [{"editor": e, "betweenness": b} for e, b in top_brokers],
    }
    return {"graph": G, "stats": stats}


def save_degree_figure(G: nx.DiGraph, path=None) -> str:
    import matplotlib.pyplot as plt

    path = path or (FIGURES / "pilot_en_degree_hist.png")
    degrees = [d for _, d in G.degree()]
    fig, ax = plt.subplots(figsize=(6, 4))
    if degrees:
        ax.hist(degrees, bins=min(20, max(degrees) + 1), color="#1B3A5F", edgecolor="white")
    ax.set_xlabel("Degree (revert network)")
    ax.set_ylabel("Editors")
    ax.set_title("Pilot English revert network — degree histogram")
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return str(path)
