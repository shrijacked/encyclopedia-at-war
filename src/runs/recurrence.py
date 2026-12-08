"""Compare at most five claims across the English conflict history.

One pass. Embeddings are computed only when a local model is already importable.
A missing model is recorded. Scores are not invented.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.recurrence import (
    build_payload,
    patterns_for,
    scan_claims,
    select_claims,
    similar_pairs,
)
from src.runs.assertion_scan import STATEMENTS
from src.runs.sentence_longevity import page_path
from src.sentences import iter_revisions

LONGEVITY = ROOT / "data/derived/claims/longevity_2026-11-05.json"
TRUE_CLAIMS = ROOT / "data/derived/claims/true_claims_2026-11-05.json"
OUT = ROOT / "data/derived/claims/recurrence_2026-11-30.json"
FIGURE = ROOT / "figures/tales/recurrence.png"


def _cosine_map(versions: list[dict]) -> tuple[dict[tuple[int, int], float], str]:
    try:
        from sentence_transformers import SentenceTransformer
    except Exception:
        return {}, "not_computed"
    try:
        model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    except Exception:
        return {}, "not_computed"
    if len(versions) < 2:
        return {}, "computed"
    import numpy as np

    vectors = model.encode([row["sentence"] for row in versions], show_progress_bar=False)
    cosines = {}
    for left in range(len(versions)):
        for right in range(left + 1, len(versions)):
            a = np.asarray(vectors[left], dtype=float)
            b = np.asarray(vectors[right], dtype=float)
            denom = float(np.linalg.norm(a) * np.linalg.norm(b))
            if denom == 0:
                continue
            cosines[(left, right)] = float(np.dot(a, b) / denom)
    return cosines, "computed"


def _attach(scanned: list[dict], embeddings: str) -> list[dict]:
    claims = []
    for row in scanned:
        cosines, status = ({}, embeddings)
        if embeddings != "not_computed":
            cosines, status = _cosine_map(row["versions"])
        pairs = similar_pairs(row["versions"], cosines)
        claims.append(
            {
                "line_id": row["line_id"],
                "kind": row["kind"],
                "matched_revisions": row["matched_revisions"],
                "n_versions": len(row["versions"]),
                "versions": row["versions"],
                "same_string_returns": row["same_string_returns"],
                "similar_pairs": pairs,
                "embeddings": status,
            }
        )
    return claims


def draw(claims: list[dict], path: Path = FIGURE) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(12.2, 4.4))
    for index, claim in enumerate(claims):
        stamps = [row.get("first_timestamp") or "" for row in claim.get("versions") or []]
        if not stamps:
            ax.scatter([0], [index], color="#8E3B2E")
            ax.text(0.1, index, f"{claim['line_id']}: no version", va="center", fontsize=8)
            continue
        xs = list(range(len(stamps)))
        ax.scatter(xs, [index] * len(xs), color="#1B3A5F")
        ax.plot(xs, [index] * len(xs), color="#1B3A5F", linewidth=1)
        ax.text(xs[-1] + 0.15, index, f"{claim['line_id']} ({len(stamps)} wordings)", va="center", fontsize=8)
    ax.set_yticks([])
    ax.set_xlabel("Distinct wordings, in the order they first appear")
    ax.set_title("Claim wordings across edits. One point is one wording. Not a travel measure.")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    longevity = json.loads(LONGEVITY.read_text(encoding="utf-8"))
    true_file = json.loads(TRUE_CLAIMS.read_text(encoding="utf-8"))
    true_claims = true_file.get("claims") or []
    selected = select_claims(longevity)
    specs = []
    for claim in selected:
        specs.append(
            {
                "line_id": claim["line_id"],
                "kind": claim["kind"],
                "patterns": patterns_for(claim["line_id"], STATEMENTS, true_claims),
            }
        )
    path = page_path("en", "2025 India–Pakistan conflict")
    if not path.exists():
        claims = [
            {
                "line_id": claim["line_id"],
                "kind": claim["kind"],
                "missing_raw": True,
                "matched_revisions": 0,
                "n_versions": 0,
                "versions": [],
                "same_string_returns": [],
                "similar_pairs": [],
                "embeddings": "not_computed",
            }
            for claim in selected
        ]
        embeddings = "not_computed"
    else:
        def _logged():
            seen = 0
            for revision in iter_revisions(path):
                seen += 1
                if seen % 500 == 0:
                    print(f"revisions {seen}", flush=True)
                yield revision

        scanned = scan_claims(_logged(), specs)
        embeddings = "not_computed"
        try:
            import sentence_transformers  # noqa: F401

            embeddings = "available"
        except Exception:
            embeddings = "not_computed"
        claims = _attach(scanned, embeddings)
        embeddings = "not_computed" if all(row["embeddings"] == "not_computed" for row in claims) else "computed"
    payload = build_payload(longevity, claims, embeddings)
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    draw(payload["claims"])
    print(
        json.dumps(
            {
                "n_claims": payload["n_claims"],
                "embeddings": payload["embeddings"],
                "versions": [row["n_versions"] for row in payload["claims"]],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
