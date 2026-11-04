"""Week-4 fact-check census: pages the four outlets actually list.

This inventories fact-check *pages*, not coded claim sentences.
A title is copied from the fetched page. Nothing here is a survival result.
"""

from __future__ import annotations

import json
import re
import time
from datetime import datetime
from html import unescape

import requests

from src.catalogue import SEED_URLS, _outlet, guess_text_encodable
from src.config import CLAIMS_DIR, EVENT_END, EVENT_START, REQUEST_SLEEP_S, USER_AGENT

_ALT_SKIP = (
    "/author/",
    "/type/",
    "/wp-",
    "/feed",
    "/tag/",
    "/category/",
    "/page/",
)
_ALT_SLUGS = {
    "about",
    "donate",
    "hindi",
    "methodology-for-fact-checking",
    "editorial-policy",
    "sourcing-of-information",
    "editorial-team",
    "corrections-policy",
    "code-of-ethics",
}
_BOOM_SKIP = {
    "/fact-check/business",
    "/fact-check/entertainment",
    "/fact-check/politics",
    "/fact-check/social",
    "/fact-check/sports",
    "/fact-check/world",
}


def altnews_article_urls(html: str) -> list[str]:
    found = re.findall(r'href="(https://www\.altnews\.in/[^"]+)"', html)
    out = []
    for raw in found:
        url = raw.split("?")[0]
        if not url.endswith("/"):
            url += "/"
        if any(part in url for part in _ALT_SKIP):
            continue
        slug = url.strip("/").rsplit("/", 1)[-1]
        if slug in _ALT_SLUGS or slug.count("-") < 3:
            continue
        out.append(url)
    return list(dict.fromkeys(out))


def boom_article_urls(html: str) -> list[str]:
    rels = re.findall(r'href="(/fact-check/[^"#?]+)"', html)
    out = []
    for rel in rels:
        rel = rel.rstrip("/")
        if rel in _BOOM_SKIP:
            continue
        low = rel.lower()
        if not any(k in low for k in ("sindoor", "pahalgam", "pakistan", "rafale")):
            continue
        out.append("https://www.boomlive.in" + rel)
    return list(dict.fromkeys(out))


_SOCH_SKIP = ("/category/", "/page/", "/tag/", "/about", "/contact", "/methodology", "/author/")


def soch_article_urls(html: str) -> list[str]:
    found = re.findall(r'href="(https://www\.sochfactcheck\.com/[^"#?]+)"', html)
    out = []
    for raw in found:
        url = raw if raw.endswith("/") else raw + "/"
        if any(part in url for part in _SOCH_SKIP):
            continue
        slug = url.strip("/").rsplit("/", 1)[-1]
        if slug.count("-") < 4:
            continue
        out.append(url)
    return list(dict.fromkeys(out))


def dfrac_article_urls(html: str) -> list[str]:
    found = re.findall(
        r"https://dfrac\.org/en/2025/(?:04|05|06)/\d{2}/[a-z0-9\-]+/?",
        html,
    )
    out = []
    for url in found:
        if not url.endswith("/"):
            url += "/"
        out.append(url)
    return list(dict.fromkeys(out))


def published_date(html: str) -> str:
    match = re.search(
        r'property="article:published_time"\s+content="(\d{4}-\d{2}-\d{2})',
        html,
    )
    if match:
        return match.group(1)
    match = re.search(r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})', html)
    return match.group(1) if match else ""


def in_event_window(day: str) -> bool | None:
    if not day:
        return None
    return EVENT_START <= day <= EVENT_END


def _get(url: str) -> str:
    resp = requests.get(
        url, headers={"User-Agent": USER_AGENT, "Accept": "text/html"}, timeout=45
    )
    resp.raise_for_status()
    return resp.text


