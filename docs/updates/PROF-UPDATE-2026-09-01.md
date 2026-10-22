# Professor update — 1 September 2026

**Week:** 1–2, Stage-0 pilot (task T0)  
**Since last update:** none. This is the first computed brief.

## Status

The first-run feedback list (F1–F14) is now in the repo as working code plus a filled §7.5 checklist (`docs/status/PILOT-REPORT.md`). Five English seeds were mapped to Hindi/Urdu and run through collection, revert detection, a mini English revert network, citation extraction, pageviews, and a timestamped claim-matcher. **RQs are not locked.** The pilot says several must be modified before scale-up.

## Results per RQ

**RQ1.** An English revert network *can* be built (1,444 SHA1 identity reverts; 1,149 signed edges). The pooled graph has 3,565 editors because *Dassault Rafale* and other long-lived pages were included at full history. That is not the May 2025 arena. Figure: `figures/pilot/pilot_en_degree_hist.png`. Method: SHA1 identity reverts + edit-summary regex; editors pseudonymized. **Change:** event-window only, conflict-born articles only.

**RQ2.** The matcher stores insertion/contest/removal to the second and can mark first-24h and still-alive (`data/derived/pilot/pilot_claim_matches.csv`). It was pointed at **fact-check titles**, not coded claims, so the 17 “hits” are unverified and should be ignored as findings. Method: keyword AND over revision text. **Blocked on:** 10 real claim sentences from the student.

**RQ3.** Citations come out of wikitext (266 unique domains on the English conflict article; top current-looking sources include Reuters, AP, NYT, BBC). Country labels are too thin (UNK dominates) and were counted once per revision, which inflates stable refs. Table: `data/derived/pilot/pilot_citations.csv`. **Change:** unique snapshot + a larger domain table before H3c.

**RQ4.** Hindi and English conflict texts both exist (2,849 vs 3,407 tokens). Raw Jaccard is 0.215 and is **not** an H4 test. H4 needs machine-translated English.

**RQ5.** Pageviews vs edits exist for all 13 pages (`data/derived/pilot/pilot_pageview_edit.csv`). Hindi main conflict article: 7,222 views / 27 edits vs English 1,082,150 / 3,923. Hindi IWT: 143,053 views / 81 edits. Urdu conflict article: 4,404 views / 298 edits (281 in the event window). Peak English conflict day: **7 May 2025, 692 edits** (F3 daily-intensity default). Age/urbanity was not tested (F14).

## Verification

| Item | Status |
|---|---|
| F10 resource re-verify | 12/12 pass (`data/derived/pilot/f10_resource_checks.json`). Live langlinks on the main article = **38** (not 33). XTools: 3,923 revisions / 361 editors. Operation Sindoor → conflict article. |
| Unit tests | 18 passed |
| Claim list | **Queued for you.** 12 fetched fact-check pages; 4 guessed text-encodable, 8 visual. Not a 100-claim census. |
| Claim matches | **Queued.** All `UNVERIFIED`. |
| Revert hand-check (T4) | Not yet (needs 100) |
| κ / Hindi–Urdu reading | Not yet |

## Flagged (Controversial-Findings Protocol)

Not for presentation: (1) labeled IN vs PK citation counts on Urdu; (2) keyword “survival” times; (3) any camp label on a person. Alternatives already in the data: 7 May / 23 Apr attention spikes, old-article history, unlabeled domains.

## Decisions needed

Defaults in use, marked PROVISIONAL:

1. **F3** — both first-24h checkpoint and daily intensity (peak 692 edits on 7 May). Did you mean half-life instead?
2. **F7** — 5–6 case studies after the catalogue exists?
3. **F8** — 300–400 full-text articles is too heavy (pilot stored ~940 MB for 13 pages). Propose metadata on the wide set, full text on ~60. Acceptable?
4. **F9** — this pilot is the micro-analysis. Confirm.
5. **F14** — demographics stay discussion-only. OK?
6. **F1** — if the full 22 Apr–30 Jun census is well under 100 **text-encodable** claims, accept the census + “filter at the door”?

## Next two weeks (`docs/design/PROJECT.md` §8)

Week 2: you verify claims; we rebuild RQ1 on the event window; finish the §7.5 lock with you. Week 3: freeze a core article set (not 300–400 full text unless you override) and start the real catalogue.

At risk if ignored: treating the 3,565-node graph or the 17 keyword hits as results; attempting 300–400 full histories.

## Not done yet

H3d citation-function labels; machine-translated RQ4; 100-claim census; camp permutation tests; 5–6 case studies; talk-page classification.
