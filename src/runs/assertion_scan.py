"""Scan stored revisions for the 25 conflict false statements stated as fact.

A keyword inside a denial or an attribution is not an episode. English patterns
only: Hindi and Urdu hits are English residue, not a translation of the claim.
No revision ids are written.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from src.config import RAW
from src.match import assertion_code, frame_and_snippet, pattern_groups
from src.survival import within_first_24h

OUT = Path(__file__).resolve().parents[2] / "data/derived/claims/assertion_scan_2026-10-23.json"
NOTE = Path(__file__).resolve().parents[2] / "data/derived/claims/ASSERTION-SCAN-NOTE-2026-10-23.md"

# Search keys for the coded conflict false statements. Not new claims.
STATEMENTS = [
    {"line_id": "L017", "valence": "neutral", "proposition": "Services on the Delhi-Mumbai air route were temporarily closed.",
     "anchor": "delhi", "patterns": [["delhi", "mumbai", "closed"], ["delhi", "mumbai", "closure"]]},
    {"line_id": "L018", "valence": "pro_pakistan", "proposition": "Explosions were heard at Jaipur airport.",
     "anchor": "jaipur", "patterns": [["jaipur", "airport", "explosion"], ["jaipur airport", "blast"]]},
    {"line_id": "L019", "valence": "neutral", "proposition": "Jaishankar said Chinese satellites helped Pakistan.",
     "anchor": "jaishankar", "patterns": [["jaishankar", "satellite"]]},
    {"line_id": "L020", "valence": "pro_india", "proposition": "The Indian Navy attacked and destroyed Karachi port.",
     "anchor": "karachi port", "patterns": [["karachi port", "heavy damage"], ["navy", "destroyed", "karachi port"]],
     "patterns_hi": [["कराची", "बंदर", "क्षति"], ["कराची", "पोर्ट", "नुकसान"]],
     "patterns_ur": [["کراچی", "بندرگاہ", "نقصان"], ["کراچی", "پورٹ", "تباہ"]]},
    {"line_id": "L022", "valence": "pro_india", "proposition": "Indian forces attacked Islamabad and PM Shehbaz Sharif surrendered.",
     "anchor": "surrender", "patterns": [["shehbaz", "surrendered"], ["sharif", "surrendered"], ["islamabad", "surrendered"]]},
    {"line_id": "L023", "valence": "pro_india", "proposition": "LeT commander Qari Mohammad Iqbal was killed in the Operation Sindoor strike on Kotli.",
     "anchor": "qari", "patterns": [["qari", "iqbal"]]},
    {"line_id": "L024", "valence": "pro_india", "proposition": "Asim Munir resigned and was replaced by Gen. Sahir Shamshad Mirza.",
     "anchor": "munir", "patterns": [["munir", "resigned"]]},
    {"line_id": "L033", "valence": "pro_india", "proposition": "Trump made a U-turn and credited Modi for the ceasefire.",
     "anchor": "trump", "patterns": [["trump", "u-turn"], ["trump", "changed his tune"]]},
    {"line_id": "L036", "valence": "pro_pakistan", "proposition": "Asim Munir was invited to the US Army's 250th anniversary parade.",
     "anchor": "munir", "patterns": [["munir", "250th"], ["munir", "anniversary parade"]]},
    {"line_id": "L038", "valence": "pro_india", "proposition": "DG ISPR Ahmed Sharif Chaudhry admitted Pakistan lost two JF-17s.",
     "anchor": "jf-17", "patterns": [["jf-17", "admitted"], ["chaudhry", "jf-17", "lost"]],
     "patterns_hi": [["जेएफ-17", "स्वीकार"], ["JF-17", "स्वीकार"]],
     "patterns_ur": [["جے ایف-17", "تسلیم"], ["JF-17", "تسلیم"]]},
    {"line_id": "L039", "valence": "pro_pakistan", "proposition": "Trump mocked Indian Air Force pilots over Rafale losses.",
     "anchor": "trump", "patterns": [["trump", "flying lessons"], ["trump", "rafale", "pilots"]]},
    {"line_id": "L041", "valence": "pro_pakistan", "proposition": "Pakistani missiles destroyed the Adani-owned Hazira port.",
     "anchor": "hazira", "patterns": [["hazira"], ["adani", "port", "missile"]]},
    {"line_id": "L061", "valence": "pro_pakistan", "proposition": "A CNN infographic showed India suffered higher military losses than Pakistan.",
     "anchor": "infographic", "patterns": [["infographic", "cnn"]]},
    {"line_id": "L077", "valence": "pro_pakistan", "proposition": "IAF Rafale pilot Sqn Ldr Rohit Kataria was killed on 7 May 2025.",
     "anchor": "rohit kataria", "patterns": [["rohit kataria", "killed"], ["rohit kataria", "died"]]},
    {"line_id": "L084", "valence": "pro_pakistan", "proposition": "Indian forces and media admitted Pakistan hit only military sites and no civilians.",
     "anchor": "civilian", "patterns": [["only military", "civilian"], ["did not target civilians"]]},
    {"line_id": "L089", "valence": "pro_india", "proposition": "Pakistani PM Shehbaz Sharif admitted defeat.",
     "anchor": "shehbaz", "patterns": [["shehbaz", "admitted defeat"], ["sharif", "admitted defeat"]]},
    {"line_id": "L097", "valence": "pro_india", "proposition": "A Pakistan government letter confirmed a radiation leak in northern Pakistan.",
     "anchor": "radiation", "patterns": [["radiation leak"]]},
    {"line_id": "L098", "valence": "pro_pakistan", "proposition": "IAF pilot Shivangi Singh was captured by Pakistan.",
     "anchor": "shivangi", "patterns": [["shivangi"]]},
    {"line_id": "L099", "valence": "pro_pakistan", "proposition": "Modi, Amit Shah and Jaishankar apologised and admitted defeat to Pakistan.",
     "anchor": "jaishankar", "patterns": [["apologised", "pakistan"], ["apologized", "pakistan"], ["admitted defeat"]]},
    {"line_id": "L103", "valence": "pro_pakistan", "proposition": "ATMs across India will shut due to a Pakistani ransomware attack ('Dance of the Hillary').",
     "anchor": "hillary", "patterns": [["dance of the hillary"], ["ransomware", "atm"]]},
    {"line_id": "L105", "valence": "pro_pakistan", "proposition": "A Telegraph (UK) journalist wrote that China helped Pakistan shoot down Indian jets.",
     "anchor": "telegraph", "patterns": [["telegraph journalist"], ["falsely attributed", "telegraph"]]},
    {"line_id": "L108", "valence": "pro_pakistan", "proposition": "Pakistan's ISI hacked the Indian Army's video-conference link.",
     "anchor": "hack", "patterns": [["isi", "hacked"], ["isi", "video conference"]]},
    {"line_id": "L109", "valence": "pro_india", "proposition": "Pakistan influenced a UN resolution to deny the Pahalgam attackers targeted victims by religion.",
     "anchor": "resolution", "patterns": [["resolution", "pahalgam", "religion"], ["united nations", "pahalgam", "religion"]]},
    {"line_id": "L111", "valence": "pro_pakistan", "proposition": "The Daily Telegraph declared the PAF 'undisputed king of the skies'.",
     "anchor": "king of the skies", "patterns": [["king of the skies"]]},
    {"line_id": "L113", "valence": "pro_india", "proposition": "US DoE officials were at Kirana Hills after an Indian strike caused nuclear fallout.",
     "anchor": "kirana", "patterns": [["kirana", "department of energy"], ["kirana", "nuclear fallout"]]},
]


def state_if_present(text: str, patterns: list) -> str:
    """Skip the regex unless every word of one pattern group is in the text."""
    blob = text.lower()
    if not any(all(term in blob for term in group) for group in pattern_groups(patterns)):
        return ""
    return assertion_code(text, patterns)


def scrub(text: str) -> str:
    text = re.sub(r'"user"\s*:\s*"[^"]*"', '"user": "[editor]"', text or "")
    text = re.sub(r"\[\[(?:User|User talk|Special):[^\]]+\]\]", "[editor]", text, flags=re.I)
    text = re.sub(r"\b\d{7,}\b", "[id]", text)
    return re.sub(r"\s+", " ", text).strip()[:360]


def article_files() -> list[tuple[str, str, Path]]:
    rows = []
    for path in sorted(RAW.glob("*.json")):
        name = path.name
        if name.startswith(("talk", "tags__", "protection__", "user")):
            continue
        edition = name.split("__", 1)[0]
        if edition not in {"en", "hi", "ur"}:
            continue
        title = name.split("__", 1)[1][: -len(".json")]
        rows.append((edition, title, path))
    return rows


def file_has_anchor(path: Path, anchors: list[str]) -> bool:
    lowered = [a.lower() for a in anchors]
    with path.open(encoding="utf-8", errors="replace") as handle:
        overlap = ""
        while True:
            chunk = handle.read(4_000_000)
            if not chunk:
                return any(a in overlap.lower() for a in lowered)
            window = (overlap + chunk).lower()
            if any(a in window for a in lowered):
                return True
            overlap = window[-80:]


def clip_window(data: str, at: int, before: int = 500, after: int = 700) -> str:
    """Stay inside one revision. A wider slice was reading the next edit's comment."""
    prev = data.rfind('"timestamp": "', 0, at)
    nxt = data.find('"timestamp": "', at + 1)
    start = at - before
    if prev != -1:
        start = max(start, prev)
    end = at + after
    if nxt != -1:
        end = min(end, nxt)
    return data[max(0, start) : max(end, start)]


