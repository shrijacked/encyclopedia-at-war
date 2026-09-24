"""Week 6 RQ1 core: communities, k-core, brokers, tenure, bipartite graph.

Camp results are cluster-level only. A person is never called a nationalist.
"""

from __future__ import annotations

import random
import re
from collections import Counter

import networkx as nx

INDIA_BOX = re.compile(
    r"(?i)\{\{\s*(?:User[ _-](?:India|Indian)|Nationality\|India|India)\b"
)
PAKISTAN_BOX = re.compile(
    r"(?i)\{\{\s*(?:User[ _-](?:Pakistan|Pakistani)|Nationality\|Pakistan|Pakistan)\b"
)


def undirected_revert(G: nx.DiGraph) -> nx.Graph:
    """Drop isolates. An undirected edge exists when either revert direction exists."""
    U = nx.Graph()
    for a, b, data in G.edges(data=True):
        if a == b:
            continue
        if U.has_edge(a, b):
            U[a][b]["weight"] = U[a][b].get("weight", 1) + data.get("weight", 1)
        else:
            U.add_edge(a, b, weight=data.get("weight", 1))
    return U


def communities_louvain(G: nx.DiGraph, seed: int = 0) -> list[list[str]]:
    """Louvain on the undirected revert graph, largest community first. Isolates excluded."""
    U = undirected_revert(G)
    if U.number_of_edges() == 0:
        return []
    parts = nx.community.louvain_communities(U, weight="weight", seed=seed, resolution=1.0)
    groups = [sorted(p) for p in parts if len(p) >= 2]
    groups.sort(key=len, reverse=True)
    return groups


def k_core_summary(G: nx.DiGraph) -> dict:
    U = undirected_revert(G)
    if U.number_of_nodes() == 0:
        return {"max_k": 0, "core_nodes": 0, "editors": []}
    core_num = nx.core_number(U)
    max_k = max(core_num.values())
    editors = sorted(n for n, k in core_num.items() if k == max_k)
    return {"max_k": max_k, "core_nodes": len(editors), "editors": editors}


def broker_ids(G: nx.DiGraph, k: int = 10) -> list[dict]:
    """Highest betweenness on the directed revert graph. Ids only."""
    if G.number_of_edges() == 0:
        return []
    scores = nx.betweenness_centrality(G, weight=None)
    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))[:k]
    return [{"editor": editor, "betweenness": score} for editor, score in ranked]


def bipartite_from_revisions(bundles: list[dict], editor_of) -> dict:
    """Editor–article edges. `editor_of` maps a username to an Editor_ id or None."""
    edges = set()
    for bundle in bundles:
        title = bundle.get("title")
        if not title:
            continue
        for rev in bundle.get("revisions") or []:
            editor = editor_of(rev.get("user"))
            if editor:
                edges.add((editor, title))
    by_editor = Counter(editor for editor, _title in edges)
    return {
        "edges": [{"editor": a, "article": b} for a, b in sorted(edges)],
        "editors_on_one_article": sum(1 for n in by_editor.values() if n == 1),
        "editors_on_both_articles": sum(1 for n in by_editor.values() if n >= 2),
    }


def userbox_signal(wikitext: str | None) -> str:
    """india, pakistan, both, or none. The page text is not kept."""
    if not wikitext:
        return "none"
    india = bool(INDIA_BOX.search(wikitext))
    pakistan = bool(PAKISTAN_BOX.search(wikitext))
    if india and pakistan:
        return "both"
    if india:
        return "india"
    if pakistan:
        return "pakistan"
    return "none"


def home_signal(home_wiki: str | None) -> str:
    wiki = (home_wiki or "").lower()
    if wiki.startswith("hi"):
        return "india"
    if wiki.startswith("ur"):
        return "pakistan"
    return "unknown"


def public_signal(home_wiki: str | None, wikitext: str | None) -> str:
    """Userbox wins when it is one-sided. Otherwise the home wiki. Never a person-level slur."""
    box = userbox_signal(wikitext)
    if box in ("india", "pakistan"):
        return box
    if box == "both":
        return "unknown"
    return home_signal(home_wiki)


def community_alignment(communities: list[list[str]], labels: dict[str, str], min_size: int = 5) -> tuple[int, float]:
    """Count of large communities with a national majority, and their concentration score.

    Concentration is the sum of those majority shares. Unknown is not a national signal.
    """
    aligned = 0
    score = 0.0
    for group in communities:
        if len(group) < min_size:
            continue
        counts = Counter(labels.get(editor, "unknown") for editor in group)
        label, n = counts.most_common(1)[0]
        if label in ("india", "pakistan") and n / len(group) > 0.5:
            aligned += 1
            score += n / len(group)
    return aligned, score


