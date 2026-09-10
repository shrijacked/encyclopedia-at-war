"""Paced, cached MediaWiki + REST calls. 403 without a descriptive User-Agent."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import requests

from src.config import CACHE, REQUEST_SLEEP_S, USER_AGENT

_last_request = 0.0


def _cache_path(url: str, params: dict | None) -> Path:
    key = url + "?" + urlencode(sorted((params or {}).items()), doseq=True)
    digest = hashlib.sha256(key.encode()).hexdigest()[:32]
    return CACHE / f"{digest}.json"


def _read_cached(path: Path) -> Any | None:
    if not path.exists():
        return None
    record = json.loads(path.read_text())
    if not isinstance(record, dict):
        return None
    if record.get("status") != 200 or "json" not in record:
        return None
    return record["json"]


def get_json(url: str, params: dict | None = None, use_cache: bool = True) -> Any:
    global _last_request
    path = _cache_path(url, params)
    if use_cache:
        cached = _read_cached(path)
        if cached is not None:
            return cached

    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    last_err = None
    for attempt in range(6):
        now = time.time()
        wait = REQUEST_SLEEP_S - (now - _last_request)
        if wait > 0:
            time.sleep(wait)
        resp = requests.get(url, params=params, headers=headers, timeout=60)
        _last_request = time.time()
        if resp.status_code == 429:
            last_err = requests.HTTPError(f"429 {url}")
            time.sleep(5 * (attempt + 1))
            continue
        if resp.status_code != 200:
            raise requests.HTTPError(f"{resp.status_code} {url}: {resp.text[:300]}")
        data = resp.json()
        record = {
            "url": url,
            "params": params,
            "status": 200,
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "json": data,
        }
        path.write_text(json.dumps(record, indent=2))
        return data
    raise last_err or requests.HTTPError(f"429 exhausted {url}")


def api_query(edition: str, params: dict) -> dict:
    from src.config import API_ROOTS

    q = {"format": "json", "formatversion": "2", **params}
    return get_json(API_ROOTS[edition], q)