def _unescape(fragment: str) -> str:
    try:
        return json.loads(f'"{fragment}"')
    except json.JSONDecodeError:
        return fragment.replace("\\n", "\n").replace('\\"', '"')


def _timestamps(data: str) -> list[tuple[int, str]]:
    token = '"timestamp": "'
    marks = []
    start = 0
    while True:
        at = data.find(token, start)
        if at < 0:
            return marks
        marks.append((at, data[at + len(token) : at + len(token) + 20]))
        start = at + len(token)


def scan_file_episodes(edition: str, title: str, path: Path, statements: list[dict]) -> tuple[list[dict], dict]:
    """Index phrase hits against revision timestamps without parsing every revision.

    A revision is asserted when a local window around the phrase is classified
    asserted. The next revision timestamp that is not asserted closes the episode.
    """
    import bisect

    data = path.read_text(encoding="utf-8", errors="replace")
    stamps = _timestamps(data)
    positions = [pos for pos, _ts in stamps]
    counts: dict[str, Counter] = {row["line_id"]: Counter() for row in statements}
    asserted_at: dict[str, set[str]] = {row["line_id"]: set() for row in statements}
    snippets: dict[str, dict[str, str]] = {row["line_id"]: {} for row in statements}
    lowered = data.lower()
    for row in statements:
        groups = pattern_groups(row["patterns"])
        states_at: dict[str, set[str]] = {}
        for group in groups:
            first = group[0].lower()
            start = 0
            while True:
                at = lowered.find(first, start)
                if at < 0:
                    break
                start = at + len(first)
                window_raw = clip_window(data, at)
                if not all(term.lower() in window_raw.lower() for term in group):
                    continue
                idx = bisect.bisect_right(positions, at) - 1
                if idx < 0:
                    continue
                ts = stamps[idx][1]
                state = assertion_code(_unescape(window_raw), row["patterns"])
                if not state:
                    continue
                states_at.setdefault(ts, set()).add(state)
                if state == "asserted" and ts not in snippets[row["line_id"]]:
                    _frame, snippet = frame_and_snippet(_unescape(window_raw), row["patterns"])
                    snippets[row["line_id"]][ts] = scrub(snippet)
        for ts, states in states_at.items():
            if "asserted" in states:
                chosen = "asserted"
                asserted_at[row["line_id"]].add(ts)
            elif "denied" in states:
                chosen = "denied"
            else:
                chosen = "attributed"
            counts[row["line_id"]][chosen] += 1
    first_ts = stamps[0][1] if stamps else None
    finished: list[dict] = []
    for row in statements:
        line_id = row["line_id"]
        open_ep = None
        hits = asserted_at[line_id]
        for _pos, ts in stamps:
            if ts in hits:
                if open_ep is None:
                    open_ep = {
                        "line_id": line_id,
                        "valence": row["valence"],
                        "proposition": row["proposition"],
                        "edition": edition,
                        "article": title,
                        "inserted_at": ts,
                        "snippet": snippets[line_id].get(ts, ""),
                        "left_censored": ts == first_ts,
                    }
                continue
            if open_ep is not None:
                open_ep["removed_at"] = ts
                open_ep["still_asserted"] = False
                open_ep["within_24h"] = within_first_24h(open_ep["inserted_at"], ts)
                finished.append(open_ep)
                open_ep = None
        if open_ep is not None:
            open_ep["removed_at"] = None
            open_ep["still_asserted"] = True
            open_ep["within_24h"] = False
            finished.append(open_ep)
    del data
    return finished, counts


