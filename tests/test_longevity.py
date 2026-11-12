from src.longevity import (
    counts_or_median,
    dedupe_by_sentence,
    holding_sentence,
    in_longevity_group,
    matched_baseline,
    median_diff_interval,
    percentile_rank,
    removal_by_type,
    removal_kind,
    too_broad,
    unchanged_seconds,
)


def test_a_group_under_ten_is_counts_only():
    result = counts_or_median([39, 208, 53, 48])
    assert result["status"] == "counts_only"
    assert result["n"] == 4
    assert result["median_seconds"] is None


def test_kaplan_meier_median_of_ten_observed_times():
    result = counts_or_median([10.0] * 10, [True] * 10, verified=True)
    assert result["status"] == "km_median"
    assert result["median_seconds"] == 10.0
    draft = counts_or_median([10.0] * 10, [True] * 10, verified=False)
    assert draft["status"] == "descriptive"
    assert "tested" not in draft["status"]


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


def test_one_sentence_holds_the_claim_and_two_do_not():
    text = "The port was badly damaged. The sky was clear."
    assert holding_sentence(text, [["port", "damaged"]]) == "the port was badly damaged."
    assert holding_sentence(text, [["the"]]) is None


def test_unchanged_seconds_uses_the_open_sentence():
    lifetimes = [{
        "sentence": "the port was badly damaged.",
        "page": "War",
        "inserted_at": "2025-05-09T07:00:00Z",
        "removed_at": "2025-05-09T07:10:00Z",
    }]
    assert unchanged_seconds(
        "the port was badly damaged.", "War", "2025-05-09T07:05:00Z", lifetimes
    ) == 600
    assert unchanged_seconds("missing.", "War", "2025-05-09T07:05:00Z", lifetimes) is None


def test_too_broad_is_more_than_three_sentences():
    text = "One port here. Two port here. Three port here. Four port here."
    assert too_broad([["port"]], text) is True
    assert too_broad([["four"]], text) is False


def test_the_middle_of_the_false_times_is_50_5_and_the_true_middle_is_1689():
    from src.longevity import descriptive_middle

    assert descriptive_middle([39, 48, 53, 208]) == 50.5
    assert descriptive_middle([145, 152, 1104, 1689, 5014, 15762, 234430]) == 1689


def test_a_claim_that_lands_on_more_than_three_sentences_is_too_wide():
    from src.longevity import claims_wider_than

    episodes = [
        {"line_id": "T01", "holding_sentence": f"sentence {i}"}
        for i in range(4)
    ]
    episodes.append({"line_id": "T02", "holding_sentence": "one"})
    episodes.append({"line_id": "T02", "holding_sentence": "one"})
    episodes.append({"line_id": "T03", "holding_sentence": None})
    assert claims_wider_than(episodes) == ["T01"]


def test_dedupe_keeps_one_row_per_sentence_and_drops_untimed():
    rows = [
        {"page": "War", "holding_sentence": "the port.", "unchanged_seconds": 39},
        {"page": "War", "holding_sentence": "the port.", "unchanged_seconds": 39},
        {"page": "War", "holding_sentence": "other.", "unchanged_seconds": None},
    ]
    assert dedupe_by_sentence(rows) == [rows[0]]


def test_removal_table_keeps_false_and_true_apart():
    found = removal_by_type(
        [{"line_id": "L020", "removal_kind": "revert"}],
        [{"line_id": "T01", "event_type": "strikes", "removal_kind": "edit"}],
        {"L020": "strikes"},
    )
    assert found["false"]["strikes"] == {"episodes": 1, "revert": 1, "edit": 0, "open": 0}
    assert found["true"]["strikes"] == {"episodes": 1, "revert": 0, "edit": 1, "open": 0}


def test_removal_kind_is_revert_edit_or_open():
    revisions = [
        {"timestamp": "2025-05-09T07:00:00Z", "revid": 1, "sha1": "aaa"},
        {"timestamp": "2025-05-09T07:01:00Z", "revid": 2, "sha1": "bbb"},
        {"timestamp": "2025-05-09T07:02:00Z", "revid": 3, "sha1": "aaa"},
        {"timestamp": "2025-05-09T07:03:00Z", "revid": 4, "sha1": "ccc"},
    ]
    tags = {3: ["mw-undo"], 4: ["wikieditor"]}
    assert removal_kind(None, revisions, tags) == "open"
    assert removal_kind("2025-05-09T07:02:00Z", revisions, tags) == "revert"
    assert removal_kind("2025-05-09T07:03:00Z", revisions, tags) == "edit"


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
