"""Week 6: communities stay cluster-level, and H1 can be refuted."""

import networkx as nx

from src.week6 import (
    account_age_days,
    aligned_community_count,
    between_group_test,
    bipartite_from_revisions,
    broker_tenure_test,
    camp_power_simulation,
    communities_louvain,
    configuration_model_modularity,
    cross_label_revert_share,
    h1_verdict_v2,
    home_signal,
    k_core_summary,
    parse_home_wiki,
    parse_user_batch,
    permutation_pvalue,
    public_signal,
    userbox_signal,
    _simulate_camp_graph,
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


def test_h1_is_inconclusive_not_refuted_when_underpowered():
    """Audit L1: sparse labels must yield 'inconclusive', never 'refuted'."""
    # No labelled revert pairs and no power -> inconclusive.
    between = {"n_labeled_pairs": 1, "pvalue": None}
    power = {"detection_rate": 0.1}  # underpowered at real coverage
    null_model = {"z_score": 0.0}
    tenure = {"brokers_older": True, "pvalue": 0.5}
    verdict = h1_verdict_v2(between, power, null_model, tenure)
    assert verdict["h1"] == "inconclusive"
    assert verdict["persons_labeled_nationalist"] == 0


def test_h1_supported_only_with_signal_and_structure():
    between = {"n_labeled_pairs": 40, "pvalue": 0.001}
    power = {"detection_rate": 0.9}
    null_model = {"z_score": 3.5}
    verdict = h1_verdict_v2(between, power, null_model, {"brokers_older": True, "pvalue": 0.01})
    assert verdict["h1"] == "supported"


def test_h1_refuted_only_when_powered_and_null():
    between = {"n_labeled_pairs": 40, "pvalue": 0.8}
    power = {"detection_rate": 0.9}
    null_model = {"z_score": 0.2}
    verdict = h1_verdict_v2(between, power, null_model, {"brokers_older": False, "pvalue": 0.5})
    assert verdict["h1"] == "refuted"


def test_between_group_test_detects_planted_antagonism():
    """Two camps that revert ACROSS the divide should register as significant."""
    G = nx.Graph()
    india = [f"Editor_{i:03d}" for i in range(1, 21)]
    pak = [f"Editor_{i:03d}" for i in range(21, 41)]
    labels = {e: "india" for e in india} | {e: "pakistan" for e in pak}
    import random as _r
    rng = _r.Random(0)
    for _ in range(80):  # mostly cross-camp reverts
        a, b = rng.choice(india), rng.choice(pak)
        G.add_edge(a, b)
    n_pairs, share = cross_label_revert_share(G, labels)
    assert n_pairs > 0 and share > 0.9
    res = between_group_test(G, labels, n_perm=199, seed=0)
    assert res["n_labeled_pairs"] > 0
    assert res["pvalue"] is not None and res["pvalue"] < 0.05


def test_one_pakistan_label_is_not_treated_as_half_the_graph():
    """The real sign list is about 45 to 1, not half and half."""
    import random
    from collections import Counter

    _graph, labels = _simulate_camp_graph(
        120, 100, 0.5, 0.9, random.Random(0), n_india_labels=45, n_pakistan_labels=1,
    )
    counts = Counter(labels.values())
    assert counts["pakistan"] == 1
    assert counts["india"] == 45


def test_power_simulation_reports_low_power_at_sparse_coverage():
    """At 8/111 label coverage the test should have poor power (the real situation)."""
    good = camp_power_simulation(n_nodes=40, n_edges=80, frac_labeled=1.0,
                                 cross_prob=0.9, n_sims=30, n_perm=99, seed=0)
    sparse = camp_power_simulation(n_nodes=111, n_edges=125, frac_labeled=0.07,
                                   cross_prob=0.9, n_sims=30, n_perm=99, seed=0)
    assert good["detection_rate"] > sparse["detection_rate"]
    assert sparse["detection_rate"] < 0.5


def test_configuration_model_modularity_runs():
    G = nx.DiGraph()
    for a, b in [("Editor_001", "Editor_002"), ("Editor_002", "Editor_003"),
                 ("Editor_003", "Editor_001"), ("Editor_004", "Editor_005")]:
        G.add_edge(a, b, weight=1)
    out = configuration_model_modularity(G, n_null=10, seed=0)
    assert out["status"] == "ok"
    assert "z_score" in out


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
