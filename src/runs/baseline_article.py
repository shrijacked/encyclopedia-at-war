"""One non-conflict breaking-news page, over the same 70-day window.

Death and funeral of Pope Francis, 21 April 2025 through 30 June 2025.
Metadata and revert tags only. No article text, so the file stays small.
The revert graph uses the same tag-first builder as the war pages.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.collect_v2 import fetch_revision_tags
from src.config import DERIVED, RAW
from src.mediawiki import api_query
from src.networks import build_en_revert_network
from src.preprocess import EditorMap

TITLE = "Death and funeral of Pope Francis"
START = "2025-04-21T00:00:00Z"
END = "2025-06-30T23:59:59Z"
OUT = DERIVED / "rq1_v2"


def fetch_metadata() -> list[dict]:
    revisions = []
    params = {
        "action": "query",
        "titles": TITLE,
        "prop": "revisions",
        "rvlimit": 500,
        "rvdir": "newer",
        "rvstart": START,
        "rvend": END,
        "rvprop": "ids|timestamp|user|comment|sha1|size",
    }
    while True:
        data = api_query("en", params)
        pages = data.get("query", {}).get("pages") or []
        if not pages or pages[0].get("missing"):
            break
        for rev in pages[0].get("revisions") or []:
            revisions.append(
                {
                    "revid": rev.get("revid"),
                    "timestamp": rev.get("timestamp"),
                    "user": rev.get("user"),
                    "comment": rev.get("comment"),
                    "sha1": rev.get("sha1"),
                    "size": rev.get("size"),
                }
            )
        cont = data.get("continue")
        if not cont:
            break
        params = {**params, **cont}
        print(f"  revisions {len(revisions)}", flush=True)
    return revisions


def relabel_baseline_csv(path: Path) -> None:
    """The comparison network must not reuse the war pages' Editor_ ids."""
    path.write_text(path.read_text().replace("Editor_", "Baseline_"))


def ties_per_thousand(edges: int, edits: int) -> float:
    if not edits:
        return 0.0
    return round(1000 * edges / edits, 1)


def main() -> None:
    bundle_path = RAW / "baseline__en__Death and funeral of Pope Francis.json"
    tags_path = RAW / "tags__en__Death and funeral of Pope Francis.json"
    if bundle_path.exists() and tags_path.exists() and "--fetch" not in sys.argv:
        revisions = json.loads(bundle_path.read_text())["revisions"]
        tags = json.loads(tags_path.read_text())
    else:
        revisions = fetch_metadata()
        tags = fetch_revision_tags("en", TITLE)
        bundle_path.write_text(json.dumps({"title": TITLE, "revisions": revisions}))
        tags_path.write_text(json.dumps(tags))
    edge_csv = OUT / "baseline_revert_edges.csv"
    report = build_en_revert_network(
        [{"edition": "en", "title": TITLE, "revisions": revisions}],
        EditorMap(path=RAW / "baseline_editor_map.json"),
        edge_csv=edge_csv,
        tags_by_title={TITLE: tags},
        edge_window=(START, END),
    )
    relabel_baseline_csv(edge_csv)
    stats = {key: value for key, value in report["stats"].items() if key != "top_betweenness"}
    payload = {
        "what_this_is": (
            "Comparison revert network. Death and funeral of Pope Francis, "
            "21 Apr–30 Jun 2025. Not a national two-side conflict. "
            "No username is stored in this file."
        ),
        "title": TITLE,
        "window": f"{START}..{END}",
        "revisions_in_window": len(revisions),
        "editor_id_prefix": "Baseline_",
        "revert_ties_per_1000_edits": ties_per_thousand(
            stats.get("signed_revert_edges") or 0, len(revisions)
        ),
        "revert": stats,
        "user_verified": False,
    }
    (OUT / "baseline_pope.json").write_text(json.dumps(payload, indent=2, default=str) + "\n")
    print("revisions", len(revisions), "edges", stats.get("signed_revert_edges"))


if __name__ == "__main__":
    main()
