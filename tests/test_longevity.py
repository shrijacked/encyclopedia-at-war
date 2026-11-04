from src.longevity import (
    counts_or_median,
    in_longevity_group,
    matched_baseline,
    median_diff_interval,
    percentile_rank,
)


def test_a_group_under_ten_is_counts_only():
    result = counts_or_median([39, 208, 53, 48])
    assert result["status"] == "counts_only"
    assert result["n"] == 4
    assert result["median_seconds"] is None


def test_kaplan_meier_median_of_ten_observed_times():
    result = counts_or_median([10.0] * 10, [True] * 10)
    assert result["status"] == "tested"
    assert result["median_seconds"] == 10.0


def test_percentile_rank_puts_a_short_sentence_low():
    assert percentile_rank(39, [10, 100, 1000]) == 1 / 3
    assert percentile_rank(5, [10, 100, 1000]) == 0
    assert percentile_rank(1000, [10, 100, 1000]) == 1


def test_interval_is_absent_when_a_group_is_small():
    assert median_diff_interval([1, 2, 3], [4, 5, 6]) is None


def test_interval_covers_zero_when_the_groups_match():
    low, high = median_diff_interval([10.0] * 12, [10.0] * 12, n_boot=50, seed=1)
    assert low <= 0 <= high


def test_disputed_rows_are_in_neither_group():
    assert in_longevity_group("statement") == "false"
    assert in_longevity_group("true") == "true"
    assert in_longevity_group("disputed") is None
    assert in_longevity_group("artifact") is None


def test_baseline_is_the_same_page_and_the_same_day_and_skips_the_claim_words():
    episodes = [
        {"page": "War", "inserted_at": "2025-05-09T07:00:00Z", "sentence": "the port was calm.", "left_censored": False},
        {"page": "War", "inserted_at": "2025-05-09T08:00:00Z", "sentence": "the port was badly damaged.", "left_censored": False},
        {"page": "Other", "inserted_at": "2025-05-09T07:10:00Z", "sentence": "another page.", "left_censored": False},
        {"page": "War", "inserted_at": "2025-05-12T07:00:00Z", "sentence": "three days later.", "left_censored": False},
        {"page": "War", "inserted_at": "2025-05-09T07:05:00Z", "sentence": "already there.", "left_censored": True},
    ]
    kept = matched_baseline(episodes, "2025-05-09T07:28:56Z", "War", ["badly damaged"])
    assert [ep["sentence"] for ep in kept] == ["the port was calm."]
