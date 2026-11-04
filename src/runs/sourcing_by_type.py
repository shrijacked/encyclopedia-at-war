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
from src.config import CLAIMS_DIR, EVENT_END_TS, EVENT_START_TS, FOCUS_PAGES, REQUEST_SLEEP_S
from src.runs.assertion_scan import STATEMENTS
from src.runs.sentence_longevity import page_path
from src.sections import event_type_for_heading, heading_at
from src.sentences import iter_revisions
from src.week7 import cell_is_published, side_relation
from src.match import assertion_code, pattern_groups

OUT = CLAIMS_DIR / "sourcing_by_type_2026-11-05.json"
DRAFT = CLAIMS_DIR / "domain_country_draft_2026-11-05.json"
FIGURE = ROOT / "figures" / "tales" / "sourcing_by_event_type.png"
EVENT_ORDER = ["pahalgam", "strikes", "air_war", "leaders", "ceasefire", "unassigned"]


def _wikidata_country(domain: str) -> dict:
    """One action-API lookup. A failure leaves the domain unknown."""
    import requests

    from src.config import USER_AGENT

    try:
        found = requests.get(
            "https://www.wikidata.org/w/api.php",
            params={
                "action": "query",
                "list": "search",
                "srsearch": f"haswbstatement:P856={domain}",
                "format": "json",
                "srlimit": 1,
            },
            headers={"User-Agent": USER_AGENT},
            timeout=20,
        )
    except requests.RequestException as exc:
        return {"domain": domain, "status": "error", "detail": type(exc).__name__}
    if found.status_code != 200:
        return {"domain": domain, "status": found.status_code}
    hits = found.json().get("query", {}).get("search", [])
    if not hits:
        return {"domain": domain, "status": "no_entity"}
    qid = hits[0].get("title")
    try:
        entity = requests.get(
            "https://www.wikidata.org/w/api.php",
            params={
                "action": "wbgetentities",
                "ids": qid,
                "props": "claims",
                "format": "json",
            },
            headers={"User-Agent": USER_AGENT},
            timeout=20,
        )
    except requests.RequestException as exc:
        return {"domain": domain, "qid": qid, "status": "error", "detail": type(exc).__name__}
    if entity.status_code != 200:
        return {"domain": domain, "qid": qid, "status": entity.status_code}
    claims = entity.json().get("entities", {}).get(qid, {}).get("claims", {})
    websites = []
    for row in claims.get("P856", []):
        value = row.get("mainsnak", {}).get("datavalue", {}).get("value")
        if isinstance(value, str):
            websites.append(value.lower())
    if not any(domain in site for site in websites):
        return {"domain": domain, "qid": qid, "status": "website_mismatch"}
    country = None
    for row in claims.get("P17", []):
        country = row.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id")
        if country:
            break
    label = {"Q668": "IN", "Q843": "PK"}.get(country, "INTL" if country else None)
    return {
        "domain": domain,
        "qid": qid,
        "country_qid": country,
        "label": label,
        "status": "ok" if label else "no_country",
        "source": f"https://www.wikidata.org/wiki/{qid}",
    }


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
    added: dict[tuple, Counter] = defaultdict(Counter)
    unknown_domains: set[str] = set()
    claim_report = []
    for edition, title in FOCUS_PAGES:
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
            # A page created inside the window imports its first save. Those
            # domains are the English copy, not a later editorial choice.
            imported = edition != "en" and ts == first_stamp and EVENT_START_TS <= ts <= EVENT_END_TS
            if imported or not (EVENT_START_TS <= ts <= EVENT_END_TS):
                for domain, _offset in domains_with_offsets(text):
                    seen.add(domain)
                continue
            for domain, offset in domains_with_offsets(text):
                if domain in seen:
                    continue
                seen.add(domain)
                country = label_country(domain)
                if country == "UNK":
                    unknown_domains.add(domain)
                relation = side_relation(edition, country)
                event = event_type_for_heading(heading_at(text, offset)["title"], edition)
                event_id = event["event_type"] or "unassigned"
                added[(edition, event_id)][relation] += 1
                added[(edition, event_id)]["country_" + country] += 1
        if last:
            claim_report.append(
                {
                    "edition": edition,
                    "page": title,
                    "false_statements": _claim_states(last, false_rows),
                    "true_claims": _claim_states(last, true_cmp),
                }
            )
    cells = []
    for (edition, event_id), counts in sorted(added.items()):
        labeled = counts["own"] + counts["other"] + counts["international"]
        if edition == "en":
            labeled = counts["country_IN"] + counts["country_PK"] + counts["country_INTL"]
        unknown = counts["unknown"] if edition != "en" else counts["country_UNK"]
        cells.append(
            {
                "edition": edition,
                "event_type": event_id,
                "counts": dict(counts),
                "published": cell_is_published(labeled, unknown),
            }
        )
    import time

    draft_rows = []
    extra = {}
    for index, domain in enumerate(sorted(unknown_domains)):
        if index >= 25:
            draft_rows.append({"stopped_after": index, "status": "capped_at_25"})
            break
        print(f"wikidata {domain}", flush=True)
        row = _wikidata_country(domain)
        draft_rows.append(row)
        if row.get("label") in {"IN", "PK", "INTL"}:
            extra[domain] = row["label"]
        if row.get("status") in {"error", 429, 403, 500}:
            draft_rows.append({"stopped_after": domain, "status": row.get("status")})
            break
        time.sleep(REQUEST_SLEEP_S)
    DRAFT.write_text(
        json.dumps(
            {
                "what_this_is": "Wikidata action API labels for domains the hand table left unknown. user_verified is false. A timeout is not a country.",
                "user_verified": False,
                "rows": draft_rows,
            },
            indent=2,
        )
        + "\n"
    )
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
        "wikidata_labels_used": extra,
        "note": "A cell with published false is a count. It is not a nationality table.",
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    _figure(cells)
    print(json.dumps({"cells": len(cells), "published_any": published_any, "unknown_domains": len(unknown_domains)}, indent=2))


def _figure(cells: list[dict]) -> None:
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
    for ax, edition, title in zip(axes, ("hi", "ur"), ("Hindi, paired with India", "Urdu, paired with Pakistan")):
        own, other = [], []
        labels = []
        for event_id in EVENT_ORDER:
            cell = next((c for c in cells if c["edition"] == edition and c["event_type"] == event_id), None)
            labels.append(event_id)
            own.append((cell or {}).get("counts", {}).get("own", 0))
            other.append((cell or {}).get("counts", {}).get("other", 0))
        positions = range(len(labels))
        ax.bar(positions, own, color="#1B3A5F", label="Own side")
        ax.bar(positions, other, bottom=own, color="#8E3B2E", label="Other side")
        ax.set_xticks(list(positions))
        ax.set_xticklabels(labels, rotation=30, ha="right")
        ax.set_title(title)
        ax.legend(frameon=False)
    fig.suptitle("Added references by event type. Grey cells in the file are counts, not a published table.")
    fig.tight_layout()
    fig.savefig(FIGURE, dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
