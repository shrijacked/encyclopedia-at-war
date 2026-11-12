"""References added during the war, by edition and event type.

Hindi is paired with India and Urdu with Pakistan. English is counted and is
not a same-country claim. A cell is published only when the unknown share is
under 20% and at least 20 references are labelled. user_verified is false.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.citations import domains_with_offsets, label_country
from src.config import CLAIMS_DIR, EVENT_END_TS, EVENT_START_TS, FOCUS_PAGES
from src.runs.assertion_scan import STATEMENTS
from src.runs.sentence_longevity import page_path
from src.sections import event_type_for_heading, heading_at
from src.sentences import iter_revisions
from src.week7 import cell_is_published, side_relation
from src.match import assertion_code, pattern_groups

OUT = CLAIMS_DIR / "sourcing_by_type_2026-11-05.json"
DRAFT = CLAIMS_DIR / "domain_country_draft_2026-11-05.json"
FIGURE = ROOT / "figures" / "tales" / "sourcing_by_event_type.png"
OWN_FIGURE = ROOT / "figures" / "tales" / "sourcing_own_other.png"
EVENT_ORDER = ["pahalgam", "strikes", "air_war", "leaders", "ceasefire", "unassigned"]


def _claim_states(text: str, rows: list[dict]) -> dict:
    lowered = text.lower()
    blob = None
    out = {}
    for row in rows:
        groups = pattern_groups(row["patterns"])
        if not any(all(term.lower() in lowered for term in group) for group in groups):
            out[row["line_id"]] = "absent"
            continue
        if blob is None:
            from src.match import _normalize

            blob = _normalize(text)
        out[row["line_id"]] = assertion_code(text, row["patterns"], normalized=blob) or "absent"
    return out


def source_pages() -> list[tuple[str, str]]:
    """English focus pages, plus every Hindi and Urdu dump already stored.

    Other English pages are not added. A dump that is already in the focus
    list is not counted twice.
    """
    from src.config import RAW

    pages = list(FOCUS_PAGES)
    seen = set(pages)
    for path in sorted(RAW.glob("*.json")):
        name = path.name
        if name.startswith(("tags__", "talk", "protection__", "user")):
            continue
        edition = name.split("__", 1)[0]
        if edition not in {"hi", "ur"}:
            continue
        title = name.split("__", 1)[1][: -len(".json")]
        key = (edition, title)
        if key in seen:
            continue
        seen.add(key)
        pages.append(key)
    return pages


def _count_pages(labels: dict, false_rows: list, true_cmp: list) -> tuple:
    added: dict[tuple, Counter] = defaultdict(Counter)
    unknown_domains: set[str] = set()
    claim_report = []
    for edition, title in source_pages():
        print(f"sources {edition} {title}", flush=True)
        seen: set[str] = set()
        last = ""
        first_stamp = None
        for rev in iter_revisions(page_path(edition, title)):
            ts = rev.get("timestamp") or ""
            text = rev.get("content")
            if not text:
                continue
            last = text
            if first_stamp is None:
                first_stamp = ts
            imported = edition != "en" and ts == first_stamp and EVENT_START_TS <= ts <= EVENT_END_TS
            if imported or not (EVENT_START_TS <= ts <= EVENT_END_TS):
                for domain, _offset in domains_with_offsets(text):
                    seen.add(domain)
                continue
            for domain, offset in domains_with_offsets(text):
                if domain in seen:
                    continue
                seen.add(domain)
                country = label_country(domain, extra=labels)
                if country == "UNK":
                    unknown_domains.add(domain)
                relation = side_relation(edition, country)
                event = event_type_for_heading(heading_at(text, offset)["title"], edition)
                event_id = event["event_type"] or "unassigned"
                added[(edition, event_id)][relation] += 1
                added[(edition, event_id)]["country_" + country] += 1
        if last:
            claim_report.append({
                "edition": edition,
                "page": title,
                "false_statements": _claim_states(last, false_rows),
                "true_claims": _claim_states(last, true_cmp),
            })
    return added, unknown_domains, claim_report


def _cells_from(added: dict) -> list[dict]:
    cells = []
    for (edition, event_id), counts in sorted(added.items()):
        labeled = counts["own"] + counts["other"] + counts["international"]
        if edition == "en":
            labeled = counts["country_IN"] + counts["country_PK"] + counts["country_INTL"]
        unknown = counts["unknown"] if edition != "en" else counts["country_UNK"]
        cells.append({
            "edition": edition,
            "event_type": event_id,
            "counts": dict(counts),
            "published": cell_is_published(labeled, unknown),
        })
    return cells


def main() -> None:
    true_rows = json.loads((CLAIMS_DIR / "true_claims_2026-11-05.json").read_text())
    # False statements use the signed pattern list. True claims use the draft.
    false_rows = [
        {"line_id": row["line_id"], "patterns": row["patterns"], "event_type": None}
        for row in STATEMENTS
    ]
    types = {
        row["line_id"]: row["event_type"]
        for row in json.loads((CLAIMS_DIR / "event_types_2026-11-05.json").read_text())["assignments"]
    }
    for row in false_rows:
        row["event_type"] = types.get(row["line_id"])
    true_cmp = [
        {"line_id": row["claim_id"], "patterns": row["patterns"], "event_type": row["event_type"]}
        for row in true_rows["claims"]
        if row.get("in_comparison")
    ]
    labels: dict[str, str] = {}
    added, unknown_domains, claim_report = _count_pages({}, false_rows, true_cmp)
    draft_rows = [{
        "domain": "dawn.com",
        "status": "no_entity",
        "note": "SPARQL exact-website lookup returned no item on 5 November 2026, so the sweep was not run and the function was removed.",
    }]
    DRAFT.write_text(
        json.dumps(
            {
                "what_this_is": "Wikidata official-website labels. user_verified is false. A timeout is not a country.",
                "user_verified": False,
                "rows": draft_rows,
            },
            indent=2,
        )
        + "\n"
    )
    if labels:
        print("recount with wikidata labels", flush=True)
        added, unknown_domains, claim_report = _count_pages(labels, false_rows, true_cmp)
    cells = _cells_from(added)
    published_any = any(cell["published"] for cell in cells)
    payload = {
        "what_this_is": (
            "References added between 22 April and 30 June, by the section they "
            "were added in. Hindi pairs with India and Urdu with Pakistan. "
            "English is not a same-country claim. user_verified is false."
        ),
        "user_verified": False,
        "published_any_cell": published_any,
        "cells": cells,
        "claim_state_on_last_text": claim_report,
        "wikidata_labels_used": labels,
        "note": "A cell with published false is a count. It is not a nationality table.",
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    _figure(cells)
    _own_other_figure(cells)
    print(json.dumps({"cells": len(cells), "published_any": published_any, "unknown_domains": len(unknown_domains)}, indent=2))


def cell_gate_rows(cells: list[dict]) -> list[dict]:
    """Labelled and unknown counts only. No country split, so a chart cannot show one."""
    rows = []
    for cell in cells:
        if cell.get("edition") not in {"hi", "ur"}:
            continue
        counts = cell.get("counts") or {}
        labelled = counts.get("own", 0) + counts.get("other", 0) + counts.get("international", 0)
        unknown = counts.get("unknown", 0)
        total = labelled + unknown
        rows.append({
            "edition": cell["edition"],
            "event_type": cell["event_type"],
            "n_labelled": labelled,
            "n_unknown": unknown,
            "unknown_share": (unknown / total) if total else None,
            "published": cell.get("published"),
        })
    return rows


def own_other_rows(cells: list[dict]) -> list[dict]:
    """Own, other, international, and unknown. English is left out."""
    rows = []
    for cell in cells:
        if cell.get("edition") not in {"hi", "ur"}:
            continue
        counts = cell.get("counts") or {}
        rows.append({
            "edition": cell["edition"],
            "event_type": cell["event_type"],
            "own": counts.get("own", 0),
            "other": counts.get("other", 0),
            "international": counts.get("international", 0),
            "unknown": counts.get("unknown", 0),
            "published": bool(cell.get("published")),
        })
    return rows


def _own_other_figure(cells: list[dict]) -> None:
    """Unsigned same-country and cross-country counts. Not a nationality finding."""
    OWN_FIGURE.parent.mkdir(parents=True, exist_ok=True)
    rows = own_other_rows(cells)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
    series = (
        ("own", "#1B3A5F", -0.3),
        ("other", "#8E3B2E", -0.1),
        ("international", "#2F6F4E", 0.1),
        ("unknown", "#5E5850", 0.3),
    )
    for ax, edition, panel in zip(axes, ("hi", "ur"), ("Hindi", "Urdu")):
        labels = []
        buckets = {name: [] for name, _color, _shift in series}
        for event_id in [item for item in EVENT_ORDER if item != "unassigned"]:
            row = next((item for item in rows if item["edition"] == edition and item["event_type"] == event_id), None)
            mark = "*" if row and row["published"] else ""
            labels.append(f"{event_id}{mark}")
            for name, _color, _shift in series:
                buckets[name].append((row or {}).get(name) or 0)
        positions = list(range(len(labels)))
        for name, color, shift in series:
            ax.bar([p + shift for p in positions], buckets[name], width=0.18, color=color, label=name)
        for index, height in enumerate(buckets["other"]):
            if height == 0 and labels[index].endswith("*"):
                ax.text(index - 0.1, 0.45, "0", ha="center", va="bottom", fontsize=8, color="#8E3B2E")
        ax.set_xticks(positions)
        ax.set_xticklabels(labels, rotation=30, ha="right")
        ax.set_title(panel)
        ax.legend(frameon=False, fontsize=8)
    fig.suptitle("Unsigned labels. Not a nationality finding. The lead is not plotted. A star meets the rule.")
    fig.tight_layout()
    fig.savefig(OWN_FIGURE, dpi=140)
    plt.close(fig)


def _figure(cells: list[dict]) -> None:
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    rows = cell_gate_rows(cells)
    met = sum(1 for row in rows if row["published"])
    title = (
        f"Cited websites first added during the war. {met} cells meet the publication rule."
        if met else
        "Cited websites first added during the war. No cell meets the publication rule."
    )
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
    for ax, edition, panel in zip(axes, ("hi", "ur"), ("Hindi", "Urdu")):
        labels, labelled, unknown = [], [], []
        for event_id in EVENT_ORDER:
            row = next((item for item in rows if item["edition"] == edition and item["event_type"] == event_id), None)
            labels.append(event_id)
            labelled.append((row or {}).get("n_labelled") or 0)
            unknown.append((row or {}).get("n_unknown") or 0)
        positions = list(range(len(labels)))
        ax.bar([p - 0.18 for p in positions], labelled, width=0.35, color="#1B3A5F", label="Labelled")
        ax.bar([p + 0.18 for p in positions], unknown, width=0.35, color="#5E5850", label="Unknown")
        for pos, lab, unk in zip(positions, labelled, unknown):
            total = lab + unk
            if total:
                ax.text(pos, max(lab, unk), f"{unk / total:.0%}", ha="center", va="bottom", fontsize=8)
        ax.set_xlabel("The publication rule is an unknown share under 20%.")
        ax.set_xticks(positions)
        ax.set_xticklabels(labels, rotation=30, ha="right")
        ax.set_title(panel)
        ax.legend(frameon=False)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(FIGURE, dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
