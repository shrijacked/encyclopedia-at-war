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

from src.config import CORPUS_DIR, RAW
from src.runs.hindi_overlap import EN_TITLE, HI_TITLE, cited_overlap
from src.sentences import plain_sentences

OUT = CORPUS_DIR / "hiur_independence_2026-11-05.json"
UR_TITLE = "پاک بھارت تنازع 2025ء"


def sentence_share(path: Path) -> dict:
    page = json.loads(path.read_text(encoding="utf-8"))
    revisions = [rev for rev in page.get("revisions") or [] if rev.get("content")]
    first = set(plain_sentences(revisions[0]["content"]))
    last = set(plain_sentences(revisions[-1]["content"]))
    added = last - first
    return {
        "sentences_on_first_save": len(first),
        "sentences_on_last_save": len(last),
        "sentences_on_last_that_were_not_on_first": len(added),
        "share_of_last_added_after_first": round(len(added) / len(last), 3) if last else None,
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
