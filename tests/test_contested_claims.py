from src.runs.contested_claims import claim_or_none


def test_one_quote_does_not_become_a_claim():
    assert claim_or_none("C01", "air_war", "x", [["chauhan"]], [{"http_status": 200, "quote": "only one"}]) is None


def test_two_quotes_are_kept_and_stay_unsigned():
    row = claim_or_none(
        "C01",
        "air_war",
        "Chauhan spoke about aircraft losses.",
        [["chauhan", "losses"]],
        [
            {"http_status": 200, "quote": "India lost aircraft.", "outlet": "A", "url": "https://a.example"},
            {"http_status": 401, "quote": "", "outlet": "B", "url": "https://b.example"},
            {"http_status": 200, "quote": "The jets were down.", "outlet": "C", "url": "https://c.example"},
        ],
    )
    assert row is not None
    assert len(row["sources"]) == 2
    assert row["user_verified"] is False
