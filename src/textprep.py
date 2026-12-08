"""Tokenize Wikipedia sentences without dropping negation.

"not unhappy" keeps both tokens. The stop list is local function words.
Negation words are not in it. A window is the previous sentence, the target,
and the next sentence. A missing neighbor is an empty string.
"""

from __future__ import annotations

import re

NEGATION = frozenset(
    {
        "not",
        "no",
        "never",
        "n't",
        "नहीं",
        "न",
        "मत",
        "نہ",
        "نہیں",
        "مت",
    }
)

# Function words only. Negation is absent on purpose.
STOP = frozenset(
    {
        "a",
        "an",
        "the",
        "of",
        "and",
        "or",
        "to",
        "in",
        "on",
        "for",
        "with",
        "as",
        "at",
        "by",
        "from",
        "that",
        "this",
        "it",
        "is",
        "are",
        "was",
        "were",
        "be",
        "been",
        "being",
        "which",
        "who",
        "whom",
        "their",
        "its",
        "into",
        "over",
        "after",
        "before",
        "during",
        "than",
        "then",
        "also",
        "would",
        "could",
        "may",
        "can",
        "will",
        "has",
        "have",
        "had",
        "but",
        "if",
        "about",
        "between",
        "both",
        "other",
        "such",
        "these",
        "those",
        "there",
        "when",
        "where",
        "while",
        "under",
        "more",
        "most",
        "some",
        "any",
        "का",
        "के",
        "की",
        "में",
        "से",
        "को",
        "पर",
        "है",
        "हैं",
        "था",
        "थे",
        "और",
        "या",
        "एक",
        "यह",
        "वह",
        "इस",
        "लिए",
        "भी",
        "ही",
        "نے",
        "یہ",
        "وہ",
        "اس",
        "ہے",
        "ہیں",
        "تھا",
        "تھے",
        "اور",
        "یا",
        "ایک",
        "میں",
        "سے",
        "کو",
        "پر",
        "کا",
        "کے",
        "کی",
        "ہی",
        "بھی",
    }
)

_WORD = re.compile(r"[a-z0-9]+|n't|[\u0900-\u097F]+|[\u0600-\u06FF]+")
WINDOW_LIMIT = 400


_PUNCT = frozenset("।۔")


def tokens(sentence: str) -> list[str]:
    """Lowercase tokens. Contractions leave n't in place."""
    text = (sentence or "").lower().replace("n't", " n't ")
    kept = []
    for token in _WORD.findall(text):
        token = token.strip("।۔")
        if token and token not in _PUNCT:
            kept.append(token)
    return kept


def token_records(sentence: str) -> list[dict]:
    """One record per token. Negation records set kept_negation."""
    return [{"text": token, "kept_negation": token in NEGATION} for token in tokens(sentence)]


def content_tokens(sentence: str) -> list[str]:
    """Drop function words. Keep negation even when the token is one character."""
    kept = []
    for token in tokens(sentence):
        if token in NEGATION or (token not in STOP and len(token) > 1):
            kept.append(token)
    return kept


def neighbor_window(sentences: list[str], index: int) -> dict:
    """Previous, target, and next. A missing side is an empty string."""
    if index < 0 or index >= len(sentences):
        raise IndexError(index)
    previous = sentences[index - 1] if index > 0 else ""
    following = sentences[index + 1] if index + 1 < len(sentences) else ""
    return {"previous": previous, "target": sentences[index], "next": following}


def windows_from_sentences(
    edition: str, title: str, sentences: list[str], limit: int = WINDOW_LIMIT
) -> dict:
    """Cap a page at `limit` sentences. The flag says when the tail was cut."""
    truncated = len(sentences) > limit
    kept = sentences[:limit]
    rows = []
    for index, _sentence in enumerate(kept):
        rows.append(
            {
                "edition": edition,
                "title": title,
                "index": index,
                **neighbor_window(kept, index),
            }
        )
    return {
        "edition": edition,
        "title": title,
        "truncated": truncated,
        "n_sentences": len(rows),
        "windows": rows,
    }
