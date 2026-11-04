"""Week 7: weekly snapshots count a domain once, and H3c stays blocked when UNK is high."""

from src.citations import label_country
from src.week7 import citation_sets, h3c_decision, last_text_in_range, last_texts_by_week, unk_share
from collections import Counter


def test_week_keeps_only_the_last_text_and_counts_a_domain_once():
    revisions = [
        {"timestamp": "2025-04-22T01:00:00Z", "content": "https://dawn.com/a https://dawn.com/b"},
        {"timestamp": "2025-04-23T01:00:00Z", "content": "https://www.bbc.com/c"},
        {"timestamp": "2025-04-22T12:00:00Z", "content": "https://thehindu.com/x"},
        {"timestamp": "2025-07-01T00:00:00Z", "content": "https://dawn.com/late"},
        {"timestamp": "2025-05-08T00:00:00Z", "content": ""},
    ]
    weeks = last_texts_by_week(revisions)
    assert list(weeks) == ["2025-W17"]
    assert "bbc.com" in weeks["2025-W17"]
    assert "dawn.com" not in weeks["2025-W17"]


def test_slice_uses_the_last_text_in_range():
    revisions = [
        {"timestamp": "2025-05-07T00:00:00Z", "content": "https://dawn.com/a"},
        {"timestamp": "2025-05-10T00:00:00Z", "content": "https://bbc.com/b"},
    ]
    text = last_text_in_range(revisions, "2025-05-07", "2025-05-10")
    assert text == "https://bbc.com/b"
    assert last_text_in_range(revisions, "2025-04-22", "2025-05-06") is None


def test_added_domains_ignore_what_was_already_on_the_page():
    revisions = [
        {"timestamp": "2025-04-01T00:00:00Z", "content": "<ref>https://dawn.com/a</ref>"},
        {"timestamp": "2025-05-08T00:00:00Z", "content": "<ref>https://dawn.com/a</ref> {{cite web|url=https://bbc.com/b}}"},
    ]
    got = citation_sets(revisions, "2025-04-22T00:00:00Z", "2025-06-30T23:59:59Z")
    assert got["added"] == ["bbc.com"]
    assert got["imported"] == []


def test_a_first_save_inside_the_window_is_imported_not_added():
    revisions = [
        {"timestamp": "2025-05-12T11:40:51Z", "content": "<ref>https://dawn.com/a</ref>"},
        {"timestamp": "2025-05-20T00:00:00Z", "content": "<ref>https://dawn.com/a</ref> {{cite web|url=https://bbc.com/b}}"},
    ]
    got = citation_sets(
        revisions, "2025-04-22T00:00:00Z", "2025-06-30T23:59:59Z", split_creation=True
    )
    assert got["imported"] == ["dawn.com"]
    assert got["added"] == ["bbc.com"]


def test_unknown_domain_stays_unknown():
    assert label_country("not-a-real-outlet.example") == "UNK"


def test_h3c_blocked_when_unlabeled_is_at_least_20_percent():
    blocked = h3c_decision(
        {"en": Counter({"IN": 8, "PK": 1, "INTL": 1, "UNK": 10, "domains": 20})},
        {},
    )
    assert blocked["published"] is False
    assert "matrix" not in blocked
    assert blocked["unk_share"] == 0.5


def test_h3c_published_when_unlabeled_is_under_20_percent():
    counts = Counter({"IN": 5, "PK": 4, "INTL": 10, "UNK": 1, "domains": 20})
    published = h3c_decision(
        {"en": counts, "hi": Counter({"IN": 2, "PK": 0, "INTL": 1, "UNK": 0, "domains": 3})},
        {"war": {"en": counts}},
    )
    assert published["published"] is True
    assert published["matrix"]["war"]["en"]["IN"] == 5
    assert unk_share(counts) < 0.2
