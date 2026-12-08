"""Per-language term bars and LDA. Labels use the manual read."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.textprep import content_tokens
from src.topics import best_k, grounded_label, overlap_flags, term_counts

WINDOWS = ROOT / "data/derived/text/windows_2026-11-30.json"
MANUAL = ROOT / "data/derived/topics/manual_themes_2026-11-30.json"
OUT = ROOT / "data/derived/topics/topics_2026-11-30.json"
FIGURE = ROOT / "figures/tales/term_bars.png"


def _manual_blob(pages: list[dict], edition: str) -> str:
    parts = []
    for page in pages:
        if page.get("edition") != edition:
            continue
        parts.extend(page.get("lead_quotes") or [])
        parts.extend(page.get("themes") or [])
    return " ".join(parts).lower()


def _sentences(payload: dict, edition: str) -> list[str]:
    sentences = []
    for page in payload["pages"]:
        if page.get("edition") != edition or page.get("missing"):
            continue
        sentences.extend(row["target"] for row in page.get("windows") or [])
    return sentences


def analyze(windows: dict, manual: dict) -> dict:
    editions = {}
    for edition in ("en", "hi", "ur"):
        sentences = _sentences(windows, edition)
        documents = []
        for sentence in sentences:
            tokens = content_tokens(sentence)
            if len(tokens) >= 5:
                documents.append(tokens)
        blob = _manual_blob(manual.get("pages") or [], edition)
        if len(documents) < 5:
            editions[edition] = {
                "n_sentences": len(sentences),
                "n_documents": len(documents),
                "status": "not_fit",
                "terms": term_counts(sentences),
                "chosen_k": None,
                "by_k": [],
                "topics": [],
                "n_overlap": 0,
            }
            continue
        fitted = best_k(documents)
        flags = overlap_flags(fitted.get("mixtures") or [])
        topics = []
        for words in fitted.get("topics") or []:
            topics.append({"top_words": words, "label": grounded_label(words, blob)})
        by_k = []
        for row in fitted["by_k"]:
            by_k.append(
                {
                    "k": row["k"],
                    "requested_k": row["requested_k"],
                    "npmi": row["npmi"],
                    "topics": row["topics"],
                }
            )
        editions[edition] = {
            "n_sentences": len(sentences),
            "n_documents": len(documents),
            "status": "fit",
            "terms": term_counts(sentences),
            "chosen_k": fitted["chosen_k"],
            "by_k": by_k,
            "topics": topics,
            "n_overlap": sum(1 for flag in flags if flag),
            "mixtures": fitted.get("mixtures") or [],
        }
    return {
        "what_this_is": (
            "Term counts and LDA fit separately for English, Hindi, and Urdu. "
            "A label is taken from the topic words when those words are in the manual read. "
            "Otherwise the label is unlabeled_candidate. user_verified is false."
        ),
        "user_verified": False,
        "editions": editions,
    }


def _font(edition: str):
    from matplotlib import font_manager

    paths = {
        "hi": "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "ur": "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    }
    path = paths.get(edition)
    if path and Path(path).exists():
        return font_manager.FontProperties(fname=path, size=8)
    return font_manager.FontProperties(size=8)


def draw(report: dict, path: Path = FIGURE) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(12.6, 5.2))
    for axis, edition, title in zip(axes, ("en", "hi", "ur"), ("English", "Hindi", "Urdu")):
        terms = list(reversed((report["editions"].get(edition) or {}).get("terms") or []))
        axis.barh([row["term"] for row in terms], [row["n"] for row in terms], color="#1B3A5F")
        axis.set_title(title)
        for label in axis.get_yticklabels():
            label.set_fontproperties(_font(edition))
    fig.suptitle("Top terms by language. Negation tokens are kept. Not pooled.")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    if not WINDOWS.exists() or not MANUAL.exists():
        raise SystemExit("Run text windows and manual themes before topics.")
    windows = json.loads(WINDOWS.read_text(encoding="utf-8"))
    manual = json.loads(MANUAL.read_text(encoding="utf-8"))
    report = analyze(windows, manual)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    draw(report)
    summary = {
        edition: {"k": row.get("chosen_k"), "status": row.get("status"), "topics": [topic["label"] for topic in row.get("topics") or []]}
        for edition, row in report["editions"].items()
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
