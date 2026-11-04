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


# Explicit title readings. A title that only says a video or a photo was
# mislabeled is an artifact. Valence is who the false claim flattered.
# user_verified stays false: the articles were not read.
EXPLICIT = {
    "harop": ("statement", "pro_india", False),
    "fake video of dg": ("artifact", "neutral", False),
    "shehbaz sharif accepting": ("artifact", "pro_india", False),
    "shehbaz sharif": ("statement", "pro_india", True),
    "major destruction": ("artifact", "pro_pakistan", False),
    "beirut": ("artifact", "neutral", False),
    "ayesha farooq": ("artifact", "neutral", False),
    "aurangzeb": ("statement", "pro_india", True),
    "gaza bombardment": ("artifact", "pro_india", False),
    "sialkot": ("artifact", "pro_india", False),
    "trump did not mock": ("statement", "pro_india", True),
    "rafale jet shot down": ("artifact", "pro_pakistan", False),
    "nur khan": ("artifact", "pro_india", False),
    "faisal mosque": ("statement", "pro_india", True),
    "leaving india": ("artifact", "pro_india", False),
    "karachi port": ("statement", "pro_india", True),
    "gaza airstrikes": ("artifact", "pro_india", False),
    "bahawalpur": ("statement", "pro_pakistan", True),
    "khawaja asif": ("statement", "pro_pakistan", True),
    "warn pakistan": ("statement", "neutral", False),
    "mvs kumar": ("statement", "pro_pakistan", True),
    "evacuation": ("statement", "pro_india", True),
    "gunfire": ("artifact", "neutral", False),
    "koral": ("artifact", "neutral", False),
    "incapable": ("statement", "pro_pakistan", True),
    "ai-generated": ("artifact", "pro_pakistan", False),
    "china": ("statement", "neutral", True),
    "pti protest": ("artifact", "neutral", False),
    "border skirmishes": ("artifact", "neutral", False),
    "resignations": ("statement", "pro_india", True),
    "pahalgam victim": ("artifact", "neutral", False),
    "pulwama": ("statement", "pro_india", True),
    "image does not show": ("artifact", "pro_pakistan", False),
    "shivangi": ("statement", "pro_pakistan", True),
    "lahore airport": ("statement", "pro_india", True),
}


def code_title(title: str) -> dict:
    low = title.lower()
    match = None
    for key, value in EXPLICIT.items():
        if key in low:
            match = value
            break
    if match is None:
        return {
            "is_claim": False,
            "falsity_scope": "unread",
            "text_encodable": False,
            "valence": "neutral",
            "in_survival_set": False,
            "reason": "This title is not in the explicit list. It is not coded.",
        }
    scope, valence, survival = match
    return {
        "is_claim": True,
        "falsity_scope": scope,
        "text_encodable": scope == "statement",
        "valence": valence,
        "in_survival_set": survival,
        "reason": (
            "Coded from the title on 5 November 2026. "
            "A video, clip, image, or passed-off footage is an artifact. "
            "The article text was not read. user_verified is false."
        ),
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
