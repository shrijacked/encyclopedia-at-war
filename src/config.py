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

for _p in (CACHE, RAW, DERIVED, FIGURES):
    _p.mkdir(parents=True, exist_ok=True)

# F3 default: both first-24h checkpoint AND daily-intensity covariate. PROVISIONAL.
F3_MODE = "both_24h_and_daily_intensity"  # PROVISIONAL until prof confirms

# F8 default: 300–400 is post-pilot; Stage-0 stays at 5×3. PROVISIONAL.
PILOT_ARTICLE_COUNT = 5

# F7 default: 5–6 case studies after catalogue exists. PROVISIONAL.
CASE_STUDY_TARGET = 6

# F14: demographic hypothesis is discussion-only. Never tested.
F14_DEMOGRAPHICS = "discussion_only"

CONTACT = os.environ.get("EAW_CONTACT", "").strip()
USER_AGENT = (
    f"EncyclopediaAtWar/0.1 (academic research; Plaksha University Social Computing; "
    f"U20230037; {CONTACT or 'contact via course instructor'})"
)
REQUEST_SLEEP_S = 1.25

EVENT_START = "2025-04-22"
EVENT_END = "2025-06-30"
CONTENT_FROM = "2025-04-01"  # full text only from here on large articles
CENSUS_AS_OF = "2026-09-01"  # still-alive census date (~16 months)

EDITIONS = ("en", "hi", "ur")
API_ROOTS = {
    "en": "https://en.wikipedia.org/w/api.php",
    "hi": "https://hi.wikipedia.org/w/api.php",
    "ur": "https://ur.wikipedia.org/w/api.php",
}

# exactly these two + 3 from PROJECT.md §5 seed.
PILOT_SEEDS = [
    "2025 India–Pakistan conflict",
    "2025 Pahalgam attack",
    "Dassault Rafale",
    "Indus Waters Treaty",
    "PL-15",
]

BOT_NAME_MARKERS = ("bot", "Bot")
REVERT_SUMMARY_RE = (
    r"(?i)\b(rv|revert|reverted|undid|undo|rollback|rolled\s+back)\b"
)
