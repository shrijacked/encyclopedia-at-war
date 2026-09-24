"""Re-match coded claims and rebuild the event-window English revert network.

Does not re-download. Does not overwrite the all-history pilot graph.
Every claim hit stays UNVERIFIED.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import CLAIMS_DIR, FIG_WEEK5, PILOT_DIR, RAW, WEEK5_DIR
from src.match import load_pilot_claims, match_claim_on_bundle
from src.networks import arena_bundles, build_en_revert_network, save_degree_figure
from src.preprocess import EditorMap

import pandas as pd


def _raw_bundles():
    for path in sorted(RAW.glob("*__*.json")):
        if path.name.startswith("pilot_"):
            continue
        yield json.loads(path.read_text())


def match_claims(claims: list[dict], csv_name: str) -> dict:
    """Match claims that carry pattern_groups. Writes a new file. Leaves the pilot CSV alone."""
    coded = [c for c in claims if c.get("pattern_groups")]
    rows = []
    for bundle in _raw_bundles():
        if bundle.get("missing"):
            continue
        print(f"  scan {bundle.get('edition')} {bundle.get('title')}", flush=True)
        for claim in coded:
            row = match_claim_on_bundle(claim, bundle)
            row["match_basis"] = "census_claim_patterns"
            row["valence"] = claim.get("valence")
            rows.append(row)
        del bundle
    pd.DataFrame(rows).to_csv(CLAIMS_DIR / csv_name, index=False)
    json_name = csv_name.replace(".csv", ".json")
    (CLAIMS_DIR / json_name).write_text(json.dumps(rows, ensure_ascii=False, indent=2))
    hits = [r for r in rows if r.get("inserted_at")]
    summary = {
        "n_claims": len(coded),
        "n_rows": len(rows),
        "n_insertion_hits": len(hits),
        "hits_by_claim": {},
        "note": "UNVERIFIED keyword hits. Not survival findings.",
    }
    for row in hits:
        summary["hits_by_claim"].setdefault(row["claim_id"], []).append(
            {
                "edition": row["edition"],
                "article": row["article"],
                "inserted_at": row["inserted_at"],
                "mention_frame": row.get("mention_frame"),
            }
        )
    return summary


def rematch_coded_claims() -> dict:
    claims = load_pilot_claims()
    if not claims or not any(c.get("valence") for c in claims):
        raise SystemExit("pilot_claims.json has no coded valence claims; refusing to match titles")
    rows = []
    for bundle in _raw_bundles():
        if bundle.get("missing"):
            continue
        for claim in claims:
            row = match_claim_on_bundle(claim, bundle)
            row["match_basis"] = "coded_claim_patterns"
            row["valence"] = claim.get("valence")
            rows.append(row)
        del bundle
    pd.DataFrame(rows).to_csv(PILOT_DIR / "pilot_claim_matches.csv", index=False)
    (PILOT_DIR / "pilot_claim_matches.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2)
    )
    hits = [r for r in rows if r.get("inserted_at")]
    summary = {
        "n_claims": len(claims),
        "n_rows": len(rows),
        "n_insertion_hits": len(hits),
        "hits_by_claim": {},
        "note": "UNVERIFIED keyword hits on coded patterns. Not survival findings.",
    }
    for row in hits:
        summary["hits_by_claim"].setdefault(row["claim_id"], []).append(
            {"edition": row["edition"], "article": row["article"], "inserted_at": row["inserted_at"]}
        )
    return summary


def rebuild_event_window_network() -> dict:
    bundles = []
    for bundle in _raw_bundles():
        if bundle.get("edition") != "en":
            continue
        for rev in bundle.get("revisions") or []:
            rev.pop("content", None)
        bundles.append(bundle)
    sliced = arena_bundles(bundles)
    emap = EditorMap()
    net = build_en_revert_network(
        sliced,
        emap,
        edge_csv=WEEK5_DIR / "event_window_en_revert_edges.csv",
    )
    emap.save()
    fig = save_degree_figure(
        net["graph"],
        path=FIG_WEEK5 / "event_window_en_degree_hist.png",
        title="Event-window English arena — degree histogram (not a finding)",
    )
    stats = dict(net["stats"])
    stats["articles"] = [b.get("title") for b in sliced]
    stats["window"] = "2025-04-22..2025-06-30"
    stats["excluded"] = ["Dassault Rafale", "Indus Waters Treaty", "PL-15"]
    stats["figure"] = fig
    stats["note"] = "Descriptive arena graph. Not an RQ1 finding. Camps not labeled."
    (WEEK5_DIR / "event_window_rq1.json").write_text(json.dumps(stats, indent=2))
    return stats


def main() -> None:
    print("Rematch coded claims…", flush=True)
    match_summary = rematch_coded_claims()
    print(
        f"  rows={match_summary['n_rows']} insertion_hits={match_summary['n_insertion_hits']}",
        flush=True,
    )
    print("Event-window arena network…", flush=True)
    stats = rebuild_event_window_network()
    print(
        f"  nodes={stats['nodes']} edges={stats['signed_revert_edges']} sha1={stats['sha1_reverts']}",
        flush=True,
    )
    (PILOT_DIR / "post_gate_summary.json").write_text(
        json.dumps({"matches": match_summary, "rq1_event_window": stats}, indent=2, default=str)
    )


if __name__ == "__main__":
    main()
