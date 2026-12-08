"""Readership by topic and language, from counts already stored.

A ranking of page views is not a national camp. A row with fewer than 20
edits is a thin count. A missing view total is skipped. It is not stored as zero.
user_verified stays false.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

THIN_EDITS = 20

# The seven topics already on the views slide. Titles match src/runs/views_more.py.
TOPICS = (
    (
        "War",
        (
            ("en", "2025 India–Pakistan conflict"),
            ("hi", "2025 भारत-पाकिस्तान संघर्ष"),
            ("ur", "پاک بھارت تنازع 2025ء"),
        ),
    ),
    (
        "Pahalgam",
        (
            ("en", "2025 Pahalgam attack"),
            ("hi", "पहलगाम हमला 2025"),
            ("ur", "پہلگام حملہ 2025ء"),
        ),
    ),
    (
        "Indus",
        (
            ("en", "Indus Waters Treaty"),
            ("hi", "सिंधु जल समझौता"),
            ("ur", "سندھ طاس معاہدہ"),
        ),
    ),
    (
        "Rafale",
        (
            ("en", "Dassault Rafale"),
            ("hi", "डसॉल्ट राफेल"),
            ("ur", "داسو رافال"),
        ),
    ),
    (
        "BrahMos",
        (
            ("en", "BrahMos"),
            ("hi", "ब्रह्मोस प्रक्षेपास्त्र"),
            ("ur", "براہموس میزائل"),
        ),
    ),
    (
        "Indian Air Force",
        (
            ("en", "Indian Air Force"),
            ("hi", "भारतीय वायुसेना"),
            ("ur", "بھارتی فضائیہ"),
        ),
    ),
    (
        "Pakistan Air Force",
        (
            ("en", "Pakistan Air Force"),
            ("hi", "पाकिस्तान वायुसेना"),
            ("ur", "پاک فضائیہ"),
        ),
    ),
)


def _blank(value) -> bool:
    return value is None or str(value).strip() == ""


def _views(row: dict) -> int | None:
    if str(row.get("pageviews_error") or "").strip():
        return None
    if _blank(row.get("views")):
        return None
    return int(float(row["views"]))


def _edits(row: dict) -> int | None:
    if _blank(row.get("edits")):
        return None
    return int(float(row["edits"]))


def merge_rows(csv_rows: list[dict], added_rows: list[dict] | None = None) -> list[dict]:
    """CSV wins when both files have the same page. Added rows fill gaps only."""
    merged: dict[tuple[str, str], dict] = {}
    for row in csv_rows:
        merged[(row["edition"], row["title"])] = row
    for row in added_rows or []:
        merged.setdefault((row["edition"], row["title"]), row)
    return list(merged.values())


def _member(row: dict) -> dict | None:
    views = _views(row)
    edits = _edits(row)
    if views is None or edits is None:
        return None
    return {
        "edition": row["edition"],
        "title": row["title"],
        "views": views,
        "edits": edits,
        "views_per_edit": (views / edits) if edits else None,
        "thin_count": edits < THIN_EDITS,
    }


def _lookup(rows: list[dict], edition: str, title: str) -> dict | None:
    for row in rows:
        if row.get("edition") == edition and row.get("title") == title:
            return row
    return None


def _most_views(members: list[dict]) -> str | None:
    if not members:
        return None
    ordered = sorted(members, key=lambda item: (-item["views"], item["edition"]))
    return ordered[0]["edition"]


def _above(topic: dict, left: str, right: str) -> str | None:
    found = {row["edition"]: row for row in topic["rows"]}
    if left not in found or right not in found:
        return None
    if found[left]["views"] > found[right]["views"]:
        return f"{left} above {right}"
    if found[right]["views"] > found[left]["views"]:
        return f"{right} above {left}"
    return f"{left} ties {right}"


def ranking_note(topics: list[dict]) -> str:
    """Say how the view ranking changes. Do not name a camp."""
    by_name = {topic["name"]: topic for topic in topics}
    parts = ["The edition with the most views is not the same topic to topic."]
    for name in ("Pahalgam", "Indian Air Force"):
        topic = by_name.get(name)
        if topic is None:
            continue
        relation = _above(topic, "en", "hi")
        if relation == "en above hi":
            parts.append(f"{name}: English above Hindi.")
        elif relation:
            parts.append(f"{name}: {relation}.")
    paf = by_name.get("Pakistan Air Force")
    if paf is not None:
        found = {row["edition"]: row for row in paf["rows"]}
        if "ur" in found and "hi" in found and found["ur"]["views"] > found["hi"]["views"]:
            edits = found["hi"]["edits"]
            parts.append(
                f"Pakistan Air Force: Urdu views above Hindi views. "
                f"Hindi edits are {edits}, so that views-per-edit ratio is a thin count."
            )
        elif "hi" in found and found["hi"]["thin_count"]:
            parts.append(
                f"Pakistan Air Force in Hindi has {found['hi']['edits']} edits, so that ratio is a thin count."
            )
    return " ".join(parts)


def build_report(rows: list[dict]) -> dict:
    topics = []
    for name, editions in TOPICS:
        members = []
        for edition, title in editions:
            row = _lookup(rows, edition, title)
            if row is None:
                continue
            member = _member(row)
            if member is None:
                continue
            members.append(member)
        if not members:
            continue
        topics.append(
            {
                "name": name,
                "rows": members,
                "most_views_edition": _most_views(members),
            }
        )
    return {
        "what_this_is": (
            "Views and edits for seven topics already stored in the pilot files. "
            "The ranking is not a national camp. A row with fewer than 20 edits is a thin count. "
            "user_verified is false."
        ),
        "user_verified": False,
        "camp_claim": False,
        "thin_edit_rule": THIN_EDITS,
        "note": ranking_note(topics),
        "topics": topics,
    }


def load_report(csv_path: Path, added_path: Path | None = None) -> dict:
    with csv_path.open(encoding="utf-8") as handle:
        csv_rows = list(csv.DictReader(handle))
    added_rows: list[dict] = []
    if added_path is not None and added_path.exists():
        payload = json.loads(added_path.read_text(encoding="utf-8"))
        added_rows = list(payload.get("added") or [])
    return build_report(merge_rows(csv_rows, added_rows))
