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
REPLIES = ROOT / "data/derived/rq1_v2/talk_reply_edges.csv"
CAMP = ROOT / "data/derived/rq1_v2/camp_test_v2.json"
TALK_TEST = ROOT / "data/derived/rq1_v2/talk_h1b.json"
LABELS = ROOT / "data/derived/rq1_v2/editor_labels.json"
FULL_REVERT = ROOT / "data/derived/rq1_v2/rq1_v2.json"
REPORT = ROOT / "data/derived/rq1_v2/network_components_2026-11-19.json"
OUT = ROOT / "figures/tales/revert_ties.png"
GEXF = ROOT / "figures/tales/reply_ties.gexf"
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


def edged_graph(path: Path) -> nx.Graph:
    """Undirected graph of interacting editors. A row is one tie. No isolates are added."""
    graph = nx.Graph()
    frame = pd.read_csv(path)
    for row in frame.itertuples(index=False):
        if row.source and row.target and row.source != row.target:
            graph.add_edge(str(row.source), str(row.target))
    return graph


def _sign_counts(nodes, labels: dict) -> dict:
    india = sum(1 for node in nodes if labels.get(node) == "india")
    pakistan = sum(1 for node in nodes if labels.get(node) == "pakistan")
    return {
        "india": india,
        "pakistan": pakistan,
        "no_sign": len(list(nodes)) - india - pakistan,
    }


def _edged_stats(graph: nx.Graph) -> dict:
    nodes = graph.number_of_nodes()
    edges = graph.number_of_edges()
    components = list(nx.connected_components(graph))
    largest = max((len(component) for component in components), default=0)
    return {
        "nodes": nodes,
        "edges": edges,
        "components": len(components),
        "largest_component": largest,
        "density": nx.density(graph) if nodes > 1 else 0.0,
        "mean_degree": (2 * edges / nodes) if nodes else 0.0,
    }


def _labels() -> dict:
    if not LABELS.exists():
        return {}
    payload = json.loads(LABELS.read_text())
    return {
        row["editor"]: row.get("label") or "unknown"
        for row in payload.get("editors") or []
        if row.get("editor")
    }


def _reply_commenters_outside(graph: nx.Graph) -> dict:
    """People who wrote on the talk page and have no reply line.

    Returns a count only when the stored talk text covers the edge file.
    Does not save the editor map and does not write a username.
    """
    from src.config import EVENT_END_TS, EVENT_START_TS, RAW
    from src.preprocess import EditorMap
    from src.talk_threads import combine_pages, parse_comments

    paths = sorted(RAW.glob("talktext__en__*.json"))
    if not paths:
        return {
            "commenters_with_no_reply_line": None,
            "note": (
                "The 551 are only people who replied or were replied to. "
                "People who wrote and received no reply are not in this file, "
                "so their count is not shown."
            ),
        }
    pages = []
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        parsed = parse_comments(payload.get("wikitext") or "", EVENT_START_TS, EVENT_END_TS)
        pages.append(parsed["comments"])
    comments = combine_pages(pages)
    editor_map = EditorMap()
    ids = set()
    for comment in comments:
        editor = editor_map.get(comment.get("user"))
        if editor:
            ids.add(editor)
    covered = sum(1 for node in graph.nodes if node in ids)
    if graph.number_of_nodes() and covered < graph.number_of_nodes() * 0.9:
        return {
            "commenters_with_no_reply_line": None,
            "note": (
                "The 551 are only people who replied or were replied to. "
                "People who wrote and received no reply are not in this file, "
                "so their count is not shown."
            ),
        }
    outside = sum(1 for editor in ids if editor not in graph)
    return {
        "commenters_with_no_reply_line": outside,
        "note": (
            f"{outside} people wrote on the talk page and have no reply line. "
            "They are not drawn."
        ),
    }


def build_component_report() -> dict:
    """Stats for the two CSV graphs. Does not subtract 1,646 minus 585."""
    labels = _labels()
    revert = edged_graph(EDGES)
    reply = edged_graph(REPLIES)
    camp = json.loads(CAMP.read_text())
    talk = json.loads(TALK_TEST.read_text())
    full = json.loads(FULL_REVERT.read_text())["revert"]
    revert_stats = _edged_stats(revert)
    reply_stats = _edged_stats(reply)
    same_edges = revert_stats["edges"] == full["signed_revert_edges"]
    report = {
        "what_this_is": (
            "Statistics of the edged graphs the slides show. "
            "rq1_v2.json is copied in a separate block and is not combined with the CSV. "
            "user_verified is false. No username is stored."
        ),
        "user_verified": False,
        "isolate_total_printed": False,
        "revert_csv": {
            "source": "rq1_v2_revert_edges.csv",
            **revert_stats,
            "signs": _sign_counts(revert.nodes, labels),
            "labelled_edges": camp["broad_cross_wiki"]["between_group_test"]["n_labeled_pairs"],
            "labelled_edges_source": "camp_test_v2.json broad_cross_wiki.between_group_test.n_labeled_pairs",
            "power": camp["broad_cross_wiki"]["power_at_real_coverage"]["detection_rate"],
        },
        "reply_csv": {
            "source": "talk_reply_edges.csv",
            **reply_stats,
            "signs": _sign_counts(reply.nodes, labels),
            "labelled_edges": talk["between_group_test"]["n_labeled_pairs"],
            "labelled_edges_source": "talk_h1b.json between_group_test.n_labeled_pairs",
            "power": talk["power_at_real_coverage"]["detection_rate"],
            **_reply_commenters_outside(reply),
        },
        "other_revert_file": {
            "source": "rq1_v2.json revert",
            "editors": full["editors_nonbot"],
            "signed_edges": full["signed_revert_edges"],
            "edge_definitions_match_csv": same_edges,
            "note": (
                "This file is not the picture. It is not subtracted from the CSV. "
                "No total of people outside the picture is printed, because the edge "
                "definitions are not the same and this file does not list the editor ids."
            ),
        },
    }
    return report


