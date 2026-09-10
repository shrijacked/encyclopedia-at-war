"""Claim→revision keyword matching. Every hit stays UNVERIFIED until the user says so.

F3/F2: insertion/contest/removal timestamps are stored at second precision
so the first-24h checkpoint and still-alive census can be computed.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from src.config import CENSUS_AS_OF, DERIVED
from src.preprocess import is_revert_summary
from src.survival import event_row


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower())


def first_hit(revisions: list[dict], patterns: list[str]) -> dict | None:
    compiled = [re.compile(p, re.I) for p in patterns]
    for rev in revisions:
        text = rev.get("content")
        if not text:
            continue
        blob = _normalize(text)
        if all(c.search(blob) for c in compiled):
            return {
                "revid": rev.get("revid"),
                "timestamp": rev.get("timestamp"),
                "user_anon": None,
            }
    return None


def last_presence_then_gone(revisions: list[dict], patterns: list[str]) -> tuple[dict | None, dict | None]:
    """Last revision that still matches, and the first later one that does not."""
    compiled = [re.compile(p, re.I) for p in patterns]
    last_present = None
    for i, rev in enumerate(revisions):
        text = rev.get("content")
        if text is None:
            continue
        blob = _normalize(text)
        present = all(c.search(blob) for c in compiled)
        if present:
            last_present = {"revid": rev.get("revid"), "timestamp": rev.get("timestamp"), "index": i}
        elif last_present is not None and i > last_present["index"]:
            return last_present, {"revid": rev.get("revid"), "timestamp": rev.get("timestamp")}
    return last_present, None


def first_contest(revisions: list[dict], inserted_revid: int) -> dict | None:
    seen = False
    for rev in revisions:
        if rev.get("revid") == inserted_revid:
            seen = True
            continue
        if not seen:
            continue
        comment = rev.get("comment") or ""
        content = rev.get("content") or ""
        if is_revert_summary(comment) or "{{cn}}" in content.lower() or "{{citation needed" in content.lower():
            return {"revid": rev.get("revid"), "timestamp": rev.get("timestamp")}
    return None


def match_claim_on_bundle(claim: dict, bundle: dict) -> dict:
    patterns = claim["patterns"]
    revs = bundle.get("revisions") or []
    insert = first_hit(revs, patterns)
    last_present, gone = last_presence_then_gone(revs, patterns)
    contest = first_contest(revs, insert["revid"]) if insert else None
    removed_at = None
    if insert and gone and last_present:
        removed_at = gone["timestamp"]
    # still present at last content revision → no removal
    row = event_row(
        claim_id=claim["claim_id"],
        edition=bundle.get("edition"),
        inserted_at=insert["timestamp"] if insert else None,
        contested_at=contest["timestamp"] if contest else None,
        removed_at=removed_at,
        census_at=CENSUS_AS_OF,
    )
    row.update(
        {
            "article": bundle.get("title"),
            "insert_revid": insert["revid"] if insert else None,
            "patterns": patterns,
            "source_url": claim.get("source_url"),
            "claim_text": claim.get("claim_text"),
            "content_revisions_scanned": sum(1 for r in revs if r.get("content") is not None),
        }
    )
    return row


def load_pilot_claims() -> list[dict]:
    """Only claims written to this file from fetched fact-check titles.

    The user must verify this list. Matching does not invent new claims.
    """
    path = DERIVED / "pilot_claims.json"
    if not path.exists():
        return []
    return json.loads(path.read_text())


def write_pilot_claims_from_scope(scope: dict, n: int = 10) -> list[dict]:
    """Build ≤10 keyword claims from scoped page titles. Still UNVERIFIED."""
    claims = []
    for i, row in enumerate(scope.get("rows") or []):
        if row.get("http") != 200 or not row.get("title"):
            continue
        title = row["title"]
        # keywords: keep tokens that can appear in encyclopedia prose
        tokens = re.findall(r"[A-Za-z][A-Za-z\-']{3,}", title)
        stop = {
            "this", "that", "with", "from", "video", "shared", "after", "over",
            "live", "news", "fact", "check", "fake", "falsely", "false",
            "claims", "claim", "report", "india", "indian", "pakistan",
            "operation", "sindoor", "about", "while", "being", "does",
        }
        keep = [t.lower() for t in tokens if t.lower() not in stop][:4]
        if len(keep) < 2:
            continue
        claims.append(
            {
                "claim_id": f"pilot_{len(claims)+1:02d}",
                "claim_text": title,
                "source_url": row["url"],
                "outlet": row.get("outlet"),
                "text_encodable_guess": row.get("text_encodable_guess"),
                "patterns": keep[:3],
                "user_verified": False,
                "note": "Patterns taken from the fact-check TITLE, not from a human-coded claim sentence. User must replace with the actual false claim wording.",
            }
        )
        if len(claims) >= n:
            break
    (DERIVED / "pilot_claims.json").write_text(json.dumps(claims, ensure_ascii=False, indent=2))
    return claims


def match_all(claims: list[dict], bundles: list[dict]) -> list[dict]:
    rows = []
    for claim in claims:
        for bundle in bundles:
            if bundle.get("missing"):
                continue
            rows.append(match_claim_on_bundle(claim, bundle))
    path = DERIVED / "pilot_claim_matches.csv"
    import pandas as pd

    pd.DataFrame(rows).to_csv(path, index=False)
    (DERIVED / "pilot_claim_matches.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2))
    return rows
