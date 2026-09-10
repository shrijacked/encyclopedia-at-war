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


def label_country(domain: str) -> str:
    if domain in DOMAIN_COUNTRY:
        return DOMAIN_COUNTRY[domain]
    for key, val in DOMAIN_COUNTRY.items():
        if domain.endswith(key):
            return val
    return "UNK"
