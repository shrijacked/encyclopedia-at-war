"""Census Soch Fact Check pages for the event window. AFP returned HTTP 403.

New rows are not part of the signed 23 October coding. user_verified stays false.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.census import _get, census_rows, in_event_window, soch_article_urls
from src.config import CLAIMS_DIR, REQUEST_SLEEP_S

SEARCHES = (
    "https://www.sochfactcheck.com/?s=operation+sindoor",
    "https://www.sochfactcheck.com/?s=pahalgam",
)


def discover() -> list[str]:
    found = []
    seen = set()
    for start in SEARCHES:
        url = start
        for _page in range(1, 8):
            try:
                html = _get(url)
            except Exception as exc:
                print("search failed", url, exc, flush=True)
                break
            batch = [item for item in soch_article_urls(html) if item not in seen]
            if not batch and _page > 1:
                break
            seen.update(batch)
            found.extend(batch)
            nxt = f"{start}&paged={_page + 1}" if "?" in start else start
            # Soch uses /page/N/?s=
            query = start.split("?s=")[-1]
            url = f"https://www.sochfactcheck.com/page/{_page + 1}/?s={query}"
            time.sleep(REQUEST_SLEEP_S)
    return found


def main() -> None:
    urls = discover()
    print(f"discovered {len(urls)}", flush=True)
    rows = census_rows({"Soch": urls})
    in_window = [row for row in rows if row.get("in_window") is True]
    payload = {
        "what_this_is": (
            "Soch Fact Check pages found by search for operation sindoor and pahalgam. "
            "AFP Fact Check returned HTTP 403 from this machine, so it is not in the count. "
            "These rows are not part of the signed 23 October coding. user_verified is false."
        ),
        "afp_status": "HTTP 403 from factcheck.afp.com",
        "discovered": len(urls),
        "in_window": len(in_window),
        "rows": rows,
        "user_verified": False,
    }
    path = CLAIMS_DIR / "soch_census_2026-11-04.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"discovered": len(urls), "in_window": len(in_window), "in_window_fn": in_event_window("2025-05-08")}))


if __name__ == "__main__":
    main()
