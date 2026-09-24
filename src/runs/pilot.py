"""Stage-0 entry point: F10 → collect 5×3 → analyze → catalogue scope → match."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from src.analyze import load_bundles, run_analysis
from src.catalogue import scope_catalogue
from src.collect import collect_pilot
from src.config import PILOT_DIR
from src.match import load_pilot_claims, match_all, write_pilot_claims_from_scope
from src.verify_resources import run_f10


def main() -> None:
    t0 = time.time()
    print("F10 resource re-verify…", flush=True)
    checks = run_f10()
    for c in checks:
        print(f"  {c['status']:4} {c['resource']}", flush=True)

    print("Collect 5×3…", flush=True)
    collection = collect_pilot()
    for row in collection["collected"]:
        print(
            f"  {row.get('edition')} {row.get('seed')}: "
            f"revs={row.get('revision_count')} missing={row.get('missing')}",
            flush=True,
        )

    print("Analyze (reverts / citations / pageviews)…", flush=True)
    analysis = run_analysis()
    print("  network nodes", analysis["rq1_network"]["nodes"], "edges", analysis["rq1_network"]["signed_revert_edges"])

    print("F1 catalogue scope (fetched pages only)…", flush=True)
    scope = scope_catalogue()
    print("  pages_200", scope["pages_200"], "text_encodable_guess", scope["text_encodable_guess"])

    coded = load_pilot_claims()
    if coded and any(c.get("valence") for c in coded):
        print("F3/F2 matching on coded pilot_claims.json (UNVERIFIED)…", flush=True)
        claims = coded
    else:
        print("F3/F2 matching on scoped titles (UNVERIFIED)…", flush=True)
        claims = write_pilot_claims_from_scope(scope, n=10)
    bundles = load_bundles()
    matches = match_all(claims, bundles) if claims else []
    hits = sum(1 for m in matches if m.get("inserted_at"))
    print(f"  claims={len(claims)} match_rows={len(matches)} with_insertion={hits}")

    elapsed = time.time() - t0
    run = {
        "elapsed_s": elapsed,
        "f10_pass": sum(1 for c in checks if c["status"] == "pass"),
        "f10_fail": sum(1 for c in checks if c["status"] == "fail"),
        "collection": collection,
        "analysis_path": str(PILOT_DIR / "pilot_analysis_summary.json"),
        "scope_path": str(PILOT_DIR / "claim_catalogue_scope.json"),
        "matches_path": str(PILOT_DIR / "pilot_claim_matches.csv"),
        "n_claims": len(claims),
        "n_match_hits": hits,
    }
    (PILOT_DIR / "pilot_run.json").write_text(json.dumps(run, indent=2, default=str))
    print(f"Done in {elapsed:.1f}s", flush=True)


if __name__ == "__main__":
    main()
