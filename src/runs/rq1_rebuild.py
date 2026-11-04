"""RQ1 v2 rebuild (audit L9): revert + time-window co-edit networks on the FULL
62-page English core, instant-based phases, per-day rates, and a configuration-model
null for the community count.

Writes data/derived/rq1_v2/ alongside the Week 5/6 files (originals untouched).
Does not download. The comparison-article baseline (audit L7) needs a fresh page
download and is left as a marked TODO at the end.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import (
    ARENA_TITLES,
    CORPUS_DIR,
    DERIVED,
    EVENT_END_TS,
    EVENT_START_TS,
    PHASES_INSTANT,
    RAW,
)
from src.networks import (
    build_en_revert_network,
    build_timewindow_coedit_network,
    core_event_bundles,
    graph_descriptives,
    phase_rates,
)
from src.week6 import configuration_model_modularity
from src.preprocess import EditorMap

OUT = DERIVED / "rq1_v2"


def _core_titles() -> list[str]:
    return list(json.loads((CORPUS_DIR / "article_core.json").read_text())["titles"])


def _load_core_metadata() -> list[dict]:
    """One page at a time; keep only the fields the networks need, drop content."""
    bundles = []
    for title in _core_titles():
        path = RAW / f"en__{title}.json"
        if not path.exists():
            continue
        b = json.loads(path.read_text())
        revs = [
            {"revid": r.get("revid"), "user": r.get("user"),
             "sha1": r.get("sha1"), "timestamp": r.get("timestamp"),
             "comment": r.get("comment")}
            for r in (b.get("revisions") or [])
        ]
        bundles.append({"edition": "en", "title": b.get("title") or title, "revisions": revs})
        del b
    return bundles


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    bundles = _load_core_metadata()
    core = core_event_bundles(bundles, EVENT_START_TS, EVENT_END_TS)
    emap = EditorMap()
    tags_by_title = {}
    for title in _core_titles():
        path = RAW / f"tags__en__{title.replace('/', '_')}.json"
        if path.exists():
            tags_by_title[title] = json.loads(path.read_text())

    # Full stored history so a May revert can undo an April edit. Edges stay in the window.
    revert = build_en_revert_network(
        bundles,
        emap,
        edge_csv=OUT / "rq1_v2_revert_edges.csv",
        tags_by_title=tags_by_title,
        edge_window=(EVENT_START_TS, EVENT_END_TS),
    )
    coedit = build_timewindow_coedit_network(core, emap, window_hours=24.0,
                                             edge_csv=OUT / "rq1_v2_coedit_edges.csv")
    emap.save()

    rates = phase_rates(core, PHASES_INSTANT)
    null_model = configuration_model_modularity(revert["graph"], n_null=50, seed=0)

    arena_pages = [b.get("title") for b in core if b.get("title") in ARENA_TITLES]
    payload = {
        "what_this_is": (
            "RQ1 v2. Revert and time-window co-edit networks on the full English core "
            "(event window, instant-based phases). Replaces the 2-article Week 5/6 build. "
            "Descriptive only — camp verdict is in camp_test_v2.json. No person is labelled."
        ),
        "window": f"{EVENT_START_TS}..{EVENT_END_TS}",
        "n_core_pages_with_event_revisions": sum(1 for b in core if b["revisions"]),
        "arena_pages_present": arena_pages,
        "revert": {k: v for k, v in revert["stats"].items() if k != "detector_agreement"},
        "detector_agreement_by_page": revert["stats"].get("detector_agreement"),
        "coedit": coedit["stats"],
        "phases_instant": rates,
        "community_null_model": null_model,
        "comparison_article_baseline": {
            "status": "BUILT",
            "file": "data/derived/rq1_v2/baseline_pope.json",
            "note": (
                "Death and funeral of Pope Francis, 21 Apr–30 Jun 2025. "
                "Editor ids in that file use the Baseline_ prefix and are not the war Editor_ ids."
            ),
        },
    }
    (OUT / "rq1_v2.json").write_text(json.dumps(payload, indent=2, default=str))

    note = [
        "# RQ1 v2 note (audit L9 rebuild)",
        "",
        "Full 62-page English core, event window, instant-based phases (IST event times).",
        "Co-edit ties are same-article edits within 24h, not whole-article cliques.",
        "Descriptive only. Camp verdict: see camp_test_v2.json. No camp labels here.",
        "",
        f"- Core pages with event-window revisions: {payload['n_core_pages_with_event_revisions']} (`rq1_v2.json` -> `n_core_pages_with_event_revisions`)",
        f"- Revert nodes: {revert['stats']['nodes']} (`rq1_v2.json` -> `revert.nodes`)",
        f"- Revert edges: {revert['stats']['signed_revert_edges']} (`rq1_v2.json` -> `revert.signed_revert_edges`)",
        f"- Detector: {revert['stats']['detector']} on {revert['stats']['pages_with_tags']} pages (`rq1_v2.json` -> `revert.detector`)",
        f"- SHA1 editor-ties in the window (one revert can make several): {revert['stats']['sha1_reverts']} (`rq1_v2.json` -> `revert.sha1_reverts`). This is not a count of reverting edits.",
        f"- Co-edit (<=24h) nodes/edges: {coedit['stats']['nodes']}/{coedit['stats']['edges']} (`rq1_v2.json` -> `coedit`)",
        f"- Community count vs degree-preserving null (modularity z): {null_model.get('z_score')} (`rq1_v2.json` -> `community_null_model.z_score`)",
        "",
        "Per-day edit rate by phase:",
    ]
    for name, row in rates.items():
        note.append(f"- {name} ({row['start']}..{row['end']}, {row['duration_days']}d): "
                    f"{row['edits']} edits, {row['edits_per_day']}/day (`rq1_v2.json` -> `phases_instant.{name}`)")
    (OUT / "rq1_v2_note.md").write_text("\n".join(note) + "\n")

    print("RQ1 v2:",
          "revert_nodes", revert["stats"]["nodes"],
          "revert_edges", revert["stats"]["signed_revert_edges"],
          "coedit_edges", coedit["stats"]["edges"],
          "modularity_z", null_model.get("z_score"), flush=True)


if __name__ == "__main__":
    main()
