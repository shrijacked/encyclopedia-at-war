from src.match import first_hit, last_presence_then_gone
from src.survival import event_row, within_first_24h


def test_first_hit_requires_all_patterns():
    revs = [
        {"revid": 1, "timestamp": "2025-05-07T10:00:00Z", "content": "only rafale mentioned"},
        {"revid": 2, "timestamp": "2025-05-07T11:00:00Z", "content": "rafale jets shot down"},
    ]
    hit = first_hit(revs, ["rafale", "shot down"])
    assert hit["revid"] == 2


def test_removal_timestamp_is_first_absent_revision():
    revs = [
        {"revid": 1, "timestamp": "2025-05-07T10:00:00Z", "content": "karachi port attack"},
        {"revid": 2, "timestamp": "2025-05-07T12:00:00Z", "content": "karachi port attack still"},
        {"revid": 3, "timestamp": "2025-05-08T09:00:00Z", "content": "no such sentence"},
    ]
    last, gone = last_presence_then_gone(revs, ["karachi", "port"])
    assert last["revid"] == 2
    assert gone["revid"] == 3
    row = event_row("x", "en", last["timestamp"], None, gone["timestamp"], "2026-09-01")
    assert row["still_alive"] is False
    assert within_first_24h(last["timestamp"], gone["timestamp"]) is True
