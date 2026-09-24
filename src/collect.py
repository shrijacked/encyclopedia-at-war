"""Stage-0 collection: 5 English seeds × langlinks, revisions, moves, talk."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from src.config import (
    CONTENT_FROM,
    EDITIONS,
    PILOT_SEEDS,
    RAW,
)
from urllib.parse import quote

from src.mediawiki import api_query, get_json


def _revision_count(edition: str, title: str) -> int:
    host = {
        "en": "en.wikipedia.org",
        "hi": "hi.wikipedia.org",
        "ur": "ur.wikipedia.org",
    }[edition]
    path = quote(title.replace(" ", "_"), safe="")
    url = f"https://{host}/w/rest.php/v1/page/{path}/history/counts/edits"
    data = get_json(url)
    return int(data.get("count") or 0)


def _parse_mw_ts(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def resolve_page(edition: str, title: str) -> dict:
    data = api_query(
        edition,
        {
            "action": "query",
            "titles": title,
            "redirects": 1,
            "prop": "info|langlinks",
            "lllimit": 500,
            "inprop": "id",
        },
    )
    pages = data.get("query", {}).get("pages", [])
    if not pages:
        return {"edition": edition, "requested": title, "missing": True}
    page = pages[0]
    langlinks = {ll["lang"]: ll.get("title") for ll in page.get("langlinks", [])}
    return {
        "edition": edition,
        "requested": title,
        "title": page.get("title"),
        "pageid": page.get("pageid"),
        "missing": bool(page.get("missing")),
        "redirects": data.get("query", {}).get("redirects", []),
        "langlinks": langlinks,
        "langlink_count": len(langlinks),
    }


def fetch_move_logs(edition: str, title: str) -> list[dict]:
    data = api_query(
        edition,
        {
            "action": "query",
            "list": "logevents",
            "letype": "move",
            "letitle": title,
            "lelimit": 50,
        },
    )
    return data.get("query", {}).get("logevents", [])


def _revision_from_api(rev: dict, include_content: bool) -> dict:
    slot = (rev.get("slots") or {}).get("main") or {}
    content = slot.get("content") if include_content else None
    return {
        "revid": rev.get("revid"),
        "parentid": rev.get("parentid"),
        "timestamp": rev.get("timestamp"),
        "user": rev.get("user"),
        "comment": rev.get("comment"),
        "sha1": rev.get("sha1") or slot.get("sha1"),
        "size": rev.get("size") or slot.get("size"),
        "content": content,
    }


def fetch_revisions(
    edition: str,
    title: str,
    with_content: bool = False,
    rvstart: str | None = None,
) -> list[dict]:
    """Page through revisions. Content is expensive; caller decides.

    rvstart limits the walk to revisions at or after that UTC timestamp.
    """
    params = {
        "action": "query",
        "titles": title,
        "prop": "revisions",
        "rvlimit": 50,
        "rvdir": "newer",
        "rvprop": "ids|timestamp|user|comment|sha1|size" + ("|content" if with_content else ""),
        "rvslots": "main",
    }
    if rvstart:
        params["rvstart"] = rvstart
    out: list[dict] = []
    while True:
        data = api_query(edition, params)
        pages = data.get("query", {}).get("pages", [])
        if not pages or pages[0].get("missing"):
            break
        for rev in pages[0].get("revisions", []):
            out.append(_revision_from_api(rev, with_content))
        if len(out) % 500 < 50:
            print(f"    {edition} {title}: {len(out)} revisions…", flush=True)
        cont = data.get("continue")
        if not cont:
            break
        params = {**params, **cont}
    return out


def fetch_content_for_revids(edition: str, revids: list[int]) -> dict[int, str]:
    content: dict[int, str] = {}
    for i in range(0, len(revids), 20):
        batch = revids[i : i + 20]
        data = api_query(
            edition,
            {
                "action": "query",
                "revids": "|".join(str(r) for r in batch),
                "prop": "revisions",
                "rvprop": "ids|content",
                "rvslots": "main",
            },
        )
        for page in data.get("query", {}).get("pages", []):
            for rev in page.get("revisions", []):
                slot = (rev.get("slots") or {}).get("main") or {}
                if "content" in slot:
                    content[rev["revid"]] = slot["content"]
    return content


# Pages at or under this size get every revision. Larger pages get text from CONTENT_FROM.
FULL_HISTORY_MAX = 2500


def collect_mode(revision_count: int) -> str:
    """full_history, or from_content_cutoff when paging the whole page would not fit."""
    if revision_count <= FULL_HISTORY_MAX:
        return "full_history"
    return "from_content_cutoff"


def select_content_revids(revisions: list[dict]) -> list[int]:
    """Full text if the page is small; else only from CONTENT_FROM onward."""
    if len(revisions) <= 2500:
        return [r["revid"] for r in revisions if r.get("revid")]
    cutoff = datetime.strptime(CONTENT_FROM, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    chosen = []
    for r in revisions:
        ts = r.get("timestamp")
        if not ts or not r.get("revid"):
            continue
        if _parse_mw_ts(ts) >= cutoff:
            chosen.append(r["revid"])
    return chosen


def collect_one(edition: str, title: str) -> dict:
    info = resolve_page(edition, title)
    if info.get("missing"):
        return info
    out = RAW / f"{edition}__{info['title'].replace('/', '_')}.json"
    if out.exists():
        bundle = json.loads(out.read_text())
        if bundle.get("content_revision_count"):
            bundle["_path"] = str(out)
            bundle["_resumed"] = True
            return bundle
        # metadata present, content missing — fill content only
        resolved = bundle["title"]
        need = select_content_revids(bundle.get("revisions") or [])
        contents = fetch_content_for_revids(edition, need)
        for r in bundle.get("revisions") or []:
            r["content"] = contents.get(r["revid"])
        bundle["content_revision_count"] = sum(
            1 for r in bundle.get("revisions") or [] if r.get("content") is not None
        )
        out.write_text(json.dumps(bundle, ensure_ascii=False))
        bundle["_path"] = str(out)
        bundle["_resumed"] = True
        return bundle
    resolved = info["title"]
    moves = fetch_move_logs(edition, resolved)
    talk_title = "Talk:" + resolved
    talk_info = resolve_page(edition, talk_title)
    talk_revs = []
    talk_count = 0
    if not talk_info.get("missing"):
        # Stage-0: count only. Full talk text is droppable and too large for the pilot.
        talk_count = _revision_count(edition, talk_info["title"])

    revisions = fetch_revisions(edition, resolved, with_content=False)
    # checkpoint metadata so a 429 during content does not lose the history
    meta = {
        "edition": edition,
        "requested": title,
        "title": resolved,
        "pageid": info.get("pageid"),
        "langlink_count": info.get("langlink_count"),
        "langlinks": info.get("langlinks"),
        "redirects": info.get("redirects"),
        "moves": moves,
        "revision_count": len(revisions),
        "content_revision_count": 0,
        "talk_title": talk_info.get("title"),
        "talk_revision_count": talk_count,
        "revisions": revisions,
        "talk_revisions": talk_revs,
    }
    out.write_text(json.dumps(meta, ensure_ascii=False))
    need = select_content_revids(revisions)
    print(f"    {edition} {resolved}: fetching content for {len(need)} revisions", flush=True)
    contents = fetch_content_for_revids(edition, need)
    for r in revisions:
        r["content"] = contents.get(r["revid"])

    bundle = {
        "edition": edition,
        "requested": title,
        "title": resolved,
        "pageid": info.get("pageid"),
        "langlink_count": info.get("langlink_count"),
        "langlinks": info.get("langlinks"),
        "redirects": info.get("redirects"),
        "moves": moves,
        "revision_count": len(revisions),
        "content_revision_count": sum(1 for r in revisions if r.get("content") is not None),
        "talk_title": talk_info.get("title"),
        "talk_revision_count": talk_count,
        "revisions": revisions,
        "talk_revisions": talk_revs,
    }
    out = RAW / f"{edition}__{resolved.replace('/', '_')}.json"
    # Do not write raw usernames into a committed file; raw/ is gitignored.
    out.write_text(json.dumps(bundle, ensure_ascii=False))
    bundle["_path"] = str(out)
    return bundle


def collect_core_english(title: str) -> dict:
    """One frozen-core page. Large pages keep full-history count, text from CONTENT_FROM."""
    info = resolve_page("en", title)
    if info.get("missing"):
        return info
    resolved = info["title"]
    out = RAW / f"en__{resolved.replace('/', '_')}.json"
    if out.exists():
        bundle = json.loads(out.read_text())
        if bundle.get("content_revision_count"):
            bundle["_path"] = str(out)
            bundle["_resumed"] = True
            return bundle
    total = _revision_count("en", resolved)
    mode = collect_mode(total)
    moves = fetch_move_logs("en", resolved)
    talk_info = resolve_page("en", "Talk:" + resolved)
    talk_count = 0
    if not talk_info.get("missing"):
        talk_count = _revision_count("en", talk_info["title"])
    rvstart = None if mode == "full_history" else f"{CONTENT_FROM}T00:00:00Z"
    revisions = fetch_revisions("en", resolved, with_content=False, rvstart=rvstart)
    need = [r["revid"] for r in revisions if r.get("revid")] if mode == "from_content_cutoff" else select_content_revids(revisions)
    print(f"    en {resolved}: {mode}, history={total}, fetching {len(need)} texts", flush=True)
    contents = fetch_content_for_revids("en", need)
    for rev in revisions:
        rev["content"] = contents.get(rev["revid"])
    bundle = {
        "edition": "en",
        "requested": title,
        "title": resolved,
        "pageid": info.get("pageid"),
        "langlink_count": info.get("langlink_count"),
        "langlinks": info.get("langlinks"),
        "redirects": info.get("redirects"),
        "moves": moves,
        "revision_count": total,
        "revisions_stored": len(revisions),
        "collect_mode": mode,
        "content_revision_count": sum(1 for rev in revisions if rev.get("content") is not None),
        "talk_title": talk_info.get("title"),
        "talk_revision_count": talk_count,
        "revisions": revisions,
        "talk_revisions": [],
    }
    out.write_text(json.dumps(bundle, ensure_ascii=False))
    bundle["_path"] = str(out)
    return bundle


def map_seeds() -> dict:
    """Resolve 5 English seeds and their hi/ur langlinks."""
    mapping = []
    for seed in PILOT_SEEDS:
        en = resolve_page("en", seed)
        row = {
            "seed": seed,
            "en": None if en.get("missing") else en["title"],
            "en_pageid": en.get("pageid"),
            "en_langlink_count": en.get("langlink_count"),
            "hi": (en.get("langlinks") or {}).get("hi"),
            "ur": (en.get("langlinks") or {}).get("ur"),
            "redirects": en.get("redirects"),
        }
        mapping.append(row)
    path = RAW / "pilot_article_map.json"
    path.write_text(json.dumps(mapping, ensure_ascii=False, indent=2))
    return {"articles": mapping, "path": str(path)}


def collect_pilot() -> dict:
    mapping = map_seeds()
    collected = []
    for row in mapping["articles"]:
        for ed in EDITIONS:
            title = row.get(ed)
            print(f"  collecting {ed} :: {title or row['seed']}", flush=True)
            if not title:
                collected.append(
                    {
                        "edition": ed,
                        "seed": row["seed"],
                        "missing": True,
                    }
                )
                continue
            bundle = collect_one(ed, title)
            collected.append(
                {
                    "edition": ed,
                    "seed": row["seed"],
                    "title": bundle.get("title"),
                    "missing": bundle.get("missing", False),
                    "revision_count": bundle.get("revision_count"),
                    "content_revision_count": bundle.get("content_revision_count"),
                    "talk_revision_count": bundle.get("talk_revision_count"),
                    "moves": len(bundle.get("moves") or []),
                    "path": bundle.get("_path"),
                }
            )
    summary = {"map": mapping["articles"], "collected": collected}
    (RAW / "pilot_collection_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2)
    )
    return summary
