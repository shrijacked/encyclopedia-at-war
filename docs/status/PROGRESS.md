# PROGRESS.md

**Course week:** 7. See the audit correction below — several Week 3–7 gates are NOT met.  
**Hard rule (student, 2026-09-22):** Do not start the next week until the current week's gate in `docs/design/PROJECT.md` §8 is met.  
**Updated:** 2026-11-30 (final pass run; 160 tests passed)  
**Mode this session:** WORK — the 30 Nov final pass

## Audit fixes (2026-11-04)

- Revert ties now use Wikipedia's revert tags and credit every editor a revert undid. On the 62 English pages the two detectors agree on 545 reverting edits, with 33 tag-only and 32 hash-only. The picture is 585 people and 687 lines.
- Country signs were looked up for all 938 editors who have a revert or a talk reply. On the revert picture, 45 signs point toward India and 1 toward Pakistan. 16 lines join two signed people. 2 of those cross. p = 0.33. Power = 0. Still inconclusive. The power check uses that 45-to-1 imbalance, not two equal camps.
- Talk replies are the other network. 29 signed replies, p = 0.82, power = 0. The verdict is inconclusive.
- The Hindi war page's first save cites the same 91 sites as the English page 27 minutes earlier. It is not tagged as Wikipedia's translation tool. 26 edits came after.
- Citation count is links added during the war, inside references. 29% of news sites still have no country, so the nationality table stays unpublished. Wikidata's query service timed out.
- Soch Fact Check added 34 in-window pages. On 6 November the articles were read: 20 are videos or pictures, 12 sentences were searched, and none was a new stated-as-fact episode. They are not part of the signed 25. AFP returned HTTP 403.
- A planted sentence check is not a recall estimate and is not on the slides. Hindi and Urdu patterns for the two English episodes found no copy.
- Comparison page, Death and funeral of Pope Francis, same length of time: 1,242 edits, 73 revert ties. One page, not the 62-page war set.

## Feedback queue (5 Nov)

Record: `docs/updates/PROF-FEEDBACK-2026-11-05.md`. Review: `docs/audits/2026-11-05-autoplan.md`. One task per pass. A box is ticked only after its test and its run. New coding stays `user_verified: false`.

- [x] t1 Record the feedback and the three corrections (Hindi copy, old 8/24 numbers, 46 of 585 coloured).
- [x] t2 Pre-register H2d and the per-event-type citation cell. Update PROJECT.md and REFERENCES.md.
- [x] t3 Event types, the disagreement rule, and the true-claim sourcing rule. 25 of 25 assigned.
- [x] t4 True-claim draft. 10 comparison rows, each with a BBC quote and a Guardian quote. Reuters 401, AP 403.
- [x] t5 Sentence lifetimes rebuilt after headings and footnote labels were stripped.
- [x] t6 Longevity figure shows the true group. T01 was dropped because "pahalgam" and "26" match more than 3 sentences. Seven unsigned background sentences remain. Four are under 30 minutes. The middle one is 28 minutes. One lasted about 65 hours. Four false episodes remain 39, 208, 53, and 48 seconds. Not a test.
- [x] t7 Section types. Hindi headings drafted. Urdu has an unsigned draft. Analysis, effect, casualties, India, and Pakistan are left untyped.
- [x] t8 Sourcing chart shows labelled against unknown. All stored Hindi and Urdu dumps are counted. 1 event-type cell meets the rule. The lead is not counted as an event. Country counts stay off the slide.
- [x] t9 Undo lines are distinct pairs. 231 pairs, 41.4 per 1,000 edits. English war page: 157 pairs from 190 events.
- [x] t10 Hindi first save still 91 of 91. On 12 May, four large edits reworded sections and the cited sites stayed 91. Urdu first save had no citations, so the source overlap says nothing.
- [x] t11 Deck patched to 20 slides. A second run added nothing. `build()` was not used.
- [x] t12 LibreOffice 26.8.2 installed after the broken cask was removed. Slides 5, 10, 14, 15, 16, 18, and 20 were opened as images. The captions fit.
- [x] t13 Tests: 145 passed on 6 November 2026. Review note: `docs/audits/2026-11-06-review.md`.

## Feedback queue (19 Nov)

Record: `docs/updates/PROF-FEEDBACK-2026-11-19.md`. The notes do not name the meeting date. This queue dates the day they were received. A box is ticked only after its test and its run. New files stay `user_verified: false`. Do not edit the four signed 23 October files.

