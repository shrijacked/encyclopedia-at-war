"""Read the 34 in-window Soch articles and search only the false sentences.

A video, image, or audio claim is an artifact and is not searched. Soch's own
reporting, with no "Claim:" line, is not a false sentence. A page that does
not load is unread. user_verified stays false. The title-only file is left as it was.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import CLAIMS_DIR, FOCUS_PAGES
from src.runs.assertion_scan import file_has_anchor, scan_file_episodes
from src.runs.sentence_longevity import page_path

FETCH = CLAIMS_DIR / "soch_fetch_2026-11-06.json"
OUT = CLAIMS_DIR / "soch_read_2026-11-06.json"

_MEDIA = re.compile(r"\b(video|footage|clip|image|photo|photograph|audio)\b", re.I)
_CLAIM = re.compile(r"^claim\s*\d*\s*:\s*", re.I)

# The phrase has to occur in the quoted claim. First match wins.
# duplicate_of is a signed 23 October line, so it is not a new episode.
_RULES = (
    {
        "phrase": "karachi port",
        "valence": "pro_india",
        "event_type": "strikes",
        "patterns": [["attacked karachi port"], ["karachi port", "admitted"]],
        "duplicate_of": "L020",
    },
    {
        "phrase": "haemorrhoids",
        "valence": "pro_india",
        "event_type": "leaders",
        "patterns": [["shehbaz", "hospitalised"], ["shehbaz", "hemorrhoids"]],
    },
    {
        "phrase": "aurangzeb ahmed has been terminated",
        "valence": "pro_india",
        "event_type": "leaders",
        "patterns": [["aurangzeb", "terminated"]],
    },
    {
        "phrase": "mocked pakistan",
        "valence": "pro_india",
        "event_type": "ceasefire",
        "patterns": [["trump", "mocked", "indus"]],
    },
    {
        "phrase": "faisal mosque",
        "valence": "pro_india",
        "event_type": "strikes",
        "patterns": [["faisal mosque", "drone"]],
    },
    {
        "phrase": "khawaja asif",
        "valence": "pro_india",
        "event_type": "air_war",
        "patterns": [["khawaja asif", "three indian"]],
    },
    {
        "phrase": "orchestrated by india",
        "valence": "pro_pakistan",
        "event_type": "pahalgam",
        "patterns": [["orchestrated by india"]],
    },
    {
        "phrase": "wagah",
        "valence": "pro_india",
        "event_type": "strikes",
        "patterns": [["wagah", "evacuat"]],
    },
    {
        "phrase": "seize control of ladakh",
        "valence": "pro_pakistan",
        "event_type": "ceasefire",
        "patterns": [["ladakh", "seize"]],
    },
    {
        "phrase": "requests for resignation",
        "valence": "pro_india",
        "event_type": "leaders",
        "patterns": [["resignation", "pakistan"]],
    },
    {
        "phrase": "sukhoi",
        "valence": "pro_pakistan",
        "event_type": "air_war",
        "patterns": [["sukhoi", "bahawalpur"]],
    },
    {
        "phrase": "pulwama",
        "valence": "pro_india",
        "event_type": "pahalgam",
        "patterns": [["pulwama", "aurangzeb"]],
    },
    {
        "phrase": "lahore airport",
        "valence": "pro_india",
        "event_type": "strikes",
        "patterns": [["lahore airport", "fire"], ["lahore", "aeroplane", "fire"]],
    },
)


def claim_quote(paragraphs: list[str]) -> str:
    """The claim sentence the article itself labels, else nothing."""
    for paragraph in paragraphs:
        if _CLAIM.match(paragraph.strip()):
            return _CLAIM.sub("", paragraph.strip()).strip()
    return ""


def code_article(http_status, title: str, paragraphs: list[str]) -> dict:
    """One Soch page. Search is true only for a false sentence with a specific phrase."""
    quote = claim_quote(paragraphs)
    base = {
        "title": title,
        "quote": quote,
        "http": http_status,
        "falsity_scope": "unread",
        "valence": None,
        "event_type": None,
        "patterns": [],
        "duplicate_of": None,
        "search": False,
        "note": "",
        "user_verified": False,
    }
    if http_status != 200:
        base["note"] = "The page did not load, so no claim was guessed."
        return base
    if not quote:
        base["falsity_scope"] = "own_report"
        base["note"] = "The article has no Claim line. It is Soch's own reporting, not a false sentence."
        return base
    if _MEDIA.search(title or "") or _MEDIA.search(quote):
        base["falsity_scope"] = "artifact"
        base["note"] = "The claim is a video, image, or audio. It is not a sentence to time."
        return base
    lowered = quote.lower()
    for rule in _RULES:
        if rule["phrase"] in lowered:
            base.update(
                {
                    "falsity_scope": "statement",
                    "valence": rule["valence"],
                    "event_type": rule["event_type"],
                    "patterns": rule["patterns"],
                    "duplicate_of": rule.get("duplicate_of"),
                    "search": True,
                    "note": "The quote is the Claim line. user_verified is false.",
                }
            )
            return base
    base["falsity_scope"] = "statement"
    base["note"] = "The quote has no specific phrase from the rule list, so it was not searched."
    return base


_NOT_THE_PAGE = re.compile(
    r"stating|allegation|according to|claimed|said that|false flag",
    re.I,
)


def keep_stated(episode: dict) -> bool:
    """A sentence that only reports what someone said is not the page stating it."""
    return _NOT_THE_PAGE.search(episode.get("snippet") or "") is None


def episodes_in_file(edition: str, title: str, path: Path, rows: list[dict]) -> list[dict]:
    """Stated-as-fact episodes. Attributions and denials do not open one."""
    statements = []
    for row in rows:
        if not row.get("search") or row.get("duplicate_of"):
            continue
        statements.append(
            {
                "line_id": row.get("line_id") or "soch",
                "valence": row.get("valence"),
                "proposition": row.get("quote"),
                "patterns": row["patterns"],
            }
        )
    if not statements:
        return []
    found, _counts = scan_file_episodes(edition, title, path, statements)
    found = [episode for episode in found if keep_stated(episode)]
    for episode in found:
        episode["user_verified"] = False
        episode["source"] = "soch_read_2026-11-06"
    return found


def main() -> None:
    fetched = json.loads(FETCH.read_text())
    coded = []
    for index, row in enumerate(fetched, start=1):
        item = code_article(row.get("http"), row.get("title") or "", row.get("paragraphs") or [])
        item["url"] = row.get("url")
        item["published"] = row.get("published")
        item["line_id"] = f"S{index:02d}"
        coded.append(item)
    searchable = [row for row in coded if row["search"] and not row.get("duplicate_of")]
    episodes = []
    for edition, title in FOCUS_PAGES:
        path = page_path(edition, title)
        if not path.exists() or not searchable:
            continue
        anchors = [group[0] for row in searchable for group in row["patterns"]]
        if not file_has_anchor(path, anchors):
            print(f"skip {edition} {title}", flush=True)
            continue
        print(f"scan {edition} {title}", flush=True)
        episodes.extend(episodes_in_file(edition, title, path, searchable))
    payload = {
        "what_this_is": (
            "Soch Fact Check articles dated 22 April to 30 June 2025, read from the page. "
            "A video or a picture is not searched. user_verified is false. "
            "This is not part of the signed 23 October set."
        ),
        "user_verified": False,
        "n": len(coded),
        "n_statement": sum(1 for row in coded if row["falsity_scope"] == "statement"),
        "n_artifact": sum(1 for row in coded if row["falsity_scope"] == "artifact"),
        "n_own_report": sum(1 for row in coded if row["falsity_scope"] == "own_report"),
        "n_unread": sum(1 for row in coded if row["falsity_scope"] == "unread"),
        "n_searched": len(searchable),
        "n_episodes": len(episodes),
        "rows": coded,
        "episodes": episodes,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: payload[k] for k in ("n", "n_statement", "n_artifact", "n_own_report", "n_searched", "n_episodes")}))


if __name__ == "__main__":
    main()
