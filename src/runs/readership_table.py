"""Write the seven-topic readership table and figure from stored view counts."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.readership import load_report

CSV_PATH = ROOT / "data/derived/pilot/pilot_pageview_edit.csv"
ADDED_PATH = ROOT / "data/derived/pilot/views_added_2026-11-19.json"
OUT = ROOT / "data/derived/pilot/readership_2026-11-30.json"
FIGURE = ROOT / "figures/tales/readership.png"


def draw(report: dict, path: Path = FIGURE) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    topics = report["topics"]
    labels = []
    for topic in topics:
        thin = any(row["thin_count"] for row in topic["rows"])
        labels.append(topic["name"] + (" *" if thin else ""))
    editions = ("en", "hi", "ur")
    colors = {"en": "#1B3A5F", "hi": "#8E3B2E", "ur": "#C4A574"}
    names = {"en": "English", "hi": "Hindi", "ur": "Urdu"}
    fig, ax = plt.subplots(figsize=(12.4, 4.8))
    spots = list(range(len(labels)))
    width = 0.25
    for offset, edition in enumerate(editions):
        heights = []
        for topic in topics:
            found = {row["edition"]: row["views"] for row in topic["rows"]}
            heights.append(found.get(edition) or 0)
        ax.bar(
            [spot + (offset - 1) * width for spot in spots],
            [height if height > 0 else 1e-9 for height in heights],
            width,
            color=colors[edition],
            label=names[edition],
        )
    ax.set_yscale("log")
    ax.set_xticks(spots)
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.set_ylabel("Views, log scale")
    ax.set_title("Stored view counts. English is ahead on every topic. A star marks a thin edit count.")
    ax.legend(frameon=False)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    report = load_report(CSV_PATH, ADDED_PATH)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    draw(report)
    print(json.dumps({"topics": [topic["name"] for topic in report["topics"]], "camp_claim": report["camp_claim"]}, indent=2))


if __name__ == "__main__":
    main()
