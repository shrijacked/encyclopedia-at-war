"""Compare how long false sentences and true sentences stayed up.

A group with fewer than 10 episodes is a count. It is not a median test.
The same-day baseline is "not flagged false". It is not called true.
"""

from __future__ import annotations

import random
import statistics

from src.survival import hours_between, parse_ts

MIN_GROUP = 10


def duration_seconds(inserted_at: str | None, removed_at: str | None) -> float | None:
    if not inserted_at or not removed_at:
        return None
    return (parse_ts(removed_at) - parse_ts(inserted_at)).total_seconds()


def counts_or_median(durations: list[float], events: list[bool] | None = None) -> dict:
    """Kaplan–Meier median when the group has 10 or more rows. Otherwise counts.

    `events` is True when the sentence was removed. A missing list means every
    row was removed. A censored row still counts toward the 10.
    """
    n = len(durations)
    if events is None:
        events = [True] * n
    if n < MIN_GROUP:
        return {
            "n": n,
            "n_removed": sum(1 for flag in events if flag),
            "status": "counts_only",
            "median_seconds": None,
        }
    from lifelines import KaplanMeierFitter

    kmf = KaplanMeierFitter()
    kmf.fit(durations, event_observed=events)
    median = kmf.median_survival_time_
    if median is None or median != median or median == float("inf"):
        median_out = None
        status = "counts_only"
    else:
        median_out = float(median)
        status = "tested"
    return {"n": n, "n_removed": sum(1 for flag in events if flag), "status": status, "median_seconds": median_out}


def percentile_rank(value: float, sample: list[float]) -> float | None:
    """Share of the sample that is less than or equal to value. Low means short."""
    if not sample:
        return None
    return sum(1 for item in sample if item <= value) / len(sample)


def median_diff_interval(
    left: list[float], right: list[float], n_boot: int = 200, seed: int = 0
) -> tuple[float, float] | None:
    """Bootstrap interval for median(left) - median(right). Needs 10 on each side."""
    if len(left) < MIN_GROUP or len(right) < MIN_GROUP:
        return None
    rng = random.Random(seed)
    diffs = []
    for _ in range(n_boot):
        draw_l = [rng.choice(left) for _ in left]
        draw_r = [rng.choice(right) for _ in right]
        diffs.append(statistics.median(draw_l) - statistics.median(draw_r))
    diffs.sort()
    low = diffs[int(0.025 * (len(diffs) - 1))]
    high = diffs[int(0.975 * (len(diffs) - 1))]
    return low, high


def matched_baseline(episodes: list[dict], inserted_at: str, page: str, needles: list[str]) -> list[dict]:
    """Sentences added on `page` within 24 hours, excluding the claim's own words.

    Left-censored sentences were already on the page. They are not "added".
    """
    kept = []
    for ep in episodes:
        if ep.get("page") != page or ep.get("left_censored"):
            continue
        if abs(hours_between(inserted_at, ep["inserted_at"])) >= 24:
            continue
        text = ep.get("sentence") or ""
        if any(needle and needle.lower() in text for needle in needles):
            continue
        kept.append(ep)
    return kept


def in_longevity_group(falsity_scope: str | None) -> str | None:
    """Disputed and artifact rows are in neither group."""
    if falsity_scope == "statement":
        return "false"
    if falsity_scope == "true":
        return "true"
    return None
