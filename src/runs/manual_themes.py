"""Copy the first eight sentences of each focus page and name themes from those words."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.runs.text_windows import OUT as WINDOWS
from src.runs.text_windows import build as build_windows
from src.topics import theme_phrases

OUT = ROOT / "data/derived/topics/manual_themes_2026-11-30.json"


def from_windows(payload: dict) -> dict:
    pages = []
    for page in payload["pages"]:
        quotes = [row["target"] for row in page.get("windows") or []][:8]
        pages.append(
            {
                "edition": page["edition"],
                "title": page["title"],
                "missing": bool(page.get("missing")),
                "lead_quotes": quotes,
                "themes": theme_phrases(quotes),
            }
        )
    return {
        "what_this_is": (
            "The first eight sentences of each focus page, and up to five theme words that occur in those sentences. "
            "This is an unsigned draft. user_verified is false."
        ),
        "user_verified": False,
        "pages": pages,
    }


def main() -> None:
    if WINDOWS.exists():
        payload = json.loads(WINDOWS.read_text(encoding="utf-8"))
    else:
        payload = build_windows()
        WINDOWS.parent.mkdir(parents=True, exist_ok=True)
        WINDOWS.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report = from_windows(payload)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"pages": len(report["pages"])}, indent=2))


if __name__ == "__main__":
    main()
