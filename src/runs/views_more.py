"""Add war-related views-per-edit rows, then redraw the comparison figure.

Rafale is already in the pilot CSV. BrahMos, Indian Air Force, and Pakistan
Air Force are added only when Hindi and Urdu titles are in the provenance
file, the English title is that page's stored langlink, and both views and
the pilot revision count exist. A missing number drops the title.
user_verified stays false.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT / "data/derived/pilot/pilot_pageview_edit.csv"
PROVENANCE = ROOT / "data/derived/corpus/hiur_provenance.json"
MANIFEST = ROOT / "data/derived/corpus/collection_manifest_v2.json"
NOTE = ROOT / "data/derived/pilot/views_added_2026-11-19.json"
FIGURE = ROOT / "figures/tales/views_per_edit.png"

# English titles are the langlinks read from the English bundles on 19 Nov 2026.
# Hindi and Urdu titles are rows in hiur_provenance.json. The provenance file
# does not itself store the English title.
CANDIDATES = (
    {
        "name": "BrahMos",
        "en": "BrahMos",
        "hi": "ब्रह्मोस प्रक्षेपास्त्र",
        "ur": "براہموس میزائل",
    },
    {
        "name": "Indian Air Force",
        "en": "Indian Air Force",
        "hi": "भारतीय वायुसेना",
        "ur": "بھارتی فضائیہ",
    },
    {
        "name": "Pakistan Air Force",
        "en": "Pakistan Air Force",
        "hi": "पाकिस्तान वायुसेना",
        "ur": "پاک فضائیہ",
    },
)

SHOWN = (
    ("War", "en", "2025 India–Pakistan conflict", "hi", "2025 भारत-पाकिस्तान संघर्ष", "ur", "پاک بھارت تنازع 2025ء"),
    ("Pahalgam", "en", "2025 Pahalgam attack", "hi", "पहलगाम हमला 2025", "ur", "پہلگام حملہ 2025ء"),
    ("Indus", "en", "Indus Waters Treaty", "hi", "सिंधु जल समझौता", "ur", "سندھ طاس معاہدہ"),
    ("Rafale", "en", "Dassault Rafale", "hi", "डसॉल्ट राफेल", "ur", "داسو رافال"),
    ("BrahMos", "en", "BrahMos", "hi", "ब्रह्मोस प्रक्षेपास्त्र", "ur", "براہموس میزائل"),
    ("Indian Air Force", "en", "Indian Air Force", "hi", "भारतीय वायुसेना", "ur", "بھارتی فضائیہ"),
    ("Pakistan Air Force", "en", "Pakistan Air Force", "hi", "पाकिस्तान वायुसेना", "ur", "پاک فضائیہ"),
)


def _read_rows() -> list[dict]:
    with CSV_PATH.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _ratio(edition: str, title: str, rows: list[dict] | None = None) -> int | None:
    rows = _read_rows() if rows is None else rows
    for row in rows:
        if row["edition"] == edition and row["title"] == title and row.get("pageviews_per_edit"):
            return round(float(row["pageviews_per_edit"]))
    return None


def shown_topics(rows: list[dict] | None = None) -> list[dict]:
    """Topics whose English and Hindi ratios are both already in the CSV."""
    rows = _read_rows() if rows is None else rows
    kept = []
    for name, en_ed, en_title, hi_ed, hi_title, ur_ed, ur_title in SHOWN:
        english = _ratio(en_ed, en_title, rows)
        hindi = _ratio(hi_ed, hi_title, rows)
        if english is None or hindi is None:
            continue
        hindi_edits = None
        for row in rows:
            if row["edition"] == hi_ed and row["title"] == hi_title and row.get("edits"):
                hindi_edits = int(float(row["edits"]))
        kept.append(
            {
                "name": name,
                "english": english,
                "hindi": hindi,
                "urdu": _ratio(ur_ed, ur_title, rows),
                "hindi_edits": hindi_edits,
            }
        )
    return kept


def slide_lines(rows: list[dict] | None = None) -> list[str]:
    topics = shown_topics(rows)

    def _pairs(group: list[dict]) -> str:
        return ", ".join(f"{row['name']} {row['english']} English and {row['hindi']} Hindi" for row in group)

    urdu_bits = [f"{row['name']} {row['urdu']}" for row in topics if row["urdu"] is not None]
    urdu = ", ".join(urdu_bits) if urdu_bits else "none"
    thin = [
        f"{row['name']} in Hindi has {row['hindi_edits']} edits, so that ratio is a thin count."
        for row in topics
        if row.get("hindi_edits") is not None and row["hindi_edits"] < 20
    ]
    lines = [
        "A pilot count, not a test. Views per edit are not one language result. The Hindi war page is about the same as English.",
        f"English and Hindi: {_pairs(topics[:4])}.",
    ]
    if len(topics) > 4:
        lines.append(f"English and Hindi, continued: {_pairs(topics[4:])}.")
    lines.append(f"Urdu, where that title is already in the provenance file: {urdu}.")
    lines.append("Do not read this as Hindi edited less as a language.")
    lines.extend(thin)
    return lines


def _provenance_titles() -> set[tuple[str, str]]:
    payload = json.loads(PROVENANCE.read_text())
    return {(row["edition"], row["title"]) for row in payload["pages"]}


def _revision_counts() -> dict[tuple[str, str], int]:
    payload = json.loads(MANIFEST.read_text())
    counts = {}
    for row in payload["entries"]:
        counts[(row["edition"], row["title"])] = row.get("revision_count") or 0
    return counts


def _append(new_rows: list[dict]) -> None:
    if not new_rows:
        return
    existing = _read_rows()
    seen = {(row["edition"], row["title"]) for row in existing}
    fieldnames = list(existing[0].keys())
    with CSV_PATH.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        for row in new_rows:
            if (row["edition"], row["title"]) in seen:
                continue
            writer.writerow(row)


def add_rows() -> dict:
    """Fetch views for the three candidates. Skip a title that lacks views or edits."""
    from src.config import EVENT_END, EVENT_START
    from src.pageviews import fetch_pageviews

    known = _provenance_titles()
    edits = _revision_counts()
    existing = {(row["edition"], row["title"]) for row in _read_rows()}
    added = []
    skipped = []
    for candidate in CANDIDATES:
        if ( "hi", candidate["hi"]) not in known or ("ur", candidate["ur"]) not in known:
            skipped.append({**candidate, "reason": "Hindi or Urdu title is not in hiur_provenance.json"})
            continue
        topic_rows = []
        topic_skip = None
        urdu_note = None
        for edition, title in (("en", candidate["en"]), ("hi", candidate["hi"]), ("ur", candidate["ur"])):
            revision_count = edits.get((edition, title)) or 0
            if revision_count <= 0:
                if edition == "ur":
                    urdu_note = "Urdu has no revision count"
                    continue
                topic_skip = f"{edition} has no revision count"
                break
            if (edition, title) in existing:
                topic_rows.append({"edition": edition, "title": title, "already_present": True})
                continue
            views = fetch_pageviews(edition, title, EVENT_START, EVENT_END)
            if not isinstance(views, int):
                if edition == "ur":
                    urdu_note = f"Urdu views missing: {views}"
                    continue
                topic_skip = f"{edition} views missing: {views}"
                break
            topic_rows.append(
                {
                    "edition": edition,
                    "title": title,
                    "views": views,
                    "edits": revision_count,
                    "event_window_edits": "",
                    "peak_event_day": "",
                    "peak_event_edits": "",
                    "pageviews_error": "",
                    "pageviews_per_edit": views / revision_count,
                }
            )
        if topic_skip:
            skipped.append({**candidate, "reason": topic_skip})
            continue
        if urdu_note:
            skipped.append({**candidate, "reason": urdu_note, "kept_english_and_hindi": True})
        fresh = [row for row in topic_rows if not row.get("already_present")]
        added.extend(fresh)
        if not fresh:
            skipped.append({**candidate, "reason": "already in the CSV"})
    _append(added)
    payload = {
        "what_this_is": (
            "Views per edit for three war-related pages. Edits are the revision_count "
            "stored in collection_manifest_v2.json, the same field the pilot wrote as edits. "
            "A title is skipped when views or that count is missing. user_verified is false."
        ),
        "user_verified": False,
        "added": added,
        "skipped": skipped,
    }
    NOTE.write_text(json.dumps(payload, indent=2) + "\n")
    return payload


def draw(path: Path = FIGURE) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    topics = shown_topics()
    if not topics:
        raise SystemExit("No views-per-edit rows to draw.")
    labels = [row["name"] for row in topics]
    english = [row["english"] for row in topics]
    hindi = [row["hindi"] for row in topics]
    has_urdu = any(row["urdu"] is not None for row in topics)
    fig, ax = plt.subplots(figsize=(12.4, 4.8))
    spots = list(range(len(labels)))
    width = 0.25 if has_urdu else 0.36
    ax.bar([spot - width for spot in spots], english, width, color="#1B3A5F", label="English")
    ax.bar(spots, hindi, width, color="#8E3B2E", label="Hindi")
    if has_urdu:
        urdu = [row["urdu"] or 0 for row in topics]
        ax.bar([spot + width for spot in spots], urdu, width, color="#C4A574", label="Urdu")
    ax.set_xticks(spots)
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.set_ylim(0, max(english + hindi + [row["urdu"] or 0 for row in topics]) * 1.12)
    ax.set_ylabel("Views per edit")
    ax.set_title("Views per edit. A pilot count, not a test.")
    ax.legend(frameon=False)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    payload = add_rows()
    draw()
    print(json.dumps({"added": len(payload["added"]), "skipped": payload["skipped"], "topics": [row["name"] for row in shown_topics()]}, indent=2))


if __name__ == "__main__":
    main()
