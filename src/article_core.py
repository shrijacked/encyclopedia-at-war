"""F8 article-set freeze. Titles only. No revision text.

The full-text core is the English conflict article plus every mainspace
page that it links and that links back. The wider backlink list is the
metadata pool, not the download set.
"""

from __future__ import annotations

import json
import re
from datetime import datetime

from src.config import CORPUS_DIR
from src.mediawiki import api_query

SEED = "2025 India–Pakistan conflict"
_NS = re.compile(
    r"^(File|Image|Category|Wikipedia|Template|Help|Portal|Draft|Talk|User):",
    re.I,
)


def fulltext_core(seed: str, outgoing: list[str], incoming: list[str]) -> list[str]:
    """Pages in both link directions, plus the seed article."""
    both = set(outgoing) & set(incoming)
    both.add(seed)
    return sorted(both)


def _outgoing(title: str) -> list[str]:
    data = api_query(
        "en",
        {"action": "parse", "page": title, "prop": "wikitext", "formatversion": "2"},
    )
    text = data["parse"]["wikitext"]
    found = re.findall(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]", text)
    out = []
    for raw in found:
        name = raw.strip().replace("_", " ")
        if not name or _NS.match(name):
            continue
        if name[:1].islower():
            name = name[:1].upper() + name[1:]
        out.append(name)
    return list(dict.fromkeys(out))


def _incoming(title: str) -> list[str]:
    titles = []
    cont: dict = {}
    while True:
        data = api_query(
            "en",
            {
                "action": "query",
                "list": "backlinks",
                "bltitle": title,
                "blnamespace": "0",
                "bllimit": "500",
                **cont,
            },
        )
        titles += [page["title"] for page in data["query"]["backlinks"]]
        if "continue" not in data:
            break
        cont = {"blcontinue": data["continue"]["blcontinue"]}
    return titles


def _canonical(titles: list[str]) -> list[dict]:
    rows = []
    for start in range(0, len(titles), 40):
        batch = titles[start : start + 40]
        data = api_query(
            "en",
            {
                "action": "query",
                "titles": "|".join(batch),
                "redirects": "1",
                "formatversion": "2",
            },
        )
        for page in data["query"]["pages"]:
            rows.append(
                {
                    "title": page["title"],
                    "pageid": page.get("pageid"),
                    "missing": bool(page.get("missing")),
                }
            )
    # Drop duplicates created when two spellings resolve to one page.
    seen = set()
    unique = []
    for row in rows:
        if row["title"] in seen:
            continue
        seen.add(row["title"])
        unique.append(row)
    return unique


def write_article_core() -> dict:
    outgoing = _outgoing(SEED)
    incoming = _incoming(SEED)
    titles = fulltext_core(SEED, outgoing, incoming)
    resolved = _canonical(titles)
    present = [row for row in resolved if not row["missing"]]
    summary = {
        "frozen_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rule": (
            "English mainspace pages linked from the current text of "
            "2025 India–Pakistan conflict that also link back to it, "
            "plus that article. Titles only. Full revision text was not downloaded."
        ),
        "seed": SEED,
        "outgoing_links": len(outgoing),
        "backlinks_mainspace": len(incoming),
        "fulltext_core_count": len(present),
        "missing": [row["title"] for row in resolved if row["missing"]],
        "full_text_downloaded": False,
        "titles": sorted(row["title"] for row in present),
    }
    (CORPUS_DIR / "article_core.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2)
    )
    return summary
