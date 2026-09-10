# PROGRESS.md

**Course week:** entering 3 (Weeks 1–2 Stage-0 / T0 computed)  
**Updated:** 2026-09-01  
**Mode this session:** WORK — professor-facing deck update (not analysis)

## Status this session

Updated the existing generator `proposal/build_slides.py` and regenerated `proposal/research_proposal_slides.pptx` (11 slides, footer `n / 11`). Corrected stale facts on slides 1–7 (RQ tags; langlinks 38; 3,923 revisions / 449 MB; F8 scale; Weeks 1–2 DONE). Added four slides: what we ran, provisional observations, F1–F14 implemented, decisions needed. Speaker notes rewritten into spoken first-person (contractions, short beats, Sindoor newsroom hook); `proposal/speaker_script.md` matches. python-pptx round-trip: 11 slides, notes present. Pre-pilot `proposal/research_proposal_slides.tex` / `.pdf` left untouched. Title slide now shows the Pahalgam → Sindoor → ceasefire line.

Prior session: Stage-0 pilot **ran to completion** (`src/run_pilot.py`, 3,547.5 s). Outputs: `PILOT-REPORT.md`, `PROF-UPDATE-2026-09-01.md`, `data/derived/*`, `figures/pilot_en_degree_hist.png`. Gate is **open**: RQs are recommended lock/modify in the pilot report, not locked by the student/professor.

## Tasks T0–T14

| Task | Status | Notes |
|---|---|---|
| T0 Stage-0 pilot + §7.5 checklist | **ran; gate open** | See PILOT-REPORT.md |
| T1 Article set 300–400 + ethics memo | ethics memo drafted; F8 recommend **not** 300–400 full text | `ethics-memo.md` |
| T2 Full corpus | not started | |
| T3 ~100-claim catalogue | **scoped only** (12 pages, not a census) | user verifies |
| T4–T14 | not started | |

## Gate outcomes

- Week-2 Stage-0: **pilot computed; lock not signed**
- Week-4 catalogue: not yet; sample suggests many visual claims

## Provisional decisions

| Q | Default used | Marker |
|---|---|---|
| F3 | both 24h checkpoint and daily intensity (peak 692 on 2025-05-07) | PROVISIONAL |
| F7 | 5–6 case studies after catalogue | PROVISIONAL |
| F8 | metadata-wide, full text on ~60; not 300–400 full histories | PROVISIONAL (pilot cost) |
| F9 | this run is the micro-analysis | PROVISIONAL |
| F14 | discussion only | PROVISIONAL |
| F1 if <100 text-encodable | census fallback | ask at Week-4 |

## Human-verification queue

- [x] Replace `data/derived/pilot_claims.json` with 10 real false-claim sentences + valence — DONE 2026-09-01 via web recheck: claim wording extracted from the actual AltNews roundup + BOOM May-2025 report pages (source URLs in file). 7 pro-India / 3 pro-Pakistan valence (imbalance noted; rebalance at Week-4 census). **Student eyeball pass still owed** (`user_verified` stays false until then)
- [x] Keep/drop rows in `claim_catalogue_scope.json` — DONE 2026-09-01: 7 keep / 6 drop with reasons; "drop" rows retained for the visual-share (filter-at-the-door) statistic; PIB PDF (406) needs an alternate URL at census time. **Student eyeball pass still owed**
- [ ] Do not approve `pilot_claim_matches.csv` as-is (title keywords) — still stands; RE-RUN matcher on the new real claims
- [ ] T4: 100 hand-checked reverts
- [ ] Hindi reading; Urdu spot-checks

## Week-2 gate — maintainer review (2026-09-01)

