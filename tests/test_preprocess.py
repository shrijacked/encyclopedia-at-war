from src.preprocess import (
    EditorMap,
    is_revert_summary,
    looks_like_bot_name,
    sha1_identity_reverts,
    summary_is_content_revert,
)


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
