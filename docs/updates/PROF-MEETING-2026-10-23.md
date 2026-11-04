# Professor meeting — 23 October 2026

Source: the student's transcript summary and self-notes from the meeting, read against the repo on the same day. This file records what was decided, what was only suggested, and what the repo then changed. It does not add a result.

The five yes/no questions in [PROF-UPDATE-2026-09-29.md](PROF-UPDATE-2026-09-29.md) were not answered as a list. Only the withdrawal of "there were no national camps" is consistent with what was said. The midpoint move, the small-cell rule, dropping the extra citation studies, and the Hindi-as-translation wording were not decided in this conversation.

## What the instructor framed

The paper opens on the incident, not on Wikipedia. Two sides, India and Pakistan, circulated reports during Operation Sindoor that were false or misleading. The use case is how those two sides used that material, and how the two narratives can be told apart. The instructor's title for the paper is **Tales of Two Sides**.

Wikipedia enters second. It is the source because it is treated as neutral and because many people moderate a page, unlike a single newsroom. The study looks at English, Hindi, and Urdu. The draft needs a citation before it calls Wikipedia neutral. Two different claims have to stay separate:

- Wikipedia's own rule says articles take a neutral point of view. Cite [Wikipedia:Neutral point of view](https://en.wikipedia.org/wiki/Wikipedia:Neutral_point_of_view).
- Whether readers and other researchers treat it as neutral is a different sentence. The reading list already has Rogers and Sendijarević, *Neutral or National Point of View?* (2012). A public-perception citation is not pinned yet. Do not write one from memory.

People have studied Reddit and X. This project studies the editors who write the encyclopedia. Age, city, and "where someone is from" are not in the Wikimedia data. They are not guessed.

The instructor called the questions light and said they would wait for results. Results may suggest new questions. A question with no signal stays unanswered.

## What we kept, and what we connected

Assumption, stated because the note is compressed: the phrase "no keep it as it is" is the student's decision. The instructor had said claim-duration might not be its own question and could sit inside the side analysis. The student kept it as RQ2. If that reading is wrong, say so and the table can be folded.

| Pair | Question | Why they are one pair |
|---|---|---|
| RQ1 with RQ3 | Who undoes whose edit, and whose news the page cites | Both ask which side is visible on the English pages |
| RQ2 with RQ4 | How long a false claim stayed asserted, and whether the Hindi or Urdu page is a translation | A duration on a page pasted after the ceasefire is not live wartime editing |
| RQ5 | Views next to edits | An observation. Not a hypothesis test |

RQ2 stays specific: on each side, how long did claims that flattered that side remain. "Side" here is who the claim flatters, not a label on an editor.

## How two editors are connected

The instructor asked for the network to be thought through, and had not picked a picture.

Settled for the data we have:

- The link is a revert. Editor A undid editor B's edit. The line means that and nothing else. It is not agreement and it is not a national side.
- A second link, already built, joins two editors who changed the same article within 24 hours. That graph is dense. It is not evidence of camps.
- A claim has two times: when it was added as an assertion, and when it was removed or only remained inside a sentence that calls it false. A keyword that sits inside a debunk is not "still alive."

Proposed and not built: connect editors who touched the same passage in the same hours, then color them by stance. Stance colors need a public label. We do not invent one.

Hypothesis, from the instructor, not a finding: there should be fewer links inside a country-side cluster than across clusters. Echo chambers are not the expected Wikipedia pattern. The disconfirming pattern is the echo chamber (more links inside a side than across).

The labelled graph cannot test this. In `data/derived/rq1_v2/camp_test_v2.json`, the broad label set has 24 labelled editors on 487 nodes: 23 India and 1 Pakistan, 8 labelled revert pairs, cross-side share 0.25 against a null of about 0.08, p = 0.326, power 0. One Pakistan label means "across" is almost entirely about that one editor's ties. H1 is inconclusive. The sentence "editors did not split into sides" stays withdrawn. No person is named, and no person is called a nationalist.

## The claim list, as said in the room

The transcript says 113 claims, down from 130, and about 70% done. In the repo those are different objects:

- 113 is the number of lines copied from fact-check pages (`claim_catalogue.json`). It is not 113 coded claims.
- 130 is the number of rows in the keyword-match table `census_claim_matches_v2.json`. Most rows are not hits.
- The unsigned September draft had already coded the 113 lines. Nothing in that file was signed. "70% complete" is not a status this repo can defend.

The four outlets in the design are Alt News, BOOM, DFRAC, and PIB. The transcript names Alt News and PIB. BOOM and DFRAC are the other two already in the catalogue. PIB's May PDF had no extractable text, and many PIB checks are short videos. A conclusion that needs those videos is not available until the videos are watched. This coding pass does not watch them.

The student delegated the line coding, the match reading, and the revert reading on 23 October, and asked for a written note on every judgment. That delegation is recorded on each file. On 4 November 2026 the student signed those four files (`claim_coding_2026-10-23.json`, `match_review_2026-10-23.json`, `revert_review_2026-10-23.json`, `assertion_scan_2026-10-23.json`). `user_verified` is true on them. A later scan is a different file and is not covered by this signature.

## What this meeting did not do

- It did not move the Week 9 midpoint to Week 10.
- It did not adopt a minimum-N rule for charts. The pre-registration table already refuses a chart when the cell is small. That rule is unchanged.
- It did not drop the citation studies, and it did not drop Urdu or the talk page.
- It did not sign the Hindi-war-page finding. The data still say the Hindi conflict article was created on 12 May 2025 as one long paste, and the Urdu conflict article grew from 7 May. That is a provenance result to show, not a decision the instructor has countersigned.