All lock/modify recommendations in PILOT-REPORT.md are **endorsed as consistent with PROJECT.md and the F1–F14 feedback**: RQ1 event-windowing (22 Apr–30 Jun) with long-lived seeds excluded from the arena graph; RQ2 real-claims-only matching; RQ3 current-snapshot unique citations + expanded domain-nationality table before any H3c matrix; RQ4 secondary; RQ5 locked; F8 metadata-wide/full-text-on-core. Langlinks discrepancy resolved: direct API count = **38** (the direct count was right; the earlier "33" was a summarization error, planning docs corrected). **Gate formally locks when the student accepts and the professor sees PROF-UPDATE-2026-09-01.md** — carry the F3/F7/F8/F9/F14 defaults there as PROVISIONAL. Next session: re-run claim matcher on the 10 real claims, then event-windowed RQ1 rebuild.

## F10 resource log (live, 2026-08-31T21:17Z)

| Resource | Status | Detail |
|---|---|---|
| mediawiki en/hi/ur | pass | sitenames returned |
| XTools en conflict | pass | **3,923 revisions / 361 editors** |
| langlinks | pass | **38** editions; hi and ur titles recorded |
| Operation Sindoor | pass | redirect → 2025 India–Pakistan conflict |
| dumps.wikimedia.org | pass | HTTP 200 |
| PyPI mwreverts | pass | HTTP 200 |
| WikiWho | pass | HTTP 200 |
| Shi arXiv:2509.18403 | pass | HTTP 200 |
| BOOM May 2025 report | pass | HTTP 200 |
| Pageviews API | pass | HTTP 200 |

## Results log

- RQ1 pooled network: 3,565 nodes, 1,149 edges (polluted by old articles) — `pilot_analysis_summary.json`
- RQ5 pageviews/edits: `pilot_pageview_edit.csv`
- RQ2 matcher: 10 patterns, 130 rows, 17 unverified insertions
- RQ4 feature check: texts exist; Jaccard 0.215 (not H4)
- Global-user home: 18/20 resolved (17 enwiki, 1 bnwiki)

## Controversial-findings log (F4)

1. Urdu labeled IN>PK citation counts — flagged, not a finding (UNK + per-revision inflation).
2. Keyword survival times — flagged, not a finding.
3. Camp labels — none issued.

## Prof-feedback log

- Late Aug 2026: F1–F14 in FEEDBACK-REVISION.md
- 2026-09-01: first WORK execution; PROF-UPDATE-2026-09-01.md written from repo outputs
- 2026-09-01 (later): WORK presentation update — `proposal/build_slides.py` → 11-slide `research_proposal_slides.pptx` + matching `speaker_script.md`. Numbers taken from PILOT-REPORT / PROF-UPDATE / PROGRESS / derived JSON-CSV / `figures/pilot_en_degree_hist.png` only. Slide 9 labeled “pilot sample, not a finding”; F4 items only as flagged. Git was not initialized before this session; first commit includes the deck.
- 2026-09-01 (later still): speaker-notes review pass: fixed slide-5 langlinks phrasing, slide-7 tournament reference (notes + on-slide text), slide-10 'all twelve passed' inaccuracy (PIB PDF 406). PPTX regenerated, speaker_script.md synced.
- 2026-09-01 (later again): full speaker-notes rewrite into verbatim read-aloud script — flowing spoken sentences, all numbers preserved, ~2,150 words (~16 min at 130 wpm). NOTES dict in build_slides.py replaced, PPTX regenerated (11 slides verified), speaker_script.md re-synced from the PPTX notes.
- 2026-09-01 (round 2 feedback): F15–F17 logged. RQ-DATA-MAP.md written; 2 real figures + 3 watermarked projections generated (palette CVD-validated via dataviz checks; bar-clipping and label bugs caught in render review and fixed). RQ5 now has a first REAL result figure. Next session: matcher on 10 coded claims, then event-windowed RQ1.
- 2026-09-10: local git catch-up in incremental commits (gitignore → spec → pipeline → derived → figures → reports → proposal archive → spoken-notes deck). Intended GitHub name: `encyclopedia-at-war`. Course outline PDF left untracked. Raw dumps and `editor_map.json` stay gitignored.
