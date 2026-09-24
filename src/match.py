"""Claim→revision keyword matching. Every hit stays UNVERIFIED until the user says so.

F3/F2: insertion/contest/removal timestamps are stored at second precision
so the first-24h checkpoint and still-alive census can be computed.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from src.config import CENSUS_AS_OF, PILOT_DIR
from src.preprocess import is_revert_summary
from src.survival import event_row


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower())


_DENIAL = re.compile(
    r"discredited|false reports?|unverified|misinformation|fact[- ]check|"
    r"debunk(?:ed)?|rumou?rs?|circulated stories|widely circulated|fog of war",
    re.I,
)


def phrase_regex(phrase: str) -> re.Pattern:
    """Whole-word phrase. Short tokens stay exact so 'coup' does not match 'couple'.

    Longer tokens allow a suffix so 'surrender' matches 'surrendered'.
    """
    parts = []
    for word in phrase.split():
        escaped = re.escape(word)
        if len(word) <= 5:
            parts.append(rf"\b{escaped}\b")
        else:
            parts.append(rf"\b{escaped}\w*\b")
    return re.compile(r"\W+".join(parts), re.I)


def pattern_groups(patterns: list) -> list[list[str]]:
    """A list of lists is OR-of-AND. A flat list is one AND group."""
    if patterns and isinstance(patterns[0], (list, tuple)):
        return [list(group) for group in patterns]
    return [list(patterns)]


def _compiled_groups(patterns: list) -> list[list[re.Pattern]]:
    return [[phrase_regex(phrase) for phrase in group] for group in pattern_groups(patterns)]


def _matching_cluster(blob: str, compiled: list[list[re.Pattern]], window: int = 500):
    """Start and end of the first OR-group whose AND-terms fall inside `window`."""
    from itertools import product

    for group in compiled:
        found = [list(cre.finditer(blob))[:40] for cre in group]
        if any(not hits for hits in found):
            continue
        for combo in product(*found):
            starts = [match.start() for match in combo]
            if max(starts) - min(starts) <= window:
                return min(starts), max(match.end() for match in combo)
    return None


def _matches(blob: str, compiled: list[list[re.Pattern]]) -> bool:
    return _matching_cluster(blob, compiled) is not None


def first_hit(revisions: list[dict], patterns: list) -> dict | None:
    compiled = _compiled_groups(patterns)
    for rev in revisions:
        text = rev.get("content")
        if not text:
            continue
        if _matches(_normalize(text), compiled):
            return {
                "revid": rev.get("revid"),
                "timestamp": rev.get("timestamp"),
                "user_anon": None,
            }
    return None


def last_presence_then_gone(revisions: list[dict], patterns: list) -> tuple[dict | None, dict | None]:
    """Last matching revision, and the next revision only if the phrase stays gone.

    A gap that the phrase returns from is not a removal.
    """
    compiled = _compiled_groups(patterns)
    last_present = None
    for i, rev in enumerate(revisions):
        text = rev.get("content")
        if text is None:
            continue
        if _matches(_normalize(text), compiled):
            last_present = {"revid": rev.get("revid"), "timestamp": rev.get("timestamp"), "index": i}
    if last_present is None:
        return None, None
    for rev in revisions[last_present["index"] + 1 :]:
        if rev.get("content") is None:
            continue
        return last_present, {"revid": rev.get("revid"), "timestamp": rev.get("timestamp")}
    return last_present, None


def mention_frame(text: str, needle: str, at: int | None = None) -> str:
    """Keyword frame only. Not a human reading of the sentence.

    `at` is the match start. Without it, the first match of `needle` is used.
    """
    if at is None:
        match = phrase_regex(needle).search(text)
        if match is None:
            return "stated_as_fact"
        at = match.start()
    heading_at = text.rfind("==", 0, at)
    if heading_at >= 0:
        heading = text[heading_at : heading_at + 80]
        if re.search(r"misinformation|falsehood|fact[- ]check|rumou?r", heading, re.I):
            return "mentioned_as_false"
    window = text[max(0, at - 400) : at + 400]
    if _DENIAL.search(window):
        return "mentioned_as_false"
    return "stated_as_fact"


def frame_and_snippet(text: str, patterns: list) -> tuple[str, str]:
    cluster = _matching_cluster(text, _compiled_groups(patterns))
    if cluster is None:
        return "", ""
    start, end = cluster
    snippet = re.sub(r"\s+", " ", text[max(0, start - 140) : end + 180]).strip()
    heading_at = text.rfind("==", 0, start)
    if heading_at >= 0:
        heading = text[heading_at : heading_at + 80]
        if re.search(r"misinformation|falsehood|fact[- ]check|rumou?r", heading, re.I):
            return "mentioned_as_false", snippet
    window = text[max(0, start - 400) : end + 400]
    if _DENIAL.search(window):
        return "mentioned_as_false", snippet
    return "stated_as_fact", snippet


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
    patterns = claim.get("pattern_groups") or claim["patterns"]
    revs = bundle.get("revisions") or []
    insert = first_hit(revs, patterns)
    last_present, gone = last_presence_then_gone(revs, patterns)
    contest = first_contest(revs, insert["revid"]) if insert else None
    removed_at = None
    if insert and gone and last_present:
        removed_at = gone["timestamp"]
    frame = ""
    snippet = ""
    if insert:
        inserted = next(r for r in revs if r.get("revid") == insert["revid"])
        frame, snippet = frame_and_snippet(inserted.get("content") or "", patterns)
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
            "mention_frame": frame,
            "match_snippet": snippet,
        }
    )
    return row


def load_pilot_claims() -> list[dict]:
    """Only claims written to this file from fetched fact-check titles.

    The user must verify this list. Matching does not invent new claims.
    """
    path = PILOT_DIR / "pilot_claims.json"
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
    (PILOT_DIR / "pilot_claims.json").write_text(json.dumps(claims, ensure_ascii=False, indent=2))
    return claims


def match_all(claims: list[dict], bundles: list[dict]) -> list[dict]:
    rows = []
    for claim in claims:
        for bundle in bundles:
            if bundle.get("missing"):
                continue
            rows.append(match_claim_on_bundle(claim, bundle))
    path = PILOT_DIR / "pilot_claim_matches.csv"
    import pandas as pd

    pd.DataFrame(rows).to_csv(path, index=False)
    (PILOT_DIR / "pilot_claim_matches.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2))
    return rows
