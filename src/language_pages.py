"""Keep English, Hindi, and Urdu as three pages.

A shared citation list on the first Hindi save does not make that page a
translation. Urdu's empty first save does not either. user_verified is false.
"""

from __future__ import annotations


def translation_fields(
    jaccard: float | None = None,
    shared_domains: int | None = None,
    english_domains: int | None = None,
    first_save_citations: int | None = None,
) -> dict:
    """is_translation is false even when every cited domain matches."""
    if first_save_citations == 0:
        note = "The first save had no citations, so the source overlap says nothing."
    elif jaccard == 1.0 and shared_domains and english_domains and shared_domains == english_domains:
        note = "The first save copied sources and later edits reworded the page."
    else:
        note = "Source overlap does not make the page a translation."
    return {
        "is_translation": False,
        "jaccard": jaccard,
        "shared_domains": shared_domains,
        "english_domains": english_domains,
        "first_save_citations": first_save_citations,
        "note": note,
    }


def edition_column(
    edition: str,
    title: str,
    created: str | None,
    revision_count: int | None,
    first_sentence_count: int | None,
    last_sentence_count: int | None,
    views: int | None,
    edits: int | None,
    lead_sentences: list[str],
    translation: dict,
    missing: bool = False,
) -> dict:
    return {
        "edition": edition,
        "title": title,
        "missing": missing,
        "created": created,
        "revision_count": revision_count,
        "first_sentence_count": first_sentence_count,
        "last_sentence_count": last_sentence_count,
        "views": views,
        "edits": edits,
        "lead_sentences": lead_sentences[:8],
        **translation,
    }


def topic_block(name: str, columns: list[dict]) -> dict:
    return {"name": name, "editions": columns}


def build_report(topics: list[dict]) -> dict:
    return {
        "what_this_is": (
            "War and Pahalgam, each kept as three language pages. "
            "A matching source list is not a translation. user_verified is false."
        ),
        "user_verified": False,
        "topics": topics,
    }
