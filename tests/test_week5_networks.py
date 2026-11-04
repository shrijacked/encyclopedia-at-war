"""Week 5 arena networks: slices, co-edit ties, bots, and the long-lived seeds."""

import json
from pathlib import Path

from src.networks import build_en_revert_network, week5_report
from src.preprocess import EditorMap
from src.runs.week5 import render_note, write_week5


def _bundles():
    return [
        {
            "edition": "en",
            "title": "Dassault Rafale",
            "revisions": [
                {"timestamp": "2025-05-07T00:00:00Z", "user": "RafaleOnly", "sha1": "r1"},
            ],
        },
        {
            "edition": "en",
            "title": "2025 India–Pakistan conflict",
            "revisions": [
                {"timestamp": "2025-04-22T00:00:00Z", "user": "Ada", "sha1": "a"},
                {"timestamp": "2025-04-23T00:00:00Z", "user": "Bea", "sha1": "b"},
                {"timestamp": "2025-04-24T00:00:00Z", "user": "Ada", "sha1": "a"},
                {"timestamp": "2025-05-08T00:00:00Z", "user": "Cy", "sha1": "c"},
                {"timestamp": "2025-05-12T00:00:00Z", "user": "ConflictBot", "sha1": "d"},
                {"timestamp": "2025-07-01T00:00:00Z", "user": "Late", "sha1": "e"},
            ],
        },
        {
            "edition": "en",
            "title": "2025 Pahalgam attack",
            "revisions": [
                {"timestamp": "2025-05-06T00:00:00Z", "user": "Ada", "sha1": "p"},
            ],
        },
    ]


def test_week5_drops_bots_rafale_and_july():
    report = week5_report(_bundles(), EditorMap(path=Path("/tmp/eaw-week5-map-absent.json")))
    ids = set(report["graphs"]["revert"].nodes) | set(report["graphs"]["coedit"].nodes)
    assert ids
    assert all(n.startswith("Editor_") for n in ids)
    # RafaleOnly, ConflictBot, and the July editor never become nodes.
    assert report["revert"]["nodes"] == 3
    assert "Dassault Rafale" not in report["articles"]
    assert report["articles"] == ["2025 India–Pakistan conflict", "2025 Pahalgam attack"]


def test_slices_and_cumulative_growth():
    report = week5_report(_bundles(), EditorMap(path=Path("/tmp/eaw-week5-map-absent-2.json")))
    buildup = report["phases"]["buildup"]["coedit"]
    war = report["phases"]["war"]["coedit"]
    after = report["phases"]["after_ceasefire"]["coedit"]
    assert buildup["nodes"] == 2  # Ada, Bea. May 6 Pahalgam is still buildup.
    assert war["nodes"] == 1  # Cy
    assert after["nodes"] == 0  # only the bot
    growth_nodes = [report["growth"][name]["revert"]["nodes"] for name, _, _ in (
        ("buildup", None, None),
    )]
    # cumulative editors never shrink
    seq = [report["growth"][name]["coedit"]["nodes"] for name in ("buildup", "war", "after_ceasefire")]
    assert seq == sorted(seq)
    assert seq[-1] == 3
    assert growth_nodes[0] == 2


def test_coedit_is_shared_article_and_revert_is_identity():
    report = week5_report(_bundles(), EditorMap(path=Path("/tmp/eaw-week5-map-absent-3.json")))
    co = report["graphs"]["coedit"]
    # Ada, Bea, and Cy all edited the conflict article, so the full window is a triangle.
    assert co.number_of_edges() == 3
    weights = {co.edges[a, b]["weight"] for a, b in co.edges}
    signs = {co.edges[a, b]["sign"] for a, b in co.edges}
    assert weights == {1}
    assert signs == {1}
    rev = report["graphs"]["revert"]
    assert rev.number_of_edges() == 1
    src, dst = next(iter(rev.edges))
    assert rev.edges[src, dst]["sign"] == -1


