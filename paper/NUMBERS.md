# Numbers used in paper/TALES.md

Every digit in the paper comes from a line below. A number that is not on this list does not go in the paper.

## Dates and citations named in the paper

- 22 April 2025, the Pahalgam attack. 7 May 2025, the strikes, as the English lead states them. 10 May 2025, the ceasefire. 12 May 2025, the Hindi war page. 6 May is not used.
- Rogers and Sendijarević 2012. Dammak and Lemmerich 2023. Shi, Yu, Romero, and Horvát 2025. Kumar, West, and Leskovec 2016. Vosoughi, Roy, and Aral 2018. These years are the years already in `docs/literature/REFERENCES.md`.

## Who undid whom

- 585 editors, 687 undo lines — `data/derived/rq1_v2/network_components_2026-11-19.json` — `revert_csv.nodes`, `revert_csv.edges`
- largest undo component 354 — same file — `revert_csv.largest_component`
- 45 India signs, 1 Pakistan sign, 16 labelled undo lines, power 0 — same file — `revert_csv.signs`, `revert_csv.labelled_edges`, `revert_csv.power`
- 551 editors, 1,547 replies — same file — `reply_csv.nodes`, `reply_csv.edges`
- 40 India signs and 2 Pakistan signs on the reply picture, power 0 — same file — `reply_csv.signs`, `reply_csv.power`
- 1,646 editors and 740 signed edges in a different revert file — same file — `other_revert_file.editors`, `other_revert_file.signed_edges`

## Persistence

- false unchanged clocks 39, 208, 53, and 48 seconds — `data/derived/claims/longevity_2026-11-05.json` — `false_unchanged_seconds`
- false n=4, status counts_only, median_seconds null — same file — `false`
- middle of the false list 50.5 seconds — `src/longevity.py` `descriptive_middle` on those four clocks. 39 and 53 average to 50.5
- true unchanged clocks 5014, 1104, 15762, 1689, 234430, 145, and 152 seconds — same longevity file — `true_unchanged_seconds`
- true n=7, status counts_only — same file — `true_unchanged`
- middle of the true list 1689 seconds, which is 28 minutes — `descriptive_middle` on those seven clocks. 1689 / 60 = 28.15, rounded to 28
- 2 of 25 false statements were stated as fact, line ids L020 and L038 — `data/derived/claims/source_agreement_2026-11-19.json` — `conflict_page_stated_as_fact`
- 25 conflict false statements: 10 pro-India, 13 pro-Pakistan, 2 neutral — `data/derived/claims/claim_coding_2026-10-23.json` — `summary.conflict_false_statements`

## Readership

Window 22 April 2025 through 30 June 2025. Source: `data/derived/pilot/readership_2026-11-30.json`, which reads `data/derived/pilot/pilot_pageview_edit.csv`.

- War: English 1,082,150 views and 3,923 edits; Hindi 7,222 views and 27 edits; Urdu 4,404 views and 298 edits
- Pahalgam: English 2,326,691 views and 2,161 edits; Hindi 46,371 views and 93 edits; Urdu 271 views and 17 edits. Urdu edits are under 20, so the row is thin
- Indian Air Force: English 579,099 views and 7,530 edits; Hindi 10,763 views and 240 edits; Urdu 167 views and 28 edits
- Pakistan Air Force: English 492,500 views and 6,982 edits; Hindi 1,490 views and 9 edits; Urdu 1,883 views and 119 edits. Hindi edits are 9, so the row is thin
- `camp_claim` is false

## Topics

Source: `data/derived/topics/topics_2026-11-30.json`.

