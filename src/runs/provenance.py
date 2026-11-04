"""hi/ur provenance (audit L6): creation time, first-revision size, translation flag,
lag vs the English counterpart, and a live-vs-translated split.

"Hindi during the war" is undefined for the main article — it was created 12 May
(after the ceasefire) as a bulk translation. This table makes that explicit for every
hi/ur page so survival/sourcing statements can be restricted to pages that were LIVE
during the event.

Writes data/derived/corpus/hiur_provenance.json. Reads only local files.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import CORPUS_DIR, EVENT_END_TS, RAW, STRIKES_UTC

TRANSLATION_RE = re.compile(
    r"translat|अनुवाद|ترجم|ContentTranslation|created by translating|section translation",
    re.I,
)
BULK_FIRST_REV_BYTES = 20000  # a first revision this large is a paste/import, not a stub


def _en_creation_times() -> dict[str, str]:
    """Creation timestamp of each en core page, where reliably known.

    Only full-history en pages give a true creation time (revisions[0]); pages stored
    from the content cutoff do not, so those are omitted (lag stays unknown)."""
    out = {}
    core = json.loads((CORPUS_DIR / "article_core.json").read_text())["titles"]
    for title in core:
        p = RAW / f"en__{title}.json"
        if not p.exists():
            continue
        b = json.loads(p.read_text())
        mode = b.get("collect_mode")
        revs = b.get("revisions") or []
        # arena pilot pages have full history; treat first stored rev as creation only
        # when the whole history is stored.
        if revs and (mode == "full_history" or b.get("revisions_stored") in (None, b.get("revision_count"))):
            out[title] = revs[0].get("timestamp")
        # langlinks -> map en title to hi/ur target for lag lookup
        ll = b.get("langlinks") or {}
        if ll.get("hi"):
            out[f"hi::{ll['hi']}"] = out.get(title)
        if ll.get("ur"):
            out[f"ur::{ll['ur']}"] = out.get(title)
        del b
    return out


def _classify(first_rev_bytes, creation_ts, summary) -> tuple[str, bool]:
    translated = bool(summary and TRANSLATION_RE.search(summary))
    bulk = (first_rev_bytes or 0) >= BULK_FIRST_REV_BYTES
    if translated or bulk:
        kind = "translated_or_bulk_import"
    else:
        kind = "grew_live"
    return kind, translated


def main() -> None:
    en_creation = _en_creation_times()
    rows = []
    for path in sorted(RAW.glob("hi__*.json")) + sorted(RAW.glob("ur__*.json")):
        edition = path.name[:2]
        b = json.loads(path.read_text())
        revs = b.get("revisions") or []
        if not revs:
            del b
            continue
        first = revs[0]
        creation_ts = first.get("timestamp")
        first_bytes = first.get("size")
        kind, translated = _classify(first_bytes, creation_ts, first.get("comment"))
        title = b.get("title")
        en_ts = en_creation.get(f"{edition}::{title}")
        lag_days = None
        if en_ts and creation_ts:
            from datetime import datetime, timezone
            try:
                a = datetime.strptime(en_ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                c = datetime.strptime(creation_ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                lag_days = round((c - a).total_seconds() / 86400.0, 2)
            except ValueError:
                lag_days = None
        live_during_event = bool(creation_ts and creation_ts < STRIKES_UTC)
        rows.append(
            {
                "edition": edition,
                "title": title,
                "creation_ts": creation_ts,
                "first_revision_bytes": first_bytes,
                "n_revisions": len(revs),
                "creation_summary_translation": translated,
                "provenance": kind,
                "lag_days_vs_en_creation": lag_days,
                "created_before_strikes": live_during_event,
            }
        )
        del b
    live = [r for r in rows if r["created_before_strikes"] and r["provenance"] == "grew_live"]
    payload = {
        "what_this_is": (
            "hi/ur provenance (audit L6). existed_before_strikes lists pages that already "
            "existed before the strikes and were not a bulk import. That includes ordinary "
            "pages such as a biography, so it is not a list of wartime editing. A page created "
            "after the ceasefire, or created as one large first save, is not in that list. "
            "Lag is vs the English counterpart's creation where that is reliably known."
        ),
        "strikes_instant": STRIKES_UTC,
        "event_end": EVENT_END_TS,
        "n_pages": len(rows),
        "n_existed_before_strikes": len(live),
        "existed_before_strikes": [f"{r['edition']}:{r['title']}" for r in live],
        "pages": rows,
    }
    (CORPUS_DIR / "hiur_provenance.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    print(f"provenance: {len(rows)} hi/ur pages, {len(live)} existed before the strikes and were not a bulk import")
    for r in rows:
        if r["title"] and ("संघर्ष" in r["title"] or "تنازع" in r["title"] or "हमला" in r["title"] or "حملہ" in r["title"]):
            print(f"  {r['edition']} {r['title'][:24]}: created {r['creation_ts']} "
                  f"first={r['first_revision_bytes']}B {r['provenance']} lag={r['lag_days_vs_en_creation']}d "
                  f"live={r['created_before_strikes']}")


if __name__ == "__main__":
    main()
