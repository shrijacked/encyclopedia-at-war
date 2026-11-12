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


def counts_or_median(durations: list[float], events: list[bool] | None = None, verified: bool = False) -> dict:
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
        status = "km_median" if verified else "descriptive"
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


def holding_sentence(text: str, patterns: list) -> str | None:
    """The one plain sentence that contains a whole pattern group.

    Two matching sentences means the words do not pick out one sentence.
    """
    from src.sentences import plain_sentences

    sentences = plain_sentences(text)
    hits = []
    for sentence in sentences:
        if any(all(term.lower() in sentence for term in group) for group in patterns):
            hits.append(sentence)
    if len(hits) == 1:
        return hits[0]
    return None


def unchanged_seconds(sentence: str, page: str, inserted_at: str, lifetimes: list[dict]) -> float | None:
    """How long that exact sentence stayed, from the episode open at inserted_at."""
    moment = parse_ts(inserted_at)
    for episode in lifetimes:
        if episode.get("page") != page or episode.get("sentence") != sentence:
            continue
        start = parse_ts(episode["inserted_at"])
        end = episode.get("removed_at")
        if start <= moment and (end is None or moment < parse_ts(end)):
            return duration_seconds(episode["inserted_at"], end)
    return None


def too_broad(patterns: list, last_text: str) -> bool:
    """True when the patterns match more than three sentences."""
    from src.sentences import plain_sentences

    hits = 0
    for sentence in plain_sentences(last_text):
        if any(all(term.lower() in sentence for term in group) for group in patterns):
            hits += 1
    return hits > 3


def removal_kind(removed_at: str | None, revisions: list[dict], tags: dict) -> str:
    """How the claim left: a revert, an ordinary edit, or still open."""
    from src.preprocess import REVERTING_TAGS

    if not removed_at:
        return "open"
    seen: set[str] = set()
    for revision in revisions:
        sha = revision.get("sha1")
        if revision.get("timestamp") == removed_at:
            revid = revision.get("revid")
            mark = set(tags.get(revid) or tags.get(str(revid)) or [])
            if mark & REVERTING_TAGS or (sha and sha in seen):
                return "revert"
            return "edit"
        if sha:
            seen.add(sha)
    return "edit"


def descriptive_middle(values: list[float]) -> float | None:
    """Middle of the observed times. Even counts use the average of the two middle values.

    This is a description of the list. It is not a hypothesis test.
    """
    ordered = sorted(values)
    count = len(ordered)
    if count == 0:
        return None
    if count % 2 == 1:
        return float(ordered[count // 2])
    left = ordered[count // 2 - 1]
    right = ordered[count // 2]
    return (left + right) / 2


def claims_wider_than(episodes: list[dict], limit: int = 3) -> list[str]:
    """Claim ids whose search words land on more than `limit` different sentences.

    A missing holding sentence is not counted. The last save of a page can look
    narrow while the history is not.
    """
    seen: dict[str, set] = {}
    for episode in episodes:
        sentence = episode.get("holding_sentence")
        if not sentence:
            continue
        seen.setdefault(episode.get("line_id"), set()).add(sentence)
    return sorted(line_id for line_id, sentences in seen.items() if len(sentences) > limit)


def dedupe_by_sentence(rows: list[dict]) -> list[dict]:
    """One row per sentence episode. Untimed rows are dropped."""
    seen = set()
    kept = []
    for row in rows:
        seconds = row.get("unchanged_seconds")
        if seconds is None:
            continue
        key = (row.get("page"), row.get("holding_sentence"), seconds)
        if key in seen:
            continue
        seen.add(key)
        kept.append(row)
    return kept


def removal_by_type(false_rows: list[dict], true_rows: list[dict], type_of: dict) -> dict:
    """False and true episodes stay in separate cells."""
    out = {"false": {}, "true": {}}
    for group, rows in (("false", false_rows), ("true", true_rows)):
        for row in rows:
            event = row.get("event_type") or type_of.get(row.get("line_id"), "unassigned")
            cell = out[group].setdefault(event, {"episodes": 0, "revert": 0, "edit": 0, "open": 0})
            cell["episodes"] += 1
            cell[row.get("removal_kind") or "open"] += 1
    return out


def in_longevity_group(falsity_scope: str | None) -> str | None:
    """Disputed and artifact rows are in neither group."""
    if falsity_scope == "statement":
        return "false"
    if falsity_scope == "true":
        return "true"
    return None
