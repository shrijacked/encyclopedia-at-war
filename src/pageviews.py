"""Pageview vs edit ratios (RQ5 pilot)."""

from __future__ import annotations

from urllib.parse import quote

from src.mediawiki import get_json

PAGEVIEWS = (
    "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
    "{project}/all-access/user/{article}/daily/{start}/{end}"
)


def _pageview_url(edition: str, title: str, start: str, end: str) -> str:
    project = {"en": "en.wikipedia", "hi": "hi.wikipedia", "ur": "ur.wikipedia"}[edition]
    article = quote(title.replace(" ", "_"), safe="")
    return PAGEVIEWS.format(
        project=project,
        article=article,
        start=start.replace("-", ""),
        end=end.replace("-", ""),
    )


def _pageview_items(edition: str, title: str, start: str, end: str) -> list[dict] | dict:
    url = _pageview_url(edition, title, start, end)
    try:
        data = get_json(url)
    except Exception as exc:
        return {"edition": edition, "title": title, "error": str(exc), "views": None}
    return data.get("items") or []


def fetch_pageviews(edition: str, title: str, start: str, end: str) -> int | dict:
    items = _pageview_items(edition, title, start, end)
    if isinstance(items, dict):
        return items
    return sum(i.get("views", 0) for i in items)


def daily_pageviews(edition: str, title: str, start: str, end: str) -> list[dict] | dict:
    """One row per UTC day. A failure is the error dict, not a guessed count."""
    items = _pageview_items(edition, title, start, end)
    if isinstance(items, dict):
        return items
    rows = []
    for item in items:
        stamp = str(item.get("timestamp") or "")
        if len(stamp) < 8:
            continue
        rows.append({"day": f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}", "views": item.get("views")})
    return rows


def ratios(rows: list[dict]) -> list[dict]:
    """Each row: edition, title, views, edits. readers_without_editors = views/edits."""
    out = []
    for r in rows:
        edits = r.get("edits") or 0
        views = r.get("views")
        ratio = (views / edits) if views is not None and edits else None
        out.append({**r, "pageviews_per_edit": ratio})
    return out