def test_revert_that_undoes_two_editors_produces_two_ties(tmp_path):
    """A restore of an earlier version undoes every editor in between, not only the last one."""
    bundle = {
        "edition": "en",
        "title": "2025 India–Pakistan conflict",
        "revisions": [
            {"revid": 1, "timestamp": "2025-05-01T00:00:00Z", "user": "Ada", "sha1": "a"},
            {"revid": 2, "timestamp": "2025-05-01T01:00:00Z", "user": "Bea", "sha1": "b"},
            {"revid": 3, "timestamp": "2025-05-01T02:00:00Z", "user": "Cy", "sha1": "c"},
            {"revid": 4, "timestamp": "2025-05-01T03:00:00Z", "user": "Ada", "sha1": "a"},
        ],
    }
    report = build_en_revert_network([bundle], EditorMap(path=tmp_path / "map.json"))
    assert report["stats"]["signed_revert_edges"] == 2
    assert report["stats"]["sha1_reverts"] == 2
    assert report["stats"]["sha1_reverting_edits"] == 1


def test_baseline_ids_do_not_reuse_the_war_prefix(tmp_path):
    from src.runs.baseline_article import relabel_baseline_csv

    path = tmp_path / "edges.csv"
    path.write_text("source,target\nEditor_001,Editor_002\n")
    relabel_baseline_csv(path)
    text = path.read_text()
    assert "Editor_" not in text
    assert "Baseline_001,Baseline_002" in text


def test_picture_box_does_not_stretch_a_wide_figure():
    from proposal.build_progress_deck import fit_box

    width, height = fit_box(1108, 455, 3130, 1000)
    assert width <= 1108 and height <= 455
    assert abs((width / height) - (3130 / 1000)) < 0.02


def test_comparison_rates_come_from_the_pope_file():
    from src.runs.rq1_rebuild import baseline_comparison

    missing = baseline_comparison(1000, 70, None)
    assert missing["status"] == "TODO_NETWORK"
    built = baseline_comparison(9610, 740, {
        "revisions_in_window": 1242,
        "revert": {"signed_revert_edges": 73},
    })
    assert built["status"] == "BUILT"
    assert built["pope_revert_ties_per_1000_edits"] == 58.8
    assert built["war_revert_ties_per_1000_edits"] == 77.0


def test_tag_detector_is_the_graph_when_tags_are_passed(tmp_path):
    """A partial revert has a new hash. The tag, not the hash, credits both editors."""
    bundle = {
        "edition": "en",
        "title": "2025 India–Pakistan conflict",
        "revisions": [
            {"revid": 1, "timestamp": "2025-05-01T00:00:00Z", "user": "Ada", "sha1": "a"},
            {"revid": 2, "timestamp": "2025-05-01T01:00:00Z", "user": "Bea", "sha1": "b"},
            {"revid": 3, "timestamp": "2025-05-01T02:00:00Z", "user": "Cy", "sha1": "c"},
            {"revid": 4, "timestamp": "2025-05-01T03:00:00Z", "user": "Dee", "sha1": "d"},
        ],
    }
    tags = {
        "2025 India–Pakistan conflict": {
            2: ["mw-reverted"],
            3: ["mw-reverted"],
            4: ["mw-undo"],
        }
    }
    report = build_en_revert_network(
        [bundle], EditorMap(path=tmp_path / "map.json"), tags_by_title=tags
    )
    assert report["stats"]["signed_revert_edges"] == 2
    assert report["stats"]["detector"] == "tag"
    assert report["stats"]["sha1_reverts"] == 0


def test_revert_builder_does_not_write_a_csv_unless_asked(tmp_path):
    target = tmp_path / "nope.csv"
    build_en_revert_network(_bundles()[1:2], EditorMap(path=tmp_path / "map.json"), edge_csv=None)
    assert not target.exists()
    asked = tmp_path / "edges.csv"
    build_en_revert_network(_bundles()[1:2], EditorMap(path=tmp_path / "map.json"), edge_csv=asked)
    assert asked.exists()


def test_note_points_every_headline_number_at_the_json(tmp_path):
    report = week5_report(_bundles(), EditorMap(path=tmp_path / "map.json"))
    report.pop("graphs")
    note = render_note(report)
    nodes = report["revert"]["nodes"]
    assert f"{nodes} (`week5_networks.json` → `revert.nodes`)" in note
    written = write_week5(report, tmp_path, tmp_path)
    payload = json.loads((tmp_path / "week5_networks.json").read_text())
    assert "graphs" not in payload
    assert payload["revert"]["nodes"] == nodes
    for name in (
        "week5_revert_degree.png",
        "week5_coedit_degree.png",
        "week5_growth.png",
        "week5_components.png",
    ):
        assert (tmp_path / name).exists()
    assert written["note"].endswith("week5_note.md")
