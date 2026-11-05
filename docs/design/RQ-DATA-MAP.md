# RQ → Dataset → Expected Result (the "no more confusion" map)

**Date:** 1 Sep 2026 · **Pre-registration added:** 29 Sep 2026. The live contract is the pre-registration table at the bottom. Simulated preview figures were removed; they were not measurements. Figures in `figures/real/` are pilot data.

## The map

| RQ | Dataset (exists, pilot-verified) | Fields used | Transformation → statistic | What the result looks like | Decision rule |
|---|---|---|---|---|---|
| **RQ1** Who fought | `data/derived/rq1_v2/rq1_v2_revert_edges.csv` (full English core, event window: 1,646 editors, 481 revert ties) | source, target, sign; public side label only | An edge is one editor reverting another. Ask whether labelled edges cross sides more than a label shuffle. 24-hour co-edits are a second graph, not the camp test. | A count of cross-side vs within-side ties. See the H1 row below. | Supported only if the pre-registered test has power. Current labels do not. Inconclusive is the honest outcome. No person is labelled a nationalist. |
| **RQ2** Claim survival | `data/derived/pilot/pilot_claims.json` (10 real coded claims, BOOM/AltNews) + full revision text (`data/raw/`, 13 pages downloaded; ~60 at scale) + Week-4 census (~100 claims or full census) | claim_text, valence, patterns; per-revision diffs, `inserted_at`/`contested_at`/`removed_at` (second precision, pilot-verified) | Human-verified claim→revision matching → Kaplan–Meier by edition & valence → Cox with attention covariate → 24h checkpoint → still-alive census | Kaplan–Meier curves by edition, plus the 24-hour checkpoint and the still-alive rate | H2a supported if survival orders inversely with edition attention. Still-alive rates are the "lasts forever" answer. If too few claims ever enter text → headline becomes the filter-at-the-door penetration rate (pre-registered fallback) |
| **RQ3** Sourcing skew | `data/derived/pilot/pilot_citations.csv` (266 unique domains on en·Conflict alone) + WP:Perennial list + TWEB reliability scores | cited domains per revision (fix at scale: current-snapshot unique), country label per domain | Expand country table until UNK <20% (pilot: labeled share is 6–71%, see real figure) → edition × nationality share matrix → H3d: LLM-classified citation function on adversary-media cites, κ-validated | **Real diagnostic:** `figures/real/rq3_label_coverage.png`. The nationality heatmap is not drawn until the unlabeled share is under 20%. | H3c supported if adversary-nation cells ≈ 0 on hi/ur while en cites both. Gate: no skew matrix is reported until UNK <20% on the pages involved (F4 protection — the pilot's raw counts are NOT reportable) |
| **RQ4** Hindi as translation (secondary) | Latest + historical article text per edition (already in `data/raw/`) | wikitext per revision, timestamps | Machine-translate en → sentence-embedding overlap with hi/ur + insertion lag | Table + lag scatter (built at Week 11; no projection needed — secondary strand) | High overlap + positive lag ⇒ hi is downstream copy, which feeds RQ5's interpretation |
| **RQ5** Observation | `data/derived/pilot/pilot_pageview_edit.csv` | views, event-window edits, per edition | Put views next to edits and stop | `figures/real/rq5_views_vs_edits.png` is a pilot picture, not a test of why Hindi has few editors | After 23 Oct this is an observation. The pilot ratios stay in the file. They are not H5. |

## What is real

- The RQ5 scatter and the RQ3 coverage diagnostic are computed from pilot data in this repo (`figures/real/`).
- The datasets behind the other RQs exist. Scale and verification are what is still open. Current gate status is in `docs/status/PROGRESS.md`.

## Scope that stayed fixed

1. **Datasets stay** the ones the pilot verified: MediaWiki revisions + talk + logs, the four fact-checker catalogues, Pageviews API, global-user API.
2. **Each RQ has one statistic**, fixed in the pre-registration table below. A figure is drawn from that statistic once the minimum N is met.
3. **Analysis order (23 Oct 2026):** coded claims → assertion-level matches → RQ2 durations where a claim was actually stated → RQ1 revert graph, read with RQ3 once country labels clear the 20% gate → RQ4 provenance next to those durations. RQ5 is an observation, not the first analysis.
4. F3, F7, F8, F9, F14, and the F1 census fallback were locked with the professor on 2026-09-22. The 23 Oct meeting is `docs/updates/PROF-MEETING-2026-10-23.md`. The five yes/no items from `docs/updates/PROF-UPDATE-2026-09-29.md` were not answered in that meeting, except that "no national camps" stays withdrawn.

## Pre-registration (added 2026-09-29, audit L12)

Purpose: fix the statistic, the minimum sample, the decision rule, and the outcome
that would *disconfirm* each hypothesis, BEFORE running the analysis. Every decision
function must be able to return **inconclusive** — absence of a detectable signal is
not evidence of absence. "Cannot come up empty" is not a licence to keep testing until
something is significant.

| Hyp | Statistic | Minimum N to test | Decision rule | Disconfirming outcome | Inconclusive when |
|---|---|---|---|---|---|
| **H1 cross-side ties** (23 Oct; replaces "two camps") | Share of revert edges that join two differently labelled editors, vs a label-shuffle null (`between_group_test`). Modularity z is descriptive only. | ≥ 20 labelled revert pairs AND power ≥ 0.5 | supported if powered, p<0.05, and the cross-side share is above the null (fights cross the aisle). Echo chamber if powered and the cross-side share is below the null | powered test, cross-side share at or below chance | pairs<20 or power<0.5 (**current: 8 pairs, 23 India labels and 1 Pakistan label, power 0.0 → inconclusive**. Direction in that tiny set is 0.25 cross vs about 0.08 expected, p=0.326. Not a result.) |
| **H2a survival by attention** | KM median survival per edition (live pages only) | ≥ 10 matched, human-verified claims per compared group | supported if survival orders en < ur < hi with non-overlapping CIs | overlapping CIs or reversed order | any group < 10 verified claims → report counts only |
| **H2b valence** | survival by in-group vs out-group valence within edition | ≥ 8 verified claims per valence cell | supported if in-group survives longer, CI-separated | no valence difference | cell < 8 → pooled/descriptive |
| **H2c immortal** | still-alive rate at census by edition×valence | ≥ 5 verified claims per cell | reported as a rate with Wilson interval; never a point "forever" | still-alive rate ≈ 0 on low-attention editions | cell < 5 → single-case narrative only |
| **H2d false vs true** (5 Nov) | Difference of Kaplan–Meier medians: hours a false sentence stayed stated as fact, minus the same for a true sentence. A second measure is hours the sentence stayed unchanged. The same-day baseline of other sentences is descriptive. It is called "not flagged false", never "true". | ≥ 10 human-verified episodes in the false group and ≥ 10 in the true group | supported only if both groups clear the minimum, the false median is shorter, and the intervals do not overlap | the false median is longer, or the intervals overlap | either group under 10 (**current false group: 4 English episodes of 2 statements. Counts and a plot. Not a test.**) |
| **H3e event-type cells** (5 Nov) | For each event type, on Hindi and Urdu, the share of references added during the war that are own-side, other-side, international, or unknown. Hindi is paired with India and Urdu with Pakistan. English is counted and is not a same-country claim. | Unknown share under 20% and at least 20 labelled references in that cell | a cell that clears the gate can be described. It is not a nationality finding until it is signed | the cell flips when the unknown domains are treated as the other side | unknown share ≥ 20%, or fewer than 20 labelled references → counts only, and the cell is not published |
| **H3a/H3c sourcing** | edition×nationality share of citations *added in window*, refs only | UNK < 20% on the pages in the matrix | supported if adversary cells ≈ 0 on hi/ur while en cites both, under all three UNK bounds | adversary media cited at baseline availability rate | UNK ≥ 20% (**current: 58.5% → blocked**) or result flips across bounds |
| **H3b revert speed** | time-to-revert, unreliable vs wire sources | ≥ 15 of each with verified reverts | supported if unreliable reverted faster, CI-separated | no difference | either group < 15 |
| **RQ4 dependency** | translation provenance + insertion lag | provenance known for the compared pages | descriptive: imported vs locally added | hi/ur grew independently, low overlap | provenance unknown |
| **RQ5 observation** | views next to edits, reported as counts | none — this is not a hypothesis test after 23 Oct | no support/refute rule | — | always an observation until a baseline of ≥ 15 non-conflict topics exists. No baseline computed. |

**Amendment, 5 November 2026 (H2d).** The headline comparison uses how long the sentence stayed unchanged, because it is the only clock with a same-day baseline. Stated-as-fact stays as a secondary clock for false against true. This was changed after the first look at the data, and is recorded here for that reason. The minimum of 10 per group is unchanged.

**Analyses we will NOT run** (to bound the forking paths): no editor-level national
labels; no significance mining over alternative community-detection resolutions; no
survival claim on unverified matches; no H3c matrix while UNK ≥ 20%; no demographic
(age/urbanity) modelling. Any statistic below its minimum N is reported as a count or a
single-case narrative, explicitly marked "under-powered", not as a hypothesis test.
