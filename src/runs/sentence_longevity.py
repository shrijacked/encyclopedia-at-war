"""How long each sentence stayed unchanged on the six focus pages.

Streams the stored history. Caches a sentence set by SHA1 so a revert that
restores an old hash is not parsed again. user_verified is false.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import CLAIMS_DIR, FOCUS_PAGES, RAW
from src.sentences import iter_revisions, lifetimes_from_sets, plain_sentences

OUT = CLAIMS_DIR / "sentence_lifetimes_2026-11-05.json"


def page_path(edition: str, title: str) -> Path:
    return RAW / f"{edition}__{title}.json"


def lifetimes_for(path: Path) -> tuple[list[dict], dict]:
    cache: dict[str, set[str]] = {}
    series: list[tuple[str, set[str] | None]] = []
    n = 0
    parsed = 0
    started = time.perf_counter()
    for rev in iter_revisions(path):
        n += 1
        text = rev.get("content")
        sha = rev.get("sha1") or ""
        if text is None:
            series.append((rev.get("timestamp") or "", None))
            continue
        if sha and sha in cache:
            current = cache[sha]
        else:
            current = set(plain_sentences(text))
            parsed += 1
            if sha:
                cache[sha] = current
        series.append((rev.get("timestamp") or "", current))
        if n % 500 == 0:
            print(f"  {n} revisions, {parsed} parsed, {time.perf_counter() - started:.0f}s", flush=True)
    episodes = lifetimes_from_sets(series, page_starts_here=True)
    summary = {
        "revisions": n,
        "parsed": parsed,
        "seconds": round(time.perf_counter() - started, 1),
        "episodes": len(episodes),
        "censored": sum(1 for ep in episodes if ep["censored"]),
        "returned": sum(1 for ep in episodes if ep["returned"]),
    }
    return episodes, summary


def main() -> None:
    pages = []
    all_eps = []
    for edition, title in FOCUS_PAGES:
        path = page_path(edition, title)
        if not path.exists():
            raise SystemExit(f"Missing {path.name}")
        print(f"sentences {edition} {title}", flush=True)
        episodes, summary = lifetimes_for(path)
        for ep in episodes:
            ep["edition"] = edition
            ep["page"] = title
        all_eps.extend(episodes)
        summary["edition"] = edition
        summary["page"] = title
        pages.append(summary)
        print(f"  {summary}", flush=True)
    payload = {
        "what_this_is": (
            "How long a sentence stayed unchanged. A reference-only edit does not "
            "end it. user_verified is false. No editor name is stored."
        ),
        "user_verified": False,
        "pages": pages,
        "n_episodes": len(all_eps),
        "episodes": all_eps,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False) + "\n")
    print(json.dumps({"wrote": str(OUT), "episodes": len(all_eps)}, indent=2))


if __name__ == "__main__":
    main()
