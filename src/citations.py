"""Extract cited domains from wikitext. No nationality guesses without a table."""

from __future__ import annotations

import re
from urllib.parse import urlparse

URL_RE = re.compile(r"https?://[^\s\]\|<>\"]+", re.I)
CITE_URL_RE = re.compile(r"\|\s*(?:url|archive-url)\s*=\s*(https?://[^\s\|\}]+)", re.I)
REF_RE = re.compile(r"<ref\b[^>]*>(.*?)</ref>", re.I | re.S)
WAYBACK_RE = re.compile(
    r"https?://(?:www\.)?web\.archive\.org/web/\d+[a-z_]*/(https?://\S+)",
    re.I,
)
OTHER_ARCHIVE_RE = re.compile(
    r"https?://(?:www\.)?(?:ghostarchive\.org|archive\.(?:is|ph|today)|webcitation\.org)/\S*?/(https?://\S+)",
    re.I,
)
# Archives, platforms, and government hosts are not news outlets.
# An exact outlet entry above still wins, so pib.gov.in stays IN.
NON_OUTLET = {
    "youtube.com", "youtu.be", "twitter.com", "x.com", "facebook.com", "instagram.com",
    "google.com", "books.google.com", "web.archive.org", "archive.org",
    "ghostarchive.org", "archive.is", "archive.ph", "archive.today", "webcitation.org",
    "wikipedia.org", "wikimedia.org", "commons.wikimedia.org",
    "un.org", "msn.com", "tandfonline.com", "brillonline.com",
}
# Country-code endings. Generic hosts (.com, .org, .io, .ai) are not in this map.
CCTLD = {
    "in": "IN", "pk": "PK",
    "uk": "INTL", "fr": "INTL", "de": "INTL", "ca": "INTL", "au": "INTL", "us": "INTL",
    "cn": "INTL", "qa": "INTL", "ae": "INTL", "sa": "INTL", "tr": "INTL", "jp": "INTL",
    "ru": "INTL", "ua": "INTL", "il": "INTL", "eg": "INTL", "bd": "INTL", "np": "INTL",
    "lk": "INTL", "sg": "INTL", "my": "INTL", "id": "INTL", "kr": "INTL", "ir": "INTL",
    "nl": "INTL", "se": "INTL", "no": "INTL", "es": "INTL", "it": "INTL", "pl": "INTL",
    "br": "INTL", "za": "INTL", "nz": "INTL", "ie": "INTL",
}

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
    "newindianexpress.com": "IN",
    "abplive.com": "IN",
    "news.abplive.com": "IN",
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
    "aaj.tv": "PK",
    "twz.com": "INTL",
    "globalsecurity.org": "INTL",
    "fas.org": "INTL",
    "defense-update.com": "INTL",
    "trt.global": "INTL",
    "middleeasteye.net": "INTL",
    "iiss.org": "INTL",
    "stimson.org": "INTL",
    "defence-ua.com": "INTL",
    "tbsnews.net": "INTL",
    "timesofisrael.com": "INTL",
    "euronews.com": "INTL",
    "rferl.org": "INTL",
    "atlanticcouncil.org": "INTL",
    "nzz.ch": "INTL",
    "arab.news": "INTL",
    "themedialine.org": "INTL",
    "caliber.az": "INTL",
    "amu.tv": "INTL",
    "fortuneindia.com": "IN",
    "urdupoint.com": "PK",
}


def normalize_domain(url: str) -> str | None:
    try:
        host = urlparse(url.strip().rstrip("].),'\"" )).netloc.lower()
    except Exception:
        return None
    if host.startswith("www."):
        host = host[4:]
    return host or None


def original_target(url: str) -> str:
    """An archive snapshot counts as the page it saved, not as the archive."""
    raw = (url or "").strip().rstrip("].),")
    match = WAYBACK_RE.search(raw) or OTHER_ARCHIVE_RE.search(raw)
    if match:
        return match.group(1).rstrip("].),")
    return raw


def domains_with_offsets(wikitext: str) -> list[tuple[str, int]]:
    """First occurrence of each cited domain, and where it sits in the text.

    Same inclusion rule as `extract_urls`: a reference body or a citation
    template. The offset is used to name the section.
    """
    if not wikitext:
        return []
    found: list[tuple[str, int]] = []
    for match in REF_RE.finditer(wikitext):
        body = match.group(1)
        base = match.start(1)
        for url in URL_RE.finditer(body):
            found.append((url.group(0), base + url.start()))
        for url in CITE_URL_RE.finditer(body):
            found.append((url.group(1), base + url.start(1)))
    for url in CITE_URL_RE.finditer(wikitext):
        found.append((url.group(1), url.start(1)))
    out: list[tuple[str, int]] = []
    seen: set[str] = set()
    for raw, offset in found:
        domain = normalize_domain(original_target(raw))
        if domain and domain not in seen:
            seen.add(domain)
            out.append((domain, offset))
    return out


