"""Revert ties by event type, with no country colours.

The type is the section where the reverted text starts. An editor who has a
tie on two pages is counted once as cross-page. Names stay inside the editor
map, and the map is not saved. user_verified is false.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.config import DERIVED, EVENT_END_TS, EVENT_START_TS, FOCUS_PAGES, RAW
from src.preprocess import (
    EditorMap,
    looks_like_bot_name,
    sha1_identity_reverts_multi,
    tag_based_reverts,
)
from src.runs.sentence_longevity import page_path
from src.sections import event_type_for_heading, first_diff_offset, heading_at
from src.sentences import iter_revisions

OUT = DERIVED / "rq1_v2" / "revert_by_type.json"
FIGURE = ROOT / "figures" / "tales" / "revert_ties_by_type.png"
POPE = DERIVED / "rq1_v2" / "baseline_pope.json"
# Published on the 62-page core. This run does not recompute that set.
PUBLISHED_WAR_PER_1000 = 77.0


def revert_counts(edges: list[dict]) -> dict:
    """Events are reverts. Pairs are distinct (reverter, reverted) editor pairs."""
    pairs = {(edge.get("reverter"), edge.get("reverted")) for edge in edges}
    return {"events": len(edges), "pairs": len(pairs)}


def _tags(edition: str, title: str) -> dict[int, list[str]] | None:
    path = RAW / f"tags__{edition}__{title}.json"
    if not path.exists():
        return None
    raw = json.loads(path.read_text())
    return {int(key): value for key, value in raw.items()}


def main() -> None:
    editor_map = EditorMap()
    editor_pages: dict[str, set[str]] = defaultdict(set)
    pages = []
    by_type: Counter = Counter()
    ties = 0
    events = 0
    edits = 0
    for edition, title in FOCUS_PAGES:
        print(f"reverts {edition} {title}", flush=True)
        tags = _tags(edition, title)
        meta = []
        prev = None
        section_of: dict[int, str] = {}
        n_edits = 0
        for rev in iter_revisions(page_path(edition, title)):
            ts = rev.get("timestamp") or ""
            text = rev.get("content")
            revid = rev.get("revid")
            if EVENT_START_TS <= ts <= EVENT_END_TS:
                n_edits += 1
            meta.append(
                {
                    "revid": revid,
                    "user": rev.get("user"),
                    "timestamp": ts,
                    "sha1": rev.get("sha1"),
                }
            )
            if text is not None and prev is not None and revid is not None:
                offset = first_diff_offset(prev, text)
                heading = heading_at(prev, offset)["title"]
                kind = event_type_for_heading(heading, edition)
                section_of[int(revid)] = kind["event_type"] or "unassigned"
            if text is not None:
                prev = text
        if tags is not None:
            edges = tag_based_reverts(meta, tags)
            detector = "tag"
        else:
            edges = sha1_identity_reverts_multi(meta)
            detector = "sha1_identity_multi"
        kept = []
        for edge in edges:
            if not (EVENT_START_TS <= (edge.get("timestamp") or "") <= EVENT_END_TS):
                continue
            if looks_like_bot_name(edge.get("reverter")) or looks_like_bot_name(edge.get("reverted")):
                continue
            if edge.get("reverter") == edge.get("reverted"):
                continue
            kept.append(edge)
        counted = revert_counts(kept)
        counts: Counter = Counter()
        seen_pairs: set[tuple] = set()
        for edge in kept:
            pair = (edge.get("reverter"), edge.get("reverted"))
            event_id = section_of.get(edge.get("rev_id"), "unassigned")
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                counts[event_id] += 1
                by_type[event_id] += 1
            for name in pair:
                code = editor_map.get(name)
                if code:
                    editor_pages[code].add(f"{edition}:{title}")
        ties += counted["pairs"]
        events += counted["events"]
        edits += n_edits
        pages.append(
            {
                "edition": edition,
                "page": title,
                "detector": detector,
                "edits_in_window": n_edits,
                "events": counted["events"],
                "distinct_pairs": counted["pairs"],
                "by_event_type": dict(counts),
            }
        )
    cross = sorted(code for code, pages_seen in editor_pages.items() if len(pages_seen) > 1)
    page_links: Counter = Counter()
    for code in cross:
        names = sorted(editor_pages[code])
        for i, left in enumerate(names):
            for right in names[i + 1 :]:
                page_links[f"{left} -- {right}"] += 1
    pope = json.loads(POPE.read_text()) if POPE.exists() else {}
    rate = round(1000 * ties / edits, 1) if edits else None
    payload = {
        "what_this_is": (
            "Distinct editor pairs by the section the undone text started in. "
            "An edits_in_window count is every revision inside 22 April to 30 June. "
            "The rate uses pairs, summed across pages, so it matches the Pope Francis "
            "count. No country colours. The editor map was not rewritten. "
            "user_verified is false."
        ),
        "user_verified": False,
        "focus_pages": pages,
        "events": events,
        "distinct_pairs": ties,
        "ties": ties,
        "edits_in_window": edits,
        "ties_per_1000_edits": rate,
        "by_event_type": dict(by_type),
        "cross_page_editors": len(cross),
        "page_links_through_shared_editors": dict(page_links),
        "comparison": {
            "pope_francis_per_1000": pope.get("revert_ties_per_1000_edits"),
            "published_62_page_war_core_per_1000": PUBLISHED_WAR_PER_1000,
            "these_six_pages_per_1000": rate,
            "note": (
                "77.0 is the 62-page core, a different set of pages, so it is not "
                "compared with the six-page rate. Both rates count distinct editor pairs."
            ),
        },
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    _figure(by_type, rate, pope.get("revert_ties_per_1000_edits"))
    print(json.dumps({"ties": ties, "per_1000": rate, "cross_page_editors": len(cross)}, indent=2))


def unassigned_headings() -> dict:
    """Heading of each unassigned pair. Does not save the editor map."""
    headings: Counter = Counter()
    pairs = 0
    for edition, title in FOCUS_PAGES:
        tags = _tags(edition, title)
        meta = []
        prev = None
        section_of: dict[int, str] = {}
        heading_of: dict[int, str] = {}
        for rev in iter_revisions(page_path(edition, title)):
            ts = rev.get("timestamp") or ""
            text = rev.get("content")
            revid = rev.get("revid")
            meta.append(
                {
                    "revid": revid,
                    "user": rev.get("user"),
                    "timestamp": ts,
                    "sha1": rev.get("sha1"),
                }
            )
            if text is not None and prev is not None and revid is not None:
                offset = first_diff_offset(prev, text)
                heading = heading_at(prev, offset)["title"] or "Lead"
                kind = event_type_for_heading(heading, edition)
                section_of[int(revid)] = kind["event_type"] or "unassigned"
                heading_of[int(revid)] = heading
            if text is not None:
                prev = text
        if tags is not None:
            edges = tag_based_reverts(meta, tags)
        else:
            edges = sha1_identity_reverts_multi(meta)
        seen: set[tuple] = set()
        for edge in edges:
            if not (EVENT_START_TS <= (edge.get("timestamp") or "") <= EVENT_END_TS):
                continue
            if looks_like_bot_name(edge.get("reverter")) or looks_like_bot_name(edge.get("reverted")):
                continue
            if edge.get("reverter") == edge.get("reverted"):
                continue
            pair = (edge.get("reverter"), edge.get("reverted"), title)
            if pair in seen:
                continue
            seen.add(pair)
            if section_of.get(edge.get("rev_id"), "unassigned") != "unassigned":
                continue
            headings[heading_of.get(edge.get("rev_id"), "Lead")] += 1
            pairs += 1
    rows = [{"title": title, "n": count} for title, count in headings.most_common()]
    return {
        "what_this_is": (
            "Headings of undo pairs the event-type rules left unassigned. "
            "A heading is named only when this count includes it. user_verified is false."
        ),
        "user_verified": False,
        "unassigned_pairs": pairs,
        "headings": rows,
    }


def _figure(by_type: Counter, rate, pope_rate) -> None:
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    labels = ["pahalgam", "strikes", "air_war", "leaders", "ceasefire", "unassigned"]
    values = [by_type.get(label, 0) for label in labels]
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    ax.bar(labels, values, color="#1B3A5F")
    ax.set_ylabel("Editor pairs")
    ax.set_title("Undo lines by event type, one colour.")
    ax.set_xlabel(
        f"These six pages: {rate} pairs per 1,000 edits. Pope Francis, counted the same way: {pope_rate}.\n"
        f"The 62-page core ({PUBLISHED_WAR_PER_1000}) is a different set of pages, so it is not compared here."
    )
    fig.tight_layout()
    fig.savefig(FIGURE, dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "headings":
        payload = unassigned_headings()
        path = DERIVED / "rq1_v2" / "unassigned_headings_2026-11-19.json"
        path.write_text(json.dumps(payload, indent=2) + "\n")
        print(json.dumps({"pairs": payload["unassigned_pairs"], "headings": payload["headings"][:8]}, indent=2))
    else:
        main()
