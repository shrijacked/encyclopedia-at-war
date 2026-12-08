"""Latest-revision windows for the six focus pages.

Streams each stored history and keeps the last text. A missing file is recorded.
The page is capped at 400 sentences.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import FOCUS_PAGES
from src.runs.sentence_longevity import page_path
from src.sentences import iter_revisions, plain_sentences
from src.textprep import windows_from_sentences

OUT = ROOT / "data/derived/text/windows_2026-11-30.json"


def latest_text(path: Path) -> str | None:
    last = None
    for revision in iter_revisions(path):
        if revision.get("content"):
            last = revision["content"]
    return last


def build() -> dict:
    pages = []
    for edition, title in FOCUS_PAGES:
        path = page_path(edition, title)
        if not path.exists():
            pages.append(
                {
                    "edition": edition,
                    "title": title,
                    "missing": True,
                    "truncated": False,
                    "n_sentences": 0,
                    "windows": [],
                }
            )
            continue
        text = latest_text(path)
        sentences = plain_sentences(text) if text else []
        page = windows_from_sentences(edition, title, sentences)
        page["missing"] = False
        pages.append(page)
    return {
        "what_this_is": (
            "Previous, target, and next sentence on the last stored text of the six focus pages. "
            "Negation tokens are kept. user_verified is false."
        ),
        "user_verified": False,
        "pages": pages,
    }


def main() -> None:
    payload = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps([{"edition": page["edition"], "title": page["title"], "n": page["n_sentences"], "missing": page["missing"]} for page in payload["pages"]], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
