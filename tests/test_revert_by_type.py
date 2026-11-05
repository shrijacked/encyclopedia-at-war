from src.runs.revert_by_type import revert_counts


def test_a_repeated_pair_counts_once():
    edges = [
        {"reverter": "a", "reverted": "b"},
        {"reverter": "a", "reverted": "b"},
        {"reverter": "c", "reverted": "d"},
    ]
    assert revert_counts(edges) == {"events": 3, "pairs": 2}
