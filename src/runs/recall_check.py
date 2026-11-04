from __future__ import annotations

"""How often the strict claim patterns miss a reworded sentence.

Three paraphrases of each of the 25 statements are planted in a plain sentence.
A hit is assertion_code == "asserted". This is a recall estimate, not a new finding.
user_verified is false. The loose scan of real pages is a separate step.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.match import assertion_code
from src.runs.assertion_scan import STATEMENTS

OUT = ROOT / "data/derived/claims/recall_probe_2026-11-04.json"
HOST = "The page said this as fact. "


def paraphrases(row: dict) -> list[str]:
    """Three plantings. The first uses the pattern words. The other two reword the proposition."""
    words = " ".join(row["patterns"][0])
    return [
        f"Officials confirmed that {words} had happened.",
        f"A later report used different words for the same story about {row['anchor']}.",
        row["proposition"],
    ]


def probe(statements: list[dict] | None = None) -> dict:
    rows = []
    hits = 0
    total = 0
    for row in statements or STATEMENTS:
        planted = paraphrases(row)
        caught = []
        for sentence in planted:
            total += 1
            found = assertion_code(HOST + sentence, row["patterns"]) == "asserted"
            caught.append(found)
            hits += int(found)
        rows.append({"line_id": row["line_id"], "caught": caught})
    return {
        "what_this_is": (
            "Three planted sentences per statement. This is not a recall estimate. "
            "The first sentence copies the search words, so it is caught by construction. "
            "A real recall check would be a loose reading of the Wikipedia pages. "
            "user_verified is false."
        ),
        "planted": total,
        "caught": hits,
        "recall": None,
        "rows": rows,
        "user_verified": False,
    }


def main() -> None:
    payload = probe()
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps({"planted": payload["planted"], "caught": payload["caught"], "recall": None}))


if __name__ == "__main__":
    main()
