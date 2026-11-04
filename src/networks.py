"""English revert network + descriptives (RQ1 mini-result)."""

from __future__ import annotations

from collections import Counter
from typing import Optional

import networkx as nx
import pandas as pd

from src.config import ARENA_TITLES, EVENT_END, EVENT_START, FIG_PILOT, PHASES
from src.preprocess import (
    EditorMap,
    is_revert_summary,
    looks_like_bot_name,
    sha1_identity_reverts_multi,
    tag_based_reverts,
)


def is_arena_bundle(bundle: dict) -> bool:
    """English conflict-born pages only. Long-lived seeds are not the arena."""
    return bundle.get("edition") == "en" and bundle.get("title") in ARENA_TITLES


def revisions_in_event_window(revisions: list[dict]) -> list[dict]:
    """Keep revisions whose UTC date falls in 22 Apr–30 Jun 2025."""
    kept = []
    for rev in revisions:
        day = (rev.get("timestamp") or "")[:10]
        if len(day) == 10 and EVENT_START <= day <= EVENT_END:
            kept.append(rev)
    return kept


def arena_bundles(bundles: list[dict]) -> list[dict]:
    """Event-window slices of the English arena articles."""
    out = []
    for bundle in bundles:
        if not is_arena_bundle(bundle) or bundle.get("missing"):
            continue
        sliced = dict(bundle)
        sliced["revisions"] = revisions_in_event_window(bundle.get("revisions") or [])
        out.append(sliced)
    return out


def _in_window(timestamp: Optional[str], edge_window) -> bool:
    if edge_window is None:
        return True
    start, end = edge_window
    return bool(timestamp) and start <= timestamp <= end


def _int_tags(raw: dict) -> dict[int, list[str]]:
    return {int(key): value for key, value in (raw or {}).items()}