The notes say false claims lasted 50.5 minutes, and that 25 sentences remained presented as facts. The repo does not say that. False clocks are 39, 208, 53, and 48 seconds, so the middle is 50.5 seconds. True middle is 28 minutes, n=7. Not a test. The assertion scan found 2 of 25 stated as fact. Do not mix the picture (585 editors, 687 ties; 551 editors, 1,547 replies) with the other revert file (1,646 editors, 740 signed edges).

- [x] m1 Record the notes and those corrections.
- [x] m2 The 1,061 editors with no undo line and the 38 with no reply line are drawn as grey dots beside the largest components. The reply legend counts the drawn panel only: 503 with no sign, 40 India signs, 2 Pakistan signs. Matplotlib drew the slide. Gephi was not used.
- [x] m3 Agreement inside the 25 is 0. Agreement inside the 21 keyword hits is 7 denied rows, and those 7 are not part of the 25. The 5 true sentences that flatter neither are named as government measures or the ceasefire.
- [x] m4 8 May: 2,247 views. 9 May: 1,798. 10 May: 66,034. The Karachi sentence has no view count of its own. The 28 minutes is the unchanged-sentence clock. One Pahalgam row is unchanged for 145 seconds; that episode runs from 23 April to 29 April.
- [x] m5 Seven view rows, none skipped. Rafale was already in the file: 128 English, 176 Hindi, 12 Urdu. Added BrahMos 214 / 236 / 9, Indian Air Force 77 / 45 / 6, Pakistan Air Force 71 / 166 / 16. Pakistan Air Force in Hindi has 9 edits, so that ratio is a thin count. Not a test.
- [x] m6 Takeaways slide is before the closing slide. The speaker note says this is not a finding that Wikipedia sided against India.
- [x] m7 `tests/test_feedback_deck.py` and `tests/test_network_components.py`: 7 passed on 19 November 2026. Unassigned headings, 184 pairs: Lead 117, Analysis 36, Pakistan 12, Casualties 6, Rest of India 4, Impact 3, and six headings with 1. No heading contains terrorism or internal conflict, so those words are not on the slide. Pakistan and Rest of India are labeled as section titles. LibreOffice opened slides 6, 10, 13, and 15. The deck is 22 slides. `build()` was not used.

## Feedback queue (30 Nov)

Record: `docs/updates/PROF-FEEDBACK-2026-11-30.md`. A box is ticked only after its test and its run. New files stay `user_verified: false`. Do not edit the four signed 23 October files. Do not rebuild the revert or reply networks.

The false middle is 50.5 seconds, n=4. The true middle is 28 minutes, n=7. Not a test. Readers, topics, and stance codes are not two camps. Recurrence across edits is not how far a sentence travelled. The Hindi war page is not a translation.

- [x] f1 Record the notes, the corrections, and the out-of-scope list.
- [x] f2 Readership table from the stored view files. `camp_claim` is false. Edits under 20 are a thin count.
- [x] f3 Windows for the six focus pages. Negation tokens stay in the text.
- [x] f4 Manual lead quotes, then per-language term bars and LDA. Labels come from the words.
- [x] f5 Stance, sentiment, and exploratory emotion. The hypothesis status stays `not_tested`.
- [x] f6 At most five claims compared across later edits. Persistence stays a separate note. Embeddings were not computed.
- [x] f7 War and Pahalgam in three columns. `is_translation` is false.
- [x] f8 Course paper and new slides. Old slides stay. The deck is 27 slides. LibreOffice opened slides 22 through 26. The lines fit.
- [x] f9 Full test run and the six run modules. A missing page is recorded, not filled in. `.venv/bin/pytest -q`: 160 passed on 30 November 2026. No focus page was missing.

## Show on Monday or Tuesday

30 November final pass. Unsigned except the signed 23 October false episodes.

1. False middle 50.5 seconds, n=4. True middle 28 minutes, n=7. Not a test. L038 comes back twice as the same string. That is not how far the sentence travelled.
2. Readers are not two camps. English is ahead on Pahalgam and the Indian Air Force page. On the Pakistan Air Force page, Urdu views are above Hindi, and Hindi has 9 edits, a thin count.
3. Topics were fit separately. English keeps 3, Hindi 2, Urdu 2. Labels are the words. नहीं is still in the Hindi list.
4. Stance cues are English. 1 Indian-account cue and 3 Pakistani-account cues in 695 English sentences. Hindi and Urdu side cues are 0. The hypothesis is not tested.
5. The Hindi war page shares 91 of 91 sites and is not a translation: 232 of the later sentences are new wording. Urdu started on 7 May with 8 sentences and no citations.

