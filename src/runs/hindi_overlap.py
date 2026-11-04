"""Did the Hindi war page's first save copy the English page's sources?

Compares cited domains. Does not load the 449 MB English history as one object.
Does not write a username. A high overlap is evidence of a copy. It is not,
by itself, a ContentTranslation tag.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.citations import extract_urls
from src.config import CORPUS_DIR, RAW

HI_TITLE = "2025 भारत-पाकिस्तान संघर्ष"
EN_TITLE = "2025 India–Pakistan conflict"
CUTOFF = "2025-05-12T11:40:51Z"


def _decode_string(blob: str, quote_at: int) -> str:
    end = quote_at + 1
    while end < len(blob):
        char = blob[end]
        if char == "\\":
            end += 2
            continue
        if char == '"':
            return json.loads(blob[quote_at : end + 1])
        end += 1
    raise ValueError("unterminated JSON string")


def english_text_at(path: Path, cutoff: str) -> tuple[str, str]:
    """Last stored English wikitext at or before cutoff. Returns (timestamp, text)."""
    blob = path.read_text(encoding="utf-8", errors="replace")
    needle = '"timestamp": "'
    chosen_at = None
    chosen_ts = ""
    start = 0
    while True:
        at = blob.find(needle, start)
        if at < 0:
            break
        ts = blob[at + len(needle) : at + len(needle) + 20]
        if len(ts) == 20 and ts <= cutoff and ts >= chosen_ts:
            chosen_ts = ts
            chosen_at = at
        start = at + len(needle)
    if chosen_at is None:
        raise SystemExit(f"no English revision at or before {cutoff}")
    content_key = '"content": '
    content_at = blob.find(content_key, chosen_at)
    if content_at < 0:
        raise SystemExit("revision has no content field")
    value_at = content_at + len(content_key)
    if blob.startswith("null", value_at):
        raise SystemExit(f"English revision {chosen_ts} has no stored text")
    return chosen_ts, _decode_string(blob, value_at)


def main() -> None:
    hi_path = RAW / f"hi__{HI_TITLE}.json"
    en_path = RAW / f"en__{EN_TITLE}.json"
    hi = json.loads(hi_path.read_text(encoding="utf-8"))
    revisions = hi.get("revisions") or []
    first = revisions[0]
    hi_text = first.get("content") or ""
    summary = first.get("comment") or ""
    en_ts, en_text = english_text_at(en_path, first.get("timestamp") or CUTOFF)
    hi_domains = extract_urls(hi_text)
    en_domains = extract_urls(en_text)
    hi_set, en_set = set(hi_domains), set(en_domains)
    union = hi_set | en_set
    both = hi_set & en_set
    tag_path = RAW / f"tags__hi__{HI_TITLE}.json"
    translation_tag = None
    if tag_path.exists():
        tags = json.loads(tag_path.read_text())
        first_tags = tags.get(str(first.get("revid"))) or tags.get(first.get("revid")) or []
        translation_tag = "contenttranslation" in first_tags
    payload = {
        "what_this_is": (
            "Cited-domain overlap between the Hindi war page's first save and the "
            "English war page at that moment. user_verified is false. A username "
            "is not stored."
        ),
        "hindi_created": first.get("timestamp"),
        "hindi_first_bytes": first.get("size"),
        "hindi_revisions": len(revisions),
        "hindi_edits_after_creation": max(0, len(revisions) - 1),
        "creation_summary_mentions_translation": bool(
            summary and any(word in summary.lower() for word in ("translat", "अनुवाद", "ترجم"))
        ),
        "contenttranslation_tag": translation_tag,
        "english_revision_timestamp": en_ts,
        "hindi_domains": len(hi_set),
        "english_domains": len(en_set),
        "shared_domains": len(both),
        "jaccard": round(len(both) / len(union), 3) if union else None,
        "user_verified": False,
    }
    out = CORPUS_DIR / "hindi_war_page_overlap.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
