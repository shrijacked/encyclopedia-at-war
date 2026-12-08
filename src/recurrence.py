"""Whether a later edit says something similar to an earlier claim wording.

Persistence is how long one wording stayed. This module is a different
question: do a few claims come back in later revisions. It is an exploratory
proxy. It is not a measure of travel between readers. At most five claims.
"""

from __future__ import annotations

import json
from pathlib import Path

from src.longevity import descriptive_middle, holding_sentence
from src.textprep import tokens

MAX_CLAIMS = 5
JACCARD_MIN = 0.5
COSINE_MIN = 0.75
BANNED_KEYS = frozenset({"spread", "propagation", "retweet", "virality"})
BANNED_WORDS = ("spread", "propagation", "retweet", "virality")


def jaccard(left: str, right: str) -> float:
    left_tokens = set(tokens(left))
    right_tokens = set(tokens(right))
    if not left_tokens and not right_tokens:
        return 1.0
    union = left_tokens | right_tokens
    if not union:
        return 0.0
    return len(left_tokens & right_tokens) / len(union)


def is_similar(left: str, right: str, cosine: float | None = None) -> bool:
    if jaccard(left, right) >= JACCARD_MIN:
        return True
    return cosine is not None and cosine >= COSINE_MIN


def reject_banned(payload: dict) -> None:
    """Raise if a banned word is a key or appears anywhere in the JSON text."""

    def walk(obj) -> None:
        if isinstance(obj, dict):
            for key, value in obj.items():
                if str(key).lower() in BANNED_KEYS:
                    raise ValueError(key)
                walk(value)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    walk(payload)
    text = json.dumps(payload).lower()
    for word in BANNED_WORDS:
        if word in text:
            raise ValueError(word)


def select_claims(longevity: dict) -> list[dict]:
    """L020, then L038, then up to three true rows that have a holding sentence."""
    chosen: list[dict] = []
    false_rows = longevity.get("false_episodes") or []
    for line_id in ("L020", "L038"):
        rows = [row for row in false_rows if row.get("line_id") == line_id]
        if not rows:
            continue
        chosen.append(
            {
                "line_id": line_id,
                "kind": "false",
                "page": rows[0].get("page"),
                "edition": rows[0].get("edition"),
                "episodes": rows,
                "holding_sentence": next((row.get("holding_sentence") for row in rows if row.get("holding_sentence")), None),
            }
        )
    true_rows = [
        row
        for row in (longevity.get("true_episodes") or [])
        if row.get("holding_sentence") and row.get("page") == "2025 India–Pakistan conflict"
    ]
    seen_ids = {claim["line_id"] for claim in chosen}
    for row in true_rows:
        if len(chosen) >= MAX_CLAIMS or row.get("line_id") in seen_ids:
            continue
        seen_ids.add(row.get("line_id"))
        chosen.append(
            {
                "line_id": row.get("line_id"),
                "kind": "true",
                "page": row.get("page"),
                "edition": row.get("edition"),
                "episodes": [row],
                "holding_sentence": row.get("holding_sentence"),
            }
        )
    return chosen[:MAX_CLAIMS]


def persistence_note(longevity: dict) -> dict:
    false_values = [float(value) for value in longevity.get("false_unchanged_seconds") or []]
    true_values = [float(value) for value in longevity.get("true_unchanged_seconds") or []]
    false_middle = descriptive_middle(false_values)
    true_middle = descriptive_middle(true_values)
    return {
        "false_n": len(false_values),
        "false_middle_seconds": false_middle,
        "true_n": len(true_values),
        "true_middle_seconds": true_middle,
        "true_middle_minutes": None if true_middle is None else round(true_middle / 60),
        "status": "counts_only",
        "note": (
            "These clocks say how long one wording stayed. "
            "Both groups are under 10, so this is the middle of a list, not a test. "
            "Recurrence across later edits is a different question."
        ),
    }


def collect_versions(revisions, patterns: list) -> dict:
    """Distinct wordings whose sentence matches the pattern, in time order.

    A same-string return is an exact sentence that shows up again after a
    revision where that sentence was absent.
    """
    distinct: list[dict] = []
    seen: dict[str, dict] = {}
    previous: set[str] = set()
    same_string_returns = []
    matched_revisions = 0
    by_sha: dict[str, str | None] = {}
    for revision in revisions:
        text = revision.get("content")
        if not text:
            continue
        sha = revision.get("sha1") or ""
        if sha and sha in by_sha:
            sentence = by_sha[sha]
        else:
            folded = text.lower()
            if patterns and not any(all(term.lower() in folded for term in group) for group in patterns):
                sentence = None
            else:
                sentence = holding_sentence(text, patterns)
            if sha:
                by_sha[sha] = sentence
        if not sentence:
            previous = set()
            continue
        matched_revisions += 1
        stamp = revision.get("timestamp")
        if sentence in seen and sentence not in previous:
            same_string_returns.append({"sentence": sentence, "timestamp": stamp})
        if sentence not in seen:
            row = {"sentence": sentence, "first_timestamp": stamp, "last_timestamp": stamp, "n_revisions": 1}
            seen[sentence] = row
            distinct.append(row)
        else:
            seen[sentence]["last_timestamp"] = stamp
            seen[sentence]["n_revisions"] += 1
        previous = {sentence}
    return {
        "versions": distinct,
        "same_string_returns": same_string_returns,
        "matched_revisions": matched_revisions,
    }