def build_en_revert_network(
    bundles: list[dict],
    editor_map: EditorMap,
    edge_csv=None,
    tags_by_title: Optional[dict] = None,
    edge_window: Optional[tuple] = None,
) -> dict:
    """Revert ties.

    When `tags_by_title` has a page, the graph uses Wikipedia's revert tags and
    credits every reverted editor. Otherwise it uses SHA1 identity and also
    credits every reverted editor. SHA1 stays the comparison, not a second graph.
    `edge_window` keeps reverting revisions inside the window. Detection still
    sees earlier revisions, so a May revert can undo an April edit.
    """
    nodes_users = set()
    edges_raw = []
    summary_reverts = 0
    sha_reverts = 0
    sha_reverting_edits = 0
    primary_reverts = 0
    pages_with_tags = 0
    agreements = []

    for bundle in bundles:
        if bundle.get("edition") != "en" or bundle.get("missing"):
            continue
        title = bundle.get("title")
        revs = [r for r in bundle.get("revisions", []) if not looks_like_bot_name(r.get("user"))]
        for r in revs:
            if r.get("user") and _in_window(r.get("timestamp"), edge_window):
                nodes_users.add(r["user"])
            if is_revert_summary(r.get("comment")) and _in_window(r.get("timestamp"), edge_window):
                summary_reverts += 1
        sha_edges = sha1_identity_reverts_multi(revs)
        tags = None
        if tags_by_title is not None and title in tags_by_title:
            tags = _int_tags(tags_by_title[title])
            pages_with_tags += 1
            chosen = tag_based_reverts(revs, tags)
        else:
            chosen = sha_edges
        sha_kept = [e for e in sha_edges if _in_window(e.get("timestamp"), edge_window)]
        chosen_kept = [e for e in chosen if _in_window(e.get("timestamp"), edge_window)]
        sha_reverts += len(sha_kept)
        sha_reverting_edits += len({e["rev_id"] for e in sha_kept})
        primary_reverts += len(chosen_kept)
        if tags is not None:
            tag_ids = {e["rev_id"] for e in chosen_kept}
            sha_ids = {e["rev_id"] for e in sha_kept}
            agreements.append(
                {
                    "title": title,
                    "tag_reverts": len(tag_ids),
                    "sha1_reverts": len(sha_ids),
                    "in_both": len(tag_ids & sha_ids),
                    "tag_only": len(tag_ids - sha_ids),
                    "sha1_only": len(sha_ids - tag_ids),
                }
            )
        for e in chosen_kept:
            if e.get("reverter") and e.get("reverted") and e["reverter"] != e["reverted"]:
                if looks_like_bot_name(e["reverter"]) or looks_like_bot_name(e["reverted"]):
                    continue
                edges_raw.append(e)

    G = nx.DiGraph()
    counts: Counter = Counter()
    for e in edges_raw:
        a = editor_map.get(e["reverter"])
        b = editor_map.get(e["reverted"])
        counts[(a, b)] += 1
    for (a, b), w in counts.items():
        G.add_edge(a, b, weight=w, sign=-1)

    for u in nodes_users:
        G.add_node(editor_map.get(u))

    n_nodes = G.number_of_nodes()
    n_edges = G.number_of_edges()
    degrees = [d for _, d in G.degree()]
    weakly = nx.number_weakly_connected_components(G) if n_nodes else 0
    density = nx.density(G) if n_nodes else 0

    betweenness = {}
    if n_nodes and n_edges:
        betweenness = nx.betweenness_centrality(G)
    top_brokers = sorted(betweenness.items(), key=lambda x: x[1], reverse=True)[:8]

    edge_rows = [
        {"source": a, "target": b, "weight": w, "sign": -1}
        for (a, b), w in counts.items()
    ]
    if edge_csv is not None:
        pd.DataFrame(edge_rows).to_csv(edge_csv, index=False)

    stats = {
        "editors_nonbot": len(nodes_users),
        "nodes": n_nodes,
        "signed_revert_edges": n_edges,
        "sha1_reverts": sha_reverts,
        "sha1_reverting_edits": sha_reverting_edits,
        "primary_reverts": primary_reverts,
        "detector": "tag" if pages_with_tags else "sha1_identity_multi",
        "pages_with_tags": pages_with_tags,
        "detector_agreement": agreements,
        "summary_reverts": summary_reverts,
        "weakly_connected_components": weakly,
        "density": density,
        "mean_degree": (sum(degrees) / len(degrees)) if degrees else 0,
        "max_degree": max(degrees) if degrees else 0,
        "top_betweenness": [{"editor": e, "betweenness": b} for e, b in top_brokers],
    }
    return {"graph": G, "stats": stats}


def revisions_between(revisions: list[dict], start: str, end: str) -> list[dict]:
    """Inclusive UTC dates. Empty timestamps are dropped."""
    kept = []
    for rev in revisions:
        day = (rev.get("timestamp") or "")[:10]
        if len(day) == 10 and start <= day <= end:
            kept.append(rev)
    return kept


def bundles_between(bundles: list[dict], start: str, end: str) -> list[dict]:
    out = []
    for bundle in bundles:
        sliced = dict(bundle)
        sliced["revisions"] = revisions_between(bundle.get("revisions") or [], start, end)
        out.append(sliced)
    return out


def graph_descriptives(G: nx.Graph) -> dict:
    """Degree histogram, components, and isolates. Directed graphs use weak components."""
    degrees = [d for _, d in G.degree()]
    hist = Counter(degrees)
    n_nodes = G.number_of_nodes()
    if n_nodes == 0:
        components = 0
        largest = 0
    elif G.is_directed():
        parts = list(nx.weakly_connected_components(G))
        components = len(parts)
        largest = max(len(c) for c in parts)
    else:
        parts = list(nx.connected_components(G))
        components = len(parts)
        largest = max(len(c) for c in parts)
    return {
        "nodes": n_nodes,
        "edges": G.number_of_edges(),
        "components": components,
        "largest_component": largest,
        "isolates": sum(1 for d in degrees if d == 0),
        "mean_degree": (sum(degrees) / len(degrees)) if degrees else 0,
        "max_degree": max(degrees) if degrees else 0,
        "degree_histogram": {str(k): hist[k] for k in sorted(hist)},
    }


