"""Extract cited domains from wikitext. No nationality guesses without a table."""

from __future__ import annotations

import re
from urllib.parse import urlparse

URL_RE = re.compile(r"https?://[^\s\]\|<>\"]+", re.I)
CITE_URL_RE = re.compile(r"\|\s*url\s*=\s*(https?://[^\s\|\}]+)", re.I)

# Hand-coded, conservative labels for domains that appear in the pilot.
# Unknown stays unknown. Do not invent outlet nationality.
DOMAIN_COUNTRY = {
    "thehindu.com": "IN",
    "indianexpress.com": "IN",
    "hindustantimes.com": "IN",
    "timesofindia.indiatimes.com": "IN",
    "indiatoday.in": "IN",
    "ndtv.com": "IN",
    "pib.gov.in": "IN",
    "mea.gov.in": "IN",
    "dawn.com": "PK",
    "geo.tv": "PK",
    "thenews.com.pk": "PK",
    "tribune.com.pk": "PK",
    "radio.gov.pk": "PK",
    "reuters.com": "INTL",
    "apnews.com": "INTL",
    "bbc.com": "INTL",
    "bbc.co.uk": "INTL",
    "aljazeera.com": "INTL",
    "theguardian.com": "INTL",
    "nytimes.com": "INTL",
    "afp.com": "INTL",
    # Expanded only for outlets whose country is public knowledge. Archives and platforms stay UNK.
    "economictimes.indiatimes.com": "IN",
    "theprint.in": "IN",
    "tribuneindia.com": "IN",
    "firstpost.com": "IN",
    "deccanherald.com": "IN",
    "financialexpress.com": "IN",
    "news18.com": "IN",
    "business-standard.com": "IN",
    "livemint.com": "IN",
    "thewire.in": "IN",
    "businesstoday.in": "IN",
    "dnaindia.com": "IN",
    "rediff.com": "IN",
    "timesnownews.com": "IN",
    "indiatoday.intoday.in": "IN",
    "theweek.in": "IN",
    "indiatvnews.com": "IN",
    "hindu.com": "IN",
    "zeenews.india.com": "IN",
    "outlookindia.com": "IN",
    "aninews.in": "IN",
    "thehindubusinessline.com": "IN",
    "wionews.com": "IN",
    "thestatesman.com": "IN",
    "telegraphindia.com": "IN",
    "thequint.com": "IN",
    "orfonline.org": "IN",
    "cnbctv18.com": "IN",
    "thenewsminute.com": "IN",
    "oneindia.com": "IN",
    "ibnlive.in.com": "IN",
    "pib.nic.in": "IN",
    "scroll.in": "IN",
    "bharat-rakshak.com": "IN",
    "eurasiantimes.com": "IN",
    "dailytimes.com.pk": "PK",
    "nation.com.pk": "PK",
    "brecorder.com": "PK",
    "pakistantoday.com.pk": "PK",
    "samaa.tv": "PK",
    "en.dailypakistan.com.pk": "PK",
    "washingtonpost.com": "INTL",
    "cnn.com": "INTL",
    "thediplomat.com": "INTL",
    "telegraph.co.uk": "INTL",
    "economist.com": "INTL",
    "janes.com": "INTL",
    "foreignpolicy.com": "INTL",
    "dw.com": "INTL",
    "independent.co.uk": "INTL",
    "wsj.com": "INTL",
    "defensenews.com": "INTL",
    "bloomberg.com": "INTL",
    "france24.com": "INTL",
    "time.com": "INTL",
    "flightglobal.com": "INTL",
    "scmp.com": "INTL",
    "ft.com": "INTL",
    "nationalinterest.org": "INTL",
    "newsweek.com": "INTL",
    "ainonline.com": "INTL",
    "lemonde.fr": "INTL",
    "arabnews.com": "INTL",
    "news.sky.com": "INTL",
    "npr.org": "INTL",
    "carnegieendowment.org": "INTL",
    "foxnews.com": "INTL",
    "hrw.org": "INTL",
    "voanews.com": "INTL",
    "airforce-technology.com": "INTL",
    "cbc.ca": "INTL",
    "csmonitor.com": "INTL",
    "asiatimes.com": "INTL",
    "moneycontrol.com": "IN",
    "dunyanews.tv": "PK",
    "twz.com": "INTL",
    "globalsecurity.org": "INTL",
    "fas.org": "INTL",
    "defense-update.com": "INTL",
}


def normalize_domain(url: str) -> str | None:
    try:
        host = urlparse(url.strip().rstrip("].),'\"" )).netloc.lower()
    except Exception:
        return None
    if host.startswith("www."):
        host = host[4:]
    return host or None


def extract_urls(wikitext: str) -> list[str]:
    if not wikitext:
        return []
    found = URL_RE.findall(wikitext) + CITE_URL_RE.findall(wikitext)
    out, seen = [], set()
    for raw in found:
        d = normalize_domain(raw)
        if d and d not in seen:
            seen.add(d)
            out.append(d)
    return out


def snapshot_counts(wikitext: str) -> dict:
    """Each domain once. A citation present on every revision is not counted every time."""
    countries: dict[str, int] = {}
    domains = extract_urls(wikitext or "")
    for domain in domains:
        label = label_country(domain)
        countries[label] = countries.get(label, 0) + 1
    return {
        "unique_domains": len(domains),
        "in_count": countries.get("IN", 0),
        "pk_count": countries.get("PK", 0),
        "intl_count": countries.get("INTL", 0),
        "unk_count": countries.get("UNK", 0),
    }


def label_country(domain: str) -> str:
    if domain in DOMAIN_COUNTRY:
        return DOMAIN_COUNTRY[domain]
    for key, val in DOMAIN_COUNTRY.items():
        if domain.endswith(key):
            return val
    return "UNK"
