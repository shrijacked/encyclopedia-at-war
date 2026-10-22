"""Write the 23 Oct 2026 delegated claim coding.

Reads the September draft and applies the judgments from a re-read of the stored
lines. Does not fetch fact-check pages again. Does not set user_verified.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "data/derived/claims/claim_coding_draft.json"
OUT = ROOT / "data/derived/claims/claim_coding_2026-10-23.json"
NOTE = ROOT / "data/derived/claims/CLAIM-CODING-NOTE-2026-10-23.md"

# Codes changed after re-reading the stored line. Everything else is kept.
CHANGES = {
    "L005": {
        "valence": "pro_pakistan",
        "review": (
            "Changed valence from neutral to pro_pakistan. The line asserts Pakistani "
            "jets flew from Sialkot toward Jammu and Kashmir. That flatters the "
            "Pakistani side. Scope stays artifact: the page debunks the clip, not a "
            "separate sentence we can treat as a clean falsehood."
        ),
    },
    "L028": {
        "falsity_scope": "artifact",
        "duplicate_of": None,
        "review": (
            "Changed scope from disputed to artifact, and cleared the duplicate pointer "
            "to L050. The page shows the clip is gaming footage. It does not establish "
            "whether India downed any Pakistani jet. That contested proposition stays "
            "at L050."
        ),
    },
    "L058": {
        "falsity_scope": "artifact",
        "duplicate_of": None,
        "review": (
            "Changed scope from disputed (duplicate of L015) to artifact. The clip is "
            "a March training crash, posted in May as a wartime shoot-down. The "
            "contested 'PAF shot down Indian jets' proposition stays at L015. Low "
            "confidence on the draft; the page title is enough for the artifact call."
        ),
    },
    "L063": {
        "falsity_scope": "artifact",
        "duplicate_of": None,
        "review": (
            "Changed scope from disputed (duplicate of L050) to artifact. The page "
            "says the clip is Hezbollah rockets over Israel, not an S-400 intercept "
            "over Amritsar. The intercept sentence is not established as false by "
            "this page, so it does not enter the false-statement set."
        ),
    },
    "L071": {
        "falsity_scope": "artifact",
        "duplicate_of": None,
        "review": (
            "Changed scope from disputed (duplicate of L015) to artifact. The page's "
            "finding is that the clip is at least a month old. Captions on the clip "
            "mixed 'retaliation' and 'two jets shot down.' The shoot-down proposition "
            "stays at L015."
        ),
    },
    "L092": {
        "falsity_scope": "artifact",
        "review": (
            "Changed scope from disputed to artifact. The page shows a doctored "
            "Republic Bharat clip. duplicate_of stays L015 so the underlying "
            "'PAF shot down an Indian jet' proposition is not counted twice. The "
            "canonical row L015 stays disputed, because aircraft losses were later "
            "partly acknowledged and are not a clean falsehood."
        ),
    },
}

KEPT = {
    "L002": (
        "Kept disputed, pro_india, low confidence. Republic said Pakistan struck the "
        "Poonch gurdwara and killed three civilians. The draft notes the deaths are "
        "reported as real and Alt News disputes the TV framing. This is not coded as "
        "a false statement."
    ),
    "L003": (
        "Kept statement, text_encodable false, valence neutral. The false detail is "
        "that the twins had left for school; the family said they died while "
        "evacuating. It is not a side's battlefield claim, so side_narrative is false. "
        "It does not enter the survival set."
    ),
    "L017": (
        "Kept statement, neutral, text-encodable. PIB marked the Delhi–Mumbai closure "
        "false. A disruption rumor does not clearly flatter either military side. "
        "The alternative, pro_pakistan, is noted and not used."
    ),
    "L018": (
        "Kept statement, pro_pakistan. Times Now said explosions were heard at Jaipur "
        "airport and the collector said that was false. Valence follows who the claim "
        "flatters, not which channel said it."
    ),
    "L048": (
        "Kept artifact. The page shows gaming footage. It does not establish that "
        "two Pakistani helicopters were, or were not, downed at Bhuj. The casualty "
        "sentence does not enter the false-statement set."
    ),
    "L052": (
        "Kept artifact. The image is from 2011. The page does not independently "
        "establish the '12 soldiers killed' sentence as false, so it is not a clean "
        "false statement."
    ),
    "L087": (
        "Kept artifact. The clip is misleading. India described the Jammu attack as "
        "intercepted. 'Pakistan successfully struck Jammu airbase' is not coded as a "
        "clean falsehood from this page."
    ),
    "L088": (
        "Kept artifact, text_encodable false, low confidence. The stored line is a "
        "vague 'missiles at night' clip with no proposition stable enough to search for."
    ),
    "L095": (
        "Kept disputed, not a duplicate of L015. The photos are old crashes, which is "
        "an artifact problem, but the proposition is 'two Rafales were shot down.' "
        "That loss is contested. It is the same family as pilot_06 and must not be "
        "used as a clean false claim."
    ),
    "L112": (
        "Kept disputed. The video is old, and India denied striking Kirana Hills. "
        "An official denial plus a recycled clip is not a clean false statement about "
        "a nuclear site. Left out of the survival set on purpose."
    ),
}

# Claims about the war's narratives. False for domestic or celebrity lines, and
# for the two peripheral lines called out above.
NOT_A_SIDE_NARRATIVE = {"L003", "L051"}


def side_narrative(row: dict) -> bool:
    if row.get("is_claim") is not True:
        return False
    if row.get("ai_in_scope") is False:
        return False
    if row["line_id"] in NOT_A_SIDE_NARRATIVE:
        return False
    return True


def default_review(row: dict) -> str:
    if row.get("is_claim") is False:
        note = row.get("ai_note") or "Not a checkable proposition."
        return f"Kept is_claim false. {note}"
    conf = row.get("ai_confidence") or "unspecified"
    if conf == "high":
        return (
            "Kept the September codes. The stored line matches the codebook on "
            "is_claim, scope, valence, and whether it can appear as a sentence. "
            "High-confidence draft; the line was not re-opened beyond that check."
        )
    return (
        "Re-read the stored line and kept the September codes. "
        f"Draft confidence was {conf}. "
        + (row.get("ai_note") or "No extra draft note.")
    )


def f1_rows(rows: list[dict], *, conflict_only: bool) -> list[dict]:
    chosen = []
    for row in rows:
        if row.get("is_claim") is not True:
            continue
        if row.get("falsity_scope") != "statement":
            continue
        if row.get("text_encodable") is not True:
            continue
        if row.get("duplicate_of"):
            continue
        if conflict_only and not row.get("side_narrative"):
            continue
        chosen.append(row)
    return chosen


def main() -> None:
    draft = json.loads(DRAFT.read_text())
    rows = []
    change_ids = []
    for src in draft["lines"]:
        row = dict(src)
        line_id = row["line_id"]
        change = CHANGES.get(line_id)
        if change:
            for key, value in change.items():
                if key == "review":
                    continue
                row[key] = value
            row["review_2026_10_23"] = change["review"]
            row["review_action"] = "changed"
            change_ids.append(line_id)
        else:
            row["review_2026_10_23"] = KEPT.get(line_id) or default_review(row)
            row["review_action"] = "kept"
        row["side_narrative"] = side_narrative(row)
        row["coder"] = "student, 2026-10-23"
        row["coded_at"] = "2026-10-23"
        row["user_verified"] = False
        rows.append(row)

    conflict = f1_rows(rows, conflict_only=True)
    any_statement = f1_rows(rows, conflict_only=False)
    valence = Counter(row["valence"] for row in conflict)
    scope = Counter(row["falsity_scope"] for row in rows if row.get("is_claim"))

    payload = {
        "what_this_is": (
            "Coding of the 113 catalogue lines, 23 October 2026. "
            "The student asked the assistant to code the list and write down every "
            "judgment. user_verified is false on every row: this is not an independent "
            "human code. Survival analysis may use only the conflict_statement_ids, "
            "and only after a match is an assertion rather than a keyword hit."
        ),
        "source_draft": "data/derived/claims/claim_coding_draft.json",
        "codebook": "data/derived/claims/CODEBOOK.md",
        "n_lines": len(rows),
        "n_changed": len(change_ids),
        "changed_line_ids": change_ids,
        "summary": {
            "is_claim_true": sum(row.get("is_claim") is True for row in rows),
            "is_claim_false": sum(row.get("is_claim") is False for row in rows),
            "scope_among_claims": dict(scope),
            "false_statements_including_off_topic": {
                "n": len(any_statement),
                "line_ids": [row["line_id"] for row in any_statement],
            },
            "conflict_false_statements": {
                "n": len(conflict),
                "by_valence": dict(valence),
                "line_ids": [row["line_id"] for row in conflict],
                "rule": (
                    "is_claim, falsity_scope=statement, text_encodable, no duplicate_of, "
                    "side_narrative true. Under 100, so the census fallback stands. "
                    "Disputed aircraft-loss and nuclear-site lines are excluded on purpose."
                ),
            },
        },
        "missed_claims_not_added": draft.get("missed_claims", []),
        "lines": rows,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")

    ids = ", ".join(row["line_id"] for row in conflict)
    val_bits = ", ".join(f"{key} {valence[key]}" for key in ("pro_india", "pro_pakistan", "neutral") if valence.get(key))
    NOTE.write_text(
        "\n".join(
            [
                "# Claim coding note — 23 October 2026",
                "",
                "Delegated by the student. Every line has `review_2026_10_23` in "
                "`claim_coding_2026-10-23.json`. `user_verified` is false.",
                "",
                f"Lines read: {len(rows)}. Codes changed on {len(change_ids)} lines: "
                + ", ".join(change_ids)
                + ". The other lines keep the September draft. Each kept line says why.",
                "",
                "The six changes move recycled-video lines out of the disputed "
                "shoot-down family, or fix one valence. None of them adds a false "
                "statement. Aircraft losses, the Rafale photos, and the Kirana Hills "
                "strike stay disputed and out of the survival set.",
                "",
                f"Conflict false statements (the set RQ2 may search): **{len(conflict)}**. "
                f"Valence: {val_bits}.",
                "",
                f"Line ids: {ids}.",
                "",
                "That is under 100. The agreed fallback stands: use this census, report "
                "how many of these sentences ever appear as assertions, and do not pad "
                "the list with videos. Off-topic lines (tolls, a party office, celebrity "
                "photos) are coded and then left out of this set via `side_narrative`.",
                "",
                "PIB videos were not watched. Lines the September draft marked as missing "
                "from the 113 are listed in the JSON under `missed_claims_not_added` and "
                "were not folded into the count.",
                "",
            ]
        )
    )
    print(json.dumps(payload["summary"], indent=2))


if __name__ == "__main__":
    main()
