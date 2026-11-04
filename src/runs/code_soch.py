"""Title-level codes for the Soch pages inside the event window.

This is not the signed 23 October pass. Each row says which rule fired.
A video or a clip is an artifact, not a false sentence for the survival set.
user_verified stays false.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data/derived/claims/soch_census_2026-11-04.json"
OUT = ROOT / "data/derived/claims/soch_coding_2026-11-04.json"

ARTIFACT = re.compile(r"video|clip|footage|image|photo|ai-generated|deepfake", re.I)


def _valence(title: str) -> str:
    low = title.lower()
    pakistan_flattered = any(
        phrase in low
        for phrase in (
            "rafale",
            "indian jet",
            "indian fighter",
            "shivangi",
            "incapable",
            "indian army",
            "leaving india",
        )
    )
    india_flattered = any(
        phrase in low
        for phrase in (
            "karachi",
            "shehbaz",
            "defeat",
            "nur khan",
            "bahawalpur",
            "sialkot",
            "islamabad",
            "harop",
            "khawaja asif",
        )
    )
    if india_flattered and not pakistan_flattered:
        return "pro_india"
    if pakistan_flattered and not india_flattered:
        return "pro_pakistan"
    return "neutral"


def code_title(title: str) -> dict:
    if ARTIFACT.search(title):
        return {
            "is_claim": True,
            "falsity_scope": "artifact",
            "text_encodable": False,
            "valence": _valence(title),
            "in_survival_set": False,
            "reason": "The title is about a video, clip, image, or AI clip. The artifact is what was checked. It is not a sentence for the survival set until someone watches it.",
        }
    return {
        "is_claim": True,
        "falsity_scope": "statement",
        "text_encodable": True,
        "valence": _valence(title),
        "in_survival_set": True,
        "reason": "The title states a checkable claim and does not say the item is a video or an image. This is a title reading, not a reading of the article.",
    }


def main() -> None:
    census = json.loads(SRC.read_text())
    rows = []
    for row in census["rows"]:
        if row.get("in_window") is not True:
            continue
        title = re.sub(r"\s+-\s+Soch Fact Check$", "", row.get("title") or "")
        coded = code_title(title)
        coded.update({"title": title, "published": row.get("published"), "url": row.get("url"), "user_verified": False})
        rows.append(coded)
    survival = [row for row in rows if row["in_survival_set"]]
    payload = {
        "what_this_is": (
            "Title-level codes for Soch Fact Check pages dated 22 Apr–30 Jun 2025. "
            "Not part of the signed 23 October set. user_verified is false. "
            "AFP Fact Check returned HTTP 403 and is not included."
        ),
        "n_in_window": len(rows),
        "n_artifact": sum(1 for row in rows if row["falsity_scope"] == "artifact"),
        "n_statement": len(survival),
        "valence_among_statements": {
            "pro_india": sum(1 for row in survival if row["valence"] == "pro_india"),
            "pro_pakistan": sum(1 for row in survival if row["valence"] == "pro_pakistan"),
            "neutral": sum(1 for row in survival if row["valence"] == "neutral"),
        },
        "rows": rows,
        "user_verified": False,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: payload[k] for k in ("n_in_window", "n_artifact", "n_statement", "valence_among_statements")}))


if __name__ == "__main__":
    main()
