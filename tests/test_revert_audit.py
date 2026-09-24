from src.preprocess import audit_identity_reverts


def test_identity_revert_is_confirmed_and_a_copyedit_is_not_a_summary_hit():
    revisions = [
        {"revid": 1, "timestamp": "2025-05-01T00:00:00Z", "sha1": "aaa", "comment": "start"},
        {"revid": 2, "timestamp": "2025-05-01T01:00:00Z", "sha1": "bbb", "comment": "added a claim"},
        {"revid": 3, "timestamp": "2025-05-01T02:00:00Z", "sha1": "aaa", "comment": "copyedit"},
        {"revid": 4, "timestamp": "2025-05-01T03:00:00Z", "sha1": "ccc", "comment": "rv vandalism"},
    ]
    report = audit_identity_reverts(revisions, limit=100)
    assert report["sample_size"] == 1
    assert report["sha1_confirmed"] == 1
    assert report["sample_also_summary"] == 0
    assert report["summary_flags_in_list"] == 1
    assert report["summary_flags_that_are_identity"] == 0
    assert "user" not in report["rows"][0]
