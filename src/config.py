"""Pilot configuration. Open questions use FEEDBACK-REVISION.md defaults."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CACHE = DATA / "cache"
RAW = DATA / "raw"
DERIVED = DATA / "derived"
FIGURES = ROOT / "figures"
# Stage folders. editor_map.json stays in DERIVED and is gitignored.
PILOT_DIR = DERIVED / "pilot"
CORPUS_DIR = DERIVED / "corpus"
CLAIMS_DIR = DERIVED / "claims"
WEEK5_DIR = DERIVED / "week5"
WEEK6_DIR = DERIVED / "week6"
WEEK7_DIR = DERIVED / "week7"
FIG_PILOT = FIGURES / "pilot"
FIG_WEEK5 = FIGURES / "week5"
FIG_WEEK6 = FIGURES / "week6"
FIG_WEEK7 = FIGURES / "week7"

for _p in (
    CACHE, RAW, DERIVED, FIGURES,
    PILOT_DIR, CORPUS_DIR, CLAIMS_DIR, WEEK5_DIR, WEEK6_DIR, WEEK7_DIR,
    FIG_PILOT, FIG_WEEK5, FIG_WEEK6, FIG_WEEK7,
):
    _p.mkdir(parents=True, exist_ok=True)

# Locked 2026-09-22. Student reports the professor agreed in person the same day.
# F3: first-24h survival is primary; daily intensity is the attention covariate.
# Half-life is a Kaplan–Meier output, not a third study.
F3_MODE = "both_24h_and_daily_intensity"

# F8: metadata on the wide set; full text on the ~60-article event core.
# Not 300–400 full histories. One English conflict article was 449 MB.
PILOT_ARTICLE_COUNT = 5
F8_SCALE = "metadata_wide_fulltext_core_60"

# F7: six case studies if each can be traced; stop at five if the sixth is visual-only.
CASE_STUDY_TARGET = 6
CASE_STUDY_FLOOR = 5

# F9: the Stage-0 pilot is the micro-analysis. It is done.
F9_PILOT_IS_MICRO = True

# F14: age and city stay discussion-only. Never tested from public Wikipedia data.
F14_DEMOGRAPHICS = "discussion_only"

# F1: aim for ~100 text claims. If the census is smaller, take all text-encodable
# claims and report penetration. Do not pad with video-only items.
F1_IF_UNDER_100 = "full_census_plus_penetration"

# RQ1 arena: conflict-born English articles only. Rafale / IWT / PL-15 stay out.
ARENA_TITLES = (
    "2025 India–Pakistan conflict",
    "2025 Pahalgam attack",
)

CONTACT = os.environ.get("EAW_CONTACT", "").strip()
USER_AGENT = (
    f"EncyclopediaAtWar/0.1 (academic research; Plaksha University Social Computing; "
    f"U20230037; {CONTACT or 'contact via course instructor'})"
)
REQUEST_SLEEP_S = 1.25

EVENT_START = "2025-04-22"
EVENT_END = "2025-06-30"
# Week 5 slices. Inclusive dates. War is 7–10 May; ceasefire slice starts 11 May.
# NOTE (audit L9): these UTC *date* cuts confound the phases — the conflict article
# was created 2025-05-06T20:28Z (≈02:00 IST 7 May, just after the strikes), so its
# first ~204 edits fall in "buildup". RQ1 v2 uses the instant-based bounds below.
PHASES = (
    ("buildup", "2025-04-22", "2025-05-06"),
    ("war", "2025-05-07", "2025-05-10"),
    ("after_ceasefire", "2025-05-11", "2025-06-30"),
)

# RQ1 v2 phase boundaries as UTC instants converted from IST event times.
# Operation Sindoor strikes began ~01:05 IST 7 May 2025 = 2025-05-06T19:35:00Z.
# Ceasefire announced ~17:00 IST 10 May 2025 = 2025-05-10T11:30:00Z.
# These are adjustable parameters, not settled facts; documented so a reviewer can
# change them and re-run.
EVENT_START_TS = "2025-04-22T00:00:00Z"
STRIKES_UTC = "2025-05-06T19:35:00Z"
CEASEFIRE_UTC = "2025-05-10T11:30:00Z"
EVENT_END_TS = "2025-06-30T23:59:59Z"
PHASES_INSTANT = (
    ("buildup", EVENT_START_TS, STRIKES_UTC),
    ("war", STRIKES_UTC, CEASEFIRE_UTC),
    ("after_ceasefire", CEASEFIRE_UTC, EVENT_END_TS),
)
CONTENT_FROM = "2025-04-01"  # full text only from here on large articles
CENSUS_AS_OF = "2026-09-01"  # still-alive census date (~16 months)

EDITIONS = ("en", "hi", "ur")
API_ROOTS = {
    "en": "https://en.wikipedia.org/w/api.php",
    "hi": "https://hi.wikipedia.org/w/api.php",
    "ur": "https://ur.wikipedia.org/w/api.php",
}

# The six pages the 5 November feedback asked about: the war and Pahalgam in en/hi/ur.
FOCUS_PAGES = (
    ("en", "2025 India–Pakistan conflict"),
    ("en", "2025 Pahalgam attack"),
    ("hi", "2025 भारत-पाकिस्तान संघर्ष"),
    ("hi", "पहलगाम हमला 2025"),
    ("ur", "پاک بھارت تنازع 2025ء"),
    ("ur", "پہلگام حملہ 2025ء"),
)

# Pilot seeds: the two conflict articles plus 3 from docs/design/PROJECT.md §5.
PILOT_SEEDS = [
    "2025 India–Pakistan conflict",
    "2025 Pahalgam attack",
    "Dassault Rafale",
    "Indus Waters Treaty",
    "PL-15",
]

BOT_NAME_MARKERS = ("bot", "Bot")
REVERT_SUMMARY_RE = (
    r"(?i)\b(rv|revert\w*|undid|undo|rollback|rolled\s+back)\b"
)
