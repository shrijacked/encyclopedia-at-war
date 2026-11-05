import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRUE_CLAIMS = ROOT / "data/derived/claims/true_claims_2026-11-05.json"
EVENT_TYPES = ROOT / "data/derived/claims/event_types_2026-11-05.json"
SIGNED = (
    "L017", "L018", "L019", "L020", "L022", "L023", "L024", "L033", "L036",
    "L038", "L039", "L041", "L061", "L077", "L084", "L089", "L097", "L098",
    "L099", "L103", "L105", "L108", "L109", "L111", "L113",
)
TYPES = {"pahalgam", "strikes", "air_war", "leaders", "ceasefire"}


def test_every_false_statement_has_one_event_type():
    payload = json.loads(EVENT_TYPES.read_text())
    assert payload["user_verified"] is False
    ids = [row["line_id"] for row in payload["assignments"]]
    assert ids == list(SIGNED)
    assert {row["event_type"] for row in payload["assignments"]} <= TYPES
    assert all(row["note"] for row in payload["assignments"])


def test_every_comparison_claim_has_two_fetched_quotes():
    payload = json.loads(TRUE_CLAIMS.read_text())
    assert payload["user_verified"] is False
    comparison = [row for row in payload["claims"] if row["in_comparison"]]
    dropped = [row for row in payload["claims"] if not row["in_comparison"]]
    assert dropped
    assert all("too broad" in row["note"] for row in dropped)
    assert {row["event_type"] for row in comparison} <= TYPES
    assert {row["event_type"] for row in payload["claims"]} == TYPES
    for row in comparison:
        assert row["patterns"]
        assert len(row["sources"]) >= 2
        for source in row["sources"]:
            assert source["quote"].strip()
            assert source["url"].startswith("http")
            assert source["http_status"] == 200
    blocked = {row["http_status"] for row in payload["blocked"]}
    assert 401 in blocked
    assert 403 in blocked
