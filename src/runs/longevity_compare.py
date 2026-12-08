"""False sentences against true sentences, and against other sentences added the same day.

The false episodes are the signed 23 October scan. They are not recomputed.
A group under 10 is a count. The figure is drawn either way. user_verified is false.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.config import CLAIMS_DIR, FOCUS_PAGES, RAW
from src.longevity import (
    counts_or_median,
    claims_wider_than,
    descriptive_middle,
    dedupe_by_sentence,
    duration_seconds,
    holding_sentence,
    matched_baseline,
    removal_by_type,
    removal_kind,
    too_broad,
    unchanged_seconds,
)
from src.match import _normalize, assertion_code, pattern_groups
from src.runs.assertion_scan import STATEMENTS as _FALSE_STATEMENTS
from src.runs.sentence_longevity import page_path
from src.sentences import iter_revisions

FALSE_SCAN = CLAIMS_DIR / "assertion_scan_2026-10-23.json"
TRUE_CLAIMS = CLAIMS_DIR / "true_claims_2026-11-05.json"
SENTENCES = CLAIMS_DIR / "sentence_lifetimes_2026-11-05.json"
OUT = CLAIMS_DIR / "longevity_2026-11-05.json"
FIGURE = ROOT / "figures" / "tales" / "longevity.png"


def _needles(patterns: list) -> list[str]:
    words = []
    for group in patterns:
        words.extend(group)
    return words


def _track(statements: list[dict]) -> list[dict]:
    """Stated-as-fact episodes. Attributed and denied hits do not open one."""
    open_ep: dict[str, dict] = {}
    finished: list[dict] = []
    prev = {row["line_id"]: False for row in statements}
    for edition, title in FOCUS_PAGES:
        path = page_path(edition, title)
        first = None
        prev = {row["line_id"]: False for row in statements}
        for rev in iter_revisions(path):
            ts = rev.get("timestamp") or ""
            text = rev.get("content")
            if text is None:
                continue
            if first is None:
                first = ts
            lowered = text.lower()
            blob = None
            for row in statements:
                groups = pattern_groups(row["patterns"])
                if not any(all(term in lowered for term in group) for group in groups):
                    asserted = False
                else:
                    if blob is None:
                        blob = _normalize(text)
                    asserted = assertion_code(text, row["patterns"], normalized=blob) == "asserted"
                lid = row["line_id"]
                key = f"{edition}|{title}|{lid}"
                if asserted and not prev[lid]:
                    open_ep[key] = {
                        "line_id": lid,
                        "edition": edition,
                        "page": title,
                        "inserted_at": ts,
                        "removed_at": None,
                        "censored": True,
                        "left_censored": ts == first,
                        "event_type": row.get("event_type"),
                        "group": row.get("group") or "true",
                    }
                elif not asserted and prev[lid] and key in open_ep:
                    ep = open_ep.pop(key)
                    ep["removed_at"] = ts
                    ep["censored"] = False
                    finished.append(ep)
                prev[lid] = asserted
        for key in [key for key in open_ep if key.startswith(f"{edition}|{title}|")]:
            finished.append(open_ep.pop(key))
    return finished


def _false_episodes() -> list[dict]:
    payload = json.loads(FALSE_SCAN.read_text())
    rows = []
    for line_id, block in payload["by_line"].items():
        for ep in block["episodes"]:
            rows.append(
                {
                    "line_id": line_id,
                    "edition": ep["edition"],
                    "page": ep["article"],
                    "inserted_at": ep["inserted_at"],
                    "removed_at": ep["removed_at"],
                    "censored": ep["removed_at"] is None,
                    "seconds": duration_seconds(ep["inserted_at"], ep["removed_at"]),
                    "group": "false",
                    "valence": ep.get("valence"),
                }
            )
    return rows


def _figure(unchanged_false, baseline_median, stated_false, unchanged_true, stated_true, false_middle=None, true_middle=None) -> None:
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    left, right = axes
    if unchanged_true:
        left.scatter(unchanged_true, [1.15] * len(unchanged_true), s=36, color="#5E5850", zorder=2, label=f"True draft (n={len(unchanged_true)})")
    if unchanged_false:
        left.scatter(unchanged_false, [1] * len(unchanged_false), s=50, color="#8E3B2E", zorder=3, label="False")
    if false_middle:
        left.axvline(false_middle, color="#8E3B2E", linestyle="--", label=f"False middle, n={len(unchanged_false)}")
    if true_middle:
        left.axvline(true_middle, color="#5E5850", linestyle="--", label=f"True middle, n={len(unchanged_true)}")
    if baseline_median:
        left.axvline(baseline_median, color="#1B3A5F", label="Same-day, not called true")
    left.set_xscale("log")
    left.set_yticks([])
    left.set_xlabel("Seconds the sentence stayed unchanged")
    left.set_title("Same clock")
    left.legend(frameon=False, fontsize=8)
    if stated_true:
        right.scatter(stated_true, [1.15] * len(stated_true), s=36, color="#5E5850", label=f"True draft (n={len(stated_true)})")
    if stated_false:
        right.scatter(stated_false, [1] * len(stated_false), s=50, color="#8E3B2E", label="False, stated as fact")
    right.set_xscale("log")
    right.set_yticks([])
    right.set_xlabel("Seconds stated as fact. Secondary. No baseline.")
    right.set_title("Different clock")
    right.legend(frameon=False, fontsize=8)
    fig.suptitle("Two statements. Three of the four clocks are one sentence. Not a test.")
    fig.tight_layout()
    fig.savefig(FIGURE, dpi=140)
    plt.close(fig)


def main() -> None:
    if not SENTENCES.exists():
        raise SystemExit("Run python -m src.runs.sentence_longevity first.")
    false_rows = _false_episodes()
    true_file = json.loads(TRUE_CLAIMS.read_text())
    statements = []
    for row in true_file["claims"]:
        if not row.get("in_comparison"):
            continue
        statements.append(
            {
                "line_id": row["claim_id"],
                "patterns": row["patterns"],
                "event_type": row["event_type"],
                "group": "true",
            }
        )
    contested_path = CLAIMS_DIR / "contested_claims_2026-11-06.json"
    contested_file = json.loads(contested_path.read_text()) if contested_path.exists() else {"claims": []}
    for row in contested_file.get("claims") or []:
        if not row.get("in_comparison"):
            continue
        statements.append(
            {
                "line_id": row["claim_id"],
                "patterns": row["patterns"],
                "event_type": row["event_type"],
                "group": "contested",
            }
        )
    for edition, title in (("en", "2025 India–Pakistan conflict"), ("en", "2025 Pahalgam attack")):
        last = ""
        for rev in iter_revisions(page_path(edition, title)):
            if rev.get("content"):
                last = rev["content"]
        for row in true_file["claims"]:
            if row.get("in_comparison") and too_broad(row["patterns"], last):
                row["in_comparison"] = False
                row["note"] = "Search words match more than 3 sentences; too broad to time one sentence."
    TRUE_CLAIMS.write_text(json.dumps(true_file, indent=2, ensure_ascii=False) + "\n")
    still_in = {
        item["claim_id"]
        for item in true_file["claims"]
        if item.get("in_comparison")
    }
    statements = [
        row for row in statements
        if row.get("group") == "contested" or row["line_id"] in still_in
    ]
    print(f"scanning {len(statements)} true claims", flush=True)
    true_eps = _track(statements)
    stated_true = [
        duration_seconds(ep["inserted_at"], ep["removed_at"])
        for ep in true_eps if ep.get("removed_at")
    ]
    stated_false = [row["seconds"] for row in false_rows if row.get("seconds") is not None]
    false_summary = counts_or_median(stated_false, verified=True)
    true_summary = counts_or_median(stated_true, verified=False)

    sentences = json.loads(SENTENCES.read_text())
    baseline_pool = []
    for ep in sentences["episodes"]:
        if ep.get("censored") or ep.get("removed_at") is None:
            continue
        seconds = duration_seconds(ep["inserted_at"], ep["removed_at"])
        if seconds is None:
            continue
        ep = dict(ep)
        ep["seconds"] = seconds
        baseline_pool.append(ep)

    pattern_map = {item["line_id"]: item["patterns"] for item in _FALSE_STATEMENTS}
    claim_patterns = {row["claim_id"]: row["patterns"] for row in true_file["claims"]}
    for row in contested_file.get("claims") or []:
        claim_patterns[row["claim_id"]] = row["patterns"]
    lifetimes = sentences["episodes"]
    def texts_at(edition: str, title: str, stamps: set[str]) -> dict[str, str]:
        found: dict[str, str] = {}
        current = ""
        for rev in iter_revisions(page_path(edition, title)):
            if rev.get("content"):
                current = rev["content"]
            ts = rev.get("timestamp") or ""
            if ts in stamps:
                found[ts] = current
            if len(found) == len(stamps):
                break
        return found

    def page_revisions(edition: str, title: str) -> list[dict]:
        return [
            {"timestamp": rev.get("timestamp"), "revid": rev.get("revid"), "sha1": rev.get("sha1")}
            for rev in iter_revisions(page_path(edition, title))
        ]

    def page_tags(edition: str, title: str) -> dict:
        path = ROOT / "data/raw" / f"tags__{edition}__{title}.json"
        if not path.exists():
            return {}
        return json.loads(path.read_text())

    revision_cache: dict[tuple[str, str], list[dict]] = {}
    tag_cache: dict[tuple[str, str], dict] = {}
    wanted: dict[tuple[str, str], set[str]] = {}
    for row in list(false_rows) + list(true_eps):
        wanted.setdefault((row["edition"], row["page"]), set()).add(row["inserted_at"])
    text_at_page = {key: texts_at(*key, stamps) for key, stamps in wanted.items()}
    unchanged_false = []
    for row in false_rows:
        text = text_at_page.get((row["edition"], row["page"]), {}).get(row["inserted_at"], "")
        sentence = holding_sentence(text, pattern_map.get(row["line_id"], []))
        row["holding_sentence"] = sentence
        row["unchanged_seconds"] = unchanged_seconds(sentence, row["page"], row["inserted_at"], lifetimes) if sentence else None
        if row["unchanged_seconds"] is not None:
            unchanged_false.append(row["unchanged_seconds"])
        key = (row["edition"], row["page"])
        revision_cache.setdefault(key, page_revisions(*key))
        tag_cache.setdefault(key, page_tags(*key))
        row["removal_kind"] = removal_kind(row.get("removed_at"), revision_cache[key], tag_cache[key])
    for ep in true_eps:
        text = text_at_page.get((ep["edition"], ep["page"]), {}).get(ep["inserted_at"], "")
        sentence = holding_sentence(text, claim_patterns.get(ep["line_id"], []))
        ep["holding_sentence"] = sentence
        ep["unchanged_seconds"] = unchanged_seconds(sentence, ep["page"], ep["inserted_at"], lifetimes) if sentence else None
        key = (ep["edition"], ep["page"])
        revision_cache.setdefault(key, page_revisions(*key))
        tag_cache.setdefault(key, page_tags(*key))
        ep["removal_kind"] = removal_kind(ep.get("removed_at"), revision_cache[key], tag_cache[key])

    wide = set(claims_wider_than(true_eps))
    if wide:
        for row in true_file["claims"]:
            if row["claim_id"] in wide:
                row["in_comparison"] = False
                row["note"] = "Search words match more than 3 sentences across the history; too broad to time one sentence."
        TRUE_CLAIMS.write_text(json.dumps(true_file, indent=2, ensure_ascii=False) + "\n")
        for row in contested_file.get("claims") or []:
            if row["claim_id"] in wide:
                row["in_comparison"] = False
                row["note"] = "Search words match more than 3 sentences across the history; too broad to time one sentence."
        if contested_path.exists():
            contested_path.write_text(json.dumps(contested_file, indent=2, ensure_ascii=False) + "\n")
        true_eps = [ep for ep in true_eps if ep["line_id"] not in wide]
    background = [ep for ep in true_eps if ep.get("group") != "contested"]
    contested_eps = [ep for ep in true_eps if ep.get("group") == "contested"]
    stated_true = [
        duration_seconds(ep["inserted_at"], ep["removed_at"])
        for ep in background if ep.get("removed_at")
    ]
    true_summary = counts_or_median(stated_true, verified=False)
    true_eps = background

    matched_seconds: list[float] = []
    for row in false_rows:
        needles = [term for group in pattern_map.get(row["line_id"], []) for term in group]
        matched = matched_baseline(baseline_pool, row["inserted_at"], row["page"], needles)
        matched_seconds.extend(ep["seconds"] for ep in matched)
    baseline_summary = counts_or_median(matched_seconds, verified=False) if matched_seconds else {
        "n": 0, "status": "counts_only", "median_seconds": None, "n_removed": 0
    }
    type_of = {item["line_id"]: item["event_type"] for item in json.loads((ROOT / "data/derived/claims/event_types_2026-11-05.json").read_text())["assignments"]}
    by_type = removal_by_type(false_rows, true_eps, type_of)
    true_unique = dedupe_by_sentence(true_eps)
    true_unchanged_seconds = [row["unchanged_seconds"] for row in true_unique]
    contested_unique = dedupe_by_sentence(contested_eps)
    contested_seconds = [row["unchanged_seconds"] for row in contested_unique]
    contested_ids = {row["claim_id"] for row in contested_file.get("claims") or []}
    if contested_seconds:
        contested_note = "Contested draft, unsigned. These quotes were fetched and the sentences were timed."
    elif wide & contested_ids:
        contested_note = "Contested quotes were fetched. The page mentions them too often to time one sentence."
    elif contested_file.get("claims"):
        contested_note = "Contested quotes were fetched. The quote-specific words were not stated as one sentence on these pages, so they are not timed."
    else:
        contested_note = "No contested-but-confirmed claim has been added yet."
    verdict = {
        "h2d": "inconclusive",
        "reason": (
            f"The false group has {false_summary['n']} episodes on the stated-as-fact clock "
            f"and {len(unchanged_false)} on the unchanged clock. A median test needs 10. This is a count."
        ),
        "confound": "The true claims are background facts. Contested facts later confirmed are a separate group, and only when two quotes were fetched.",
    }
    payload = {
        "what_this_is": (
            "The headline clock is how long the sentence stayed unchanged. "
            "Stated-as-fact is secondary and has no baseline. True episodes are an unsigned draft. "
            "user_verified is false."
        ),
        "user_verified": False,
        "false_stated_as_fact": false_summary,
        "false_unchanged_seconds": unchanged_false,
        "descriptive_false_middle_seconds": descriptive_middle(unchanged_false),
        "descriptive_true_middle_seconds": descriptive_middle(true_unchanged_seconds),
        "false": false_summary,
        "false_episodes": false_rows,
        "true": true_summary,
        "true_unchanged_seconds": true_unchanged_seconds,
        "true_unchanged": counts_or_median(true_unchanged_seconds, verified=False),
        "true_unchanged_timed_of": {
            "timed": len(true_unchanged_seconds),
            "stated_removed": true_summary["n"],
            "tracked": len(true_eps),
        },
        "contested_unchanged_seconds": contested_seconds,
        "contested_unchanged": counts_or_median(contested_seconds, verified=False) if contested_seconds else {
            "n": 0, "status": "counts_only", "median_seconds": None, "n_removed": 0,
        },
        "contested_note": contested_note,
        "dropped_as_too_wide": sorted(wide),
        "true_episodes": [
            {key: ep.get(key) for key in ("line_id", "edition", "page", "inserted_at", "removed_at", "censored", "event_type", "holding_sentence", "unchanged_seconds", "removal_kind")}
            for ep in true_eps
        ],
        "true_by_claim": dict(Counter(ep["line_id"] for ep in true_eps)),
        "baseline_unchanged": baseline_summary,
        "baseline": baseline_summary,
        "by_event_type": by_type,
        "verdict": verdict,
        "figure": str(FIGURE.relative_to(ROOT)),
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    _figure(
        unchanged_false,
        baseline_summary.get("median_seconds"),
        stated_false,
        true_unchanged_seconds,
        stated_true,
        descriptive_middle(unchanged_false),
        descriptive_middle(true_unchanged_seconds),
    )
    print(json.dumps({"false": false_summary, "true": true_summary, "baseline_n": baseline_summary["n"], "verdict": verdict["h2d"]}, indent=2))


if __name__ == "__main__":
    main()
