"""Failing-behavior tests for F2/F3 timestamps. Written before claiming the pilot."""

from src.survival import (
    daily_intensity,
    event_row,
    hours_between,
    still_alive,
    survival_input_summary,
    within_first_24h,
)


def test_hours_between_is_second_precise():
    assert hours_between("2025-05-07T10:00:00Z", "2025-05-07T11:30:00Z") == 1.5


def test_first_24h_includes_same_hour_and_excludes_exactly_24h():
    start = "2025-05-07T10:00:00Z"
    assert within_first_24h(start, "2025-05-07T10:00:00Z") is True
    assert within_first_24h(start, "2025-05-08T09:59:59Z") is True
    assert within_first_24h(start, "2025-05-08T10:00:00Z") is False
    assert within_first_24h(start, "2025-05-06T10:00:00Z") is False


def test_still_alive_when_never_removed():
    assert still_alive(None, "2026-09-01") is True


def test_still_alive_false_if_removed_before_census():
    assert still_alive("2025-05-10T00:00:00Z", "2026-09-01") is False


def test_still_alive_true_if_removed_after_census():
    assert still_alive("2026-09-02T00:00:00Z", "2026-09-01") is True


def test_event_row_records_24h_and_immortal_flags():
    row = event_row(
        "c1",
        "en",
        inserted_at="2025-05-07T08:00:00Z",
        contested_at="2025-05-07T12:00:00Z",
        removed_at=None,
        census_at="2026-09-01",
    )
    assert row["first24h_contested"] is True
    assert row["first24h_removed"] is False
    assert row["still_alive"] is True
    assert row["hours_to_remove"] is None
    assert row["verification"] == "UNVERIFIED"


def test_daily_intensity_counts_one_utc_day():
    stamps = [
        "2025-05-07T01:00:00Z",
        "2025-05-07T23:00:00Z",
        "2025-05-08T00:00:00Z",
    ]
    assert daily_intensity(stamps, "2025-05-07") == 2
    assert daily_intensity(stamps, "2025-05-08") == 1


def test_survival_summary_keeps_hits_unverified_and_does_not_fit_a_curve():
    summary = survival_input_summary(
        [
            {"claim_id": "a", "inserted_at": None, "still_alive": False, "first24h_removed": False},
            {"claim_id": "b", "inserted_at": "2025-05-07T00:00:00Z", "still_alive": True, "first24h_removed": False},
        ]
    )
    assert summary["status"] == "not_a_finding"
    assert summary["kaplan_meier_fit"] is False
    assert summary["verification"] == "UNVERIFIED"
    assert summary["n_insertion_hits"] == 1
    assert summary["n_still_alive"] == 1