def nearby_signature(text: str, patterns: list, window: int = 400) -> str | None:
    """Windows of raw text where a pattern group's terms sit near each other.

    The signature is only a cache key. The sentence itself comes from the parser.
    """
    low = (text or "").lower()
    chunks = []
    for group in patterns:
        terms = [term.lower() for term in group if term]
        if not terms:
            continue
        start = 0
        needle = terms[0]
        while True:
            at = low.find(needle, start)
            if at < 0:
                break
            left = max(0, at - window)
            right = min(len(low), at + len(needle) + window)
            chunk = low[left:right]
            if all(term in chunk for term in terms):
                chunks.append(chunk)
                break
            start = at + 1
    if not chunks:
        return None
    return "\n".join(chunks)


def scan_claims(revisions, specs: list[dict]) -> list[dict]:
    """One pass over revisions for every claim.

    A full parse runs when the cheap extract's candidate sentence changes.
    An unchanged candidate reuses the previous parse.
    """
    from src.sentences import plain_sentences

    states = []
    for spec in specs:
        states.append(
            {
                "line_id": spec["line_id"],
                "kind": spec.get("kind"),
                "patterns": spec.get("patterns") or [],
                "seen": {},
                "distinct": [],
                "previous": set(),
                "returns": [],
                "matched": 0,
                "cache": {},
                "last_signature": None,
                "last_confirmed": None,
            }
        )
    for revision in revisions:
        text = revision.get("content")
        if not text:
            continue
        stamp = revision.get("timestamp")
        sha = revision.get("sha1") or ""
        parsed = None
        for state in states:
            if sha and sha in state["cache"]:
                sentence = state["cache"][sha]
            else:
                patterns = state["patterns"]
                signature = nearby_signature(text, patterns)
                if signature is None:
                    sentence = None
                elif signature == state["last_signature"]:
                    sentence = state["last_confirmed"]
                else:
                    if parsed is None:
                        parsed = plain_sentences(text)
                    hits = [
                        item
                        for item in parsed
                        if any(all(term.lower() in item for term in group) for group in patterns)
                    ]
                    sentence = hits[0] if len(hits) == 1 else None
                    state["last_signature"] = signature
                    state["last_confirmed"] = sentence
                if sha:
                    state["cache"][sha] = sentence
            if not sentence:
                state["previous"] = set()
                continue
            state["matched"] += 1
            if sentence in state["seen"] and sentence not in state["previous"]:
                state["returns"].append({"sentence": sentence, "timestamp": stamp})
            if sentence not in state["seen"]:
                row = {
                    "sentence": sentence,
                    "first_timestamp": stamp,
                    "last_timestamp": stamp,
                    "n_revisions": 1,
                }
                state["seen"][sentence] = row
                state["distinct"].append(row)
            else:
                state["seen"][sentence]["last_timestamp"] = stamp
                state["seen"][sentence]["n_revisions"] += 1
            state["previous"] = {sentence}
    packed = []
    for state in states:
        packed.append(
            {
                "line_id": state["line_id"],
                "kind": state["kind"],
                "versions": state["distinct"],
                "same_string_returns": state["returns"],
                "matched_revisions": state["matched"],
            }
        )
    return packed


def similar_pairs(versions: list[dict], cosines: dict[tuple[int, int], float] | None = None) -> list[dict]:
    """Pairs of different wordings that clear the fixed thresholds."""
    pairs = []
    cosines = cosines or {}
    for left_index, left in enumerate(versions):
        for right_index in range(left_index + 1, len(versions)):
            right = versions[right_index]
            if left["sentence"] == right["sentence"]:
                continue
            score = jaccard(left["sentence"], right["sentence"])
            cosine = cosines.get((left_index, right_index))
            if not is_similar(left["sentence"], right["sentence"], cosine):
                continue
            pairs.append(
                {
                    "left_timestamp": left.get("first_timestamp"),
                    "right_timestamp": right.get("first_timestamp"),
                    "jaccard": round(score, 3),
                    "cosine": None if cosine is None else round(cosine, 3),
                    "left": left["sentence"],
                    "right": right["sentence"],
                }
            )
    return pairs


def build_payload(longevity: dict, claim_results: list[dict], embeddings: str) -> dict:
    claims = select_claims(longevity)
    payload = {
        "what_this_is": (
            "An exploratory proxy for whether a handful of claims recur in later edits. "
            "It compares wordings. It does not measure how far a sentence travelled. "
            "user_verified is false."
        ),
        "user_verified": False,
        "status": "exploratory",
        "embeddings": embeddings,
        "n_claims": len(claim_results),
        "claim_cap": MAX_CLAIMS,
        "thresholds": {"jaccard": JACCARD_MIN, "cosine": COSINE_MIN},
        "persistence_note": persistence_note(longevity),
        "selected_line_ids": [claim["line_id"] for claim in claims],
        "claims": claim_results,
    }
    reject_banned(payload)
    return payload


def patterns_for(line_id: str, false_statements: list[dict], true_claims: list[dict]) -> list:
    for row in false_statements:
        if row.get("line_id") == line_id:
            return list(row.get("patterns") or [])
    for row in true_claims:
        if row.get("claim_id") == line_id:
            return list(row.get("patterns") or [])
    return []


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