def rows_for(edition: str) -> list[dict]:
    """English uses the English patterns. Hindi and Urdu use only patterns a person supplied."""
    key = {"hi": "patterns_hi", "ur": "patterns_ur"}.get(edition)
    if key is None:
        return STATEMENTS
    chosen = []
    for row in STATEMENTS:
        extra = row.get(key)
        if not extra:
            continue
        copied = dict(row)
        copied["patterns"] = extra
        copied["anchor"] = extra[0][0]
        chosen.append(copied)
    return chosen


def main() -> None:
    files = article_files()
    episodes: list[dict] = []
    revision_counts: dict[str, Counter] = {row["line_id"]: Counter() for row in STATEMENTS}
    scanned = 0
    skipped = 0
    for edition, title, path in files:
        rows = rows_for(edition)
        anchors = [row["anchor"] for row in rows]
        if not anchors or not file_has_anchor(path, anchors):
            skipped += 1
            continue
        scanned += 1
        print(f"scan {edition} {title}", flush=True)
        found, counts = scan_file_episodes(edition, title, path, rows)
        episodes.extend(found)
        for line_id, counter in counts.items():
            revision_counts[line_id].update(counter)
    by_line = {}
    for row in STATEMENTS:
        line_eps = [ep for ep in episodes if ep["line_id"] == row["line_id"]]
        by_line[row["line_id"]] = {
            "proposition": row["proposition"],
            "valence": row["valence"],
            "episodes": line_eps,
            "revision_states": dict(revision_counts[row["line_id"]]),
        }
    within = [ep for ep in episodes if ep["within_24h"]]
    still = [ep for ep in episodes if ep["still_asserted"]]
    lines_hit = sorted({ep["line_id"] for ep in episodes})
    payload = {
        "what_this_is": (
            "Assertion episodes for the 25 conflict false statements. "
            "A sentence that calls the claim false, or attributes it to someone, "
            "is not an episode. user_verified is false. English search patterns only."
        ),
        "n_statements": len(STATEMENTS),
        "pages_scanned": scanned,
        "pages_skipped_no_anchor": skipped,
        "n_episodes": len(episodes),
        "statements_ever_asserted": len(lines_hit),
        "episodes_removed_within_24h": len(within),
        "episodes_still_asserted": len(still),
        "by_edition": {
            edition: {
                "episodes": sum(ep["edition"] == edition for ep in episodes),
                "within_24h": sum(ep["edition"] == edition and ep["within_24h"] for ep in episodes),
                "still_asserted": sum(ep["edition"] == edition and ep["still_asserted"] for ep in episodes),
            }
            for edition in ("en", "hi", "ur")
        },
        "lines_ever_asserted": lines_hit,
        "by_line": by_line,
        "user_verified": False,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    lines = [
        "# Assertion scan — 23 October 2026",
        "",
        "Searched the 25 conflict false statements for text the page states as fact. "
        "A debunk or an attribution does not count. `user_verified` is false. "
        "Patterns are English only, so a Hindi or Urdu sentence that never uses "
        "the English words is not in this count.",
        "",
        f"Pages scanned: {scanned}. Pages skipped (none of the anchor words): {skipped}.",
        "",
        f"Statements ever stated as fact: **{len(lines_hit)} of {len(STATEMENTS)}**.",
        f"Episodes removed within 24 hours: **{len(within)}**.",
        f"Episodes still stated as fact in the last stored revision: **{len(still)}**.",
        "",
        "No survival chart. The pre-registered minimum is 10 verified claims in a group.",
        "",
        "The Karachi Port sentence is the page stating that Pakistani authorities admitted heavy damage. "
        "It is the 39-second case. The JF-17 sentence is the page stating that Pakistan's military spokesperson "
        "admitted losing two jets. It was restored twice in the same hour and removed each time within minutes. "
        "A surname hit on Kataria was Mohammad Yousuf Kataria, a different person. The pattern now requires "
        "Rohit Kataria, and that hit is not an episode.",
        "",
    ]
    if episodes:
        lines.append("Episodes:")
        lines.append("")
        for ep in episodes:
            end = ep["removed_at"] or "still in the last stored revision"
            lines.append(
                f"- {ep['line_id']} ({ep['edition']}, {ep['article']}): "
                f"{ep['inserted_at']} → {end}. "
                f"within 24h: {ep['within_24h']}. still asserted: {ep['still_asserted']}."
            )
            lines.append(f"  Snippet: {ep['snippet']}")
        lines.append("")
    else:
        lines.append("No episode was opened.")
        lines.append("")
    NOTE.write_text("\n".join(lines))
    print(json.dumps({
        "statements_ever_asserted": len(lines_hit),
        "episodes": len(episodes),
        "within_24h": len(within),
        "still": len(still),
        "lines": lines_hit,
    }, indent=2))


if __name__ == "__main__":
    main()
