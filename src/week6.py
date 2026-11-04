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
    """DEPRECATED (audit L1). Kept only so old records can be re-read.

    This verdict called H1 "refuted" whenever national signals were sparse, which
    is exactly the flaw the audit found: absence of a *detectable* signal was
    reported as absence of the *phenomenon*. Do not use for new results. Use
    `h1_verdict_v2`, which returns `inconclusive` when the test has no power.
    """
    return {
        "h1": "deprecated",
        "reason": "Superseded by h1_verdict_v2 (between-group test + power). See audit L1.",
        "cluster_level_only": True,
        "persons_labeled_nationalist": 0,
    }


# --- Audit L1 rebuild: between-group test, null model, power, inconclusive verdict ---

def _undirected_labeled_edges(G, labels: dict[str, str]) -> list[tuple[str, str]]:
    """Undirected revert pairs where BOTH endpoints carry a national label."""
    out = []
    seen = set()
    for a, b in G.edges():
        if a == b:
            continue
        la, lb = labels.get(a, "unknown"), labels.get(b, "unknown")
        if la in ("india", "pakistan") and lb in ("india", "pakistan"):
            key = tuple(sorted((a, b)))
            if key in seen:
                continue
            seen.add(key)
            out.append(key)
    return out


def cross_label_revert_share(G, labels: dict[str, str]) -> tuple[int, float | None]:
    """Among labelled-labelled revert pairs, the share that cross India<->Pakistan.

    Two antagonistic camps predict this share is HIGH relative to a label-shuffled
    null (reverts concentrate between camps). Returns (n_pairs, share)."""
    pairs = _undirected_labeled_edges(G, labels)
    if not pairs:
        return 0, None
    cross = sum(1 for a, b in pairs if labels[a] != labels[b])
    return len(pairs), cross / len(pairs)


def between_group_test(G, labels: dict[str, str], n_perm: int = 999, seed: int = 0) -> dict:
    """Permutation test on the cross-camp revert share.

    Null: shuffle the india/pakistan labels among labelled nodes. Two-sided.
    `n_labeled_pairs` is reported so the reader can see whether the test had any
    material to work with (this is the number the old design silently lacked).
    """
    n_pairs, observed = cross_label_revert_share(G, labels)
    labeled_nodes = [n for n in G.nodes if labels.get(n) in ("india", "pakistan")]
    result = {
        "statistic": "cross_camp_revert_share",
        "n_labeled_nodes": len(labeled_nodes),
        "n_labeled_pairs": n_pairs,
        "observed": observed,
        "expected_under_null": None,
        "pvalue": None,
        "n_perm": n_perm,
    }
    if n_pairs == 0 or len(labeled_nodes) < 2:
        result["note"] = "No labelled-labelled revert pairs; test has no material."
        return result
    label_vals = [labels[n] for n in labeled_nodes]
    rng = random.Random(seed)
    ge = le = 0
    null_shares = []
    for _ in range(n_perm):
        shuffled = label_vals[:]
        rng.shuffle(shuffled)
        perm = dict(zip(labeled_nodes, shuffled))
        _n, share = cross_label_revert_share(G, {**labels, **perm})
        if share is None:
            continue
        null_shares.append(share)
        ge += share >= observed
        le += share <= observed
    if null_shares:
        result["expected_under_null"] = sum(null_shares) / len(null_shares)
        two_sided = 2 * min(ge + 1, le + 1) / (n_perm + 1)
        result["pvalue"] = min(1.0, two_sided)
    return result


def configuration_model_modularity(G, n_null: int = 50, seed: int = 0) -> dict:
    """Observed Louvain modularity vs degree-preserving random graphs.

    A sparse graph produces many 'communities' by itself. This reports whether the
    observed modularity is beyond what the degree sequence alone yields (z-score)."""
    U = undirected_revert(G)
    if U.number_of_edges() == 0:
        return {"status": "no_edges"}
    obs_parts = nx.community.louvain_communities(U, weight="weight", seed=seed)
    q_obs = nx.community.modularity(U, obs_parts, weight="weight")
    degs = [d for _, d in U.degree()]
    rng = random.Random(seed)
    qs = []
    for i in range(n_null):
        R = nx.configuration_model(degs, seed=rng.randint(0, 10**9))
        R = nx.Graph(R)
        R.remove_edges_from(nx.selfloop_edges(R))
        if R.number_of_edges() == 0:
            continue
        qs.append(nx.community.modularity(R, nx.community.louvain_communities(R, seed=seed)))
    if not qs:
        return {"status": "no_null", "modularity_observed": q_obs}
    mean = sum(qs) / len(qs)
    var = sum((q - mean) ** 2 for q in qs) / len(qs)
    std = var ** 0.5
    return {
        "status": "ok",
        "modularity_observed": q_obs,
        "null_mean": mean,
        "null_std": std,
        "z_score": (q_obs - mean) / std if std > 0 else None,
        "n_null": len(qs),
        "note": "z near 0 means the community count is what the degree sequence alone produces.",
    }