All of this is an unsigned draft except the signed 23 October false episodes.

1. False median 50.5 seconds, n=4. True median 28 minutes, n=7. Not a test. Both groups are under 10. The true sentences are unsigned background facts, not the Karachi or JF-17 kind. Karachi was a revert. The JF-17 line was one revert and two edits. Hindi and Urdu have no stated-as-fact false episode to split.
2. The Hindi and Urdu chart shows own, other, international, and unknown for each event type. Hindi Pahalgam meets the rule: 14 own, 0 other, 8 international, 5 unknown. The labels are unsigned. Do not read this as Hindi avoids Pakistani newspapers.
3. 231 editor pairs on the six pages, 41.4 per 1,000 edits, counted the same way as the Pope Francis page (58.8). The 62-page core's 77.0 is a different set of pages.
4. The Hindi first save still matches the English sources, 91 of 91. On 12 May, a few edits reworded most sentences, one section at a time, and the cited sites stayed the same 91. The Urdu page started with no citations.

## Sign-off (2026-11-04)

The student checked the 23 October claim coding, match reading, revert reading, and assertion scan, and signed them. `user_verified` is true, `verified_by` is `student`, `verified_on` is `2026-11-04` on:

- `data/derived/claims/claim_coding_2026-10-23.json`
- `data/derived/claims/match_review_2026-10-23.json`
- `data/derived/claims/revert_review_2026-10-23.json`
- `data/derived/claims/assertion_scan_2026-10-23.json`

Anything produced after this date (new fact-checker rows, Hindi and Urdu wording, talk-page parsing, new country labels) stays `user_verified: false` until it is checked.

## Meeting (2026-10-23)

Record: `docs/updates/PROF-MEETING-2026-10-23.md`. Pitch is now the two sides during Operation Sindoor, then Wikipedia as a platform treated as neutral. RQ2 stays its own question. RQ1 is read with RQ3, RQ2 with RQ4, RQ5 is an observation. The camp hypothesis is now "more links across sides than inside them," and the labelled graph still cannot test it (8 pairs, power 0). The September yes/no list is still open except that "no camps" stays withdrawn.

Delegated reads. Signed by the student on 4 November 2026 (see Sign-off above):

- Claims: `data/derived/claims/claim_coding_2026-10-23.json`. 113 lines, 6 code changes, **25** conflict false statements (10 pro-India, 13 pro-Pakistan, 2 neutral). Under 100, so the census fallback stands. Note: `CLAIM-CODING-NOTE-2026-10-23.md`.
- Matches: `data/derived/claims/match_review_2026-10-23.json`. 21 hits. One false statement asserted as fact: Karachi Port, 39 seconds on 9 May, checked in the raw text. The other hits are denials, wrong phrases, citations, or the disputed Rafale line.
- Reverts: `data/derived/claims/revert_review_2026-10-23.json`. 100 summaries reread. 97 interpersonal. One label changed (R001, Mumbai/Kashmir wording, from vandalism to a content correction). 66 of 84 content or wording rows are about the war. Not a camp result.

## Audit correction (2026-09-29)

Two independent audit passes (`docs/audits/2026-09-29-week7-audit-1.md`, `docs/audits/2026-09-29-week7-audit-2.md`) revised the Week 1–7 status. Corrected gate status, replacing the over-optimistic lines below:

