"""Label leftover news domains from Wikidata: official website to country.

Does not override the hand table. IN and PK stay themselves. Any other country
is INTL. A domain Wikidata does not know stays unlabeled. user_verified is false.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.citations import label_country
from src.config import USER_AGENT, WEEK7_DIR
from src.mediawiki import get_json

ENDPOINT = "https://query.wikidata.org/sparql"
OUT = WEEK7_DIR / "wikidata_domains.json"


def _query(domains: list[str]) -> dict[str, str]:
    values = " ".join(f'"{domain}"' for domain in domains)
    sparql = f"""
    SELECT ?domain ?code WHERE {{
      VALUES ?domain {{ {values} }}
      ?item wdt:P856 ?site ;
            wdt:P17/wdt:P297 ?code .
      BIND(REPLACE(REPLACE(LCASE(STR(?site)), "^https?://", ""), "^www\\\\.", "") AS ?host)
      FILTER(STRSTARTS(?host, CONCAT(?domain, "/")) || ?host = ?domain || STRSTARTS(?host, CONCAT(?domain, "?")))
    }}
    """
    data = get_json(
        ENDPOINT,
        {"query": sparql, "format": "json"},
    )
    found = {}
    for row in (data.get("results") or {}).get("bindings") or []:
        domain = row.get("domain", {}).get("value")
        code = (row.get("code", {}).get("value") or "").upper()
        if not domain or not code:
            continue
        if domain in found and found[domain] != code:
            found[domain] = "MIXED"
        else:
            found[domain] = code
    labeled = {}
    for domain, code in found.items():
        if code == "IN":
            labeled[domain] = "IN"
        elif code == "PK":
            labeled[domain] = "PK"
        elif code != "MIXED":
            labeled[domain] = "INTL"
    return labeled


def unlabeled_from_summary(summary: dict) -> list[str]:
    names = []
    for domain, _count in summary.get("top_unlabeled_domains") or []:
        if label_country(domain) == "UNK":
            names.append(domain)
    return names


def main() -> None:
    summary_path = WEEK7_DIR / "week7_citations.json"
    if not summary_path.exists():
        raise SystemExit("week7_citations.json is missing")
    summary = json.loads(summary_path.read_text())
    domains = unlabeled_from_summary(summary)
    labeled = {}
    for start in range(0, len(domains), 25):
        chunk = domains[start : start + 25]
        try:
            labeled.update(_query(chunk))
        except Exception as exc:
            print("wikidata chunk failed", start, exc, flush=True)
        print(f"  {min(start + 25, len(domains))}/{len(domains)} labeled {len(labeled)}", flush=True)
        time.sleep(1.0)
    payload = {
        "what_this_is": (
            "Wikidata official-website country for domains the hand table left unlabeled. "
            "Does not override the hand table. user_verified is false."
        ),
        "queried": len(domains),
        "labeled": len(labeled),
        "domains": labeled,
        "user_verified": False,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps({"queried": len(domains), "labeled": len(labeled)}))


if __name__ == "__main__":
    main()
