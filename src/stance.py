"""Stance, sentiment, and emotion on a three-sentence window.

Stance reads the target sentence. A neighbor's tone does not set it.
Sentiment is a separate lexicon. Emotion is exploratory and is not a
selected method. The alignment hypothesis stays not_tested while the
codes are unsigned.
"""

from __future__ import annotations

import re
from collections import Counter

STANCE_LABELS = (
    "favors_indian_account",
    "favors_pakistani_account",
    "attributes_both_or_neither",
    "not_about_the_conflict",
)

HYPOTHESIS = "english_and_hindi_align_urdu_differs"

CONFLICT_TERMS = (
    "port",
    "strike",
    "strikes",
    "pahalgam",
    "ceasefire",
    "jet",
    "jets",
    "पहलगाम",
    "कराची",
    "हवाई",
    "پہلگام",
    "کراچی",
    "جنگ",
)

_NEGATION = re.compile(r"\b(?:not|no|never|did not|n't)\b", re.I)
_DENIAL = (
    "claimed",
    "alleges",
    "alleged",
    "discredited",
    "false report",
    "debunked",
    "झूठ",
    "غلط",
)

_POSITIVE = frozenset({"happy", "glad", "welcome", "hopeful", "relieved", "excited", "joy"})
_NEGATIVE = frozenset({"angry", "sad", "afraid", "terrible", "awful", "unhappy", "furious"})
_NEGATION_TOKENS = frozenset({"not", "no", "never", "n't"})

_ANGER = frozenset({"angry", "anger", "furious", "rage"})
_EXCITEMENT = frozenset({"excited", "excitement", "thrilled"})
_LOW_MOOD = frozenset({"sad", "unhappy", "depressed"})


def _low(text: str) -> str:
    return (text or "").lower()


def _has_conflict(text: str) -> bool:
    folded = _low(text)
    return any(term in folded for term in CONFLICT_TERMS)


def _negated(text: str) -> bool:
    return _NEGATION.search(text) is not None


def _both_sides(text: str) -> bool:
    folded = _low(text)
    india = "india" in folded or "indian" in folded
    pakistan = "pakistan" in folded or "pakistani" in folded
    return india and pakistan


def classify_stance(previous: str, target: str, following: str) -> str:
    """Alignment of the target toward the May 2025 conflict.

    The previous and following sentences can show that the window is about
    the conflict. They do not override a cue in the target, and an angry or
    cheerful neighbor does not choose the label.
    """
    window = " ".join(part for part in (previous, target, following) if part)
    folded = _low(target)
    if not _has_conflict(window):
        return "not_about_the_conflict"
    denial = any(cue in folded for cue in _DENIAL)
    if denial and (_both_sides(folded) or "false" in folded or "debunked" in folded or "discredited" in folded):
        return "attributes_both_or_neither"
    if "opposed the strikes" in folded:
        return "favors_indian_account" if _negated(folded) else "favors_pakistani_account"
    if "supported the strikes" in folded:
        return "favors_pakistani_account" if _negated(folded) else "favors_indian_account"
    if "destroy" in folded and ("strike" in folded or "port" in folded):
        indian = "india" in folded
        pakistani = "pakistan" in folded and not indian
        negated = _negated(folded)
        if indian:
            return "favors_pakistani_account" if negated else "favors_indian_account"
        if pakistani:
            return "favors_indian_account" if negated else "favors_pakistani_account"
    if "pakistan admitted" in folded or "pakistan lost" in folded:
        return "favors_pakistani_account" if _negated(folded) else "favors_indian_account"
    if "india admitted" in folded or "india lost" in folded:
        return "favors_indian_account" if _negated(folded) else "favors_pakistani_account"
    if _has_conflict(folded) or _has_conflict(window):
        return "attributes_both_or_neither"
    return "not_about_the_conflict"


def lock_status(user_verified: bool, proposed: str) -> str:
    """Unsigned codes cannot be reported as support for the hypothesis."""
    if proposed == "supported" and not user_verified:
        raise ValueError("refusing to mark the hypothesis supported while user_verified is false")
    if not user_verified:
        return "not_tested"
    return proposed


def hypothesis_block(user_verified: bool = False) -> dict:
    return {
        "hypothesis": HYPOTHESIS,
        "status": lock_status(user_verified, "not_tested"),
    }


def label_shares(labels: list[str]) -> dict[str, float]:
    count = len(labels)
    if count == 0:
        return {label: 0.0 for label in STANCE_LABELS}
    found = Counter(labels)
    return {label: found[label] / count for label in STANCE_LABELS}


def total_variation(left: dict[str, float], right: dict[str, float]) -> float:
    keys = set(left) | set(right)
    return 0.5 * sum(abs(left.get(key, 0.0) - right.get(key, 0.0)) for key in keys)


def _lexicon_tokens(text: str) -> list[str]:
    return re.findall(r"[a-z']+", _low(text))


def sentiment_of(text: str) -> str:
    """Positive, negative, mixed, or none. Negation covers the next token only."""
    words = _lexicon_tokens(text)
    positive = 0
    negative = 0
    index = 0
    while index < len(words):
        word = words[index]
        if word in _NEGATION_TOKENS and index + 1 < len(words):
            nxt = words[index + 1]
            if nxt in _POSITIVE:
                negative += 1
            elif nxt in _NEGATIVE:
                positive += 1
            index += 2
            continue
        if word in _POSITIVE:
            positive += 1
        elif word in _NEGATIVE:
            negative += 1
        index += 1
    if positive and negative:
        return "mixed"
    if positive:
        return "positive"
    if negative:
        return "negative"
    return "none"


def sentiment_window(previous: str, target: str, following: str) -> dict:
    """Target sentiment stands alone when the target lexicon is empty."""
    return {
        "sentiment": sentiment_of(target),
        "neighbor_sentiment": sentiment_of(f"{previous} {following}"),
    }


def emotion_of(text: str) -> str:
    words = set(_lexicon_tokens(text))
    if words & _ANGER:
        return "anger"
    if words & _EXCITEMENT:
        return "excitement"
    if words & _LOW_MOOD:
        return "low_mood"
    return "none"


def emotion_report(rows: list[dict]) -> dict:
    counts: Counter[str] = Counter(emotion_of(row.get("target") or "") for row in rows)
    return {
        "what_this_is": (
            "An exploratory emotion count on the same windows as stance. "
            "It is not a selected method and not a conclusion. user_verified is false."
        ),
        "user_verified": False,
        "role": "exploratory",
        "selected_method": False,
        "counts": {
            "anger": counts["anger"],
            "excitement": counts["excitement"],
            "low_mood": counts["low_mood"],
            "none": counts["none"],
        },
    }
