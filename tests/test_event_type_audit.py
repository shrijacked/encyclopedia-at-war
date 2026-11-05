import json
from pathlib import Path


def test_the_audit_left_consistent_rows_in_place_and_unsigned():
    data = json.loads(Path("data/derived/claims/event_types_2026-11-05.json").read_text())
    by_id = {row["line_id"]: row["event_type"] for row in data["assignments"]}
    assert by_id["L020"] == "strikes"
    assert by_id["L022"] == "leaders"
    assert by_id["L038"] == "air_war"
    assert data["user_verified"] is False
    assert "No row was moved" in data["what_this_is"]
