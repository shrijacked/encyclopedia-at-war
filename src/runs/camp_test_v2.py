"""Camp test v2 (audit L1/L11): between-group revert test + configuration-model
null + power analysis at the real label coverage, with strict and broad label sets.

Labels are reconstructed from the LOCAL API cache (no network): strict = home wiki;
broad = cross-wiki edit counts above a threshold (the signal the Week-6 code fetched
via guiprop=merged but never used). No username is written out; only Editor_ ids and
cluster-level counts.

Writes data/derived/rq1_v2/camp_test_v2.json.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import networkx as nx

from src.config import CACHE, DERIVED
from src.preprocess import EditorMap
from src.week6 import (
    between_group_test,
    camp_power_simulation,
    configuration_model_modularity,
    h1_verdict_v2,
)

OUT = DERIVED / "rq1_v2"
INDIC = {"hiwiki", "bnwiki", "tawiki", "tewiki", "mrwiki", "mlwiki", "knwiki",
         "guwiki", "orwiki", "sawiki", "newiki", "aswiki"}
PK_WIKIS = {"urwiki", "pnbwiki", "sdwiki", "pswiki"}
MIN_EDITS = 5  # audit L11: ignore one or two stray cross-wiki edits


def _reverse_map() -> dict[str, str]:
    fwd = EditorMap()._fwd
    return {name: eid for name, eid in fwd.items()}


def _cache_records():
    for p in CACHE.glob("*.json"):
        if p.stat().st_size > 400_000:
            continue
        try:
            rec = json.loads(p.read_text())
        except Exception:
            continue
        j = rec.get("json") if isinstance(rec, dict) else None
        if isinstance(j, dict) and "globaluserinfo" in json.dumps(j.get("query", {}))[:200]:
            yield j


def reconstruct_labels(name_to_id: dict[str, str]):
    strict: dict[str, str] = {}
    broad: dict[str, str] = {}
    for j in _cache_records():
        g = (j.get("query") or {}).get("globaluserinfo") or {}
        name = g.get("name")
        if not name or name not in name_to_id or g.get("missing") is not None:
            continue
        eid = name_to_id[name]
        home = (g.get("home") or "").lower()
        strict[eid] = "india" if home.startswith("hi") else "pakistan" if home.startswith("ur") else "unknown"
        wikis = {m.get("wiki"): (m.get("editcount") or 0) for m in (g.get("merged") or [])}
        india = any(wikis.get(w, 0) >= MIN_EDITS for w in INDIC)
        pak = any(wikis.get(w, 0) >= MIN_EDITS for w in PK_WIKIS)
        broad[eid] = "india" if india and not pak else "pakistan" if pak and not india else "unknown"
    return strict, broad


def _graph() -> nx.Graph:
    G = nx.Graph()
    import csv
    edges = OUT / "rq1_v2_revert_edges.csv"
    with edges.open() as fh:
        for row in csv.DictReader(fh):
            a, b = row["source"], row["target"]
            if a != b:
                G.add_edge(a, b)
    return G


def _coverage(G, labels):
    labeled = [n for n in G.nodes if labels.get(n) in ("india", "pakistan")]
    return len(labeled), len(labeled) / max(G.number_of_nodes(), 1)


def _run(G, labels, name):
    n_lab, frac = _coverage(G, labels)
    between = between_group_test(G, labels, n_perm=999, seed=0)
    counts = Counter(labels.get(node) for node in G.nodes if labels.get(node) in ("india", "pakistan"))
    power = camp_power_simulation(
        n_nodes=G.number_of_nodes(), n_edges=G.number_of_edges(),
        frac_labeled=max(frac, 1e-6), cross_prob=0.8, n_sims=100, n_perm=199, seed=0,
        n_india_labels=counts.get("india", 0), n_pakistan_labels=counts.get("pakistan", 0),
    )
    null_model = configuration_model_modularity(nx.DiGraph(G), n_null=50, seed=0)
    verdict = h1_verdict_v2(between, power, null_model, tenure={})
    return {
        "label_set": name,
        "n_labeled_nodes": n_lab,
        "label_coverage": round(frac, 4),
        "label_counts": dict(Counter(
            labels.get(node) for node in G.nodes if labels.get(node) in ("india", "pakistan")
        )),
        "between_group_test": between,
        "power_at_real_coverage": power,
        "community_null_model": null_model,
        "verdict": verdict,
    }


def labels_from_file():
    path = OUT / "editor_labels.json"
    if not path.exists():
        return None
    payload = json.loads(path.read_text())
    strict, broad = {}, {}
    for row in payload.get("editors") or []:
        editor = row.get("editor")
        if not editor:
            continue
        broad[editor] = row.get("label") or "unknown"
        strict[editor] = row.get("home_label") or "unknown"
    return strict, broad


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    G = _graph()
    stored = labels_from_file()
    if stored is None:
        name_to_id = _reverse_map()
        strict, broad = reconstruct_labels(name_to_id)
        source = "api_cache"
    else:
        strict, broad = stored
        source = "editor_labels.json"
    payload = {
        "what_this_is": (
            "Camp test v2 (audit L1). Between-group revert test vs a label-shuffled null, "
            "a degree-preserving modularity null, and a power analysis at the real label "
            "coverage. Verdict is inconclusive when the test lacks power — absence of a "
            "detectable signal is not evidence of no camps. Cluster-level only."
        ),
        "graph": {"nodes": G.number_of_nodes(), "edges": G.number_of_edges(),
                  "source": "rq1_v2_revert_edges.csv (full core, event window)"},
        "label_source": source,
        "min_cross_wiki_edits_for_broad_label": MIN_EDITS,
        "strict_home_wiki": _run(G, strict, "strict_home_wiki"),
        "broad_cross_wiki": _run(G, broad, "broad_cross_wiki"),
    }
    (OUT / "camp_test_v2.json").write_text(json.dumps(payload, indent=2, default=str))
    for key in ("strict_home_wiki", "broad_cross_wiki"):
        r = payload[key]
        print(key, "| labeled", r["n_labeled_nodes"], "coverage", r["label_coverage"],
              "| pairs", r["between_group_test"]["n_labeled_pairs"],
              "p", r["between_group_test"]["pvalue"],
              "| power", r["power_at_real_coverage"]["detection_rate"],
              "| verdict", r["verdict"]["h1"], flush=True)


if __name__ == "__main__":
    main()