def extract_urls(wikitext: str) -> list[str]:
    """Domains inside a reference or a citation template. A bare link does not count."""
    if not wikitext:
        return []
    found: list[str] = []
    for body in REF_RE.findall(wikitext):
        found.extend(URL_RE.findall(body))
        found.extend(CITE_URL_RE.findall(body))
    found.extend(CITE_URL_RE.findall(wikitext))
    out, seen = [], set()
    for raw in found:
        domain = normalize_domain(original_target(raw))
        if domain and domain not in seen:
            seen.add(domain)
            out.append(domain)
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
        "non_outlet_count": countries.get("NON_OUTLET", 0),
    }


def _is_non_outlet(domain: str) -> bool:
    parts = domain.split(".")
    for index in range(len(parts)):
        if ".".join(parts[index:]) in NON_OUTLET:
            return True
    if (
        domain.endswith(".gov")
        or domain.endswith(".mil")
        or domain.endswith(".edu")
        or ".gov." in domain
        or domain.endswith(".nic.in")
    ):
        return True
    return False


def _cctld(domain: str) -> str | None:
    parts = domain.split(".")
    if len(parts) < 2:
        return None
    return CCTLD.get(parts[-1])


def wikidata_country(domain: str, get=None) -> dict:
    """Country of a news site from Wikidata's action API.

    `exturlusage` finds the item. The item counts only when its official
    website (P856) contains the domain. Country is P17, then P495.
    Q668 is India, Q843 is Pakistan, and any other country is INTL.
    """
    import requests

    from src.config import USER_AGENT

    if get is None:
        get = requests.get
    headers = {"User-Agent": USER_AGENT}
    found = get(
        "https://www.wikidata.org/w/api.php",
        params={
            "action": "query",
            "list": "exturlusage",
            "euquery": domain,
            "eunamespace": 0,
            "eulimit": 1,
            "format": "json",
        },
        headers=headers,
        timeout=20,
    )
    if found.status_code != 200:
        return {"domain": domain, "status": found.status_code}
    hits = (found.json().get("query") or {}).get("exturlusage") or []
    if not hits:
        return {"domain": domain, "status": "no_entity"}
    qid = hits[0].get("title")
    entity = get(
        "https://www.wikidata.org/w/api.php",
        params={"action": "wbgetentities", "ids": qid, "props": "claims", "format": "json"},
        headers=headers,
        timeout=20,
    )
    if entity.status_code != 200:
        return {"domain": domain, "qid": qid, "status": entity.status_code}
    claims = ((entity.json().get("entities") or {}).get(qid) or {}).get("claims") or {}
    websites = []
    for row in claims.get("P856") or []:
        value = ((row.get("mainsnak") or {}).get("datavalue") or {}).get("value")
        if isinstance(value, str):
            websites.append(value.lower())
    if not any(domain in site for site in websites):
        return {"domain": domain, "qid": qid, "status": "website_mismatch"}
    country = None
    for prop in ("P17", "P495"):
        for row in claims.get(prop) or []:
            country = (((row.get("mainsnak") or {}).get("datavalue") or {}).get("value") or {}).get("id")
            if country:
                break
        if country:
            break
    if not country:
        return {"domain": domain, "qid": qid, "status": "no_country"}
    label = {"Q668": "IN", "Q843": "PK"}.get(country, "INTL")
    return {
        "domain": domain,
        "qid": qid,
        "country_qid": country,
        "label": label,
        "status": "ok",
        "source": f"https://www.wikidata.org/wiki/{qid}",
    }


def label_country(domain: str, extra: dict | None = None) -> str:
    """Hand table, then a dot-bounded parent, then non-outlets, then a country-code ending.

    `extra` is an optional Wikidata map of domain to IN, PK, or INTL. It does not
    override the hand table. `pratidintime.com` is not `time.com`.
    """
    if not domain:
        return "UNK"
    if domain in DOMAIN_COUNTRY:
        return DOMAIN_COUNTRY[domain]
    parts = domain.split(".")
    for index in range(1, len(parts)):
        parent = ".".join(parts[index:])
        if parent in DOMAIN_COUNTRY:
            return DOMAIN_COUNTRY[parent]
    if _is_non_outlet(domain):
        return "NON_OUTLET"
    if extra and domain in extra:
        return extra[domain]
    return _cctld(domain) or "UNK"
