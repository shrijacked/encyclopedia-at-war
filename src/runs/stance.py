"""Cue stance, separate sentiment, and an exploratory emotion count."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import FOCUS_PAGES
from src.stance import (
    STANCE_LABELS,
    classify_stance,
    emotion_report,
    hypothesis_block,
    label_shares,
    sentiment_window,
    total_variation,
)

WINDOWS = ROOT / "data/derived/text/windows_2026-11-30.json"
OUT = ROOT / "data/derived/topics/stance_2026-11-30.json"
EMOTION = ROOT / "data/derived/topics/emotion_2026-11-30.json"
FIGURE = ROOT / "figures/tales/stance.png"
EMOTION_FIGURE = ROOT / "figures/tales/emotion.png"

FAMILIES = {
    "war": {FOCUS_PAGES[0][1], FOCUS_PAGES[2][1], FOCUS_PAGES[4][1]},
    "pahalgam": {FOCUS_PAGES[1][1], FOCUS_PAGES[3][1], FOCUS_PAGES[5][1]},
}


def _family(title: str) -> str | None:
    for name, titles in FAMILIES.items():
        if title in titles:
            return name
    return None


def analyze(windows: dict) -> tuple[dict, dict]:
    coded = []
    for page in windows["pages"]:
        if page.get("missing"):
            continue
        for row in page.get("windows") or []:
            tone = sentiment_window(row.get("previous") or "", row.get("target") or "", row.get("next") or "")
            coded.append(
                {
                    "edition": page["edition"],
                    "title": page["title"],
                    "family": _family(page["title"]),
                    "index": row["index"],
                    "stance": classify_stance(row.get("previous") or "", row.get("target") or "", row.get("next") or ""),
                    "sentiment": tone["sentiment"],
                    "neighbor_sentiment": tone["neighbor_sentiment"],
                }
            )
    by_edition = {}
    for edition in ("en", "hi", "ur"):
        labels = [row["stance"] for row in coded if row["edition"] == edition]
        sentiments = Counter(row["sentiment"] for row in coded if row["edition"] == edition)
        by_edition[edition] = {
            "n": len(labels),
            "stance_shares": label_shares(labels),
            "stance_counts": {label: sum(1 for item in labels if item == label) for label in STANCE_LABELS},
            "sentiment_counts": {
                "positive": sentiments["positive"],
                "negative": sentiments["negative"],
                "mixed": sentiments["mixed"],
                "none": sentiments["none"],
            },
        }
    distances = {}
    for family in ("war", "pahalgam"):
        shares = {}
        for edition in ("en", "hi", "ur"):
            labels = [row["stance"] for row in coded if row["edition"] == edition and row["family"] == family]
            shares[edition] = label_shares(labels)
        distances[family] = {
            "en_hi": total_variation(shares["en"], shares["hi"]),
            "en_ur": total_variation(shares["en"], shares["ur"]),
            "hi_ur": total_variation(shares["hi"], shares["ur"]),
            "n": {
                edition: sum(1 for row in coded if row["edition"] == edition and row["family"] == family)
                for edition in ("en", "hi", "ur")
            },
        }
    hypothesis = hypothesis_block(False)
    report = {
        "what_this_is": (
            "Cue codes for stance on the target sentence, with the previous and next sentence kept in the window. "
            "Sentiment is a separate count. The hypothesis is not tested. user_verified is false."
        ),
        "user_verified": False,
        "hypothesis": hypothesis["hypothesis"],
        "status": hypothesis["status"],
        "by_edition": by_edition,
        "distances": distances,
        "rows_stored": len(coded),
    }
    emotion_rows = [{"target": row.get("target") or ""} for page in windows["pages"] for row in page.get("windows") or []]
    return report, emotion_report(emotion_rows)


def draw(report: dict, path: Path = FIGURE) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = list(STANCE_LABELS)
    short = ["India account", "Pakistan account", "Attributed", "Not the conflict"]
    fig, ax = plt.subplots(figsize=(10.5, 4.6))
    width = 0.25
    colors = {"en": "#1B3A5F", "hi": "#8E3B2E", "ur": "#C4A574"}
    spots = list(range(len(labels)))
    for offset, edition in enumerate(("en", "hi", "ur")):
        shares = report["by_edition"][edition]["stance_shares"]
        heights = [shares[label] for label in labels]
        ax.bar([spot + (offset - 1) * width for spot in spots], heights, width, color=colors[edition], label=edition)
    ax.set_xticks(spots)
    ax.set_xticklabels(short)
    ax.set_ylabel("Share of sentences")
    ax.set_title("Unsigned stance cues. Not a test of the Urdu hypothesis.")
    ax.legend(frameon=False)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def draw_emotion(report: dict, path: Path = EMOTION_FIGURE) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    counts = report["counts"]
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    names = ["anger", "excitement", "low_mood", "none"]
    ax.bar(names, [counts[name] for name in names], color="#5E5850")
    ax.set_title("Exploratory emotion counts. Not a selected method.")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    if not WINDOWS.exists():
        raise SystemExit("Run text windows before stance.")
    windows = json.loads(WINDOWS.read_text(encoding="utf-8"))
    report, emotion = analyze(windows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    EMOTION.write_text(json.dumps(emotion, indent=2) + "\n", encoding="utf-8")
    draw(report)
    draw_emotion(emotion)
    print(json.dumps({"status": report["status"], "n": report["rows_stored"], "distances": report["distances"]}, indent=2))


if __name__ == "__main__":
    main()