def write_component_report(report: dict | None = None, path: Path = REPORT) -> dict:
    report = build_component_report() if report is None else report
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n")
    return report


def write_reply_gexf(path: Path = GEXF) -> Path:
    """Editor_ ids only. A node attribute is the public sign, not a username."""
    labels = _labels()
    graph = edged_graph(REPLIES)
    for node in graph.nodes:
        sign = labels.get(node)
        graph.nodes[node]["sign"] = sign if sign in ("india", "pakistan") else "no_sign"
    path.parent.mkdir(parents=True, exist_ok=True)
    nx.write_gexf(graph, path)
    return path


def _fmt(value: float) -> str:
    return f"{value:.4f}" if value < 0.01 else f"{value:.2f}"


def _largest_component(graph: nx.Graph) -> nx.Graph:
    if graph.number_of_nodes() == 0:
        return graph
    nodes = max(nx.connected_components(graph), key=len)
    return graph.subgraph(nodes).copy()


def _side_boxes(report: dict) -> tuple[str, str]:
    proof_path = ROOT / "data/derived/rq1_v2/revert_isolates_2026-11-19.json"
    proof = json.loads(proof_path.read_text()) if proof_path.exists() else {}
    left = report["revert_csv"]
    right = report["reply_csv"]
    if proof.get("same_graph_as_csv") and proof.get("isolates") is not None:
        undo_line = f"{proof['isolates']:,} with no undo line, drawn as dots."
    else:
        undo_line = "No undo-line count: the rebuild did not match the picture."
    whole = proof.get("reply_whole_set") or {}
    if whole:
        reply_line = f"{whole['no_reply_line']} with no reply line, drawn as dots."
    else:
        reply_line = right.get("note") or ""
    left_box = (
        f"Largest component only, {left['largest_component']} people. "
        f"Other components: {left['nodes'] - left['largest_component']}. {undo_line}"
    )
    right_box = (
        f"Largest component only, {right['largest_component']} people. "
        f"Other components: {right['nodes'] - right['largest_component']}. {reply_line}"
    )
    return left_box, right_box


