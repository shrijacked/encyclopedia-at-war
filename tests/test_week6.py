"""Week 6: communities stay cluster-level, and H1 can be refuted."""

import networkx as nx

from src.week6 import (
    account_age_days,
    aligned_community_count,
    bipartite_from_revisions,
    broker_tenure_test,
    communities_louvain,
    h1_verdict,
    home_signal,
    k_core_summary,
    parse_home_wiki,
    parse_user_batch,
    permutation_pvalue,
    public_signal,
    userbox_signal,
)


def _two_camps():
    G = nx.DiGraph()
    left = [f"Editor_{i:03d}" for i in range(1, 7)]
    right = [f"Editor_{i:03d}" for i in range(7, 13)]
    for group in (left, right):
        for a in group:
            for b in group:
                if a != b:
                    G.add_edge(a, b, weight=1, sign=-1)
    return G, left, right


def test_louvain_finds_two_communities_and_kcore():
    G, left, right = _two_camps()
    groups = communities_louvain(G, seed=1)
    assert len(groups) == 2
    assert {frozenset(g) for g in groups} == {frozenset(left), frozenset(right)}
    core = k_core_summary(G)
    assert core["max_k"] >= 2
    assert set(core["editors"]) <= set(G.nodes)


def test_userbox_and_home_never_invent_a_label():
    assert userbox_signal("{{User India}}") == "india"
    assert userbox_signal("{{User Pakistan}}") == "pakistan"
    assert userbox_signal("{{User India}} {{User Pakistani}}") == "both"
    assert userbox_signal("I like cricket") == "none"
    assert home_signal("hiwiki") == "india"
    assert home_signal("urwiki") == "pakistan"
    assert home_signal("enwiki") == "unknown"
    assert public_signal("enwiki", None) == "unknown"
    assert public_signal("enwiki", "{{User India}}") == "india"


def test_permutation_rejects_a_shuffled_graph_and_accepts_a_blocked_one():
    G, left, right = _two_camps()
    groups = communities_louvain(G, seed=1)
    labels = {e: "india" for e in left}
    labels.update({e: "pakistan" for e in right})
    blocked = permutation_pvalue(groups, labels, n_perm=99, seed=0)
    assert blocked["observed_aligned_communities"] == 2
    assert blocked["pvalue"] < 0.05
    mixed = {e: ("india" if i % 2 == 0 else "pakistan") for i, e in enumerate(left + right)}
    flat = permutation_pvalue(groups, mixed, n_perm=99, seed=0)
    assert flat["observed_aligned_communities"] == 0


def test_h1_refuted_when_signals_are_unknown():
    groups = [["Editor_001", "Editor_002", "Editor_003", "Editor_004", "Editor_005"]]
    labels = {e: "unknown" for e in groups[0]}
    alignment = permutation_pvalue(groups, labels, n_perm=49, seed=1)
    tenure = broker_tenure_test(["Editor_001"], {e: 100.0 for e in groups[0]}, n_perm=49, seed=1)
    verdict = h1_verdict(alignment, tenure)
    assert verdict["h1"] == "refuted_publishable"
    assert verdict["persons_labeled_nationalist"] == 0
    assert aligned_community_count(groups, labels) == 0


def test_bipartite_counts_one_article_and_both():
    bundles = [
        {"title": "2025 India–Pakistan conflict", "revisions": [{"user": "Ada"}, {"user": "Bea"}]},
        {"title": "2025 Pahalgam attack", "revisions": [{"user": "Ada"}]},
    ]
    ids = {"Ada": "Editor_001", "Bea": "Editor_002"}
    out = bipartite_from_revisions(bundles, lambda user: ids.get(user))
    assert out["editors_on_both_articles"] == 1
    assert out["editors_on_one_article"] == 1
    assert all(row["editor"].startswith("Editor_") for row in out["edges"])


def test_account_age_and_api_parsers_drop_nothing_invented():
    assert account_age_days("2024-04-22T00:00:00Z") == 365
    assert account_age_days(None) is None
    parsed = parse_user_batch(
        {"query": {"users": [{"name": "Ada", "registration": "2020-01-01T00:00:00Z", "editcount": 10}, {"name": "Missing", "missing": True}]}}
    )
    assert list(parsed) == ["Ada"]
    assert parse_home_wiki({"query": {"globaluserinfo": {"home": "hiwiki"}}}) == "hiwiki"
    assert parse_home_wiki({"query": {}}) is None


def test_broker_tenure_missing_age_is_not_a_result():
    out = broker_tenure_test(["Editor_001"], {"Editor_001": None, "Editor_002": None})
    assert out["status"] == "not_tested"
