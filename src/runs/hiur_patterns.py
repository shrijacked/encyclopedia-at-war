"""Hindi and Urdu search words taken from sentences already on the stored pages.

A pattern is kept only when every word sits in one plain sentence. A name that
never appears is not_on_page. Nothing is invented, and the signed scan is not edited.
user_verified stays false.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import CLAIMS_DIR, RAW
from src.runs.assertion_scan import STATEMENTS, scrub
from src.sentences import iter_revisions, plain_sentences

OUT = CLAIMS_DIR / "hiur_patterns_2026-11-06.json"

# Words copied from the English proposition. Every word in a group must occur
# in the same sentence. L020 and L038 already have patterns and are not here.
NEEDLES = {
    "L017": [["delhi", "mumbai", "closed"], ["delhi", "mumbai", "closure"]],
    "L018": [["jaipur", "airport"], ["jaipur", "explosion"], ["jaipur", "blast"]],
    "L019": [["jaishankar", "satellite"]],
    "L022": [["surrender"]],
    "L023": [["qari", "iqbal"], ["qari", "kotli"]],
    "L024": [["munir", "resigned"]],
    "L033": [["u-turn"], ["changed his tune"]],
    "L036": [["250th"], ["anniversary parade"]],
    "L039": [["flying lessons"], ["trump", "rafale"]],
    "L041": [["hazira"], ["adani", "port"]],
    "L061": [["infographic"]],
    "L077": [["kataria"]],
    "L084": [["did not target civilians"], ["only military", "civilian"]],
    "L089": [["admitted defeat"]],
    "L097": [["radiation leak"]],
    "L098": [["shivangi"]],
    "L099": [["apologised"], ["apologized"]],
    "L103": [["hillary"], ["ransomware"]],
    "L105": [["telegraph"]],
    "L108": [["isi", "hack"]],
    "L109": [["pahalgam", "religion"]],
    "L111": [["king of the skies"]],
    "L113": [["kirana", "fallout"], ["kirana", "department of energy"]],
}


def first_attested(revisions: list[dict], groups: list[list[str]]) -> dict | None:
    """The first plain sentence that contains one whole group."""
    for revision in revisions:
        text = revision.get("content")
        if not text:
            continue
        lowered = text.lower()
        pending = [group for group in groups if all(term in lowered for term in group)]
        if not pending:
            continue
        for sentence in plain_sentences(text):
            sentence_lower = sentence.lower()
            for group in pending:
                if all(term in sentence_lower for term in group):
                    return {
                        "patterns": [group],
                        "sentence": scrub(sentence),
                        "timestamp": revision.get("timestamp"),
                    }
    return None


def pages() -> list[tuple[str, str, Path]]:
    found = []
    for path in sorted(RAW.glob("*.json")):
        name = path.name
        if name.startswith(("tags__", "talk", "protection__", "user")):
            continue
        edition = name.split("__", 1)[0]
        if edition not in {"hi", "ur"}:
            continue
        title = name.split("__", 1)[1][: -len(".json")]
        found.append((edition, title, path))
    return found


def search_page(edition: str, title: str, path: Path) -> list[dict]:
    """One pass. A line is recorded once, at the first sentence that holds a group."""
    remaining = set(NEEDLES)
    hits = []
    for revision in iter_revisions(path):
        if not remaining:
            break
        text = revision.get("content")
        if not text:
            continue
        lowered = text.lower()
        due = []
        for line_id in remaining:
            groups = [group for group in NEEDLES[line_id] if all(term in lowered for term in group)]
            if groups:
                due.append((line_id, groups))
        if not due:
            continue
        sentences = [(sentence, sentence.lower()) for sentence in plain_sentences(text)]
        found_now = []
        for line_id, groups in due:
            for sentence, sentence_lower in sentences:
                matched = next((group for group in groups if all(term in sentence_lower for term in group)), None)
                if matched is None:
                    continue
                found_now.append(line_id)
                hits.append(
                    {
                        "line_id": line_id,
                        "edition": edition,
                        "page": title,
                        "patterns": [matched],
                        "sentence": scrub(sentence),
                        "timestamp": revision.get("timestamp"),
                        "user_verified": False,
                    }
                )
                break
        remaining.difference_update(found_now)
    return hits


def main() -> None:
    propositions = {row["line_id"]: row["proposition"] for row in STATEMENTS}
    by_line: dict[str, list] = {line_id: [] for line_id in NEEDLES}
    for edition, title, path in pages():
        print(f"page {edition} {title}", flush=True)
        for hit in search_page(edition, title, path):
            by_line[hit["line_id"]].append(hit)
    rows = []
    for line_id in NEEDLES:
        hits = by_line[line_id]
        rows.append(
            {
                "line_id": line_id,
                "proposition": propositions.get(line_id),
                "status": "attested" if hits else "not_on_page",
                "hits": hits,
                "user_verified": False,
            }
        )
        print(line_id, rows[-1]["status"], len(hits), flush=True)
    payload = {
        "what_this_is": (
            "Hindi and Urdu search words copied from a sentence on a stored page. "
            "not_on_page means the English words were not in any sentence. "
            "user_verified is false. The signed 23 October scan was not edited."
        ),
        "user_verified": False,
        "n_attested": sum(1 for row in rows if row["status"] == "attested"),
        "n_not_on_page": sum(1 for row in rows if row["status"] == "not_on_page"),
        "rows": rows,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"n_attested": payload["n_attested"], "n_not_on_page": payload["n_not_on_page"]}))


if __name__ == "__main__":
    main()