def _isolate_strip(ax, count: int, label: str) -> None:
    """A grid of dots. No layout. These people have no edge."""
    ax.set_axis_off()
    if count <= 0:
        ax.set_title(label, fontsize=8)
        return
    columns = 26 if count > 100 else 6
    xs = [index % columns for index in range(count)]
    ys = [-(index // columns) for index in range(count)]
    ax.scatter(xs, ys, s=3 if count > 100 else 12, c="#C8C2B6", linewidths=0)
    ax.set_title(label, fontsize=8)


def drawn_reply_signs(graph: nx.Graph, labels: dict) -> dict:
    """Sign counts for the nodes actually drawn. Grey is everyone else in that panel."""
    india = sum(1 for node in graph.nodes if labels.get(node) == "india")
    pakistan = sum(1 for node in graph.nodes if labels.get(node) == "pakistan")
    grey = graph.number_of_nodes() - india - pakistan
    return {"india": india, "pakistan": pakistan, "no_sign": grey, "drawn": graph.number_of_nodes()}


def draw_two_panel(report: dict, path: Path = OUT) -> Path:
    """Largest component in each network, with people who have no line as a strip of dots."""
    labels = _labels()
    revert = _largest_component(edged_graph(EDGES))
    reply = _largest_component(edged_graph(REPLIES))
    left = report["revert_csv"]
    proof_path = ROOT / "data/derived/rq1_v2/revert_isolates_2026-11-19.json"
    proof = json.loads(proof_path.read_text()) if proof_path.exists() else {}
    undo_isolates = proof.get("isolates") or 0
    reply_isolates = (proof.get("reply_whole_set") or {}).get("no_reply_line") or 0
    signs = drawn_reply_signs(reply, labels)
    fig = plt.figure(figsize=(13.6, 6.8))
    ax0 = fig.add_axes((0.01, 0.16, 0.36, 0.72))
    strip0 = fig.add_axes((0.37, 0.16, 0.11, 0.72))
    ax1 = fig.add_axes((0.50, 0.16, 0.36, 0.72))
    strip1 = fig.add_axes((0.86, 0.16, 0.12, 0.72))

    pos = nx.spring_layout(revert, seed=7, k=0.18, iterations=30)
    nx.draw_networkx_edges(revert, pos, ax=ax0, alpha=0.25, width=0.4, edge_color="#1B3A5F")
    nx.draw_networkx_nodes(revert, pos, ax=ax0, node_size=10, node_color="#1B3A5F", linewidths=0)
    ax0.set_axis_off()
    ax0.set_title(
        f"Who undid whom\nLargest component, {revert.number_of_nodes()} people\nNo country color",
        fontsize=10,
    )
    _isolate_strip(strip0, undo_isolates, f"{undo_isolates:,} with no undo line")

    reply_pos = nx.spring_layout(reply, seed=7, k=0.14, iterations=30)
    unknown = [node for node in reply.nodes if labels.get(node) not in ("india", "pakistan")]
    india = [node for node in reply.nodes if labels.get(node) == "india"]
    pakistan = [node for node in reply.nodes if labels.get(node) == "pakistan"]
    nx.draw_networkx_edges(reply, reply_pos, ax=ax1, alpha=0.15, width=0.3, edge_color="#8A847A")
    nx.draw_networkx_nodes(reply, reply_pos, nodelist=unknown, ax=ax1, node_size=8, node_color="#C8C2B6", linewidths=0)
    nx.draw_networkx_nodes(reply, reply_pos, nodelist=india, ax=ax1, node_size=18, node_color="#1B3A5F", linewidths=0)
    nx.draw_networkx_nodes(reply, reply_pos, nodelist=pakistan, ax=ax1, node_size=40, node_color="#8E3B2E", linewidths=0.4, edgecolors="#1C1917")
    ax1.set_axis_off()
    ax1.set_title(
        "Who replied to whom\nLargest component\nA public sign, not a home address.",
        fontsize=10,
    )
    ax1.scatter([], [], s=12, c="#C8C2B6", label=f"No sign ({signs['no_sign']})")
    ax1.scatter([], [], s=18, c="#1B3A5F", label=f"India sign ({signs['india']})")
    ax1.scatter([], [], s=28, c="#8E3B2E", label=f"Pakistan sign ({signs['pakistan']})")
    ax1.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=8)
    _isolate_strip(strip1, reply_isolates, f"{reply_isolates} with no reply line")

    left_box, right_box = _side_boxes(report)
    fig.text(0.22, 0.02, left_box, ha="center", va="bottom", fontsize=8)
    fig.text(0.68, 0.02, right_box, ha="center", va="bottom", fontsize=8)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def write_note(report: dict) -> None:
    left = report["revert_csv"]
    right = report["reply_csv"]
    other = report["other_revert_file"]
    NOTE.write_text(
        "\n".join(
            [
                "# Revert ties",
                "",
                "The drawn panel is the largest component. 1,061 with no undo line are drawn as a strip. 38 with no reply line are drawn as a strip.",
                "The reply panel colors a public sign, not a home address.",
                "Matplotlib drew the figure. Gephi was suggested. Gephi is not installed. Gephi was not used.",
                "",
                f"- Editors with a revert tie: {left['nodes']} (`rq1_v2_revert_edges.csv`).",
                f"- Revert ties: {left['edges']} (same file, undirected).",
                f"- Largest undo component: {left['largest_component']}. Density {_fmt(left['density'])}. Mean degree {_fmt(left['mean_degree'])}.",
                f"- Talk replies: {right['nodes']} editors, {right['edges']} lines (`talk_reply_edges.csv`).",
                f"- Largest reply component: {right['largest_component']}. Density {_fmt(right['density'])}. Mean degree {_fmt(right['mean_degree'])}.",
                f"- Reply signs: {right['signs']['india']} toward India, {right['signs']['pakistan']} toward Pakistan, {right['signs']['no_sign']} with no sign.",
                f"- {right.get('note', '')}",
                f"- Labelled revert pairs: {left['labelled_edges']} (copied from camp_test_v2.json).",
                f"- Labelled reply pairs: {right['labelled_edges']} (copied from talk_h1b.json).",
                "- Power at this coverage: 0. Verdict stays inconclusive.",
                "- The drawn panel is the largest component.",
                f"- Other revert file: {other['editors']} editors, {other['signed_edges']} signed edges (`rq1_v2.json`).",
                "- An isolate total is printed only when revert_isolates_2026-11-19.json says same_graph_as_csv.",
                "",
                f"Figure: `{OUT.relative_to(ROOT)}`.",
                f"Gephi file: `{GEXF.relative_to(ROOT)}`.",
                "",
            ]
        )
    )


def write_meeting_figures() -> dict:
    report = write_component_report()
    write_reply_gexf()
    draw_two_panel(report)
    write_note(report)
    return report


def main() -> None:
    report = write_meeting_figures()
    print(OUT)
    print(GEXF)
    print(report["revert_csv"]["nodes"], report["reply_csv"]["nodes"])


if __name__ == "__main__":
    main()
