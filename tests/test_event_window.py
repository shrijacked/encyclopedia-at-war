from src.networks import arena_bundles, is_arena_bundle, revisions_in_event_window


def test_rafale_is_not_the_arena():
    assert is_arena_bundle({"edition": "en", "title": "Dassault Rafale"}) is False
    assert is_arena_bundle({"edition": "en", "title": "Indus Waters Treaty"}) is False
    assert is_arena_bundle({"edition": "en", "title": "PL-15"}) is False
    assert is_arena_bundle({"edition": "hi", "title": "2025 India–Pakistan conflict"}) is False


def test_conflict_and_pahalgam_are_the_arena():
    assert is_arena_bundle({"edition": "en", "title": "2025 India–Pakistan conflict"}) is True
    assert is_arena_bundle({"edition": "en", "title": "2025 Pahalgam attack"}) is True


def test_event_window_drops_july():
    revs = [
        {"timestamp": "2025-04-22T00:00:00Z"},
        {"timestamp": "2025-05-07T12:00:00Z"},
        {"timestamp": "2025-06-30T23:59:00Z"},
        {"timestamp": "2025-07-01T00:00:00Z"},
        {"timestamp": "2024-01-01T00:00:00Z"},
    ]
    kept = revisions_in_event_window(revs)
    assert [r["timestamp"][:10] for r in kept] == ["2025-04-22", "2025-05-07", "2025-06-30"]


def test_arena_bundles_slice_only_event_revisions():
    bundles = [
        {
            "edition": "en",
            "title": "Dassault Rafale",
            "revisions": [{"timestamp": "2025-05-07T00:00:00Z", "sha1": "old"}],
        },
        {
            "edition": "en",
            "title": "2025 India–Pakistan conflict",
            "revisions": [
                {"timestamp": "2025-05-07T00:00:00Z", "sha1": "a"},
                {"timestamp": "2025-08-01T00:00:00Z", "sha1": "b"},
            ],
        },
    ]
    sliced = arena_bundles(bundles)
    assert len(sliced) == 1
    assert len(sliced[0]["revisions"]) == 1
    assert sliced[0]["revisions"][0]["sha1"] == "a"
