"""Who the seven timed true sentences flatter. Unsigned. Not part of the signed 25."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/derived/claims/true_side_2026-11-19.json"

# Locked to the codebook: who the sentence flatters, not who wrote it.
ROWS = (
    {"line_id": "T04", "unchanged_seconds": 5014.0, "side": "neither",
     "sentence": "india expelled pakistani diplomats, suspended visas for pakistanis, and suspended the indus waters treaty."},
    {"line_id": "T10", "unchanged_seconds": 1104.0, "side": "neither",
     "sentence": "trump announced that india and pakistan had agreed to a ceasefire."},
    {"line_id": "T10", "unchanged_seconds": 15762.0, "side": "neither",
     "sentence": "both foreign ministers confirmed a ceasefire."},
    {"line_id": "T09", "unchanged_seconds": 1689.0, "side": "neither",
     "sentence": "the attari border was closed and pakistani visas were cancelled."},
    {"line_id": "T04", "unchanged_seconds": 145.0, "side": "neither",
     "sentence": "india suspends the indus waters treaty."},
    {"line_id": "T03", "unchanged_seconds": 234430.0, "side": "india",
     "sentence": "india accused pakistan of supporting cross-border terrorism."},
    {"line_id": "T02", "unchanged_seconds": 152.0, "side": "pakistan",
     "sentence": "trf denied the attack and blamed indian cyber-intelligence."},
)


def true_side() -> dict:
    counts = {"india": 0, "pakistan": 0, "neither": 0}
    for row in ROWS:
        counts[row["side"]] += 1
    return {
        "what_this_is": (
            "Unsigned reading of who each timed true sentence flatters. "
            "Not part of the signed 25. user_verified is false."
        ),
        "user_verified": False,
        "n": len(ROWS),
        "counts": counts,
        "rows": list(ROWS),
    }


def main() -> None:
    payload = true_side()
    if payload["counts"] != {"india": 1, "pakistan": 1, "neither": 5}:
        raise SystemExit(f"Side counts moved: {payload['counts']}")
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(OUT)


if __name__ == "__main__":
    main()