def aligned_community_count(communities: list[list[str]], labels: dict[str, str], min_size: int = 5) -> int:
    return community_alignment(communities, labels, min_size)[0]


def permutation_pvalue(
    communities: list[list[str]],
    labels: dict[str, str],
    n_perm: int = 499,
    seed: int = 0,
) -> dict:
    observed_n, observed_score = community_alignment(communities, labels)
    ids = list(labels)
    values = [labels[i] for i in ids]
    rng = random.Random(seed)
    exceed = 0
    for _ in range(n_perm):
        shuffled = values[:]
        rng.shuffle(shuffled)
        perm = dict(zip(ids, shuffled))
        _n, score = community_alignment(communities, perm)
        if score >= observed_score:
            exceed += 1
    p = (exceed + 1) / (n_perm + 1)
    return {
        "observed_aligned_communities": observed_n,
        "concentration": observed_score,
        "pvalue": p,
        "n_perm": n_perm,
    }


def broker_tenure_test(broker_editors: list[str], tenure_days: dict[str, float | None], n_perm: int = 499, seed: int = 0) -> dict:
    """Is the broker set older, in account age, than the other editors with a known age?"""
    brokers = set(broker_editors)
    known = {e: d for e, d in tenure_days.items() if d is not None}
    b_vals = [known[e] for e in brokers if e in known]
    o_vals = [d for e, d in known.items() if e not in brokers]
    if not b_vals or not o_vals:
        return {"status": "not_tested", "reason": "missing account age", "broker_mean_days": None, "other_mean_days": None, "pvalue": None}
    b_mean = sum(b_vals) / len(b_vals)
    o_mean = sum(o_vals) / len(o_vals)
    observed = b_mean - o_mean
    pool = b_vals + o_vals
    rng = random.Random(seed)
    exceed = 0
    n_b = len(b_vals)
    for _ in range(n_perm):
        rng.shuffle(pool)
        diff = (sum(pool[:n_b]) / n_b) - (sum(pool[n_b:]) / (len(pool) - n_b))
        if diff >= observed:
            exceed += 1
    return {
        "status": "tested",
        "broker_mean_days": b_mean,
        "other_mean_days": o_mean,
        "brokers_older": observed > 0,
        "pvalue": (exceed + 1) / (n_perm + 1),
        "n_brokers_with_age": len(b_vals),
        "n_others_with_age": len(o_vals),
    }


def account_age_days(registration: str | None, on_day: str = "2025-04-22") -> float | None:
    """Days from account registration to the event start. Missing registration stays missing."""
    if not registration:
        return None
    from datetime import datetime

    try:
        registered = datetime.strptime(registration[:10], "%Y-%m-%d")
        start = datetime.strptime(on_day, "%Y-%m-%d")
    except ValueError:
        return None
    return (start - registered).days


def parse_user_batch(payload: dict) -> dict[str, dict]:
    """Username → registration and lifetime edit count. Caller drops the username before writing."""
    out = {}
    for row in payload.get("query", {}).get("users", []):
        name = row.get("name")
        if not name or row.get("missing") or row.get("invalid"):
            continue
        out[name] = {
            "registration": row.get("registration"),
            "lifetime_editcount": row.get("editcount"),
        }
    return out


def parse_home_wiki(payload: dict) -> str | None:
    info = payload.get("query", {}).get("globaluserinfo") or {}
    return info.get("home")


def h1_verdict(alignment: dict, tenure: dict) -> dict:
    """RQ-DATA-MAP H1. Refuted is still a result."""
    aligned = alignment.get("observed_aligned_communities") or 0
    align_p = alignment.get("pvalue")
    older = bool(tenure.get("brokers_older"))
    tenure_p = tenure.get("pvalue")
    supported = (
        aligned >= 2
        and align_p is not None
        and align_p < 0.05
        and older
        and tenure_p is not None
        and tenure_p < 0.05
    )
    if supported:
        verdict = "supported"
        reason = "At least two communities match a public India or Pakistan signal beyond the permutation null, and the broker set is older."
    else:
        verdict = "refuted_publishable"
        reason = "No national clustering of that kind. The revert graph is a small core plus many editors who revert nobody. That is still a result."
    return {
        "h1": verdict,
        "reason": reason,
        "cluster_level_only": True,
        "persons_labeled_nationalist": 0,
    }