def build_coedit_network(bundles: list[dict], editor_map: EditorMap, edge_csv=None) -> dict:
    """Undirected positive ties: two editors who both edited the same article.

    Weight is the number of shared articles. A single article is a clique.
    Bots are dropped. Nodes are Editor_ ids.
    """
    article_editors: dict[str, set[str]] = {}
    for bundle in bundles:
        if bundle.get("edition") not in (None, "en") or bundle.get("missing"):
            continue
        editors = set()
        for rev in bundle.get("revisions") or []:
            user = rev.get("user")
            if not user or looks_like_bot_name(user):
                continue
            editors.add(editor_map.get(user))
        if editors:
            article_editors[bundle.get("title") or ""] = editors

    counts: Counter = Counter()
    nodes: set[str] = set()
    for editors in article_editors.values():
        nodes |= editors
        ordered = sorted(editors)
        for i, a in enumerate(ordered):
            for b in ordered[i + 1 :]:
                counts[(a, b)] += 1

    G = nx.Graph()
    G.add_nodes_from(nodes)
    for (a, b), w in counts.items():
        G.add_edge(a, b, weight=w, sign=1)

    if edge_csv is not None:
        pd.DataFrame(
            [{"source": a, "target": b, "weight": w, "sign": 1} for (a, b), w in counts.items()]
        ).to_csv(edge_csv, index=False)

    stats = graph_descriptives(G)
    stats["articles"] = sorted(article_editors)
    stats["definition"] = "shared_article_clique"
    return {"graph": G, "stats": stats}


def week5_report(bundles: list[dict], editor_map: EditorMap) -> dict:
    """Arena-only English networks for the full window, each phase, and cumulative growth.

    Rafale, Indus Waters Treaty, and PL-15 never enter, even if they are in `bundles`.
    """
    arena = arena_bundles(bundles)
    full_revert = build_en_revert_network(arena, editor_map, edge_csv=None)
    full_coedit = build_coedit_network(arena, editor_map, edge_csv=None)

    phases = {}
    for name, start, end in PHASES:
        sliced = bundles_between(arena, start, end)
        phases[name] = {
            "start": start,
            "end": end,
            "revert": graph_descriptives(build_en_revert_network(sliced, editor_map, edge_csv=None)["graph"]),
            "coedit": build_coedit_network(sliced, editor_map, edge_csv=None)["stats"],
        }

    growth = {}
    for name, _start, end in PHASES:
        sliced = bundles_between(arena, EVENT_START, end)
        growth[name] = {
            "through": end,
            "revert": graph_descriptives(build_en_revert_network(sliced, editor_map, edge_csv=None)["graph"]),
            "coedit": build_coedit_network(sliced, editor_map, edge_csv=None)["stats"],
        }

    return {
        "window": f"{EVENT_START}..{EVENT_END}",
        "articles": [b.get("title") for b in arena],
        "excluded": ["Dassault Rafale", "Indus Waters Treaty", "PL-15"],
        "nodes_are": "Editor_ ids",
        "bots": "usernames containing 'bot' are dropped",
        "revert": graph_descriptives(full_revert["graph"]),
        "coedit": full_coedit["stats"],
        "phases": phases,
        "growth": growth,
        "graphs": {"revert": full_revert["graph"], "coedit": full_coedit["graph"]},
    }


# --- Audit L9 rebuild: full-core networks, instant-based phases, time-window co-edit ---

def revisions_in_window_ts(revisions: list[dict], start_ts: str, end_ts: str) -> list[dict]:
    """Keep revisions whose full UTC timestamp is in [start_ts, end_ts). Instant-precise."""
    kept = []
    for rev in revisions:
        ts = rev.get("timestamp") or ""
        if len(ts) >= 20 and start_ts <= ts < end_ts:
            kept.append(rev)
    return kept


