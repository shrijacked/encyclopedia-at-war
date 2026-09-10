from src.preprocess import (
    EditorMap,
    is_revert_summary,
    looks_like_bot_name,
    sha1_identity_reverts,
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
