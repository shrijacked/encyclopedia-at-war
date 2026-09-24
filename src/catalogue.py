"""F1: scope the claim catalogue from real public fact-check URLs only.

Never invent claim text. Every row is quoted from a fetched page title
or a sentence found on that page. User verifies before anything is locked.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from html import unescape
from html.parser import HTMLParser

import requests

from src.config import CENSUS_AS_OF, EVENT_END, EVENT_START, PILOT_DIR, USER_AGENT

# URLs returned by live search on 2026-09-01. Do not add URLs that were not fetched.
SEED_URLS = [
    # BOOM
    "https://www.boomlive.in/boom-research/boom-misinformation-report-may-2025-operation-sindoor-india-pakistan-armed-conflict-28733",
    "https://www.boomlive.in/fact-check/india-pakistan-kashmir-operation-sindoor-pahalgam-military-army-fact-check-fake-news-28491",
    "https://www.boomlive.in/fact-check/india-operation-sindoor-pakistan-army-conflict-pahalgam-vyomika-singh-air-force-28570",
    "https://www.boomlive.in/fact-check/indian-spy-lucky-bisht-praising-pakistan-sushant-sinha-interview-video-deepfake-fact-check-28707",
    # AltNews
    "https://www.altnews.in/op-sindoor-as-indian-media-made-false-outrageous-claims-pib-looked-the-other-way/",
    "https://www.altnews.in/sindoor-operation-pib-press-briefing-used-2007-video-while-showing-pulwana-attacks-in-2019/",
    "https://www.altnews.in/gaming-video-shared-as-real-footage-of-pakistani-jet-being-shoot-down-operation-sindoor/",
    "https://www.altnews.in/war-ravaged-gaza-video-from-april-shared-as-operation-sindoor-aftermath-in-pakistan/",
    # DFRAC (in-window or archive index)
    "https://dfrac.org/en/tag/operation-sindoor/",
    "https://dfrac.org/en/2025/05/30/fact-check-viral-video-of-jammu-airbase-attack-is-misleading/",
    "https://dfrac.org/en/2025/06/13/viral-video-of-operation-sindoor-on-social-media-stands-misleading/",
    # PIB fact-check index + one itemized video claim (not a war press release)
    "https://www.pib.gov.in/factcheck.aspx?lang=1&reg=3",
    "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/may/doc2025510553101.pdf",
]


class _TitleParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self._in_title = False
        self.title = ""
        self.og = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self._in_title = True
        if tag == "meta" and attrs.get("property") == "og:title":
            self.og = attrs.get("content") or ""

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def _outlet(url: str) -> str:
    if "boomlive.in" in url:
        return "BOOM"
    if "altnews.in" in url:
        return "AltNews"
    if "dfrac.org" in url:
        return "DFRAC"
    if "pib.gov.in" in url or "factcheck.pib" in url:
        return "PIB"
    return "UNK"


def fetch_page(url: str) -> dict:
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html"}
    resp = requests.get(url, headers=headers, timeout=45)
    parser = _TitleParser()
    parser.feed(resp.text)
    title = unescape((parser.og or parser.title or "").strip())
    title = re.sub(r"\s+", " ", title)
    title = re.sub(r"\s*\|\s*BOOM$", "", title)
    title = re.sub(r"\s*[–-]\s*Alt News$", "", title)
    return {
        "url": url,
        "http": resp.status_code,
        "title": title,
        "bytes": len(resp.text),
        "outlet": _outlet(url),
    }


def guess_text_encodable(title: str) -> bool:
    """Conservative: video/deepfake/footage items may never enter article text."""
    low = title.lower()
    visual = any(w in low for w in ("video", "footage", "deepfake", "image", "photo", "clip"))
    return not visual


def scope_catalogue(extra_urls: list[str] | None = None) -> dict:
    urls = list(dict.fromkeys(SEED_URLS + (extra_urls or [])))
    rows = []
    for url in urls:
        try:
            page = fetch_page(url)
        except Exception as exc:
            rows.append({"url": url, "error": str(exc), "outlet": _outlet(url)})
            continue
        rows.append(
            {
                **page,
                "window": f"{EVENT_START}..{EVENT_END}",
                "text_encodable_guess": guess_text_encodable(page.get("title") or ""),
                "user_verified": False,
            }
        )

    n_ok = sum(1 for r in rows if r.get("http") == 200)
    n_text = sum(1 for r in rows if r.get("text_encodable_guess"))
    summary = {
        "checked_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "census_as_of": CENSUS_AS_OF,
        "urls_attempted": len(urls),
        "pages_200": n_ok,
        "text_encodable_guess": n_text,
        "visual_or_unclear": n_ok - n_text,
        "outlets_seen": sorted({r.get("outlet") for r in rows if r.get("outlet")}),
        "f1_note": (
            "This is a scoping sample, not the full 100-claim census. "
            "Week-4 gate still requires pooling individual BOOM/AltNews/DFRAC/PIB "
            "fact-checks for Apr 22–Jun 30 2025. User must verify every row."
        ),
        "rows": rows,
    }
    (PILOT_DIR / "claim_catalogue_scope.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2)
    )
    return summary
