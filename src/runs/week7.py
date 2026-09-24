"""Extract Week 7 citation snapshots from the frozen core and the hi/ur pages on disk.

Does not download. Does not compute H3b or H3d.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.citations import extract_urls, label_country
from src.config import CORPUS_DIR, FIG_WEEK7, PHASES, RAW, WEEK7_DIR
from src.week7 import (
    empty_counts,
    h3c_decision,
    last_text_in_range,
    last_texts_by_week,
    skew_index,
    unk_share,
)


def _page_record(edition: str, title: str, revisions: list[dict]) -> dict:
    weeks = {week: extract_urls(text) for week, text in last_texts_by_week(revisions).items()}
    slices = {}
    for name, start, end in PHASES:
        text = last_text_in_range(revisions, start, end)
        slices[name] = extract_urls(text) if text else []
    return {"edition": edition, "title": title, "weeks": weeks, "slices": slices}


def _load_core_titles() -> list[str]:
    payload = json.loads((CORPUS_DIR / "article_core.json").read_text())
    return list(payload["titles"])


def extract_pages() -> dict:
    titles = _load_core_titles()
    pages = []
    wanted_hi = set()
    wanted_ur = set()
    for title in titles:
        path = RAW / f"en__{title}.json"
        bundle = json.loads(path.read_text())
        links = bundle.get("langlinks") or {}
        if links.get("hi"):
            wanted_hi.add(links["hi"])
        if links.get("ur"):
            wanted_ur.add(links["ur"])
        pages.append(_page_record("en", bundle.get("title") or title, bundle.get("revisions") or []))
        del bundle
        print(f"  en {len(pages)}/{len(titles)}", flush=True)
    for edition, wanted in (("hi", wanted_hi), ("ur", wanted_ur)):
        for title in sorted(wanted):
            path = RAW / f"{edition}__{title}.json"
            if not path.exists():
                continue
            bundle = json.loads(path.read_text())
            pages.append(_page_record(edition, bundle.get("title") or title, bundle.get("revisions") or []))
            del bundle
            print(f"  {edition} {title}", flush=True)
    return {
        "pages": pages,
        "hi_langlinks": len(wanted_hi),
        "ur_langlinks": len(wanted_ur),
        "hi_on_disk": sum(1 for p in pages if p["edition"] == "hi"),
        "ur_on_disk": sum(1 for p in pages if p["edition"] == "ur"),
    }


def _count_domains(domains: list[str]) -> Counter:
    counts = empty_counts()
    counts["domains"] = len(domains)
    for domain in domains:
        counts[label_country(domain)] += 1
    return counts


def summarize(extracted: dict) -> dict:
    weekly = {}
    by_edition_window = {}
    by_slice = {name: {} for name, _, _ in PHASES}
    unk_domains = Counter()
    pages_used = Counter()
    for page in extracted["pages"]:
        edition = page["edition"]
        pages_used[edition] += 1
        by_edition_window.setdefault(edition, empty_counts())
        # Window coverage: union of domains on the last slice that has text, else the last week.
        window_domains = []
        for name, _, _ in reversed(PHASES):
            if page["slices"].get(name):
                window_domains = page["slices"][name]
                break
        if not window_domains and page["weeks"]:
            last_week = sorted(page["weeks"])[-1]
            window_domains = page["weeks"][last_week]
        for domain in window_domains:
            if label_country(domain) == "UNK":
                unk_domains[domain] += 1
        add_into = by_edition_window[edition]
        snap = _count_domains(window_domains)
        add_into.update(snap)
        for week, domains in page["weeks"].items():
            weekly.setdefault(week, {})
            weekly[week].setdefault(edition, empty_counts())
            weekly[week][edition].update(_count_domains(domains))
        for name, _, _ in PHASES:
            by_slice[name].setdefault(edition, empty_counts())
            by_slice[name][edition].update(_count_domains(page["slices"].get(name) or []))

    series = []
    for week in sorted(weekly):
        row = {"week": week}
        for edition, counts in sorted(weekly[week].items()):
            row[edition] = {
                "IN": counts["IN"],
                "PK": counts["PK"],
                "INTL": counts["INTL"],
                "UNK": counts["UNK"],
                "unk_share": unk_share(counts),
                "skew_index": skew_index(counts),
            }
        series.append(row)
    decision = h3c_decision(by_edition_window, by_slice)
    return {
        "pages": dict(pages_used),
        "hi_langlinks_recorded": extracted["hi_langlinks"],
        "ur_langlinks_recorded": extracted["ur_langlinks"],
        "hi_pages_with_text": extracted["hi_on_disk"],
        "ur_pages_with_text": extracted["ur_on_disk"],
        "window_counts": {
            edition: {
                "IN": counts["IN"],
                "PK": counts["PK"],
                "INTL": counts["INTL"],
                "UNK": counts["UNK"],
                "unk_share": unk_share(counts),
            }
            for edition, counts in sorted(by_edition_window.items())
        },
        "weekly_series": series,
        "h3c": decision,
        "top_unlabeled_domains": unk_domains.most_common(40),
        "note": "Each number is a domain present on the last wikitext of that page in that week or slice. A domain is not counted again on earlier revisions.",
    }


def _figure(summary: dict) -> None:
    import matplotlib

    matplotlib.use("Agg", force=False)
    import matplotlib.pyplot as plt

    FIG_WEEK7.mkdir(parents=True, exist_ok=True)
    weeks = [row["week"] for row in summary["weekly_series"]]
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    for edition, color in (("en", "#1B3A5F"), ("hi", "#9B2D3B"), ("ur", "#5A6570")):
        shares = []
        for row in summary["weekly_series"]:
            cell = row.get(edition) or {}
            shares.append(cell.get("unk_share"))
        if any(v is not None for v in shares):
            ax.plot(range(len(weeks)), [0 if v is None else v for v in shares], marker="o", color=color, label=edition)
    ax.axhline(0.2, color="#9B2D3B", linestyle="--", label="20% unlabeled block")
    ax.set_xticks(range(len(weeks)))
    ax.set_xticklabels(weeks, rotation=45, ha="right")
    ax.set_ylabel("Share of domains with no country label")
    ax.set_title("Unlabeled citation domains by week, core pages")
    ax.set_ylim(0, 1)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG_WEEK7 / "week7_unk_coverage.png", dpi=140)
    plt.close(fig)


def main() -> None:
    extracted_path = WEEK7_DIR / "week7_page_domains.json"
    if extracted_path.exists() and "--reextract" not in sys.argv:
        extracted = json.loads(extracted_path.read_text())
    else:
        extracted = extract_pages()
        extracted_path.write_text(json.dumps(extracted))
    summary = summarize(extracted)
    (WEEK7_DIR / "week7_citations.json").write_text(json.dumps(summary, indent=2))
    published = summary["h3c"]["published"]
    lines = [
        "# Week 7 citation note",
        "",
        "62 English core articles, plus Hindi and Urdu langlink pages that already have text on disk.",
        "Each week uses the last wikitext that week. Each domain is counted once in that snapshot.",
        "",
        f"- H3c published: {published} (`week7_citations.json` → `h3c.published`)",
        f"- Unlabeled share: {summary['h3c'].get('unk_share')} (`week7_citations.json` → `h3c.unk_share`)",
        f"- Hindi langlinks recorded: {summary['hi_langlinks_recorded']} (`week7_citations.json` → `hi_langlinks_recorded`)",
        f"- Hindi pages with text: {summary['hi_pages_with_text']} (`week7_citations.json` → `hi_pages_with_text`)",
        f"- Urdu langlinks recorded: {summary['ur_langlinks_recorded']} (`week7_citations.json` → `ur_langlinks_recorded`)",
        f"- Urdu pages with text: {summary['ur_pages_with_text']} (`week7_citations.json` → `ur_pages_with_text`)",
        "",
        summary["h3c"]["reason"] if not published else "H3c matrix is in week7_citations.json under h3c.matrix.",
        "",
    ]
    (WEEK7_DIR / "week7_note.md").write_text("\n".join(lines))
    _figure(summary)
    print("published", published, "unk", summary["h3c"].get("unk_share"), flush=True)
    print("top", summary["top_unlabeled_domains"][:15], flush=True)


if __name__ == "__main__":
    main()
