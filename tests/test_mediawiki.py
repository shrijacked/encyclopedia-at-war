import json

from src import mediawiki


def test_cache_returns_inner_json_not_wrapper(tmp_path, monkeypatch):
    monkeypatch.setattr(mediawiki, "CACHE", tmp_path)
    monkeypatch.setattr(mediawiki, "_last_request", 0.0)

    calls = {"n": 0}

    class Resp:
        status_code = 200
        text = '{"query": {"pages": [{"title": "X"}]}}'

        def json(self):
            return {"query": {"pages": [{"title": "X"}]}}

        def raise_for_status(self):
            return None

    def fake_get(*args, **kwargs):
        calls["n"] += 1
        return Resp()

    monkeypatch.setattr(mediawiki.requests, "get", fake_get)
    monkeypatch.setattr(mediawiki.time, "sleep", lambda *_: None)

    first = mediawiki.get_json("https://example.test/api", {"a": "1"})
    second = mediawiki.get_json("https://example.test/api", {"a": "1"})
    assert first == {"query": {"pages": [{"title": "X"}]}}
    assert second == first
    assert calls["n"] == 1


def test_error_responses_are_not_reused(tmp_path, monkeypatch):
    monkeypatch.setattr(mediawiki, "CACHE", tmp_path)
    monkeypatch.setattr(mediawiki, "_last_request", 0.0)

    class Bad:
        status_code = 429
        text = "slow down"

        def json(self):
            return {}

        def raise_for_status(self):
            raise mediawiki.requests.HTTPError("429")

    monkeypatch.setattr(mediawiki.requests, "get", lambda *a, **k: Bad())
    monkeypatch.setattr(mediawiki.time, "sleep", lambda *_: None)
    try:
        mediawiki.get_json("https://example.test/api", {"b": "2"})
    except mediawiki.requests.HTTPError:
        pass
    cached = list(tmp_path.glob("*.json"))
    assert cached == []
