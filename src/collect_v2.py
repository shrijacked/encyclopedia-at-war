"""Corpus v2 collection (audit L2/L6/L4).

Adds what Week-3 collection missed, without touching the tested Week-3 code in
`src/collect.py`:

- all hi/ur langlink pages (not just the 8 pilot pages)
- revision tags (mw-undo / mw-rollback / mw-manual-revert / mw-reverted) for the
  tag-based revert detector
- protection logs (letype=protect)
- user groups for editors (extended-confirmed / sysop as the veteran signal)
- talk-page revision metadata (ids/timestamps/users, no content)
- a fetch manifest (title, pageid, last revid, fetch time)

Every function is paced and cached through `src.mediawiki`. Raw usernames are
written only into gitignored `data/raw/`; nothing here writes a username into a
committed derived file.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from src.collect import collect_one, resolve_page
from src.config import DERIVED, RAW
from src.mediawiki import api_query

MANIFEST = DERIVED / "corpus" / "collection_manifest_v2.json"
TAGS_DIR = RAW  # tag files live beside the raw bundles, gitignored


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def collect_langlink_pages(targets: dict[str, list[str]]) -> list[dict]:
    """Full-history + content for every hi/ur langlink title. Small pages.

    Reuses the tested `collect_one`, which resolves redirects, fetches revisions
    and content, move logs, and the talk-revision count, then writes the bundle
    to data/raw/{edition}__{title}.json.
    """
    rows = []
    for edition in ("hi", "ur"):
        for title in targets.get(edition, []):
            bundle = collect_one(edition, title)
            rows.append(
                {
                    "edition": edition,
                    "requested": title,
                    "title": bundle.get("title"),
                    "missing": bool(bundle.get("missing")),
                    "revision_count": bundle.get("revision_count"),
                    "content_revision_count": bundle.get("content_revision_count"),
                    "resumed": bool(bundle.get("_resumed")),
                }
            )
            print(f"  {edition} {title}: revs={bundle.get('revision_count')} "
                  f"content={bundle.get('content_revision_count')} "
                  f"resumed={bool(bundle.get('_resumed'))}", flush=True)
    return rows


def fetch_revision_tags(edition: str, title: str) -> dict[int, list[str]]:
    """revid -> list of change tags, across the whole history. Paged at 500."""
    params = {
        "action": "query",
        "titles": title,
        "prop": "revisions",
        "rvlimit": 500,
        "rvdir": "newer",
        "rvprop": "ids|tags",
        "rvslots": "main",
    }
    out: dict[int, list[str]] = {}
    while True:
        data = api_query(edition, params)
        pages = data.get("query", {}).get("pages", [])
        if not pages or pages[0].get("missing"):
            break
        for rev in pages[0].get("revisions", []):
            out[int(rev["revid"])] = list(rev.get("tags") or [])
        cont = data.get("continue")
        if not cont:
            break
        params = {**params, **cont}
    return out


def write_tags(edition: str, title: str) -> str:
    tags = fetch_revision_tags(edition, title)
    path = TAGS_DIR / f"tags__{edition}__{title.replace('/', '_')}.json"
    path.write_text(json.dumps(tags))
    return str(path)


def fetch_protection_log(edition: str, title: str) -> list[dict]:
    """letype=protect events for a page. Small; one or two requests."""
    events: list[dict] = []
    params = {
        "action": "query",
        "list": "logevents",
        "letype": "protect",
        "letitle": title,
        "lelimit": 500,
        "leprop": "type|action|timestamp|details|comment",
    }
    while True:
        data = api_query(edition, params)
        events += data.get("query", {}).get("logevents", [])
        cont = data.get("continue")
        if not cont:
            break
        params = {**params, **cont}
    return events


def fetch_user_groups(edition: str, names: list[str]) -> dict[str, dict]:
    """Username -> {groups, registration, editcount}. Batched 50/request.

    The caller maps usernames to Editor_ ids before writing anything to disk.
    """
    out: dict[str, dict] = {}
    for i in range(0, len(names), 50):
        chunk = [n for n in names[i : i + 50] if n]
        if not chunk:
            continue
        data = api_query(
            edition,
            {
                "action": "query",
                "list": "users",
                "ususers": "|".join(chunk),
                "usprop": "groups|registration|editcount",
            },
        )
        for row in data.get("query", {}).get("users", []):
            name = row.get("name")
            if not name or row.get("missing") or row.get("invalid"):
                continue
            out[name] = {
                "groups": [g for g in (row.get("groups") or [])
                           if g not in ("*", "user", "autoconfirmed")],
                "registration": row.get("registration"),
                "editcount": row.get("editcount"),
            }
    return out


def fetch_talk_metadata(edition: str, talk_title: str) -> list[dict]:
    """Talk-page revisions: revid, parentid, timestamp, user. No content."""
    params = {
        "action": "query",
        "titles": talk_title,
        "prop": "revisions",
        "rvlimit": 500,
        "rvdir": "newer",
        "rvprop": "ids|timestamp|user",
    }
    out: list[dict] = []
    while True:
        data = api_query(edition, params)
        pages = data.get("query", {}).get("pages", [])
        if not pages or pages[0].get("missing"):
            break
        for rev in pages[0].get("revisions", []):
            out.append(
                {
                    "revid": rev.get("revid"),
                    "parentid": rev.get("parentid"),
                    "timestamp": rev.get("timestamp"),
                    "user": rev.get("user"),
                }
            )
        cont = data.get("continue")
        if not cont:
            break
        params = {**params, **cont}
    return out


def write_manifest(entries: list[dict]) -> str:
    payload = {
        "written_at": _now(),
        "what_this_is": (
            "Fetch manifest for corpus v2. One row per collected page with the "
            "last revision id observed, so a later run can detect drift. "
            "Raw bundles stay in gitignored data/raw/."
        ),
        "entries": entries,
    }
    MANIFEST.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    return str(MANIFEST)