def core_event_bundles(bundles: list[dict], start_ts: str, end_ts: str) -> list[dict]:
    """Every English bundle sliced to the event window by instant. All core pages,
    not just the two arena articles (audit L9)."""
    out = []
    for bundle in bundles:
        if bundle.get("edition") != "en" or bundle.get("missing"):
            continue
        sliced = dict(bundle)
        sliced["revisions"] = revisions_in_window_ts(bundle.get("revisions") or [], start_ts, end_ts)
        out.append(sliced)
    return out


def build_timewindow_coedit_network(
    bundles: list[dict],
    editor_map: EditorMap,
    window_hours: float = 24.0,
    edge_csv=None,
) -> dict:
    """Positive ties: two editors who edited the SAME article within `window_hours`
    of each other (audit L10/§7.1). This is not a whole-article clique — an editor
    active in April and one active in June on the same page are not tied unless their
    edits are close in time. Weight = number of such close co-edit events."""
    from datetime import datetime, timezone

    def _ts(rev):
        t = rev.get("timestamp") or ""
        try:
            return datetime.strptime(t, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        except ValueError:
            return None

    counts: Counter = Counter()
    nodes: set[str] = set()
    window = window_hours * 3600
    for bundle in bundles:
        if bundle.get("edition") != "en" or bundle.get("missing"):
            continue
        events = []
        for rev in bundle.get("revisions") or []:
            user = rev.get("user")
            if not user or looks_like_bot_name(user):
                continue
            t = _ts(rev)
            if t is None:
                continue
            events.append((t, editor_map.get(user)))
            nodes.add(editor_map.get(user))
        events.sort(key=lambda e: e[0])
        # sliding window over time-ordered edits on this article
        for i in range(len(events)):
            ti, ei = events[i]
            for j in range(i + 1, len(events)):
                tj, ej = events[j]
                if (tj - ti).total_seconds() > window:
                    break
                if ei != ej:
                    counts[tuple(sorted((ei, ej)))] += 1
    G = nx.Graph()
    G.add_nodes_from(nodes)
    for (a, b), w in counts.items():
        G.add_edge(a, b, weight=w, sign=1)
    if edge_csv is not None:
        pd.DataFrame(
            [{"source": a, "target": b, "weight": w, "sign": 1} for (a, b), w in counts.items()]
        ).to_csv(edge_csv, index=False)
    stats = graph_descriptives(G)
    stats["definition"] = f"co-edit within {window_hours}h on the same article"
    stats["window_hours"] = window_hours
    return {"graph": G, "stats": stats}


def phase_rates(bundles: list[dict], phases_instant) -> dict:
    """Edits and per-day edit rate in each instant-bounded phase, pooled over bundles."""
    from datetime import datetime, timezone

    def _dt(ts):
        return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)

    out = {}
    for name, start, end in phases_instant:
        n = 0
        for bundle in bundles:
            if bundle.get("edition") != "en":
                continue
            for rev in bundle.get("revisions") or []:
                ts = rev.get("timestamp") or ""
                if len(ts) >= 20 and start <= ts < end and not looks_like_bot_name(rev.get("user")):
                    n += 1
        days = max((_dt(end) - _dt(start)).total_seconds() / 86400.0, 1e-9)
        out[name] = {
            "start": start,
            "end": end,
            "duration_days": round(days, 3),
            "edits": n,
            "edits_per_day": round(n / days, 2),
        }
    return out


def save_degree_figure(G: nx.DiGraph, path=None, title=None) -> str:
    import matplotlib.pyplot as plt

    path = path or (FIG_PILOT / "pilot_en_degree_hist.png")
    degrees = [d for _, d in G.degree()]
    fig, ax = plt.subplots(figsize=(6, 4))
    if degrees:
        ax.hist(degrees, bins=min(20, max(degrees) + 1), color="#1B3A5F", edgecolor="white")
    ax.set_xlabel("Degree (revert network)")
    ax.set_ylabel("Editors")
    ax.set_title(title or "Pilot English revert network — degree histogram")
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return str(path)