def _simulate_camp_graph(n_nodes, n_edges, frac_labeled, cross_prob, rng,
                         n_india_labels=None, n_pakistan_labels=None):
    """Two planted camps. `cross_prob` = P(a revert edge is cross-camp).

    The default labels a random share of nodes, which comes out near half and
    half. Pass `n_india_labels` and `n_pakistan_labels` to use the study's real
    imbalance. One Pakistan label cannot be treated as half the graph.
    """
    half = n_nodes // 2
    camp = {i: ("india" if i < half else "pakistan") for i in range(n_nodes)}
    G = nx.Graph()
    G.add_nodes_from(range(n_nodes))
    for _ in range(n_edges):
        a = rng.randrange(n_nodes)
        if rng.random() < cross_prob:
            b = rng.randrange(half, n_nodes) if a < half else rng.randrange(0, half)
        else:
            b = rng.randrange(0, half) if a < half else rng.randrange(half, n_nodes)
        if a != b:
            G.add_edge(a, b)
    if n_india_labels is not None and n_pakistan_labels is not None:
        india_nodes = [i for i in range(half)]
        pakistan_nodes = [i for i in range(half, n_nodes)]
        picked = rng.sample(india_nodes, min(n_india_labels, len(india_nodes)))
        picked += rng.sample(pakistan_nodes, min(n_pakistan_labels, len(pakistan_nodes)))
        labels = {n: camp[n] for n in picked}
        return G, labels
    labeled = rng.sample(range(n_nodes), max(2, int(round(frac_labeled * n_nodes))))
    labels = {n: camp[n] for n in labeled}
    return G, labels


def camp_power_simulation(
    n_nodes: int,
    n_edges: int,
    frac_labeled: float,
    cross_prob: float = 0.8,
    n_sims: int = 100,
    n_perm: int = 199,
    alpha: float = 0.05,
    seed: int = 0,
    n_india_labels=None,
    n_pakistan_labels=None,
) -> dict:
    """Detection rate of `between_group_test` at the study's real size/coverage.

    If detection rate is low at the observed label coverage, a non-significant
    real result is uninformative -> the verdict must be `inconclusive`, not
    `refuted`. This is the check the Week-6 design never ran."""
    rng = random.Random(seed)
    detected = 0
    for _ in range(n_sims):
        G, labels = _simulate_camp_graph(
            n_nodes, n_edges, frac_labeled, cross_prob, rng,
            n_india_labels=n_india_labels, n_pakistan_labels=n_pakistan_labels,
        )
        res = between_group_test(G, labels, n_perm=n_perm, seed=rng.randint(0, 10**9))
        p = res.get("pvalue")
        if p is not None and p < alpha:
            detected += 1
    return {
        "n_nodes": n_nodes,
        "n_edges": n_edges,
        "frac_labeled": frac_labeled,
        "cross_prob_assumed": cross_prob,
        "n_india_labels": n_india_labels,
        "n_pakistan_labels": n_pakistan_labels,
        "n_sims": n_sims,
        "detection_rate": detected / n_sims,
        "alpha": alpha,
        "note": "Share of planted-camp graphs at this size/coverage where the test reached significance.",
    }


def h1_verdict_v2(between: dict, power: dict, null_model: dict, tenure: dict,
                  power_floor: float = 0.5) -> dict:
    """supported / refuted / inconclusive for H1 (audit L1).

    - inconclusive if the test had no power at the real label coverage, or no
      labelled revert pairs existed. Absence of a detectable signal is NOT
      evidence of absence.
    - supported if the between-camp test is significant AND the community
      structure exceeds the degree-preserving null.
    - refuted only when the test HAD power and still found nothing.
    """
    detection = (power or {}).get("detection_rate")
    n_pairs = (between or {}).get("n_labeled_pairs") or 0
    p = (between or {}).get("pvalue")
    z = (null_model or {}).get("z_score")

    if n_pairs < 3 or detection is None or detection < power_floor:
        return {
            "h1": "inconclusive",
            "reason": (
                f"Test underpowered at the real label coverage "
                f"(labelled revert pairs={n_pairs}, detection_rate={detection}). "
                "No conclusion about camps can be drawn — this is NOT 'refuted'."
            ),
            "cluster_level_only": True,
            "persons_labeled_nationalist": 0,
        }
    structure_ok = z is not None and z > 2
    signal_ok = p is not None and p < 0.05
    if signal_ok and structure_ok:
        verdict, reason = "supported", (
            "Cross-camp reverts depart from the label-shuffled null and community "
            "structure exceeds the degree-preserving null."
        )
    elif not signal_ok:
        verdict, reason = "refuted", (
            "Test had adequate power, yet cross-camp reverts do not depart from the "
            "null. No two-camp antagonism at the cluster level."
        )
    else:
        verdict, reason = "inconclusive", (
            "Mixed: a signal without community structure beyond the degree null, or "
            "vice versa. Report descriptively, do not headline."
        )
    return {
        "h1": verdict,
        "reason": reason,
        "cluster_level_only": True,
        "persons_labeled_nationalist": 0,
        "tenure_context": {"brokers_older": bool(tenure.get("brokers_older")),
                            "pvalue": tenure.get("pvalue")},
    }
