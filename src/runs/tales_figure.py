"""One figure for Tales of Two Sides: who undid whom, and the cross-side test.

Numbers are read from the revert edge list and camp_test_v2.json.
Nodes are Editor_ ids. No usernames. No side colors: almost nobody has a label.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
EDGES = ROOT / "data/derived/rq1_v2/rq1_v2_revert_edges.csv"
CAMP = ROOT / "data/derived/rq1_v2/camp_test_v2.json"
OUT = ROOT / "figures/tales/revert_ties.png"
NOTE = ROOT / "figures/tales/revert_ties.md"


def colored_by_country(path: Path = ROOT / "figures/tales/revert_ties_by_country.png") -> Path:
    """Color only editors with a public country sign. Do not write usernames."""
    import sys
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from src.runs.camp_test_v2 import _graph, labels_from_file

    graph = _graph()
    stored = labels_from_file()
    broad = stored[1] if stored else {}
    unknown = [n for n in graph.nodes if broad.get(n) not in ("india", "pakistan")]
    india = [n for n in graph.nodes if broad.get(n) == "india"]
    pakistan = [n for n in graph.nodes if broad.get(n) == "pakistan"]
    pos = nx.spring_layout(graph, seed=7, k=0.15)
    fig, ax = plt.subplots(figsize=(7.2, 5.4))
    nx.draw_networkx_edges(graph, pos, ax=ax, alpha=0.18, width=0.35, edge_color="#8A847A")
    nx.draw_networkx_nodes(graph, pos, nodelist=unknown, ax=ax, node_size=9, node_color="#C8C2B6", linewidths=0)
    nx.draw_networkx_nodes(graph, pos, nodelist=india, ax=ax, node_size=28, node_color="#1B3A5F", linewidths=0)
    nx.draw_networkx_nodes(graph, pos, nodelist=pakistan, ax=ax, node_size=80, node_color="#8E3B2E", linewidths=0.6, edgecolors="#1C1917")
    ax.set_axis_off()
    ax.set_title("Same people. Color means a public sign, not a home address.", fontsize=11)
    ax.scatter([], [], s=18, c="#C8C2B6", label=f"No country sign ({len(unknown)})")
    ax.scatter([], [], s=28, c="#1B3A5F", label=f"Sign points to India ({len(india)})")
    ax.scatter([], [], s=40, c="#8E3B2E", label=f"Sign points to Pakistan ({len(pakistan)})")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.08), ncol=1, fontsize=8)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    edges = pd.read_csv(EDGES)
    graph = nx.Graph()
    for row in edges.itertuples(index=False):
        graph.add_edge(row.source, row.target)
    camp = json.loads(CAMP.read_text())
    broad = camp["broad_cross_wiki"]
    test = broad["between_group_test"]
    power = broad["power_at_real_coverage"]["detection_rate"]
    labels = broad["label_counts"]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(14.4, 4.6))

    ax = axes[0]
    pos = nx.spring_layout(graph, seed=7, k=0.15)
    nx.draw_networkx_edges(graph, pos, ax=ax, alpha=0.25, width=0.4, edge_color="#1B3A5F")
    nx.draw_networkx_nodes(graph, pos, ax=ax, node_size=8, node_color="#1B3A5F", linewidths=0)
    ax.set_axis_off()
    ax.set_title(
        f"Who undid whom\n{graph.number_of_nodes()} editors, {graph.number_of_edges()} revert ties"
    )

    ax = axes[1]
    observed = test["observed"]
    expected = test["expected_under_null"]
    ax.bar(
        ["Observed\ncross-side share", "Expected if\nlabels were random"],
        [observed, expected],
        color=["#1B3A5F", "#C4C4C4"],
    )
    ax.set_ylim(0, 1)
    ax.set_ylabel("Share of labelled revert ties")
    ax.set_title("Cross-side ties\nInconclusive")
    ax.text(
        0.5,
        0.82,
        (
            f"{test['n_labeled_pairs']} labelled pairs\n"
            f"{labels.get('india', 0)} India labels, {labels.get('pakistan', 0)} Pakistan label\n"
            f"p = {test['pvalue']}\npower = {power}"
        ),
        transform=ax.transAxes,
        ha="center",
        va="top",
        fontsize=9,
    )

    ax = axes[2]
    talk_path = ROOT / "data/derived/rq1_v2/talk_reply_edges.csv"
    talk = nx.Graph()
    if talk_path.exists():
        talk_edges = pd.read_csv(talk_path)
        for row in talk_edges.itertuples(index=False):
            talk.add_edge(row.source, row.target)
    if talk.number_of_edges():
        talk_pos = nx.spring_layout(talk, seed=7, k=0.12)
        nx.draw_networkx_edges(talk, talk_pos, ax=ax, alpha=0.15, width=0.3, edge_color="#8E3B2E")
        nx.draw_networkx_nodes(talk, talk_pos, ax=ax, node_size=6, node_color="#8E3B2E", linewidths=0)
    ax.set_axis_off()
    ax.set_title(
        f"Who replied to whom\n{talk.number_of_nodes()} editors, {talk.number_of_edges()} replies"
    )
    fig.suptitle("Tales of Two Sides — English revert network, 22 Apr–30 Jun 2025", fontsize=12)
    fig.tight_layout()
    fig.savefig(OUT, dpi=140)
    plt.close(fig)

    NOTE.write_text(
        "\n".join(
            [
                "# Revert ties",
                "",
                "Social network for the English event-window core.",
                "A node is an editor. An edge means one editor undid the other's edit.",
                "Editors are not colored by side. A public side label exists for too few of them.",
                "",
                f"- Editors with a revert tie: {graph.number_of_nodes()} (`rq1_v2_revert_edges.csv`).",
                f"- Revert ties: {graph.number_of_edges()} (same file, undirected).",
                f"- Talk replies: {talk.number_of_nodes()} editors, {talk.number_of_edges()} lines (`talk_reply_edges.csv`).",
                f"- Labelled revert pairs: {test['n_labeled_pairs']} (`camp_test_v2.json` → `broad_cross_wiki.between_group_test`).",
                f"- Observed cross-side share: {observed}. Expected under a label shuffle: {expected}. p = {test['pvalue']}.",
                f"- Power at this coverage: {power}.",
                "- Verdict: inconclusive. This picture does not show camps and does not show that camps are absent.",
                "",
                f"Figure: `{OUT.relative_to(ROOT)}`.",
                "",
            ]
        )
    )
    print(OUT)


if __name__ == "__main__":
    main()
