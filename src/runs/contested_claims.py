"""Contested claims that were later confirmed, with two fetched quotes each.

A claim with fewer than two quotes is not added. user_verified stays false.
Reuters returned 401. Pakistan radio did not connect. Those are recorded and unused.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import CLAIMS_DIR

OUT = CLAIMS_DIR / "contested_claims_2026-11-06.json"


def claim_or_none(claim_id: str, event_type: str, proposition: str, patterns: list, sources: list) -> dict | None:
    """Two stored quotes are required. One quote is not a claim."""
    loaded = [row for row in sources if row.get("http_status") == 200 and row.get("quote")]
    if len(loaded) < 2:
        return None
    return {
        "claim_id": claim_id,
        "event_type": event_type,
        "proposition": proposition,
        "patterns": patterns,
        "in_comparison": True,
        "sources": loaded,
        "user_verified": False,
    }


def main() -> None:
    chauhan = claim_or_none(
        "C01",
        "air_war",
        "On 31 May 2025 Anil Chauhan said India had lost aircraft in the May fighting and did not give a number.",
        [["jet being down"], ["unspecified number", "fighter jets"]],
        [
            {
                "outlet": "CNN",
                "url": "https://www.cnn.com/2025/05/31/asia/india-pakistan-kashmir-conflict-jets-intl",
                "http_status": 200,
                "fetched": "2026-11-06",
                "quote": (
                    "India's military has acknowledged for the first time that an unspecified number of its "
                    "fighter jets were shot down during strikes on Pakistani-controlled territory amid intense "
                    "fighting between the neighbors in early May."
                ),
            },
            {
                "outlet": "Scroll",
                "url": "https://scroll.in/latest/1083017/what-is-important-is-not-the-jet-being-down-but-why-they-were-being-down-indian-military-chief",
                "http_status": 200,
                "fetched": "2026-11-06",
                "quote": (
                    "In comments viewed by some as an acknowledgement of the Indian Air Force having lost "
                    "aircraft during Operation Sindoor, Chief of Defence Staff General Anil Chauhan on Saturday "
                    "told Bloomberg that what was important was not the jet being down, but why they were being down."
                ),
            },
        ],
    )
    nur_khan = claim_or_none(
        "C02",
        "strikes",
        "Pakistan's prime minister said an Indian missile hit Nur Khan airbase on the night of 9-10 May 2025.",
        [["one missile hit the nur khan"], ["missiles hit nur khan airbase"]],
        [
            {
                "outlet": "Mid-day",
                "url": "https://www.mid-day.com/news/india-news/article/after-series-of-denials-pakistan-pm-shehbaz-sharif-admits-indias-missiles-hit-nur-khan-airbase-23545092",
                "http_status": 200,
                "fetched": "2026-11-06",
                "quote": (
                    "Shehbaz Sharif admitted that India's ballistic missiles hit Nur Khan Airbase and other "
                    "sites on May 10, a rare acknowledgement that contradicts Pakistan's usual stance of denial "
                    "when it comes to Indian military action."
                ),
            },
            {
                "outlet": "The Times of India",
                "url": "https://timesofindia.indiatimes.com/india/sharif-admits-nur-khan-base-was-struck-munir-rang-me-up-at-2-30am/articleshow/121241652.cms",
                "http_status": 200,
                "fetched": "2026-11-06",
                "quote": "One missile hit the Nur Khan airbase and some others have hit other areas, Sharif said.",
            },
        ],
    )
    claims = [row for row in (chauhan, nur_khan) if row]
    payload = {
        "what_this_is": (
            "Contested sentences later confirmed, each with two fetched quotes. "
            "user_verified is false. A claim with one quote is left out."
        ),
        "user_verified": False,
        "source_limit": {
            "C01": "CNN and Scroll both describe one Bloomberg interview. They are not two independent interviews.",
            "C02": "Mid-day and The Times of India are quoting Shehbaz Sharif. They are not Pakistani primary sources.",
        },
        "blocked": [
            {"outlet": "Reuters", "http_status": 401, "note": "The 31 May Chauhan story did not load."},
            {"outlet": "Radio Pakistan", "http_status": "connection_error", "note": "The 10 May ISPR briefing did not connect."},
            {"outlet": "NDTV", "http_status": 403, "note": "The Sharif speech page refused the connection."},
            {
                "outlet": "Bloomberg",
                "url": "https://www.bloomberg.com/news/articles/2025-05-31/india-s-top-general-says-fighter-jets-were-lost-in-pakistan-clash",
                "http_status": 403,
                "note": "Tried once on 6 November 2026. Not used.",
            },
            {
                "outlet": "Dawn",
                "url": "https://www.dawn.com/news/1911000/shehbaz-confirms-nur-khan-hit",
                "http_status": 403,
                "note": "Tried once on 6 November 2026. The page did not load, so it was not used.",
            },
        ],
        "claims": claims,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"claims": [row["claim_id"] for row in claims]}))


if __name__ == "__main__":
    main()
