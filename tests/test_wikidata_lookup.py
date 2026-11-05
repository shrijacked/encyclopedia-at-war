from src.citations import wikidata_country


class _Response:
    def __init__(self, status, payload):
        self.status_code = status
        self._payload = payload

    def json(self):
        return self._payload


def test_dawn_resolves_to_pakistan_when_the_website_matches():
    calls = []

    def get(url, params=None, headers=None, timeout=None):
        calls.append(params)
        if params.get("list") == "exturlusage":
            return _Response(200, {"query": {"exturlusage": [{"title": "Q6286"}]}})
        return _Response(
            200,
            {
                "entities": {
                    "Q6286": {
                        "claims": {
                            "P856": [{"mainsnak": {"datavalue": {"value": "https://www.dawn.com/"}}}],
                            "P17": [{"mainsnak": {"datavalue": {"value": {"id": "Q843"}}}}],
                        }
                    }
                }
            },
        )

    found = wikidata_country("dawn.com", get=get)
    assert found["label"] == "PK"
    assert found["qid"] == "Q6286"
    assert calls[0]["euquery"] == "dawn.com"
    assert calls[0]["eunamespace"] == 0


def test_a_rate_limit_stops_the_lookup():
    def get(url, params=None, headers=None, timeout=None):
        return _Response(429, {})

    assert wikidata_country("dawn.com", get=get)["status"] == 429


def test_a_website_mismatch_is_not_a_country():
    def get(url, params=None, headers=None, timeout=None):
        if params.get("list") == "exturlusage":
            return _Response(200, {"query": {"exturlusage": [{"title": "Q1"}]}})
        return _Response(
            200,
            {"entities": {"Q1": {"claims": {"P856": [{"mainsnak": {"datavalue": {"value": "https://other.example/"}}}]}}}},
        )

    found = wikidata_country("dawn.com", get=get)
    assert found["status"] == "website_mismatch"
    assert "label" not in found or found.get("label") is None
