"""Three columns for the war pages and the Pahalgam pages."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import FOCUS_PAGES
from src.language_pages import build_report, edition_column, topic_block, translation_fields
from src.readership import load_report
from src.runs.sentence_longevity import page_path
from src.sentences import iter_revisions, plain_sentences

INDEPENDENCE = ROOT / "data/derived/corpus/hiur_independence_2026-11-05.json"
WINDOWS = ROOT / "data/derived/text/windows_2026-11-30.json"
CSV_PATH = ROOT / "data/derived/pilot/pilot_pageview_edit.csv"
ADDED_PATH = ROOT / "data/derived/pilot/views_added_2026-11-19.json"
OUT = ROOT / "data/derived/corpus/language_differences_2026-11-30.json"
FIGURE = ROOT / "figures/tales/language_pages.png"

FAMILIES = (
    ("war", (FOCUS_PAGES[0], FOCUS_PAGES[2], FOCUS_PAGES[4])),
    ("pahalgam", (FOCUS_PAGES[1], FOCUS_PAGES[3], FOCUS_PAGES[5])),
)


def _ends(path: Path) -> dict | None:
    if not path.exists():
        return None
    first = None
    last = None
    count = 0
    created = None
    for revision in iter_revisions(path):
        count += 1
        if created is None:
            created = revision.get("timestamp")
        if revision.get("content"):
            if first is None:
                first = revision["content"]
            last = revision["content"]
    return {
        "created": created,
        "revision_count": count,
        "first_sentence_count": len(plain_sentences(first)) if first else 0,
        "last_sentence_count": len(plain_sentences(last)) if last else 0,
        "lead": plain_sentences(last)[:8] if last else [],
    }


def _views(report: dict, edition: str, title: str) -> tuple[int | None, int | None]:
    for topic in report["topics"]:
        for row in topic["rows"]:
            if row["edition"] == edition and row["title"] == title:
                return row["views"], row["edits"]
    return None, None


def _independence() -> dict[tuple[str, str], dict]:
    payload = json.loads(INDEPENDENCE.read_text(encoding="utf-8"))
    found = {}
    for page in payload["pages"]:
        overlap = page["overlap"]
        found[(overlap["edition"], overlap["title"])] = page
    return found


def _leads(windows: dict | None, edition: str, title: str) -> list[str] | None:
    if not windows:
        return None
    for page in windows["pages"]:
        if page["edition"] == edition and page["title"] == title and not page.get("missing"):
            return [row["target"] for row in page.get("windows") or []][:8]
    return None


def build() -> dict:
    readers = load_report(CSV_PATH, ADDED_PATH)
    stored = _independence()
    windows = json.loads(WINDOWS.read_text(encoding="utf-8")) if WINDOWS.exists() else None
    topics = []
    for name, pages in FAMILIES:
        columns = []
        for edition, title in pages:
            ends = _ends(page_path(edition, title))
            known = stored.get((edition, title))
            views, edits = _views(readers, edition, title)
            if ends is None and known is None:
                columns.append(
                    edition_column(
                        edition,
                        title,
                        None,
                        None,
                        None,
                        None,
                        views,
                        edits,
                        [],
                        translation_fields(),
                        missing=True,
                    )
                )
                continue
            created = (known or {}).get("overlap", {}).get("created") if known else None
            created = created or (ends or {}).get("created")
            revision_count = (known or {}).get("overlap", {}).get("revisions") if known else None
            revision_count = revision_count or (ends or {}).get("revision_count")
            sentences = (known or {}).get("sentences") or {}
            first_count = sentences.get("sentences_on_first_save")
            last_count = sentences.get("sentences_on_last_save")
            if first_count is None:
                first_count = (ends or {}).get("first_sentence_count")
            if last_count is None:
                last_count = (ends or {}).get("last_sentence_count")
            overlap = (known or {}).get("overlap") or {}
            translation = translation_fields(
                jaccard=overlap.get("jaccard"),
                shared_domains=overlap.get("shared_domains"),
                english_domains=overlap.get("english_domains"),
                first_save_citations=overlap.get("first_save_citations"),
            )
            leads = _leads(windows, edition, title)
            if leads is None:
                leads = (ends or {}).get("lead") or []
            columns.append(
                edition_column(
                    edition,
                    title,
                    created,
                    revision_count,
                    first_count,
                    last_count,
                    views,
                    edits,
                    leads,
                    translation,
                    missing=ends is None and not leads,
                )
            )
        topics.append(topic_block(name, columns))
    return build_report(topics)


def draw(report: dict, path: Path = FIGURE) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.4))
    metrics = (
        ("views", "Views"),
        ("edits", "Edits"),
        ("last_sentence_count", "Sentences on the last save"),
    )
    colors = {"en": "#1B3A5F", "hi": "#8E3B2E", "ur": "#C4A574"}
    for axis, (key, label) in zip(axes, metrics):
        labels = []
        series = {edition: [] for edition in ("en", "hi", "ur")}
        for topic in report["topics"]:
            labels.append(topic["name"])
            found = {row["edition"]: row for row in topic["editions"]}
            for edition in ("en", "hi", "ur"):
                value = (found.get(edition) or {}).get(key)
                series[edition].append(value or 0)
        spots = list(range(len(labels)))
        width = 0.25
        for offset, edition in enumerate(("en", "hi", "ur")):
            heights = [value if value > 0 else 1e-9 for value in series[edition]]
            axis.bar([spot + (offset - 1) * width for spot in spots], heights, width, color=colors[edition], label=edition)
        if key == "views":
            axis.set_yscale("log")
        axis.set_xticks(spots)
        axis.set_xticklabels(labels)
        axis.set_title(label)
    axes[0].legend(frameon=False)
    fig.suptitle("Three pages, different dates and sizes.")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    report = build()
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    draw(report)
    brief = []
    for topic in report["topics"]:
        brief.append(
            {
                "name": topic["name"],
                "editions": [
                    {
                        "edition": row["edition"],
                        "missing": row["missing"],
                        "sentences": row["last_sentence_count"],
                        "is_translation": row["is_translation"],
                    }
                    for row in topic["editions"]
                ],
            }
        )
    print(json.dumps(brief, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
