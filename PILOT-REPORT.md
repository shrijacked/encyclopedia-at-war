# Stage-0 pilot report

**Date:** 1 September 2026  
**Task:** T0 / F9 / F12  
**Run:** `python -m src.runs.pilot` → `data/derived/pilot/pilot_run.json` (3,547.5 s)  
**Tests:** 18 passed (`pytest -q`)

RQs stay **provisional** until you and the instructor accept the lock/modify column below.

## What was actually run

5 English seeds × langlinks: *2025 India–Pakistan conflict*, *2025 Pahalgam attack*, *Dassault Rafale*, *Indus Waters Treaty*, *PL-15*.

13 pages collected (PL-15 has no hi/ur langlink). Operation Sindoor redirects to the English conflict article (F10). One move log on the English conflict article.

Editors were renamed at ingestion. Raw files stay in `data/raw/` (gitignored).

## §7.5 RQ × feature checklist

| RQ | Feature required | Pilot check | Verdict |
|---|---|---|---|
| RQ1 | Enough English reverts; camp signals retrievable | SHA1 identity reverts = 1,444; summary-flagged = 1,469; signed edges = 1,149. Global-user home wiki resolved for **18/20** sampled editors (`data/derived/pilot/pilot_rq4_rq1_featurecheck.json`). | **Feature exists.** Network must be **event-windowed**. Pooled all-history graph is 3,565 nodes because Rafale/IWT/PL-15 are old articles. |
| RQ2 | Claims findable in revision text; timestamps precise enough for 24h and still-alive | Matcher writes `inserted_at` / `contested_at` / `removed_at` to the second and computes `first24h_*` and `still_alive`. **10 title-derived patterns are not claims.** 17/130 rows had an insertion hit; all rows are `UNVERIFIED`. | **Pipeline exists. Claim list does not.** User must supply 10 real fact-check sentences. |
| RQ3 | Citations extractable; outlet nationality mappable; sentences recoverable | Unique domains per English conflict article = 266. Country table covers only a short hand list; **UNK dominates**. Counts below are *per revision*, so they inflate stable citations. | **Extractable. Counting method must change** (unique current snapshot, not sum over history). |
| RQ4 | hi/ur text + timestamps for overlap/lag | Latest English conflict text: 3,407 tokens. Hindi: 2,849 tokens, including 1,428 Latin tokens. Raw Jaccard = 0.215. Not an H4 test (needs machine-translated English). | **Texts exist.** H4 method still to be run. |
| RQ5 | Pageviews per edition; cross-wiki data public | Pageviews API returned numbers for all 13 pages. See table. F14 demographics not tested. | **Lock RQ5** on these observables. |

## Mini-results (descriptive only)

### RQ1 — English revert network

Source: `data/derived/pilot/pilot_en_revert_edges.csv`, `figures/pilot/pilot_en_degree_hist.png`.

- 3,565 non-bot editors, 1,149 signed revert edges, density ≈ 9×10⁻⁵, 2,594 weak components, max degree 177.
- This is **not** the May 2025 arena. It mixes twenty years of *Dassault Rafale* with the war articles.
- **Modify:** build RQ1 only on revisions dated 22 Apr–30 Jun 2025, and treat Rafale / IWT / PL-15 as citation/attention articles, not network cores.

### RQ2 — survival pipeline (UNVERIFIED)

Source: `data/derived/pilot/pilot_claim_matches.csv`.

Patterns were taken from fact-check **titles**, not from coded false-claim sentences (the user provides the claims). Hits such as `iran+missile+strike` or `jammu+airbase` are almost certainly false positives.

Among the 17 unverified hits: 8 coded `first24h_removed=True`, 5 coded `still_alive=True`. **Do not treat these as findings.** They only show the timestamp fields work.

### RQ3 — citations

Source: `data/derived/pilot/pilot_citations.csv`.

On the **current-looking** English conflict article, international wires sit in the top domains (Reuters, AP, NYT, BBC, Al Jazeera) together with India Today. Hindi Pahalgam’s labeled domains are Indian + international, **0 labeled PK** in this short table. Urdu conflict’s labeled IN count (1,710) exceeds labeled PK (786). **F4: do not headline that.** UNK is an order of magnitude larger, and counts are per-revision.

### RQ5 — Hindi gap

