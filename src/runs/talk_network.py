"""Fetch talk archives and build the reply network for H1b.

Raw wikitext stays in data/raw/. Derived edges use Editor_ ids only.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import DERIVED, EVENT_END_TS, EVENT_START_TS, RAW
from src.mediawiki import api_query
from src.preprocess import EditorMap
from src.talk_threads import (
    combine_pages,
    coparticipation_edges,
    parse_comments,
    pseudonymized_edges,
    reply_edges,
)
from src.week6 import between_group_test, camp_power_simulation, h1_verdict_v2

TITLES = ("2025 India–Pakistan conflict", "2025 Pahalgam attack")
OUT = DERIVED / "rq1_v2"


def archive_titles(title: str) -> list[str]:
    pages = [f"Talk:{title}"]
    params = {
        "action": "query",
        "list": "allpages",
        "apnamespace": 1,
        "apprefix": f"{title}/",
        "aplimit": "max",
    }
    while True:
        data = api_query("en", params)
        for row in data.get("query", {}).get("allpages", []):
            pages.append(row["title"])
        cont = data.get("continue")
        if not cont:
            return pages
        params = {**params, **cont}


def page_wikitext(title: str) -> str:
    data = api_query(
        "en",
        {
            "action": "query",
            "titles": title,
            "prop": "revisions",
            "rvprop": "content",
            "rvslots": "main",
            "rvlimit": 1,
        },
    )
    pages = data.get("query", {}).get("pages") or []
    if not pages or pages[0].get("missing"):
        return ""
    revisions = pages[0].get("revisions") or []
    if not revisions:
        return ""
    slot = (revisions[0].get("slots") or {}).get("main") or {}
    return slot.get("content") or ""


def fetch() -> list[Path]:
    written = []
    for title in TITLES:
        for talk_title in archive_titles(title):
            text = page_wikitext(talk_title)
            safe = talk_title.replace("/", "_").replace(" ", "_")
            path = RAW / f"talktext__en__{safe}.json"
            path.write_text(json.dumps({"title": talk_title, "wikitext": text}, ensure_ascii=False))
            written.append(path)
            print(f"  {talk_title}: {len(text)} chars", flush=True)
    return written


def build() -> None:
    pages = []
    unsigned = 0
    n_pages = 0
    for path in sorted(RAW.glob("talktext__en__*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        parsed = parse_comments(payload.get("wikitext") or "", EVENT_START_TS, EVENT_END_TS)
        pages.append(parsed["comments"])
        unsigned += parsed["unsigned"]
        n_pages += 1
    comments = combine_pages(pages)
    editor_map = EditorMap()
    replies = pseudonymized_edges(reply_edges(comments), editor_map.get)
    together = pseudonymized_edges(coparticipation_edges(comments), editor_map.get)
    editor_map.save()
    OUT.mkdir(parents=True, exist_ok=True)
    _write_edges(OUT / "talk_reply_edges.csv", replies)
    _write_edges(OUT / "talk_copart_edges.csv", together)
    summary = {
        "what_this_is": (
            "Talk-page replies during 22 Apr–30 Jun 2025. A reply is the nearest "
            "earlier comment in the same thread at a smaller indent. Bullet and "
            "numbered replies count. A comment copied onto a second archive page "
            "is kept once. user_verified is false. No username is stored."
        ),
        "pages": n_pages,
        "comments_in_window": len(comments),
        "unsigned_dropped": unsigned,
        "reply_edges": len(replies),
        "coparticipation_edges": len(together),
        "user_verified": False,
    }
    (OUT / "talk_network.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


def _write_edges(path: Path, pairs: list[tuple[str, str]]) -> None:
    counts = Counter(pairs)
    lines = ["source,target,weight"]
    for (source, target), weight in sorted(counts.items()):
        lines.append(f"{source},{target},{weight}")
    path.write_text("\n".join(lines) + "\n")


def h1b() -> None:
    import csv
    import networkx as nx

    labels_path = OUT / "editor_labels.json"
    if not labels_path.exists():
        raise SystemExit("editor_labels.json is missing. Run fetch_labels first.")
    labels = {
        row["editor"]: row.get("label") or "unknown"
        for row in json.loads(labels_path.read_text()).get("editors") or []
    }
    graph = nx.Graph()
    with (OUT / "talk_reply_edges.csv").open() as handle:
        for row in csv.DictReader(handle):
            graph.add_edge(row["source"], row["target"])
    between = between_group_test(graph, labels, n_perm=999, seed=0)
    labeled = [node for node in graph.nodes if labels.get(node) in ("india", "pakistan")]
    counts = Counter(labels.get(node) for node in labeled)
    frac = len(labeled) / max(graph.number_of_nodes(), 1)
    power = camp_power_simulation(
        n_nodes=max(graph.number_of_nodes(), 2),
        n_edges=max(graph.number_of_edges(), 1),
        frac_labeled=max(frac, 1e-6),
        cross_prob=0.2,
        n_sims=100,
        n_perm=199,
        seed=0,
        n_india_labels=counts.get("india", 0),
        n_pakistan_labels=counts.get("pakistan", 0),
    )
    verdict = h1_verdict_v2(between, power, {}, {})
    observed = between.get("observed")
    expected = between.get("expected_under_null")
    direction = None
    if observed is not None and expected is not None:
        direction = "more_inside_than_chance" if observed < expected else "more_across_than_chance"
    payload = {
        "what_this_is": (
            "H1b. An echo chamber would put reply ties inside a side more often "
            "than a label shuffle. The instructor expects no echo chamber. "
            "user_verified is false."
        ),
        "reply_nodes": graph.number_of_nodes(),
        "reply_edges": graph.number_of_edges(),
        "between_group_test": between,
        "power_at_real_coverage": power,
        "direction": direction,
        "verdict": verdict,
        "user_verified": False,
    }
    (OUT / "talk_h1b.json").write_text(json.dumps(payload, indent=2, default=str) + "\n")
    print(json.dumps({"direction": direction, "verdict": verdict["h1"], "pairs": between.get("n_labeled_pairs")}, indent=2))


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("fetch", "all"):
        fetch()
    if cmd in ("build", "all"):
        build()
    if cmd in ("h1b", "all") and (OUT / "editor_labels.json").exists():
        h1b()


if __name__ == "__main__":
    main()
