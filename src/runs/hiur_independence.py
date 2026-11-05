"""Are the Hindi and Urdu war pages a copy of English, or later writing?

Urdu uses the same cited-domain comparison as Hindi. The locally written
share is the sentences on the last save that were not on the first save.
user_verified is false.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.citations import extract_urls
from src.config import CORPUS_DIR, RAW
from src.runs.hindi_overlap import EN_TITLE, HI_TITLE, cited_overlap, english_text_at
from src.sentences import plain_sentences

OUT = CORPUS_DIR / "hiur_independence_2026-11-05.json"
UR_TITLE = "پاک بھارت تنازع 2025ء"


def near_copy_split(new_sentences: list[str], first_sentences: list[str]) -> dict:
    """A sentence is an edited copy when it is at least 90% the same as one old sentence."""
    import difflib

    edited = 0
    for sentence in new_sentences:
        best = 0.0
        for old in first_sentences:
            best = max(best, difflib.SequenceMatcher(None, sentence, old).ratio())
        if best >= 0.9:
            edited += 1
    return {"edited_copy": edited, "new_wording": len(new_sentences) - edited}


def turnover_rows(revisions: list[dict], threshold: int = 20) -> list[dict]:
    """Edits that add or remove more than `threshold` sentences."""
    from src.sentences import plain_sentences

    rows = []
    previous = None
    for revision in revisions:
        text = revision.get("content")
        if not text:
            continue
        current = set(plain_sentences(text))
        if previous is not None:
            gone = len(previous - current)
            added = len(current - previous)
            if gone > threshold or added > threshold:
                rows.append({
                    "timestamp": revision.get("timestamp"),
                    "kept": len(previous & current),
                    "gone": gone,
                    "added": added,
                })
        previous = current
    return rows


def sentence_share(path: Path) -> dict:
    page = json.loads(path.read_text(encoding="utf-8"))
    revisions = [rev for rev in page.get("revisions") or [] if rev.get("content")]
    first = set(plain_sentences(revisions[0]["content"]))
    last = set(plain_sentences(revisions[-1]["content"]))
    added = [sentence for sentence in last if sentence not in first]
    return {
        "sentences_on_first_save": len(first),
        "sentences_on_last_save": len(last),
        "sentences_on_last_that_were_not_on_first": len(added),
        "share_of_last_added_after_first": round(len(added) / len(last), 3) if last else None,
        "wording": near_copy_split(added, list(first)),
    }


def main() -> None:
    english = RAW / f"en__{EN_TITLE}.json"
    rows = []
    for edition, title in (("hi", HI_TITLE), ("ur", UR_TITLE)):
        path = RAW / f"{edition}__{title}.json"
        print(f"overlap {edition}", flush=True)
        overlap = cited_overlap(path, english, edition)
        print(f"sentences {edition}", flush=True)
        share = sentence_share(path)
        if edition == "hi":
            page = json.loads(path.read_text(encoding="utf-8"))
            revisions = [rev for rev in page.get("revisions") or [] if rev.get("content")]
            turnover = turnover_rows(revisions)
            for row in turnover:
                rev = next(item for item in revisions if item.get("timestamp") == row["timestamp"])
                en_ts, en_text = english_text_at(english, row["timestamp"])
                hindi_sites = set(extract_urls(rev.get("content") or ""))
                english_sites = set(extract_urls(en_text))
                row["shared_sites_with_english"] = len(hindi_sites & english_sites)
                row["hindi_sites"] = len(hindi_sites)
                row["english_sites"] = len(english_sites)
                row["english_revision_timestamp"] = en_ts
            share["turnover"] = turnover
        if overlap.get("page_domains") == 0:
            overlap["first_save_citations"] = 0
            overlap["note"] = "The first save had no citations, so the source overlap says nothing."
        rows.append({"overlap": overlap, "sentences": share})
    payload = {
        "what_this_is": (
            "First-save source overlap with English, and how much of the last "
            "save was not in the first save. user_verified is false. A high "
            "overlap is a copy of the sources, not a translation tag."
        ),
        "user_verified": False,
        "pages": rows,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(payload, indent=2, ensure_ascii=False)[:2000])


if __name__ == "__main__":
    main()