- English: 695 sentences, 678 documents, chosen K=3, overlap 30. Coherence for K=2, 3, 4, 5, 6 is 0.021, 0.082, 0.0115, 0.0507, 0.0167. Chosen value is the K=3 score 0.082
- English topic words include pakistan, india, attack, kashmir, strikes, aircraft, and terrorists
- Hindi: 351 sentences, 342 documents, chosen K=2, overlap 12. Winning coherence 0.0688
- Hindi topic words include ने, गया, भारतीय, कि, पाकिस्तान, भारत, and नहीं
- Urdu: 241 sentences, 238 documents, chosen K=2, overlap 10. Winning coherence 0.1063
- Urdu topic words include کہ, بھارت, پاکستان, حملے, and جنگ

## Stance, sentiment, emotion

Source: `data/derived/topics/stance_2026-11-30.json` and `data/derived/topics/emotion_2026-11-30.json`.

- status `not_tested`. Hypothesis name `english_and_hindi_align_urdu_differs`
- English 695 sentences: 1 favors an Indian account, 3 favor a Pakistani account, 417 attribute or do neither, 274 are not about the conflict. Sentiment counts are 0 positive, 0 negative, 0 mixed, 695 none
- Hindi 351 sentences: 0, 0, 99, 252 on those four stance labels. Sentiment 351 none
- Urdu 241 sentences: 0, 0, 108, 133. Sentiment 241 none
- War-page total variation: English–Hindi 0.463, English–Urdu 0.345, Hindi–Urdu 0.118. Sentence counts 365, 265, 235
- Pahalgam total variation: English–Hindi 0.246, English–Urdu 0.424, Hindi–Urdu 0.671. Sentence counts 330, 86, 6. The Urdu page has 6 sentences
- Emotion: anger 1, excitement 0, low mood 0, none 1,286. `selected_method` is false. 1 + 1,286 = 1,287 windows

## Three language pages

War and Pahalgam columns: `data/derived/corpus/language_differences_2026-11-30.json`.
Hindi and Urdu war overlap: `data/derived/corpus/hiur_independence_2026-11-05.json`.

- English war page created 2025-05-06T20:28:49Z, 3,923 revisions, 1 sentence on the first save, 365 on the last, 1,082,150 views, 3,923 edits. `is_translation` false
- Hindi war page created 2025-05-12T11:40:51Z, 27 revisions, 251 sentences on the first save, 265 on the last, 233 of the last-save sentences were not on the first save, 232 of those are new wording, 1 is an edited copy. Shared cited domains 91 of 91. Jaccard 1.0. Content Translation tag false. Views 7,222. Edits 27. `is_translation` false
- Urdu war page created 2025-05-07T03:00:22Z, 298 revisions, 8 sentences on the first save, 235 on the last, 0 citations on the first save, 235 sentences are new wording. Views 4,404. Edits 298. `is_translation` false
- English Pahalgam page created 2025-04-22T14:40:38Z, 2,161 revisions, 330 sentences on the last save, 2,326,691 views, 2,161 edits
- Hindi Pahalgam page created 2025-04-24T03:11:29Z, 93 revisions, 3 sentences on the first save, 86 on the last, 46,371 views, 93 edits
- Urdu Pahalgam page created 2025-04-24T05:53:15Z, 17 revisions, 6 sentences on the first save and 6 on the last, 271 views, 17 edits. Edits are under 20

## Recurrence

Source: `data/derived/claims/recurrence_2026-11-30.json`. Embeddings field is `not_computed`. Status is `exploratory`. Five claims: L020, L038, T04, T10, T02. Thresholds: Jaccard 0.5, cosine 0.75.

- L020: 1 wording, 1 matched revision, 0 same-string returns, 0 similar pairs
- L038: 1 wording, 9 matched revisions, 2 same-string returns, 0 similar pairs
- T04: 4 wordings, 555 matched revisions, 2 same-string returns, 1 similar pair, Jaccard 0.722
- T10: 3 wordings, 53 matched revisions, 0 same-string returns, 1 similar pair, Jaccard 0.882
- T02: 4 wordings, 1,376 matched revisions, 0 same-string returns, 0 similar pairs
- False middle 50.5 seconds, n=4. True middle 1,689 seconds, reported as 28 minutes, n=7. Status counts_only
