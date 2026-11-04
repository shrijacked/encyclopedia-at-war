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
    duration_seconds,
    matched_baseline,
    median_diff_interval,
    percentile_rank,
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
                        "group": "true",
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


def _figure(false_rows: list[dict], true_summary: dict, baseline_median: float | None) -> None:
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    seconds = [row["seconds"] for row in false_rows if row.get("seconds")]
    if seconds:
        ax.scatter(
            seconds,
            [1] * len(seconds),
            s=60,
            color="#8E3B2E",
            zorder=3,
            label=f"False, stated as fact (n={len(seconds)})",
        )
    if baseline_median:
        ax.axvline(baseline_median, color="#1B3A5F", linewidth=2, label="Baseline median, not a test")
    if true_summary.get("median_seconds"):
        ax.axvline(
            true_summary["median_seconds"],
            color="#5E5850",
            linewidth=2,
            linestyle="--",
            label="True-claim median, not a test against the false group",
        )
    ax.set_xscale("log")
    ax.set_yticks([])
    ax.set_xlabel("Seconds the sentence stayed stated as fact")
    ax.set_title("False episodes against other sentences. Counts only: the false group is under 10.")
    ax.legend(frameon=False, loc="upper right")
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
            }
        )
    print(f"scanning {len(statements)} true claims", flush=True)
    true_eps = _track(statements)
    true_durations = []
    true_events = []
    for ep in true_eps:
        end = ep["removed_at"] or "2026-09-01T00:00:00Z"
        true_durations.append(duration_seconds(ep["inserted_at"], end) or 0)
        true_events.append(ep["removed_at"] is not None)
    true_summary = counts_or_median(true_durations, true_events)
    true_observed = [
        duration_seconds(ep["inserted_at"], ep["removed_at"])
        for ep in true_eps
        if ep["removed_at"]
    ]
    false_seconds = [row["seconds"] for row in false_rows if row.get("seconds") is not None]
    false_summary = counts_or_median(false_seconds)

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

    placements = []
    matched_seconds: list[float] = []
    for row in false_rows:
        # The signed scan does not store the pattern. Match on the page and the day.
        pattern_map = {item["line_id"]: item["patterns"] for item in _FALSE_STATEMENTS}
        needles = [term for group in pattern_map.get(row["line_id"], []) for term in group]
        matched = matched_baseline(baseline_pool, row["inserted_at"], row["page"], needles)
        sample = [ep["seconds"] for ep in matched]
        matched_seconds.extend(sample)
        placements.append(
            {
                "line_id": row["line_id"],
                "seconds": row["seconds"],
                "n_baseline": len(sample),
                "percentile": percentile_rank(row["seconds"], sample) if row.get("seconds") is not None else None,
            }
        )
    baseline_summary = counts_or_median(matched_seconds) if matched_seconds else {
        "n": 0, "status": "counts_only", "median_seconds": None, "n_removed": 0
    }
    verdict = {
        "h2d": "inconclusive",
        "reason": (
            "The false group has "
            f"{false_summary['n']} removed episodes and the true group has "
            f"{true_summary['n']}. A median test needs 10 in each. This is a count."
        ),
    }
    if false_summary["status"] == "tested" and true_summary["status"] == "tested":
        interval = median_diff_interval(false_seconds, true_observed)
        verdict = {"h2d": "tested", "interval_false_minus_true": interval}
    payload = {
        "what_this_is": (
            "False episodes are the signed 23 October scan. True episodes are an "
            "unsigned draft. The baseline is other sentences, not verified truth. "
            "user_verified is false."
        ),
        "user_verified": False,
        "false": false_summary,
        "false_episodes": false_rows,
        "true": true_summary,
        "true_episodes": [
            {key: ep[key] for key in ("line_id", "edition", "page", "inserted_at", "removed_at", "censored", "event_type")}
            for ep in true_eps
        ],
        "true_by_claim": dict(Counter(ep["line_id"] for ep in true_eps)),
        "baseline": baseline_summary,
        "false_percentiles": placements,
        "verdict": verdict,
        "figure": str(FIGURE.relative_to(ROOT)),
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    _figure(false_rows, true_summary, baseline_summary.get("median_seconds"))
    print(json.dumps({"false": false_summary, "true": true_summary, "baseline_n": baseline_summary["n"], "verdict": verdict["h2d"]}, indent=2))


if __name__ == "__main__":
    main()