def discover_urls(max_alt_pages: int = 12) -> dict:
    """Links found on search and tag pages. No hand-typed article URLs."""
    found = {"AltNews": [], "BOOM": [], "DFRAC": []}
    boom_seen = []
    boom_pages = 0
    for page in range(1, 15):
        url = (
            "https://www.boomlive.in/search?q=operation+sindoor"
            if page == 1
            else f"https://www.boomlive.in/search?q=operation+sindoor&page={page}"
        )
        try:
            html = _get(url)
        except Exception:
            break
        batch = [u for u in boom_article_urls(html) if u not in boom_seen]
        boom_pages = page
        if not batch:
            break
        boom_seen.extend(batch)
        time.sleep(REQUEST_SLEEP_S)
    found["BOOM"] = boom_seen
    dfrac_html = _get("https://dfrac.org/en/tag/operation-sindoor/")
    found["DFRAC"] = dfrac_article_urls(dfrac_html)
    time.sleep(REQUEST_SLEEP_S)
    seen = set()
    alt_pages = 0
    truncated = False
    for page in range(1, max_alt_pages + 1):
        url = (
            "https://www.altnews.in/?s=operation+sindoor"
            if page == 1
            else f"https://www.altnews.in/page/{page}/?s=operation+sindoor"
        )
        try:
            html = _get(url)
        except Exception:
            break
        batch = [u for u in altnews_article_urls(html) if u not in seen]
        alt_pages = page
        if not batch:
            break
        seen.update(batch)
        found["AltNews"].extend(batch)
        if page == max_alt_pages:
            truncated = True
        time.sleep(REQUEST_SLEEP_S)
    found["_meta"] = {
        "altnews_pages": alt_pages,
        "altnews_truncated": truncated,
        "boom_pages": boom_pages,
    }
    # Seed URLs already fetched on 2026-09-01 stay in the pool if the
    # search page did not list them. They are not new discoveries.
    for url in SEED_URLS:
        outlet = _outlet(url)
        if outlet in found and url.rstrip("/") not in {u.rstrip("/") for u in found[outlet]}:
            if url.endswith(".pdf") or "factcheck.aspx" in url or "/tag/" in url:
                continue
            found[outlet].append(url if url.endswith("/") or "boomlive" in url else url)
    return found


def census_rows(discovered: dict) -> list[dict]:
    rows = []
    for outlet, urls in discovered.items():
        if outlet.startswith("_"):
            continue
        for url in urls:
            try:
                resp = requests.get(
                    url,
                    headers={"User-Agent": USER_AGENT, "Accept": "text/html"},
                    timeout=45,
                )
                html = resp.text
                title = unescape(re.sub(r"\s+", " ", _title_from(html))).strip()
                title = re.sub(r"\s*\|\s*BOOM$", "", title)
                title = re.sub(r"\s*[–-]\s*Alt News$", "", title)
                day = published_date(html)
                http = resp.status_code
            except Exception as exc:
                rows.append({"url": url, "outlet": outlet, "error": str(exc)})
                time.sleep(REQUEST_SLEEP_S)
                continue
            rows.append(
                {
                    "url": url,
                    "http": http,
                    "outlet": outlet,
                    "title": title,
                    "published": day,
                    "in_window": in_event_window(day),
                    "text_encodable_guess": guess_text_encodable(title),
                    "user_verified": False,
                }
            )
            time.sleep(REQUEST_SLEEP_S)
    return rows


def _title_from(html: str) -> str:
    og = re.search(r'property="og:title"\s+content="([^"]*)"', html)
    if og:
        return og.group(1)
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    return title.group(1) if title else ""


