"""Pageview vs edit ratios (RQ5 pilot)."""

from __future__ import annotations

from urllib.parse import quote

from src.mediawiki import get_json

PAGEVIEWS = (
    "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
    "{project}/all-access/user/{article}/daily/{start}/{end}"
)


def fetch_pageviews(edition: str, title: str, start: str, end: str) -> int | dict:
    project = {"en": "en.wikipedia", "hi": "hi.wikipedia", "ur": "ur.wikipedia"}[edition]
    article = quote(title.replace(" ", "_"), safe="")
    start_n = start.replace("-", "")
    end_n = end.replace("-", "")
    url = PAGEVIEWS.format(project=project, article=article, start=start_n, end=end_n)
    try:
        data = get_json(url)
    except Exception as exc:
        return {"edition": edition, "title": title, "error": str(exc), "views": None}
    items = data.get("items") or []
    return sum(i.get("views", 0) for i in items)


def ratios(rows: list[dict]) -> list[dict]:
    """Each row: edition, title, views, edits. readers_without_editors = views/edits."""
    out = []
    for r in rows:
        edits = r.get("edits") or 0
        views = r.get("views")
        ratio = (views / edits) if views is not None and edits else None
        out.append({**r, "pageviews_per_edit": ratio})
    return out
