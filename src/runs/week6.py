"""Build the Week 6 RQ1 result from the arena graph and public editor signals.

Writes Editor_ ids and cluster shares only. Does not write usernames or user pages.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import ARENA_TITLES, EVENT_START, FIG_WEEK6, RAW, WEEK6_DIR
from src.mediawiki import api_query
from src.networks import arena_bundles, week5_report
from src.preprocess import EditorMap, looks_like_bot_name
from src.week6 import (
    account_age_days,
    bipartite_from_revisions,
    broker_ids,
    broker_tenure_test,
    communities_louvain,
    h1_verdict,
    k_core_summary,
    parse_home_wiki,
    parse_user_batch,
    permutation_pvalue,
    public_signal,
)

def _anon(username: str) -> bool:
    if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", username):
        return True
    return username.count(":") >= 2


def _load_arena():
    bundles = []
    for title in ARENA_TITLES:
        bundle = json.loads((RAW / f"en__{title}.json").read_text())
        for rev in bundle.get("revisions") or []:
            rev.pop("content", None)
        bundles.append(bundle)
    return arena_bundles(bundles)


def _hours(bundles, editor_of) -> dict[str, float]:
    stamps = defaultdict(list)
    for bundle in bundles:
        for rev in bundle.get("revisions") or []:
            user = rev.get("user")
            if not user or looks_like_bot_name(user):
                continue
            editor = editor_of(user)
            ts = rev.get("timestamp") or ""
            if editor and len(ts) >= 13:
                stamps[editor].append(int(ts[11:13]))
    return {editor: float(median(hours)) for editor, hours in stamps.items() if hours}


def _fetch_signals(id_to_name: dict[str, str]) -> dict[str, dict]:
    """Public signals. The returned dict is keyed by Editor_ id and has no username."""
    names = [name for name in id_to_name.values() if not _anon(name)]
    by_name: dict[str, dict] = {}
    for i in range(0, len(names), 50):
        chunk = names[i : i + 50]
        payload = api_query(
            "en",
            {
                "action": "query",
                "list": "users",
                "ususers": "|".join(chunk),
                "usprop": "registration|editcount",
            },
        )
        by_name.update(parse_user_batch(payload))
        print(f"  registration {min(i + 50, len(names))}/{len(names)}", flush=True)

    out = {}
    for editor, name in id_to_name.items():
        row = by_name.get(name, {})
        home = None
        wikitext = None
        pre = None
        capped = False
        if not _anon(name):
            home_payload = api_query(
                "en",
                {"action": "query", "meta": "globaluserinfo", "guiuser": name, "guiprop": "merged"},
            )
            home = parse_home_wiki(home_payload)
            try:
                page = api_query(
                    "en",
                    {
                        "action": "parse",
                        "page": f"User:{name}",
                        "prop": "wikitext",
                        "formatversion": "2",
                    },
                )
                wikitext = (page.get("parse") or {}).get("wikitext")
            except Exception:
                wikitext = None
            contribs = api_query(
                "en",
                {
                    "action": "query",
                    "list": "usercontribs",
                    "ucuser": name,
                    "ucend": "2025-04-22T00:00:00Z",
                    "ucdir": "older",
                    "uclimit": "500",
                    "ucprop": "ids",
                },
            )
            rows = contribs.get("query", {}).get("usercontribs") or []
            pre = len(rows)
            capped = "continue" in contribs
        out[editor] = {
            "account_age_days": account_age_days(row.get("registration")),
            "lifetime_editcount": row.get("lifetime_editcount"),
            "preconflict_edits": pre,
            "preconflict_edits_capped": capped,
            "signal": public_signal(home, wikitext),
        }
        if len(out) % 25 == 0:
            print(f"  signals {len(out)}/{len(id_to_name)}", flush=True)
    return out


def _cluster_rows(groups, signals, hours) -> list[dict]:
    rows = []
    for i, group in enumerate(groups, 1):
        counts = Counter(signals.get(e, {}).get("signal", "unknown") for e in group)
        member_hours = [hours[e] for e in group if e in hours]
        rows.append(
            {
                "community": i,
                "size": len(group),
                "india_share": counts.get("india", 0) / len(group),
                "pakistan_share": counts.get("pakistan", 0) / len(group),
                "unknown_share": counts.get("unknown", 0) / len(group),
                "median_edit_hour_utc": float(median(member_hours)) if member_hours else None,
            }
        )
    return rows


def _figures(groups, core, bipartite) -> None:
    import matplotlib

    matplotlib.use("Agg", force=False)
    import matplotlib.pyplot as plt

    FIG_WEEK6.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    sizes = [len(g) for g in groups] or [0]
    ax.bar(range(1, len(sizes) + 1), sizes, color="#1B3A5F")
    ax.set_xlabel("Community (largest first)")
    ax.set_ylabel("Editors")
    ax.set_title("Revert-network communities, English arena, 22 Apr–30 Jun 2025")
    fig.tight_layout()
    fig.savefig(FIG_WEEK6 / "week6_communities.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.bar(
        ["One article", "Both articles"],
        [bipartite["editors_on_one_article"], bipartite["editors_on_both_articles"]],
        color=["#1B3A5F", "#9B2D3B"],
    )
    ax.set_ylabel("Editors")
    ax.set_title("Editor–article bipartite graph, English arena")
    fig.tight_layout()
    fig.savefig(FIG_WEEK6 / "week6_bipartite.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.bar(["Main k-core"], [core["core_nodes"]], color="#1B3A5F")
    ax.set_ylabel("Editors")
    ax.set_title(f"Main k-core of the revert graph (k = {core['max_k']})")
    fig.tight_layout()
    fig.savefig(FIG_WEEK6 / "week6_kcore.png", dpi=140)
    plt.close(fig)


def main() -> None:
    bundles = _load_arena()
    emap = EditorMap()
    report = week5_report(bundles, emap)
    graph = report["graphs"]["revert"]
    # Only editors who actually have a revert tie need a public-signal lookup.
    linked = {n for n in graph.nodes if graph.degree(n) > 0}
    reverse = {editor: name for name, editor in emap._fwd.items()}
    id_to_name = {editor: reverse[editor] for editor in linked if editor in reverse}
    print(f"linked_editors={len(linked)} lookups={len(id_to_name)}", flush=True)
    signals = _fetch_signals(id_to_name)
    hours = _hours(bundles, lambda user: None if not user or looks_like_bot_name(user) else emap.get(user))
    groups = communities_louvain(graph, seed=0)
    core = k_core_summary(graph)
    brokers = broker_ids(graph, k=10)
    labels = {editor: signals.get(editor, {}).get("signal", "unknown") for editor in linked}
    # Editors inside a community who were not linked still count as unknown.
    for group in groups:
        for editor in group:
            labels.setdefault(editor, "unknown")
    alignment = permutation_pvalue(groups, labels, n_perm=499, seed=0)
    tenure_days = {editor: (signals.get(editor) or {}).get("account_age_days") for editor in labels}
    tenure = broker_tenure_test([row["editor"] for row in brokers], tenure_days, n_perm=499, seed=0)
    verdict = h1_verdict(alignment, tenure)
    editor_of = lambda user: None if not user or looks_like_bot_name(user) else emap.get(user)
    bipartite = bipartite_from_revisions(bundles, editor_of)
    pre_counts = [
        row["preconflict_edits"]
        for row in signals.values()
        if row.get("preconflict_edits") is not None
    ]
    payload = {
        "window": "2025-04-22..2025-06-30",
        "articles": [b.get("title") for b in bundles],
        "revert_nodes": graph.number_of_nodes(),
        "revert_edges": graph.number_of_edges(),
        "communities": _cluster_rows(groups, signals, hours),
        "community_count_size_at_least_2": len(groups),
        "k_core": {"max_k": core["max_k"], "core_nodes": core["core_nodes"], "editors": core["editors"]},
        "brokers": brokers,
        "broker_tenure": tenure,
        "preconflict_edit_count": {
            "editors_measured": len(pre_counts),
            "median": float(median(pre_counts)) if pre_counts else None,
            "capped_at_500": sum(1 for row in signals.values() if row.get("preconflict_edits_capped")),
            "note": "Edits on English Wikipedia before 22 Apr 2025, capped at 500.",
        },
        "alignment": alignment,
        "h1": verdict,
        "editing_hour_note": "India (UTC+5:30) and Pakistan (UTC+5) cannot be separated by editing hour. Hour is reported, not used as a national label.",
        "signal_counts": dict(Counter(labels.values())),
        "bipartite": {
            "editors_on_one_article": bipartite["editors_on_one_article"],
            "editors_on_both_articles": bipartite["editors_on_both_articles"],
            "edges": len(bipartite["edges"]),
        },
        "persons_labeled_nationalist": 0,
    }
    # Tenure without the national signal, so the file does not label a person.
    tenure_rows = {
        editor: {
            "account_age_days": row.get("account_age_days"),
            "preconflict_edits": row.get("preconflict_edits"),
            "preconflict_edits_capped": row.get("preconflict_edits_capped"),
            "lifetime_editcount": row.get("lifetime_editcount"),
        }
        for editor, row in signals.items()
    }
    WEEK6_DIR.mkdir(parents=True, exist_ok=True)
    (WEEK6_DIR / "week6_rq1.json").write_text(json.dumps(payload, indent=2))
    (WEEK6_DIR / "week6_tenure.json").write_text(json.dumps(tenure_rows, indent=2))
    (WEEK6_DIR / "week6_bipartite_edges.csv").write_text(
        "editor,article\n" + "\n".join(f"{row['editor']},{row['article']}" for row in bipartite["edges"]) + "\n"
    )
    _figures(groups, core, bipartite)
    note = [
        "# Week 6 RQ1 note",
        "",
        "Same English arena as Week 5. Cluster shares only. No person is called a nationalist.",
        "Editing hour cannot separate India and Pakistan.",
        "",
        f"- H1: {verdict['h1']} (`week6_rq1.json` → `h1.h1`)",
        f"- Communities of size at least 2: {payload['community_count_size_at_least_2']} (`week6_rq1.json` → `community_count_size_at_least_2`)",
        f"- Aligned communities: {alignment['observed_aligned_communities']} (`week6_rq1.json` → `alignment.observed_aligned_communities`)",
        f"- Alignment p-value: {alignment['pvalue']} (`week6_rq1.json` → `alignment.pvalue`)",
        f"- Main k-core k: {core['max_k']} (`week6_rq1.json` → `k_core.max_k`)",
        f"- Main k-core editors: {core['core_nodes']} (`week6_rq1.json` → `k_core.core_nodes`)",
        f"- Editors on both articles: {bipartite['editors_on_both_articles']} (`week6_rq1.json` → `bipartite.editors_on_both_articles`)",
        "",
        verdict["reason"],
        "",
    ]
    (WEEK6_DIR / "week6_note.md").write_text("\n".join(note))
    print(verdict["h1"], alignment, tenure["status"], flush=True)


if __name__ == "__main__":
    main()
