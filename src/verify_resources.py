"""F10: re-verify every docs/design/PROJECT.md §5 resource on first touch."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone

import requests

from src.config import PILOT_DIR, USER_AGENT
from src.mediawiki import api_query, get_json


def _ok(name: str, status: str, detail: dict) -> dict:
    return {
        "resource": name,
        "status": status,
        "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        **detail,
    }


def check_mediawiki_editions() -> list[dict]:
    rows = []
    for ed in ("en", "hi", "ur"):
        try:
            data = api_query(ed, {"action": "query", "meta": "siteinfo", "siprop": "general"})
            name = data["query"]["general"]["sitename"]
            rows.append(_ok(f"mediawiki_{ed}", "pass", {"sitename": name}))
        except Exception as exc:
            rows.append(_ok(f"mediawiki_{ed}", "fail", {"error": str(exc)}))
    return rows


def check_en_conflict_xtools() -> dict:
    url = (
        "https://xtools.wmcloud.org/api/page/articleinfo/"
        "en.wikipedia.org/2025_India–Pakistan_conflict"
    )
    try:
        data = get_json(url)
        return _ok(
            "xtools_en_conflict",
            "pass",
            {
                "revisions": data.get("revisions"),
                "editors": data.get("editors"),
                "url": url,
            },
        )
    except Exception as exc:
        return _ok("xtools_en_conflict", "fail", {"error": str(exc), "url": url})


def check_langlinks() -> dict:
    data = api_query(
        "en",
        {
            "action": "query",
            "titles": "2025 India–Pakistan conflict",
            "prop": "langlinks",
            "lllimit": 500,
            "redirects": 1,
        },
    )
    page = data["query"]["pages"][0]
    lls = page.get("langlinks") or []
    langs = {ll["lang"]: ll.get("title") for ll in lls}
    return _ok(
        "langlinks_main_article",
        "pass",
        {
            "count": len(langs),
            "hi": langs.get("hi"),
            "ur": langs.get("ur"),
            "correction": "PROJECT.md now says 33, not 38",
        },
    )


def check_operation_sindoor_redirect() -> dict:
    data = api_query(
        "en",
        {"action": "query", "titles": "Operation Sindoor", "redirects": 1},
    )
    redirects = data.get("query", {}).get("redirects", [])
    return _ok(
        "operation_sindoor_redirect",
        "pass" if redirects else "warn",
        {"redirects": redirects},
    )


def check_http(name: str, url: str) -> dict:
    headers = {"User-Agent": USER_AGENT}
    time.sleep(1.05)
    try:
        resp = requests.get(url, headers=headers, timeout=45)
        return _ok(name, "pass" if resp.status_code == 200 else "fail", {
            "url": url,
            "http": resp.status_code,
        })
    except Exception as exc:
        return _ok(name, "fail", {"url": url, "error": str(exc)})


def run_f10() -> list[dict]:
    rows = []
    rows.extend(check_mediawiki_editions())
    rows.append(check_en_conflict_xtools())
    rows.append(check_langlinks())
    rows.append(check_operation_sindoor_redirect())
    rows.append(check_http("dumps_wikimedia", "https://dumps.wikimedia.org/"))
    rows.append(check_http("pypi_mwreverts", "https://pypi.org/pypi/mwreverts/json"))
    rows.append(check_http("wikiwho", "https://wikiwho.wmcloud.org/"))
    rows.append(check_http("shi_arxiv", "https://arxiv.org/abs/2509.18403"))
    rows.append(
        check_http(
            "boom_sindoor_report",
            "https://www.boomlive.in/boom-research/boom-misinformation-report-may-2025-operation-sindoor-india-pakistan-armed-conflict-28733",
        )
    )
    rows.append(
        check_http(
            "pageviews_api_en_conflict",
            "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
            "en.wikipedia/all-access/user/2025_India–Pakistan_conflict/daily/20250422/20250630",
        )
    )
    (PILOT_DIR / "f10_resource_checks.json").write_text(json.dumps(rows, indent=2))
    return rows
