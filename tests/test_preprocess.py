from src.preprocess import (
    EditorMap,
    detector_agreement,
    is_revert_summary,
    looks_like_bot_name,
    sha1_identity_reverts,
    sha1_identity_reverts_multi,
    summary_is_content_revert,
    tag_based_reverts,
)


def test_multi_revert_credits_every_reverted_editor():
    """Audit L4: a revert undoing two editors must produce two edges, not one."""
    revs = [
        {"revid": 1, "sha1": "aaa", "user": "A", "timestamp": "2025-05-07T00:00:00Z"},
        {"revid": 2, "sha1": "bbb", "user": "B", "timestamp": "2025-05-07T01:00:00Z"},
        {"revid": 3, "sha1": "ccc", "user": "C", "timestamp": "2025-05-07T02:00:00Z"},
        {"revid": 4, "sha1": "aaa", "user": "D", "timestamp": "2025-05-07T03:00:00Z"},
    ]
    old = sha1_identity_reverts(revs)
    multi = sha1_identity_reverts_multi(revs)
    assert len(old) == 1  # old design credited only C
    reverted = {e["reverted"] for e in multi}
    assert reverted == {"B", "C"}  # multi credits both undone editors


def test_tag_based_detector_uses_platform_tags():
    revs = [
        {"revid": 1, "user": "A", "timestamp": "2025-05-07T00:00:00Z"},
        {"revid": 2, "user": "B", "timestamp": "2025-05-07T01:00:00Z"},
        {"revid": 3, "user": "C", "timestamp": "2025-05-07T02:00:00Z"},
    ]
    tags = {1: [], 2: ["mw-reverted"], 3: ["mw-manual-revert"]}
    edges = tag_based_reverts(revs, tags)
    assert len(edges) == 1
    assert edges[0]["reverter"] == "C" and edges[0]["reverted"] == "B"


def test_detector_agreement_reports_overlap():
    revs = [
        {"revid": 1, "sha1": "aaa", "user": "A", "timestamp": "t1"},
        {"revid": 2, "sha1": "bbb", "user": "B", "timestamp": "t2"},
        {"revid": 3, "sha1": "aaa", "user": "C", "timestamp": "t3"},
    ]
    tags = {1: [], 2: ["mw-reverted"], 3: ["mw-undo"]}
    out = detector_agreement(revs, tags)
    assert out["in_both"] == 1


def test_bot_name_suffix():
    assert looks_like_bot_name("CitationBot") is True
    assert looks_like_bot_name("ClueBot NG") is True
    assert looks_like_bot_name("HumanEditor") is False


def test_revert_summary_regex():
    assert is_revert_summary("Reverted edit by X") is True
    assert is_revert_summary("undid revision 12") is True
    assert is_revert_summary("rv vandalism") is True
    assert is_revert_summary("added a citation") is False
    assert is_revert_summary("[[Help:Reverting|Reverting]] unexplained content removal") is True


def test_page_move_and_protection_are_not_content_reverts():
    assert summary_is_content_revert("Reverting disruptive edits.") is True
    assert summary_is_content_revert(
        "GrabUp moved page [[2025 Pahalgam massacre]] to [[2025 Pahalgam attack]]: Revert undiscussed move"
    ) is True
    assert summary_is_content_revert(
        "Someone moved page [[A]] to [[B]]: per notability"
    ) is False
    assert summary_is_content_revert('Protected "[[Page]]": vandalism') is False
    assert summary_is_content_revert("") is False
    assert summary_is_content_revert("Restored revision 12 by Editor: My bad") is True


def test_editor_map_is_stable(tmp_path):
    path = tmp_path / "map.json"
    m = EditorMap(path)
    a = m.get("Alice")
    b = m.get("Bob")
    assert a == "Editor_001"
    assert b == "Editor_002"
    assert m.get("Alice") == "Editor_001"
    m.save()
    m2 = EditorMap(path)
    assert m2.get("Alice") == "Editor_001"
    assert m2.get("Carol") == "Editor_003"


def test_sha1_identity_revert_finds_restored_hash():
    revs = [
        {"revid": 1, "sha1": "aaa", "user": "A", "timestamp": "2025-05-07T00:00:00Z"},
        {"revid": 2, "sha1": "bbb", "user": "B", "timestamp": "2025-05-07T01:00:00Z"},
        {"revid": 3, "sha1": "aaa", "user": "C", "timestamp": "2025-05-07T02:00:00Z"},
    ]
    edges = sha1_identity_reverts(revs)
    assert len(edges) == 1
    assert edges[0]["reverter"] == "C"
    assert edges[0]["reverted"] == "B"
