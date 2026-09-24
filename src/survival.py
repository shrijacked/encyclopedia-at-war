"""RQ2 event timing: first-24h checkpoint (F3a) and still-alive census (F2/H2c).

F3 is PROVISIONAL: we implement both the 24h checkpoint and daily-intensity
support. Matching output is never treated as verified until the user signs it.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

ISO_FMT = "%Y-%m-%dT%H:%M:%SZ"


def parse_ts(value: str) -> datetime:
    """Parse MediaWiki timestamps (…Z) or date-only strings as UTC."""
    if value.endswith("Z"):
        return datetime.strptime(value, ISO_FMT).replace(tzinfo=timezone.utc)
    if "T" in value:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    return datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=timezone.utc)


def hours_between(start: str, end: str) -> float:
    return (parse_ts(end) - parse_ts(start)).total_seconds() / 3600.0


def within_first_24h(inserted_at: str, event_at: str) -> bool:
    """True iff event_at is at or after insertion and strictly before +24h.

    Equal to insertion counts as within 24h (same-revision tags).
    Exactly 24h later is the boundary: treated as NOT first-24h
    (checkpoint is 'within 24 hours', i.e. [0, 24)).
    """
    delta = hours_between(inserted_at, event_at)
    return 0 <= delta < 24


def still_alive(removed_at: Optional[str], census_at: str) -> bool:
    """H2c: a claim is still alive if it has no stable-removal timestamp
    at or before the census date.
    """
    if not removed_at:
        return True
    return parse_ts(removed_at) > parse_ts(census_at)


def daily_intensity(edit_timestamps: list[str], day: str) -> int:
    """F3b PROVISIONAL: count edits whose UTC date equals `day` (YYYY-MM-DD)."""
    target = parse_ts(day).date()
    return sum(1 for ts in edit_timestamps if parse_ts(ts).date() == target)


def survival_input_summary(rows: list[dict]) -> dict:
    """Checkpoint fields for rows that have an insertion time.

    This is the input list for a later Kaplan–Meier fit. It is not that fit.
    """
    hits = [row for row in rows if row.get("inserted_at")]
    return {
        "status": "not_a_finding",
        "kaplan_meier_fit": False,
        "n_rows": len(rows),
        "n_insertion_hits": len(hits),
        "n_still_alive": sum(1 for row in hits if str(row.get("still_alive")).lower() == "true" or row.get("still_alive") is True),
        "n_first24h_removed": sum(
            1 for row in hits if str(row.get("first24h_removed")).lower() == "true" or row.get("first24h_removed") is True
        ),
        "verification": "UNVERIFIED",
        "hits": [
            {
                "claim_id": row.get("claim_id"),
                "edition": row.get("edition"),
                "article": row.get("article"),
                "inserted_at": row.get("inserted_at"),
                "removed_at": row.get("removed_at"),
                "still_alive": row.get("still_alive"),
                "first24h_removed": row.get("first24h_removed"),
                "mention_frame": row.get("mention_frame"),
            }
            for row in hits
        ],
    }


def event_row(
    claim_id: str,
    edition: str,
    inserted_at: Optional[str],
    contested_at: Optional[str],
    removed_at: Optional[str],
    census_at: str,
) -> dict:
    """One claim × edition survival record. Timestamps stay second-precision."""
    first24_contested = bool(
        inserted_at and contested_at and within_first_24h(inserted_at, contested_at)
    )
    first24_removed = bool(
        inserted_at and removed_at and within_first_24h(inserted_at, removed_at)
    )
    alive = still_alive(removed_at, census_at)
    hours_to_remove = (
        hours_between(inserted_at, removed_at) if inserted_at and removed_at else None
    )
    return {
        "claim_id": claim_id,
        "edition": edition,
        "inserted_at": inserted_at,
        "contested_at": contested_at,
        "removed_at": removed_at,
        "hours_to_remove": hours_to_remove,
        "first24h_contested": first24_contested,
        "first24h_removed": first24_removed,
        "still_alive": alive,
        "census_at": census_at,
        "verification": "UNVERIFIED",
    }