Source: `data/derived/pilot/pilot_pageview_edit.csv`. Event window = 22 Apr–30 Jun 2025.

| Edition | Article | Views | Edits (all / event) | Peak event day (edits) | Views / edit |
|---|---|---|---|---|---|
| en | 2025 India–Pakistan conflict | 1,082,150 | 3,923 / 3,340 | 2025-05-07 (692) | 276 |
| hi | 2025 भारत-पाकिस्तान संघर्ष | 7,222 | 27 / 18 | 2025-05-12 (15) | 267 |
| ur | پاک بھارت تنازع 2025ء | 4,404 | 298 / 281 | 2025-05-10 (61) | 15 |
| en | 2025 Pahalgam attack | 2,326,691 | 2,161 / 1,831 | 2025-04-23 (431) | 1,077 |
| hi | पहलगाम हमला 2025 | 46,371 | 93 / 90 | 2025-04-24 (56) | 499 |
| hi | सिंधु जल समझौता | 143,053 | 81 / 11 | 2025-04-26 (3) | 1,766 |

Hindi is not unread. The main conflict article is **low volume** (7k views, 27 edits). Hindi IWT is **read a lot and barely edited**. English Pahalgam was the attention spike (2.3M views). Urdu’s conflict article has more event-window edits (281) than Hindi’s (18), against fewer views.

F3 daily intensity (PROVISIONAL): English conflict peak = **692 edits on 7 May 2025**.

## F1 — catalogue scope (not the 100-claim census)

Source: `data/derived/pilot/claim_catalogue_scope.json`. 13 URLs attempted, **12 HTTP 200**, all four outlets touched. PIB PDF returned 406.

Guess from titles only: **4** look text-encodable, **8** look visual (video/footage/deepfake). That supports the PROJECT.md risk: much of the storm may never enter article *text*. Week-4 still needs a full individual-article census for 22 Apr–30 Jun 2025. **100 vs census is not decided yet.** If the visual share holds, plan on the census fallback.

**You must verify the list.** I did not invent claim sentences. Matching used titles only.

## Per-article cost

| Unit | Observed |
|---|---|
| Full pilot wall time | 59.1 minutes (includes F10, analysis, matching) |
| Raw storage | ~940 MB for 13 pages (English conflict alone 449 MB) |
| English conflict | 3,923 full-text revisions; talk count 6,807 |
| API etiquette | 1.25 s/request; 429 on Urdu until retries; errors are not cached |

**F8 (PROVISIONAL):** 300–400 articles with full revision *text* does not fit one laptop semester. Recommended: metadata + pageviews on the wide set; full text only on an event-window core (~60), and diffs rather than full snapshots.

## Lock / modify / re-scope

| RQ | Recommendation |
|---|---|
| RQ1 | **Modify, then keep.** Event-window revert networks on conflict-born articles (conflict + Pahalgam). Long-lived seeds stay out of the arena graph. |
| RQ2 | **Modify.** Keep 24h + still-alive + ~100/census. **Stop** title-keyword matching. Wait for 10 user-coded claims. Visual-majority sample → take “filter at the door” seriously. |
| RQ3 | **Modify, then keep.** Unique current citations + a larger domain-nationality table before any H3c matrix. H3d not started. |
| RQ4 | **Keep as secondary.** Feature check passed. Run H4 only after machine-translated English. |
| RQ5 | **Lock.** Pageviews vs edits are the measure. F14 stays discussion-only. |
| F8 scale | **Modify.** Do not collect 300–400 full histories. |

## F4 — controversial-findings log

Flagged, **not** for slides:

1. Any reading that “Urdu cites Indian media more than Pakistani media.”
2. Any reading that keyword hits are survival times of fact-checked lies.
3. Any camp label on `Editor_*` nodes. Betweenness on the polluted graph is meaningless.

Benign alternatives already visible: attention spikes (7 May, 23 Apr), page size of long-lived articles, unlabeled domains, translation leftover English in Hindi wikitext.

## What you need to do

1. Sign or replace the 10 claims in `data/derived/pilot/pilot_claims.json` with real false-claim **sentences** from BOOM/AltNews (and valence).
2. Walk `claim_catalogue_scope.json` and mark keep/drop.
3. Confirm the F3/F7/F8/F9/F14 defaults or get the professor’s answers.
4. Tell the instructor: live langlinks on the main article are **38**, not 33.
