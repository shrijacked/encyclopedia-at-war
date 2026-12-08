"""Agree, conflict, and inconclusive cells from the signed files only.

Does not read Wikipedia again and does not edit the signed files.
A missing sentence is not an agreement.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCAN = ROOT / "data/derived/claims/assertion_scan_2026-10-23.json"
CODING = ROOT / "data/derived/claims/claim_coding_2026-10-23.json"
HITS = ROOT / "data/derived/claims/match_review_2026-10-23.json"
OUT = ROOT / "data/derived/claims/source_agreement_2026-11-19.json"


def source_agreement() -> dict:
    scan = json.loads(SCAN.read_text())
    coding = json.loads(CODING.read_text())
    hits = json.loads(HITS.read_text())
    summary = coding["summary"]
    conflict_ids = list(scan["lines_ever_asserted"])
    no_sentence = scan["n_statements"] - len(conflict_ids)
    return {
        "what_this_is": (
            "Where a fact-checker and the Wikipedia page meet, using the signed "
            "assertion scan and the signed coding summary. A line with no stated "
            "sentence is not an agreement. user_verified is false on this file "
            "because it is a rearrangement, not a new reading."
        ),
        "user_verified": False,
        "conflict_page_stated_as_fact": {
            "n": len(conflict_ids),
            "line_ids": conflict_ids,
            "clocks": scan["n_episodes"],
            "label": "conflict",
        },
        "factchecker_false_no_wikipedia_sentence": {
            "n": no_sentence,
            "of": scan["n_statements"],
            "label": "no Wikipedia sentence, so no agreement and no conflict",
        },
        "disputed_inconclusive": {
            "n": summary["scope_among_claims"]["disputed"],
            "label": "inconclusive",
        },
        "outside_this_table": {
            "not_a_claim": summary["is_claim_false"],
            "artifact": summary["scope_among_claims"]["artifact"],
        },
        "keyword_hits_not_a_reading_of_all_113": {
            "n": hits["n_hits"],
            "verdicts": hits["verdict_counts"],
        },
    }


def main() -> None:
    payload = source_agreement()
    conflict = payload["conflict_page_stated_as_fact"]
    if conflict["line_ids"] != ["L020", "L038"] or conflict["n"] != 2 or conflict["clocks"] != 4:
        raise SystemExit(f"Conflict cell is not the signed scan: {conflict}")
    if payload["factchecker_false_no_wikipedia_sentence"]["n"] != 23:
        raise SystemExit("The no-sentence cell is not 23.")
    if payload["disputed_inconclusive"]["n"] != 11:
        raise SystemExit("The inconclusive cell is not 11.")
    if payload["outside_this_table"] != {"not_a_claim": 22, "artifact": 33}:
        raise SystemExit("The outside counts moved.")
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(OUT)


if __name__ == "__main__":
    main()
