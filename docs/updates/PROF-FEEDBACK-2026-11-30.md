# Professor feedback — received 30 November 2026

The notes do not name a meeting date. This file dates the day the notes were written into the plan for the final pass. It records what was asked, what the repo already contradicts, what this pass computes, and what it will not treat as settled. It does not add a result.

## What was asked

- Compare readership and emphasis across English, Hindi, and Urdu. Examples already on the views slide include Pahalgam, the Indian Air Force page, and the Pakistan Air Force page. The ranking is not the same on every topic.
- Find themes with a manual read and with text analysis. A frequency chart can suggest themes. Preprocessing has to keep negation, so "not unhappy" does not lose "not." LDA can propose topic-word lists. Compare topic counts with a coherence score and by reading the words. Topics may overlap. Name a topic from the words on the page. Do not assign a name the text does not support.
- Stance is alignment toward the conflict, not a positive or negative tone. Classify a sentence together with the sentence before it and the sentence after it. Compare the three languages. One hypothesis to test later is that English and Hindi align and Urdu differs. That hypothesis is not a finding.
- Sentiment can be a separate heuristic on the same window. Emotion, such as anger, excitement, or low mood, is an extra look. It is not a selected method and not a conclusion.
- The persistence clocks stay as they are: the middle of the false list is 50.5 seconds, and the middle of the true list is 28 minutes. A possible extension is to look at a handful of claims across later edits and ask whether the wording is similar. That is a proxy for recurrence. It is not evidence of how information travels. Wikipedia edits are not posts passed from reader to reader.
- The Hindi war page began from English sources. It is not a translation, and neither is the Urdu page. The three pages have different dates, sizes, and readers. Keep the differences visible.

## Corrections against the repo

- The false clocks are 39, 208, 53, and 48 seconds. The middle is 50.5 seconds, n=4. The true middle is 28 minutes, n=7. Both groups are under 10. `src/longevity.py` returns `counts_only` and `median_seconds: null`. This is the middle of a list, not a Kaplan–Meier median and not a test. Source: `data/derived/claims/longevity_2026-11-05.json`.
- Persistence is how long one wording stayed. Recurrence is whether a later edit says something similar. They are different questions.
- Page views are not a national camp. The 19 November signs were too uneven to test camps. Power stays 0.
- The Hindi war page shares 91 of 91 cited domains with English on the first save, and the Content Translation tag is false. Later the same day, most sentences were rewritten. Source: `data/derived/corpus/hiur_independence_2026-11-05.json`. A shared source list is not a translation.
- The signed assertion scan found 2 of 25 false statements stated as fact. Do not say 25 sentences remained on the page.

## What this pass computes

- A readership table from the view files already stored. `camp_claim` is false. A row with fewer than 20 edits is a thin count.
- Tokenization that keeps negation, then previous / target / next windows for the six focus pages.
- Manual lead quotes, then per-language term bars and LDA. Labels come from the topic words, or the label is `unlabeled_candidate`.
- A cue heuristic for stance, a separate sentiment heuristic, and an emotion file marked exploratory.
- At most five claims compared across English revisions. Similarity is token overlap, plus embeddings only if a local model loads.
- A three-column table for the war pages and the Pahalgam pages. `is_translation` is false.

New files stay `user_verified: false`. The four signed 23 October files are not edited.

## What this pass will not treat as settled

- A difference in readers, topics, or stance codes is not two India/Pakistan camps.
- The stance hypothesis stays `not_tested`. Unsigned cue codes cannot support it.
- Sentiment is not stance. Emotion is not a chosen conclusion.
- The 50.5 second and 28 minute middles are not a test, and they are not a measure of how far a sentence travelled.
- A handful of similar edits is not evidence of travel between readers.
- Hindi and Urdu are not the English page in another language.
- No citation nationality matrix. No editor names. No new country lookup.

## Out of scope

Cox regression, a larger claim catalogue, a 300-article crawl, Gephi, citation-function coding, talk-page classification, and any rebuild of the revert or reply networks.
