"""Page views on the UTC day a sentence was inserted.

The number is the page's day, not the sentence's reach.
A missing day stays blank.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LONGEVITY = ROOT / "data/derived/claims/longevity_2026-11-05.json"
OUT = ROOT / "data/derived/claims/spread_proxy_2026-11-19.json"
FALSE_SECONDS = {39.0, 208.0, 53.0, 48.0}
TRUE_SECONDS = {5014.0, 1104.0, 15762.0, 1689.0, 234430.0, 145.0, 152.0}


def _day(timestamp: str) -> str:
    return timestamp[:10]


def _clocks(payload: dict, key: str, wanted: set[float]) -> list[dict]:
    rows = []
    for episode in payload[key]:
        seconds = episode.get("unchanged_seconds")
        if seconds not in wanted or not episode.get("inserted_at"):
            continue
        rows.append(
            {
                "line_id": episode["line_id"],
                "page": episode["page"],
                "edition": episode["edition"],
                "day": _day(episode["inserted_at"]),
                "seconds": seconds,
            }
        )
    return rows


def spread_proxy(daily_lookup) -> dict:
    """daily_lookup(edition, title, day) -> int or None."""
    payload = json.loads(LONGEVITY.read_text())
    false_rows = _clocks(payload, "false_episodes", FALSE_SECONDS)
    true_rows = _clocks(payload, "true_episodes", TRUE_SECONDS)
    if len(false_rows) != 4 or len(true_rows) != 7:
        raise SystemExit(f"Clock selection moved: false {len(false_rows)} true {len(true_rows)}")
    days = []
    for row in false_rows + true_rows:
        views = daily_lookup(row["edition"], row["page"], row["day"])
        days.append({**row, "page_views_that_day": views})
    return {
        "what_this_is": (
            "Views of the page on the UTC day the sentence was inserted. "
            "One public number per day. Not the reach of the sentence. "
            "user_verified is false."
        ),
        "user_verified": False,
        "not_the_sentence_reach": True,
        "rows": days,
    }


def slide_sentence(payload: dict, may10: int | None = None) -> str:
    by_day = {}
    for row in payload["rows"]:
        by_day.setdefault((row["page"], row["day"]), row["page_views_that_day"])
    def views(page: str, day: str) -> str:
        value = by_day.get((page, day))
        if value is None:
            return "unmeasured"
        return f"{value:,}"
    conflict = "2025 India–Pakistan conflict"
    may10_text = f"{may10:,}" if may10 is not None else "unmeasured"
    return (
        f"On 8 May the English conflict page had {views(conflict, '2025-05-08')} views. "
        f"On 9 May it had {views(conflict, '2025-05-09')} views, and the Karachi sentence has no view count of its own. "
        f"On 10 May it had {may10_text} views. "
        "The low 8 and 9 May numbers sit next to a much larger 10 May. "
        "The public count is one number per day, so it is not the sentence's reach."
    )


def main() -> None:
    from src.config import EVENT_END, EVENT_START
    from src.pageviews import daily_pageviews

    cache: dict[tuple[str, str], dict[str, int]] = {}

    def lookup(edition: str, title: str, day: str):
        key = (edition, title)
        if key not in cache:
            rows = daily_pageviews(edition, title, EVENT_START, EVENT_END)
            if isinstance(rows, dict):
                cache[key] = {}
            else:
                cache[key] = {row["day"]: row["views"] for row in rows if row.get("views") is not None}
        return cache[key].get(day)

    payload = spread_proxy(lookup)
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(slide_sentence(payload))


if __name__ == "__main__":
    main()
