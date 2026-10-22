"""Corpus v2 finalization (audit L2/L4). Runnable, resumable, paced.

Subcommands (argv[1]):
  arena     - tags + protection logs + talk metadata for the 2 arena pages, user groups
              for the linked editors, then a tag-vs-sha1 detector comparison.
  tags-core - revision tags for all 62 core pages (thousands of requests; slow).
  core-v2   - rebuild the article core from the 30 Jun 2025 conflict-article links
              (outgoing offline) intersected with current backlinks, dropping
              post-window pages; reports overlap with v1.
  manifest  - write the fetch manifest for everything on disk.

Everything writes under data/derived/corpus/ or beside the raw bundles (gitignored).
No usernames are written into committed files.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.collect_v2 import (
    fetch_protection_log,
    fetch_talk_metadata,
    fetch_user_groups,
    write_manifest,
    write_tags,
    fetch_revision_tags,
)
from src.config import ARENA_TITLES, CORPUS_DIR, DERIVED, EVENT_END, RAW
from src.preprocess import EditorMap, detector_agreement, looks_like_bot_name
from src.networks import revisions_in_event_window

OUT = DERIVED / "corpus"


def _arena():
    for title in ARENA_TITLES:
        p = RAW / f"en__{title}.json"
        if p.exists():
            yield title, json.loads(p.read_text())


def run_arena() -> None:
    summary = {}
    editor_names: set[str] = set()
    for title, b in _arena():
        tags = fetch_revision_tags("en", title)
        (RAW / f"tags__en__{title.replace('/', '_')}.json").write_text(json.dumps(tags))
        prot = fetch_protection_log("en", title)
        talk_title = b.get("talk_title") or ("Talk:" + title)
        talk = fetch_talk_metadata("en", talk_title)
        (RAW / f"talkmeta__en__{title.replace('/', '_')}.json").write_text(json.dumps(talk))
        # detector comparison on the event window
        ev = revisions_in_event_window(b.get("revisions") or [])
        agree = detector_agreement(ev, {int(k): v for k, v in tags.items()})
        # collect editor names for user-group lookup (raw names stay local)
        for r in ev:
            u = r.get("user")
            if u and not looks_like_bot_name(u):
                editor_names.add(u)
        summary[title] = {
            "n_tagged_revisions": len(tags),
            "n_protection_events": len(prot),
            "n_talk_revisions": len(talk),
            "detector_agreement": agree,
        }
        (OUT / f"protection__{title.replace('/', '_')}.json").write_text(
            json.dumps({"title": title, "events": prot}, ensure_ascii=False, indent=2)
        )
        print(f"  {title}: tags={len(tags)} protect={len(prot)} talk={len(talk)} "
              f"detector={agree['in_both']} both / {agree['tag_only']} tag-only / {agree['sha1_only']} sha1-only",
              flush=True)

    # user groups -> map to Editor ids, store groups only (no usernames)
    emap = EditorMap()
    groups = fetch_user_groups("en", sorted(editor_names))
    by_editor = {}
    for name, info in groups.items():
        by_editor[emap.get(name)] = {"groups": info["groups"]}
    emap.save()
    (OUT / "user_groups_by_editor.json").write_text(
        json.dumps({"what_this_is": "Advanced permissions per Editor_ id (audit L11/§7.1) "
                    "as a better 'veteran' signal than betweenness. No usernames.",
                    "editors": by_editor}, indent=2)
    )
    summary["user_groups_editors"] = len(by_editor)
    (OUT / "corpus_v2_arena_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    print("arena done:", {k: (v if not isinstance(v, dict) else "…") for k, v in summary.items()})


def run_core_v2() -> None:
    """Outgoing links from the 30 Jun 2025 conflict revision (offline) INTERSECT current
    backlinks, minus pages created after the window. Reports overlap with v1."""
    conflict = RAW / "en__2025 India\u2013Pakistan conflict.json"
    b = json.loads(conflict.read_text())
    last_text, last_ts = None, ""
    for r in b.get("revisions") or []:
        ts = r.get("timestamp") or ""
        if r.get("content") and ts[:10] <= EVENT_END and ts >= last_ts:
            last_text, last_ts = r["content"], ts
    links = set()
    if last_text:
        for raw in re.findall(r"\[\[([^\]|#]+)", last_text):
            name = raw.strip().replace("_", " ")
            if name and not re.match(r"^(File|Image|Category|Wikipedia|Template|Help|Portal|Draft|Talk|User):", name, re.I):
                links.add(name[:1].upper() + name[1:])
    del b
    v1 = set(json.loads((CORPUS_DIR / "article_core.json").read_text())["titles"])
    # post-window drop using on-disk creation where available
    def created_after_window(title):
        p = RAW / f"en__{title}.json"
        if not p.exists():
            return False
        # Large files are long-established topics (Modi, IAF, ...) -> pre-window.
        # Avoid loading 100MB+ JSON just to read a creation date.
        if p.stat().st_size > 5_000_000:
            return False
        bb = json.loads(p.read_text())
        revs = bb.get("revisions") or []
        first = revs[0].get("timestamp") if revs else None
        del bb
        return bool(first and first[:10] > EVENT_END)
    linked_v1 = sorted(t for t in v1 if t in links or t == "2025 India\u2013Pakistan conflict")
    core_v2 = [t for t in linked_v1 if not created_after_window(t)]
    payload = {
        "what_this_is": "Core v2 (audit J): outgoing links from the 30 Jun 2025 conflict "
                        "revision, intersected with v1, post-window pages dropped. "
                        "LIMITATION: backlinks remain current (historical backlinks are not "
                        "available from the API), so only the outgoing/creation parts are fixed.",
        "snapshot_ts": last_ts,
        "v1_count": len(v1),
        "core_v2_count": len(core_v2),
        "dropped_from_v1": sorted(v1 - set(core_v2)),
        "titles": core_v2,
    }
    (CORPUS_DIR / "article_core_v2.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    print(f"core v2: {len(core_v2)} pages (v1 had {len(v1)}); dropped {len(v1) - len(core_v2)}: "
          f"{payload['dropped_from_v1']}")


def run_manifest() -> None:
    entries = []
    for p in sorted(RAW.glob("*__*.json")):
        if p.name.startswith(("pilot_", "tags__", "talkmeta__")):
            continue
        try:
            b = json.loads(p.read_text())
        except Exception:
            continue
        revs = b.get("revisions") or []
        entries.append({
            "file": p.name,
            "edition": b.get("edition"),
            "title": b.get("title"),
            "pageid": b.get("pageid"),
            "revision_count": b.get("revision_count"),
            "last_revid": revs[-1].get("revid") if revs else None,
        })
        del b
    print("manifest:", write_manifest(entries), f"({len(entries)} pages)")


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "arena"
    OUT.mkdir(parents=True, exist_ok=True)
    {"arena": run_arena, "core-v2": run_core_v2, "manifest": run_manifest,
     "tags-core": lambda: [write_tags("en", t) for t in json.loads((CORPUS_DIR / "article_core.json").read_text())["titles"]]}[cmd]()


if __name__ == "__main__":
    main()
