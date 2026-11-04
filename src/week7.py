"""Week 7 citations: domains added during the event window, each domain once.

H3c is published only when unlabeled domains are under 20% on the pages in the matrix.
H3b and H3d are not computed here.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime

from src.citations import extract_urls, label_country, snapshot_counts
from src.config import EVENT_END, EVENT_START, PHASES


def iso_week(day: str) -> str:
    year, week, _ = datetime.strptime(day, "%Y-%m-%d").isocalendar()
    return f"{year}-W{week:02d}"


def last_texts_by_week(revisions: list[dict]) -> dict[str, str]:
    """Last wikitext in each ISO week inside 22 Apr–30 Jun 2025. Revisions without text are skipped."""
    chosen: dict[str, tuple[str, str]] = {}
    for rev in revisions:
        day = (rev.get("timestamp") or "")[:10]
        text = rev.get("content")
        if not text or len(day) != 10 or not (EVENT_START <= day <= EVENT_END):
            continue
        week = iso_week(day)
        prev = chosen.get(week)
        ts = rev.get("timestamp") or ""
        if prev is None or ts >= prev[0]:
            chosen[week] = (ts, text)
    return {week: text for week, (_ts, text) in chosen.items()}


def last_text_in_range(revisions: list[dict], start: str, end: str) -> str | None:
    chosen = None
    chosen_ts = ""
    for rev in revisions:
        day = (rev.get("timestamp") or "")[:10]
        text = rev.get("content")
        if not text or len(day) != 10 or not (start <= day <= end):
            continue
        ts = rev.get("timestamp") or ""
        if chosen is None or ts >= chosen_ts:
            chosen = text
            chosen_ts = ts
    return chosen


def citation_sets(revisions: list[dict], start: str, end: str, split_creation: bool = False) -> dict:
    """Domains added inside the window.

    English pages compare the last text before the window with the last text
    inside it. Hindi and Urdu pass split_creation=True: domains on a first
    revision that falls inside the window are imported, not locally added.
    """
    rows = []
    for rev in revisions:
        text = rev.get("content")
        stamp = rev.get("timestamp") or ""
        if text and len(stamp) >= 20:
            rows.append((stamp, text))
    rows.sort()
    if not rows:
        return {"imported": [], "added": [], "weeks": {}}
    inside = [(stamp, text) for stamp, text in rows if start <= stamp <= end]
    if not inside:
        return {"imported": [], "added": [], "weeks": {}}
    last = extract_urls(inside[-1][1])
    first_stamp, first_text = rows[0]
    if split_creation and start <= first_stamp <= end:
        imported = extract_urls(first_text)
        base = set(imported)
        imported_list = imported
    else:
        before = [text for stamp, text in rows if stamp < start]
        base = set(extract_urls(before[-1])) if before else set()
        imported_list = []
    seen = set(base)
    by_week: dict[str, list[str]] = {}
    last_by_week: dict[str, str] = {}
    for stamp, text in inside:
        last_by_week[iso_week(stamp[:10])] = text
    for week in sorted(last_by_week):
        domains = extract_urls(last_by_week[week])
        by_week[week] = [domain for domain in domains if domain not in seen]
        seen.update(domains)
    return {
        "imported": imported_list,
        "added": [domain for domain in last if domain not in base],
        "weeks": by_week,
    }


def unk_bounds(counts: Counter) -> dict:
    """Three readings of the unlabeled outlets. Non-outlets are already excluded."""
    india = counts["IN"]
    pakistan = counts["PK"]
    international = counts["INTL"]
    unknown = counts["UNK"]
    return {
        "unk_as_india": {"IN": india + unknown, "PK": pakistan, "INTL": international},
        "unk_as_pakistan": {"IN": india, "PK": pakistan + unknown, "INTL": international},
        "unk_excluded": {"IN": india, "PK": pakistan, "INTL": international},
    }


def add_counts(total: Counter, wikitext: str) -> None:
    snap = snapshot_counts(wikitext)
    total["IN"] += snap["in_count"]
    total["PK"] += snap["pk_count"]
    total["INTL"] += snap["intl_count"]
    total["UNK"] += snap["unk_count"]
    total["domains"] += snap["unique_domains"]


def unk_share(counts: Counter) -> float | None:
    labeled = counts["IN"] + counts["PK"] + counts["INTL"] + counts["UNK"]
    if labeled == 0:
        return None
    return counts["UNK"] / labeled


def skew_index(counts: Counter) -> float | None:
    """(Indian outlets − Pakistani outlets) / labeled outlets. Unlabeled domains are not in this index."""
    labeled = counts["IN"] + counts["PK"] + counts["INTL"]
    if labeled == 0:
        return None
    return (counts["IN"] - counts["PK"]) / labeled


def h3c_decision(by_edition: dict[str, Counter], by_slice: dict[str, dict[str, Counter]]) -> dict:
    """Publish the 3×3 matrix only when unlabeled domains are under 20%."""
    pooled = Counter()
    for counts in by_edition.values():
        pooled.update(counts)
    share = unk_share(pooled)
    coverage = {
        edition: {
            "IN": counts["IN"],
            "PK": counts["PK"],
            "INTL": counts["INTL"],
            "UNK": counts["UNK"],
            "unk_share": unk_share(counts),
        }
        for edition, counts in sorted(by_edition.items())
    }
    bounds = unk_bounds(pooled)
    if share is None or share >= 0.2:
        return {
            "published": False,
            "reason": "Unlabeled domains are 20% or more of the citation snapshots, so the H3c matrix is not published.",
            "unk_share": share,
            "coverage": coverage,
            "bounds": bounds,
        }
    matrix = {}
    for slice_name, editions in by_slice.items():
        matrix[slice_name] = {
            edition: {"IN": c["IN"], "PK": c["PK"], "INTL": c["INTL"]}
            for edition, c in sorted(editions.items())
        }
    return {"published": True, "unk_share": share, "coverage": coverage, "matrix": matrix, "bounds": bounds}


def side_relation(edition: str, country: str) -> str:
    """Hindi is paired with India. Urdu is paired with Pakistan.

    English is counted and is not a same-country claim. Non-outlets are
    outside the share. Unknown stays unknown.
    """
    if country == "NON_OUTLET":
        return "non_outlet"
    if country == "INTL":
        return "international"
    if country not in {"IN", "PK"}:
        return "unknown"
    home = {"hi": "IN", "ur": "PK"}.get(edition)
    if home is None:
        return "not_a_side_claim"
    if country == home:
        return "own"
    return "other"


def cell_is_published(n_labeled: int, n_unknown: int) -> bool:
    """A cell is published only under 20% unknown and at least 20 labelled refs."""
    total = n_labeled + n_unknown
    if total == 0 or n_labeled < 20:
        return False
    return (n_unknown / total) < 0.2


def empty_counts() -> Counter:
    return Counter({"IN": 0, "PK": 0, "INTL": 0, "UNK": 0, "domains": 0})


def phase_for(day: str) -> str | None:
    for name, start, end in PHASES:
        if start <= day <= end:
            return name
    return None
