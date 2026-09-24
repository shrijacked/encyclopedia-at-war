"""Run the mini-pipeline on already-collected raw bundles."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd

from src.citations import extract_urls, label_country
from src.config import CENSUS_AS_OF, EVENT_END, EVENT_START, PILOT_DIR, RAW
from src.networks import build_en_revert_network, save_degree_figure
from src.pageviews import fetch_pageviews, ratios
from src.preprocess import EditorMap, looks_like_bot_name


def load_bundles() -> list[dict]:
    bundles = []
    for path in sorted(RAW.glob("*__*.json")):
        if path.name.startswith("pilot_"):
            continue
        bundles.append(json.loads(path.read_text()))
    return bundles


def citation_tables(bundles: list[dict]) -> dict:
    rows = []
    for b in bundles:
        if b.get("missing"):
            continue
        domains = Counter()
        countries = Counter()
        n_with_text = 0
        for rev in b.get("revisions") or []:
            if not rev.get("content"):
                continue
            n_with_text += 1
            for d in extract_urls(rev["content"]):
                domains[d] += 1
                countries[label_country(d)] += 1
        rows.append(
            {
                "edition": b.get("edition"),
                "title": b.get("title"),
                "content_revisions": n_with_text,
                "unique_domains": len(domains),
                "top_domains": domains.most_common(8),
                "country_counts": dict(countries),
                "in_count": countries.get("IN", 0),
                "pk_count": countries.get("PK", 0),
                "intl_count": countries.get("INTL", 0),
                "unk_count": countries.get("UNK", 0),
            }
        )
    pd.DataFrame(
        [{k: v for k, v in r.items() if k != "top_domains"} | {"top_domains": str(r["top_domains"])} for r in rows]
    ).to_csv(PILOT_DIR / "pilot_citations.csv", index=False)
    return {"articles": rows}


def pageview_table(bundles: list[dict]) -> list[dict]:
    rows = []
    for b in bundles:
        if b.get("missing") or not b.get("title"):
            continue
        views = fetch_pageviews(b["edition"], b["title"], EVENT_START, EVENT_END)
        view_n = views if isinstance(views, int) else None
        err = views.get("error") if isinstance(views, dict) else None
        edits = b.get("revision_count") or 0
        # edits in event window
        ev_edits = 0
        stamps = []
        for r in b.get("revisions") or []:
            ts = r.get("timestamp")
            if not ts:
                continue
            stamps.append(ts)
            if EVENT_START <= ts[:10] <= EVENT_END:
                ev_edits += 1
        peak_day = None
        peak_n = 0
        # cheap peak over event window
        days = {}
        for ts in stamps:
            day = ts[:10]
            if EVENT_START <= day <= EVENT_END:
                days[day] = days.get(day, 0) + 1
        if days:
            peak_day, peak_n = max(days.items(), key=lambda x: x[1])
        rows.append(
            {
                "edition": b["edition"],
                "title": b["title"],
                "views": view_n,
                "edits": edits,
                "event_window_edits": ev_edits,
                "peak_event_day": peak_day,
                "peak_event_edits": peak_n,
                "pageviews_error": err,
            }
        )
    rows = ratios(rows)
    pd.DataFrame(rows).to_csv(PILOT_DIR / "pilot_pageview_edit.csv", index=False)
    return rows


def run_analysis() -> dict:
    bundles = load_bundles()
    emap = EditorMap()
    net = build_en_revert_network(bundles, emap, edge_csv=PILOT_DIR / "pilot_en_revert_edges.csv")
    emap.save()
    fig = save_degree_figure(net["graph"])
    cites = citation_tables(bundles)
    pv = pageview_table(bundles)
    summary = {
        "n_bundles": len(bundles),
        "census_as_of": CENSUS_AS_OF,
        "rq1_network": net["stats"],
        "rq1_figure": fig,
        "rq3_citations": cites,
        "rq5_pageview_edit": pv,
        "f3_daily_intensity_provisional": True,
    }
    (PILOT_DIR / "pilot_analysis_summary.json").write_text(
        json.dumps(summary, indent=2, default=str)
    )
    return summary