- **Week 6 / RQ1 / H1:** the earlier "H1 refuted (publishable)" claim is **withdrawn**. The camp-alignment test could not detect camps even in principle: only 8 of 111 revert-tied editors had a national signal, Louvain on negative (revert) ties groups antagonists *together*, no null model was run, and the 21 communities are not distinguishable from a degree-preserving random graph (modularity 0.665 vs null mean ~0.695). **H1 is UNTESTED**, not refuted. RQ1 is being rebuilt (see roadmap).
- **Week 7 / RQ3a + H3c:** the H3c block (58.5% unlabeled) was the *correct* behaviour of the gate, but the Week 7 **deliverable was not produced**. RQ3a + H3c are **NOT MET**. The citation measure also mostly reflects article topic, not wartime sourcing (see audit issue L5).
- **Week 4 / revert validation:** the "100/100 sha1 confirmed" check is circular (it verifies the detector's own rule) and was never hand-labelled. Week-4 revert validation is **NOT MET**.
- **Week 3 / corpus:** Hindi/Urdu corpus is incomplete (4 of 32 hi, 4 of 43 ur pages); no revision tags, protection logs, or talk metadata; core selected from the Sep-2026 link graph. **Partially met.**
- **Weeks 1–2 / pilot:** met.

## Status this session

Fixed claim matching in `src/match.py`. Alternate phrases are OR. Words inside one phrase must sit within 500 characters. Short words are whole words, so `coup` does not match `couple`. A claim is removed only when the phrase stays gone. Each hit has `mention_frame`: `mentioned_as_false` or `stated_as_fact` (no denial cue next to the words). `stated_as_fact` is not a human reading. All rows stay `UNVERIFIED`.

Fact-check page census written to `data/derived/claims/claim_census.json`. AltNews search (8 pages, page 9 is 404), BOOM search (10 pages, last page empty), and the DFRAC Operation Sindoor tag HTML. 138 pages fetched, 91 published inside 22 Apr–30 Jun 2025. Title keyword guess: 25 text-encodable, 66 visual. Under 100, so the locked fallback stands: do not pad with video. These are pages, not coded claims, and `user_verified` stays false. PIB PDFs are not in the count. DFRAC's tag HTML listed 3 English articles.

Those 25 text-titled pages are quoted in `data/derived/claims/text_claim_quotes.json`. 16 carry a false-claim sentence copied from the page. 4 are roundups. 5 are not a single false claim. Nothing has been matched to Wikipedia.

Prior this day: student locked F3/F7/F8/F9/F14/F1. Event-window RQ1 graph is unchanged (500 nodes, 139 edges).

Prior session: Stage-0 pilot **ran to completion** (`src/runs/pilot.py`, 3,547.5 s). Outputs: `docs/status/PILOT-REPORT.md`, `docs/updates/PROF-UPDATE-2026-09-01.md`, `data/derived/*`, `figures/pilot/pilot_en_degree_hist.png`. Gate is **open**: RQs are recommended lock/modify in the pilot report, not locked by the student/professor.

## Tasks T0–T14

| Task | Status | Notes |
|---|---|---|
| T0 Stage-0 pilot + §7.5 checklist | **ran; gate open** | See `docs/status/PILOT-REPORT.md` |
| T1 Article set 300–400 + ethics memo | ethics memo drafted; F8 recommend **not** 300–400 full text | `docs/design/ethics-memo.md` |
| T2 Full corpus | **partial** — 62 en full-text; hi/ur incomplete; no tags/logs/talk | audit L2; corpus v2 in progress |
| T3 ~100-claim catalogue | **uncoded text only** (113 quoted lines, 74 from visual pages, no valence/falsity) | audit L3; coding scaffold owed to student |
| T4 Revert detection + validation | **detector runs; validation NOT met** (circular check, no hand-label) | audit L4 |
| T5 Revert/co-edit networks | **built on 2 of 62 pages; being rebuilt** | audit L9 |
| T6 Communities/camps/brokers | **H1 withdrawn — UNTESTED, not refuted** | audit L1 |
| T7 Citation extraction + H3c | **NOT MET** — measure invalid, H3c blocked | audit L5 |
| T8–T14 | not started | |

## Gate outcomes

- Week-2 Stage-0: **pilot computed; lock not signed**
- Week-4 catalogue: page census done 2026-09-22 (91 in-window pages, 25 text-guess / 66 visual-guess). Coded claim sentences not written yet. **F1 fallback decision is UNDECIDED** — the 113 quoted lines are not coded claims (74 come from pages tagged visual), so neither "count_meets_100" nor "fallback applies" is supported until the student codes the lines. The `fallback` field in `claim_catalogue.json` is not authoritative.
- Week-4 revert validation: **NOT MET** (machine check only; no hand-label).
- Week-7 RQ3a + H3c: **NOT MET** (deliverable not produced; H3c correctly blocked at 58.5% unlabeled).

## Provisional decisions

| Q | Decision | Marker |
|---|---|---|
| F3 | first-24h survival primary; daily intensity is the covariate; half-life comes from the survival curve | **professor agreed in person, as reported 2026-09-22** |
| F7 | 6 case studies, floor 5 if the sixth is visual-only | **professor agreed in person, as reported 2026-09-22** |
| F8 | metadata-wide, full text on ~60; not 300–400 full histories | **professor agreed in person, as reported 2026-09-22** |
| F9 | Stage-0 pilot is the micro-analysis | **professor agreed in person, as reported 2026-09-22** |
| F14 | discussion only; testable piece is en-vs-hi editing, not age/city | **professor agreed in person, as reported 2026-09-22** |
| F1 if <100 text-encodable | full census + penetration rate; do not pad with video | **professor agreed in person, as reported 2026-09-22** |

## Human-verification queue

**Drafts ready for student review (2026-09-29, all `user_verified: false`):**
- [ ] Claim coding — `data/derived/claims/claim_coding_draft.json`. First blind-code the 30 lines in `blind_sample_for_agreement` in the empty `claim_coding_template.json`, then compare. Draft result: 25 F1-eligible claims → census fallback.
- [ ] Match verdicts — `data/derived/claims/match_verification_draft.json` (21 hits; 1 genuine assertion: Karachi port, 39 s).
- [ ] Revert hand-check — `data/derived/claims/revert_handcheck_100_draft.json` (revision ids in the gitignored `revert_handcheck_100_local.json`).
- [ ] Hindi provenance spot-check — a check confirms the split: hi conflict = 12 May bulk translation; hi Pahalgam = grew live from 24 Apr.
- [ ] Professor sign-off on the five decisions in `docs/updates/PROF-UPDATE-2026-09-29.md`.

- [x] Replace `data/derived/pilot/pilot_claims.json` with 10 real false-claim sentences + valence — DONE 2026-09-01 via web recheck: claim wording extracted from the actual AltNews roundup + BOOM May-2025 report pages (source URLs in file). 7 pro-India / 3 pro-Pakistan valence (imbalance noted; rebalance at Week-4 census). **Student eyeball pass still owed** (`user_verified` stays false until then)
- [x] Keep/drop rows in `claim_catalogue_scope.json` — DONE 2026-09-01: 7 keep / 6 drop with reasons; "drop" rows retained for the visual-share (filter-at-the-door) statistic; PIB PDF (406) needs an alternate URL at census time. **Student eyeball pass still owed**
- [ ] Do not treat `pilot_claim_matches.csv` hits as findings. Rematch 2026-09-22 after the matcher fix: 12 insertion hits, frames attached, all UNVERIFIED. `stated_as_fact` means no denial cue beside the keywords.
- [ ] T4: 100 hand-checked reverts. Machine audit of 100 identity reverts is in `revert_check_100.json` (100/100 sha1 confirmed). A student read of those rows is still open.
- [ ] Hindi reading; Urdu spot-checks

## Week-2 gate — maintainer review (2026-09-01)

All lock/modify recommendations in `docs/status/PILOT-REPORT.md` are **endorsed as consistent with `docs/design/PROJECT.md` and the F1–F14 feedback**: RQ1 event-windowing (22 Apr–30 Jun) with long-lived seeds excluded from the arena graph; RQ2 real-claims-only matching; RQ3 current-snapshot unique citations + expanded domain-nationality table before any H3c matrix; RQ4 secondary; RQ5 locked; F8 metadata-wide/full-text-on-core. Langlinks discrepancy resolved: direct API count = **38** (the direct count was right; the earlier "33" was a summarization error, planning docs corrected). **Gate formally locks when the student accepts and the professor sees `docs/updates/PROF-UPDATE-2026-09-01.md`** — carry the F3/F7/F8/F9/F14 defaults there as PROVISIONAL. Next session: re-run claim matcher on the 10 real claims, then event-windowed RQ1 rebuild.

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

- RQ1 event-window arena (conflict + Pahalgam, 22 Apr–30 Jun 2025): 500 nodes, 139 edges, 211 SHA1 reverts — `event_window_rq1.json`. Not a finding.
- RQ1 pooled network (old, polluted): 3,565 nodes, 1,149 edges — `pilot_analysis_summary.json`
- RQ2 coded-claim matcher (fixed 2026-09-22): 10 claims, 130 rows, 12 UNVERIFIED insertion hits with mention_frame — `pilot_claim_matches.csv`
- Fact-check page census (2026-09-22): 138 pages, 91 in the publication window, 25 text-guess / 66 visual-guess — `claim_census.json`. Not a claim coding and not a survival result.
- Text-page quotes (2026-09-22): 25 pages read. 16 false-claim quotes, 4 roundups, 5 pages that are not a single false claim — `text_claim_quotes.json`. `user_verified` stays false.
- Census-claim match (2026-09-22): 10 new claims, 130 rows, 9 UNVERIFIED insertion hits — `census_claim_matches.csv`. Not survival findings. Five claims had no hit. `census_06` hit is the acronym NASR on the Rafale page. `census_10` hits are the name Ishaq Dar, not the Telegraph slogan.
- RQ5 pageviews/edits: `pilot_pageview_edit.csv`
- RQ4 feature check: texts exist; Jaccard 0.215 (not H4)
- Global-user home: 18/20 resolved (17 enwiki, 1 bnwiki)

## Controversial-findings log (F4)

1. Urdu labeled IN>PK citation counts — flagged, not a finding (UNK + per-revision inflation).
2. Keyword survival times — flagged, not a finding.
3. Camp labels — none issued.
4. Week 7 labeled counts are higher for Indian outlets than Pakistani outlets on en, hi, and ur. Flagged, not a finding. The unlabeled share is 58.5%, so the H3c matrix is blocked. A benign reading is that the label table knows more English-language Indian outlets, and that English Wikipedia cites pages its editors can read. This is content dynamics, not a claim about national bias. **Audit note (2026-09-29):** this pattern is partly an artefact — the label table is itself skewed (44 IN / 12 PK / 44 INTL) and counts whole-page snapshots dominated by non-conflict pages (Narendra Modi, IAF, BrahMos). Not reportable until the citation measure is rebuilt (audit L5).
5. **(2026-09-29) "H1 refuted."** Withdrawn. Marked as controversial *because it was being reported as a result at all*: the test cannot detect camps in principle (see audit correction at top). H1 is UNTESTED. No camp label was ever issued on any editor.
6. **(2026-11-05) Urdu added-reference counts, not split by event.** On the Urdu pages, references added during the war and not placed in a typed section: 14 Pakistani, 29 Indian, 38 international, 29 unknown. The unknown share is over 20%, the sections are untyped, and `user_verified` is false. Not a finding. Not on the slide as a nationality result. File: `sourcing_by_type_2026-11-05.json`. The exact-website query on 5 November also returned no item, and the lookup was removed. These counts did not change.

## Prof-feedback log

- 2026-11-05: notes received. RQ2 should compare false and correct sentences. RQ3 should be split by event type, Hindi and Urdu first. The fifth question stays a finding. Record: `docs/updates/PROF-FEEDBACK-2026-11-05.md`. The notes still say 8 lines and 24 labels, and they call the Hindi page directly written. Both are corrected in that file.
- 2026-10-23: meeting on pitch, question weight, and the network. Decisions in `docs/updates/PROF-MEETING-2026-10-23.md`. Student delegated claim coding, match reading, and revert reading, with a note required on every judgment.
- 2026-10-23 (assertion scan): of the 25 conflict false statements, 2 were stated as fact on the English conflict article and both were gone within 24 hours (Karachi Port, 39 seconds; the JF-17 loss, removed three times within minutes). None were still asserted in the last stored revision. Note: `data/derived/claims/ASSERTION-SCAN-NOTE-2026-10-23.md`. Not a survival chart.
- 2026-10-28 (deck): the talk is `proposal/tales_of_two_sides.pptx`, built by `proposal/build_progress_deck.py`. Same words, with a cover, cards, and the network figure. The old `research_proposal_slides.pptx` name is retired.
- 2026-10-28: slides 7 and 8 spell out the 8 lines, what p = 0.326 means, and what power = 0 means, and show the dots colored only where a public country sign exists. Manual bold on the other slides was left in place.
- 2026-10-27: paper title set to Tales of Two Sides. Neutrality sentence cites the NPOV rule and Rogers and Sendijarević 2012. Revert-tie figure is `figures/tales/revert_ties.png`. Hindi and Urdu do not carry those two English assertion sentences. Fact-checker pool is not enough for a both-sides conclusion. Citation matrix stays unpublished. Record: `docs/updates/TALES-OF-TWO-SIDES-2026-10-27.md`.
- Late Aug 2026: F1–F14 in FEEDBACK-REVISION.md
- 2026-09-01: first WORK execution; PROF-UPDATE-2026-09-01.md written from repo outputs
- 2026-09-01 (later): WORK presentation update — `proposal/build_slides.py` → 11-slide `research_proposal_slides.pptx` + matching `speaker_script.md`. Numbers taken from PILOT-REPORT / PROF-UPDATE / PROGRESS / derived JSON-CSV / `figures/pilot/pilot_en_degree_hist.png` only. Slide 9 labeled “pilot sample, not a finding”; F4 items only as flagged. Git was not initialized before this session; first commit includes the deck.
- 2026-09-01 (later still): speaker-notes review pass: fixed slide-5 langlinks phrasing, slide-7 tournament reference (notes + on-slide text), slide-10 'all twelve passed' inaccuracy (PIB PDF 406). PPTX regenerated, speaker_script.md synced.
- 2026-09-01 (later again): full speaker-notes rewrite into verbatim read-aloud script — flowing spoken sentences, all numbers preserved, ~2,150 words (~16 min at 130 wpm). NOTES dict in build_slides.py replaced, PPTX regenerated (11 slides verified), speaker_script.md re-synced from the PPTX notes.
- 2026-09-01 (round 2 feedback): F15–F17 logged. RQ-DATA-MAP.md written; 2 real figures + 3 watermarked projections generated (palette CVD-validated via dataviz checks; bar-clipping and label bugs caught in render review and fixed). RQ5 now has a first REAL result figure. Next session: matcher on 10 coded claims, then event-windowed RQ1.
- 2026-09-22: student locked F3/F7/F8/F9/F14/F1. Event-window RQ1 graph written separately from the polluted pilot graph (500 nodes, 139 edges).
- 2026-09-22 (later): matcher fix. OR phrases, whole words, proximity, removal only if the phrase stays gone, mention_frame on each hit. Rematch written to `pilot_claim_matches.csv`. Not survival findings.
- 2026-09-22 (census): pooled AltNews, BOOM, and DFRAC pages for the publication window. 25 text-guess pages, so the under-100 fallback is the working plan. PIB not counted.
- 2026-09-22 (quotes): copied ClaimReview lines and opening paragraphs from those 25 pages into `text_claim_quotes.json`. 16 are false-claim quotes. Not matched to Wikipedia yet.
- 2026-09-22 (census match): `census_01`–`census_10` scanned on the 13 pilot pages. 9 UNVERIFIED hits. No survival times. Next plan step is the ~60-article freeze, not another match.
- 2026-09-22 (F8 freeze): 62 English titles in `article_core.json`. Rule: linked from the conflict article and linking back, plus the article itself. 438 outgoing links, 858 backlinks in the metadata pool.
- 2026-09-22 (Week 3 corpus): all 62 core titles have revision text in `data/raw`. Pages over 2,500 revisions store text from 2025-04-01 and keep the full revision count. Wide pool metadata is `wide_pool_metadata.json` (858 pages, no full text). 32 titles have a Hindi langlink, 43 have Urdu. Talk counts and move logs are on each file. 17 pages have a move log; the stored history is already on the current title. The Pakistan Super League move was a draftify in August 2024, before that page's first stored revision.
- 2026-09-22 (Week 4): `claim_catalogue.json` has 113 sentences copied from the 91 in-window pages (35 BOOM ClaimReview lines, 75 AltNews, 3 DFRAC). ~~Count is over 100, so the under-100 fallback does not trigger.~~ **CORRECTED 2026-09-29 (audit L3): these are quoted lines, not coded claims — 74 come from pages tagged visual, some are not claims at all. The "over 100" / fallback conclusion is not supported until the student codes each line (is-claim / valence / statement-vs-artifact falsity / dedup).** PIB’s May 2025 PDF downloaded but had no extractable text. Revert check: 100/100 stored wikitext matches the earlier revision; 72/100 summaries read as content reverts. `revert_agreement_100.json`. Usernames removed. `user_verified` stays false. Week 5 not started.
- 2026-09-22 (revert check): 100 earliest event-window identity reverts on the English arena, 100/100 sha1 confirmed, 58/100 also say revert in the summary — `revert_check_100.json`. Not a hand-label.
- 2026-09-22 (citation snapshot): one revision per downloaded page, each domain counted once — `citation_snapshot.csv`. English conflict snapshot: 165 domains, 9 labeled IN, 7 PK, 7 INTL, 142 unlabeled. Not the 62-article core, and not an H3c result.
- 2026-09-22 (survival inputs): 9 unverified hits copied to `survival_inputs.json`. 7 still marked alive, 2 removed inside 24h. Kaplan–Meier was not fit. Not a survival result.
- 2026-09-24 (Week 5): English arena only (conflict + Pahalgam, 22 Apr–30 Jun 2025). Revert network 500 nodes, 139 edges, 405 components, largest 79. Co-edit network 500 nodes, 81,495 edges, 1 component — a shared-article clique, not a camp finding. Cumulative editors: 291 through 6 May, 422 through 10 May, 500 through 30 Jun. Active editors by phase: 291 buildup, 216 war, 152 after the ceasefire. Figures: `figures/week5/week5_revert_degree.png`, `figures/week5/week5_coedit_degree.png`, `figures/week5/week5_growth.png`, `figures/week5/week5_components.png`. Numbers: `data/derived/week5/week5_networks.json` and `week5_note.md`. Bots dropped. Rafale, Indus Waters Treaty, and PL-15 excluded. Not an RQ1 finding. No camp labels.
- 2026-09-24 (Week 6): RQ1 core on that same graph. 21 Louvain communities of size ≥2. Main k-core is k=3 with 16 editors. Top-10 betweenness brokers are older on average (3,261 vs 2,005 account-days) but the permutation p-value is 0.072, so tenure is not a significant broker marker. Editor–article bipartite graph: 84 editors on both articles, 416 on one. Public signals among 111 editors with a revert tie: 7 India, 1 Pakistan, 103 unknown. Zero communities have a national majority. Alignment p-value 1.0. ~~H1 is refuted and still publishable: no national clustering.~~ **WITHDRAWN 2026-09-29 (audit L1): H1 is UNTESTED, not refuted — the test cannot detect camps with 8/111 labels and Louvain on revert ties; no null model was run.** Editing hour cannot separate India and Pakistan. No person is labeled a nationalist. Pre-conflict edit counts are capped at 500 (62 of 103 hit the cap; median is the cap, not a true median). Files: `week6_rq1.json`, `week6_note.md`, `week6_tenure.json`, `figures/week6/week6_*.png`.
- 2026-09-24 (Week 7 block): Citation snapshots for the 62 English core pages plus the 4 Hindi and 4 Urdu langlink pages that already have text. 32 Hindi and 43 Urdu langlinks are recorded; the other pages were not downloaded. Each week uses the last wikitext that week, and each domain is counted once. After expanding the label table to outlets whose country is public knowledge, unlabeled domains are still 2,087 of 3,566 (58.5%). Archives, Google Books, and YouTube were left unlabeled on purpose. 1,016 unlabeled pairs are domains that appear on only one page, so they were not guessed. The H3c matrix is not published. Weekly unlabeled shares are in `week7_citations.json` and `figures/week7/week7_unk_coverage.png`. H3b and H3d were not run. Week 8 was not started.
- 2026-10-12: removed the superseded deck builder (`proposal/build_slides.py`), its speaker script, the August beamer sources, the compiled RQ-map handout, and the simulated `figures/projections/` images. Current deck is `proposal/build_progress_deck.py` → `proposal/research_proposal_slides.pptx`.
- 2026-11-05, corrected the same day: the longevity comparison uses the unchanged-sentence clock. Four false episodes last 39, 208, 53, and 48 seconds. The same-day median is 47 minutes. Seven true claims remain in the draft. H2d inconclusive. The six-page revert rate is 231 distinct pairs, 41.4 per 1,000 edits. The English war page is 157 pairs from 190 events. 77.0 uses 740 signed edges on 9,610 edits of the 62-page core (`rq1_v2.json`), not the 687 lines in the camp graph. Those are different graphs. Slides 6 and 8 were not changed. Wikidata's link index did not resolve dawn.com, so the domain sweep was not run. `user_verified` is false on every new file.
- 2026-11-05, second correction: each true sentence is timed once. 12 sentences, descriptive median 263 minutes (15,762 seconds). False group still 4. Removals: strikes 1 revert (Karachi); air war 1 revert and 2 edits (JF-17). Hindi turnover on 12 May kept 91 shared sites. The exact-website query for dawn.com returned no item, and the lookup was deleted. `user_verified` is false.
- 2026-11-06: the 34 Soch articles were read. 20 are videos or pictures and were not searched. 12 sentences were searched. None was a new stated-as-fact episode. Hindi and Urdu spellings already in the dumps were checked. All 23 statements without Hindi or Urdu words remain not on the page. Two quotes each were fetched for Anil Chauhan and Nur Khan. Bloomberg and Dawn returned 403. The quote-specific words were not stated as one sentence, so they are not timed. Seven unsigned background sentences remain: four under 30 minutes, the middle one 28 minutes, one about 65 hours. One event-type cell meets the publication rule. The lead is not an event type. Country counts stay off the slide. `user_verified` is false. LibreOffice.app is not installed, so the slides were not opened as images.
