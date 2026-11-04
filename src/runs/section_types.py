"""Headings on the six focus pages, and a keyword event type.

Urdu headings are stored and not classified. user_verified is false.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import CLAIMS_DIR, FOCUS_PAGES
from src.runs.sentence_longevity import page_path
from src.sections import event_type_for_heading
from src.sentences import iter_revisions

OUT = CLAIMS_DIR / "section_types_2026-11-05.json"
_HEADING = re.compile(r"^(={2,6})([^=\n]+)\1\s*$", re.M)


def last_text(path: Path) -> str:
    text = ""
    for rev in iter_revisions(path):
        if rev.get("content"):
            text = rev["content"]
    return text


def main() -> None:
    pages = []
    for edition, title in FOCUS_PAGES:
        print(f"headings {edition} {title}", flush=True)
        text = last_text(page_path(edition, title))
        headings = []
        for match in _HEADING.finditer(text):
            name = match.group(2).strip()
            kind = event_type_for_heading(name, edition)
            headings.append({"title": name, "level": len(match.group(1)), **kind})
        lead = event_type_for_heading("Lead", edition)
        pages.append(
            {
                "edition": edition,
                "page": title,
                "n_headings": len(headings),
                "lead": lead,
                "headings": headings,
            }
        )
    payload = {
        "what_this_is": (
            "Heading to event type. A keyword draft for English. Hindi is not "
            "translated. Urdu is flagged for a reader. user_verified is false."
        ),
        "user_verified": False,
        "pages": pages,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({page["edition"]: page["n_headings"] for page in pages}, ensure_ascii=False))


if __name__ == "__main__":
    main()