def summarise(rows: list[dict], discovered: dict) -> dict:
    ok = [r for r in rows if r.get("http") == 200]
    in_win = [r for r in ok if r.get("in_window") is True]
    unknown = [r for r in ok if r.get("in_window") is None]
    text = [r for r in in_win if r.get("text_encodable_guess")]
    return {
        "checked_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window": f"{EVENT_START}..{EVENT_END}",
        "what_this_is": (
            "Page inventory from AltNews and BOOM search pages and the "
            "DFRAC Operation Sindoor tag, plus 2026-09-01 seed URLs those "
            "pages missed. Titles are copied from the pages. "
            "text_encodable_guess is a title keyword check (video, footage, "
            "photo, image, deepfake, clip), not a reading of the article. "
            "A page is not one claim: roundups contain many. "
            "DFRAC's tag page is server-rendered and listed only the English "
            "articles present in that HTML. PIB fact-check PDFs are not in "
            "this count. This is not a coded claim list and not a survival "
            "result. user_verified stays false."
        ),
        "discovered_counts": {
            k: len(v) for k, v in discovered.items() if not k.startswith("_")
        },
        "search_meta": discovered.get("_meta", {}),
        "pages_fetched": len(rows),
        "pages_200": len(ok),
        "in_window": len(in_win),
        "date_unknown": len(unknown),
        "in_window_text_encodable_guess": len(text),
        "in_window_visual_guess": len(in_win) - len(text),
        "f1_status": (
            "under_100_pages"
            if len(text) < 100
            else "page_count_meets_100"
        ),
        "rows": rows,
    }


def write_census(summary: dict) -> None:
    (CLAIMS_DIR / "claim_census.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2)
    )


def _clean_html(fragment: str) -> str:
    text = re.sub(r"<[^>]+>", " ", fragment)
    text = unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def boom_claim_review(html: str) -> dict:
    """Copy the ClaimReview block. Empty strings if the page has none."""
    block = re.search(
        r'itemtype="https://schema.org/ClaimReview"(.*?)</article>',
        html,
        re.S,
    )
    chunk = block.group(1) if block else ""

    def _span(prop: str) -> str:
        match = re.search(rf'itemprop="{prop}"[^>]*>(.*?)</span>', chunk, re.S)
        return _clean_html(match.group(1)) if match else ""

    def _labeled(label: str) -> str:
        match = re.search(
            rf"{label}\s*:.*?<span class=\"value\">(.*?)</span>",
            chunk,
            re.S,
        )
        return _clean_html(match.group(1)) if match else ""

    return {
        "claim_text": _span("reviewBody"),
        "claimed_by": _labeled("Claimed By"),
        "verdict": _labeled("Fact Check"),
    }


def article_opening(html: str, limit: int = 2) -> list[str]:
    """First paragraphs inside article-body, before the related-stories rail."""
    match = re.search(r'class="article-body"(.*)', html, re.S)
    chunk = match.group(1) if match else ""
    stop = re.search(r'class="related-articles"', chunk)
    if stop:
        chunk = chunk[: stop.start()]
    paras = []
    for raw in re.findall(r"<p[^>]*>(.*?)</p>", chunk, re.S | re.I):
        text = _clean_html(raw)
        if len(text) < 80:
            continue
        paras.append(text)
        if len(paras) >= limit:
            break
    return paras


_CLAIMISH = re.compile(
    r"\b(claimed|reported that|published articles claiming|said on air)\b",
    re.I,
)


def body_claim_lines(html: str) -> list[str]:
    """Quoted claim lines from one fact-check page.

    BOOM's ClaimReview line is the claim. A roundup contributes each
    paragraph that states what was claimed. Otherwise the opening paragraph.
    """
    review = boom_claim_review(html).get("claim_text") or ""
    if review:
        return [review]
    match = re.search(r'class="article-body"(.*)', html, re.S)
    chunk = match.group(1) if match else ""
    stop = re.search(r'class="related-articles"', chunk)
    if stop:
        chunk = chunk[: stop.start()]
    claims = []
    for raw in re.findall(r"<p[^>]*>(.*?)</p>", chunk, re.S | re.I):
        text = _clean_html(raw)
        if len(text) < 80 or text.lower().startswith("also read"):
            continue
        if _CLAIMISH.search(text):
            claims.append(text)
    if len(claims) >= 2:
        return claims
    opening = article_opening(html, limit=1)
    if opening:
        return opening
    desc = og_description(html)
    return [desc] if desc else []


def og_description(html: str) -> str:
    match = re.search(r'property="og:description"\s+content="([^"]*)"', html)
    return _clean_html(match.group(1)) if match else ""
