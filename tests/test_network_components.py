"""The slide graphs stay 585/687 and 551/1547. The other revert file is not subtracted."""

import json

import networkx as nx

from src.runs.tales_figure import build_component_report, write_reply_gexf


def _values(obj):
    if isinstance(obj, dict):
        for value in obj.values():
            yield from _values(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from _values(value)
    else:
        yield obj


def _keys(obj):
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield key
            yield from _keys(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from _keys(value)


def test_csv_graphs_are_not_mixed_with_the_1646_file():
    report = build_component_report()
    assert report["revert_csv"]["nodes"] == 585
    assert report["revert_csv"]["edges"] == 687
    assert report["reply_csv"]["nodes"] == 551
    assert report["reply_csv"]["edges"] == 1547
    assert report["other_revert_file"]["editors"] == 1646
    assert report["other_revert_file"]["signed_edges"] == 740
    assert report["other_revert_file"]["edge_definitions_match_csv"] is False
    assert report["isolate_total_printed"] is False
    assert "isolates" not in set(_keys(report))
    assert 1646 - 585 not in set(_values(report))
    blob = json.dumps(report)
    assert "1646 - 585" not in blob
    assert "1061" not in blob


def test_isolates_only_when_the_graph_matches():
    from src.runs.revert_isolates import OUT, judge_revert_graph

    rejected = judge_revert_graph(585, 687, 740, 1646, 1061, edges_match=False)
    assert rejected["same_graph_as_csv"] is False
    assert rejected["isolates"] is None
    matched = judge_revert_graph(585, 687, 740, 1646, 1061, edges_match=True)
    assert matched["same_graph_as_csv"] is True
    assert matched["isolates"] == 1646 - 585
    other = judge_revert_graph(10, 10, 10, 10, 4, edges_match=True)
    assert other["isolates"] is None
    if OUT.exists():
        written = json.loads(OUT.read_text())
        assert "same_graph_as_csv" in written
        if written["same_graph_as_csv"]:
            assert written["isolates"] == written["editors"] - 585
        else:
            assert written["isolates"] is None


def test_reply_legend_counts_only_the_drawn_component():
    from src.runs.tales_figure import REPLIES, _labels, _largest_component, drawn_reply_signs, edged_graph

    drawn = _largest_component(edged_graph(REPLIES))
    signs = drawn_reply_signs(drawn, _labels())
    assert signs["drawn"] == 545
    assert signs["india"] == 40
    assert signs["pakistan"] == 2
    assert signs["no_sign"] == signs["drawn"] - signs["india"] - signs["pakistan"]
    assert signs["no_sign"] == 503


def test_reply_gexf_uses_editor_ids_only(tmp_path):
    path = write_reply_gexf(tmp_path / "reply.gexf")
    graph = nx.read_gexf(path)
    assert graph.number_of_nodes() == 551
    assert graph.number_of_edges() == 1547
    assert all(str(node).startswith("Editor_") for node in graph.nodes)
