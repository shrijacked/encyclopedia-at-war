# Professor feedback — received 19 November 2026

The notes do not name the meeting date. This file dates the day the notes were received. It records what was asked, what the repo already contradicts, and what this pass will not treat as settled. It does not add a result.

## What was asked

- Show who reverted whom and who replied to whom. The room saw 585 editors and 687 reverts, and 551 editors and 1,547 replies. Gephi was suggested for a clearer layout. The picture in the room was Matplotlib.
- Say how many people are in the interacting graph, and keep those edges so the usual network statistics can be calculated. Isolated people should be counted beside the picture, not dropped without a word. Do the same for the reply network, which is the more connected of the two. Color a node by country only where a sign already exists.
- The undo pairs are not only the five named event types. Many pairs are unassigned.
- Give the numbers for the 113 copied lines: where a fact-checker and the page agree, and where they conflict or stay inconclusive. The room was told 25 lines were false.
- Duration is not spread. There is no retweet-like count. A page-view total was suggested as a proxy, with the limit that it is not a per-sentence reach.
- Add three or four more views-per-edit comparisons inside the war-related pages, so the slide is six or seven topics rather than three.
- The two short-lived sentences were discussed as flattering India. That reading has to stay a count.
- One slide should hold four or five takeaways, including the language difference and how long a sentence stayed.
- A government-facing event, and asking a family member about one, were mentioned as an idea. They are not a task. Neither is the Thursday meeting.

## Corrections against the repo

Checked against the signed files and the derived counts already on the slides.

- The notes say the false median is 50.5 minutes, and then say true claims lasted longer. The clocks are 39, 208, 53, and 48 seconds. The middle is 50.5 seconds. The true middle is 28 minutes, n=7. True lasting longer is the reading of those two clocks. Both groups are under 10, so it is not a test. Source: `data/derived/claims/longevity_2026-11-05.json`.
- The notes say 25 sentences remained presented as facts. The signed assertion scan found 2 of 25 stated as fact. Both were gone the same day. Nothing in that scan was still stated as fact. Source: `data/derived/claims/ASSERTION-SCAN-NOTE-2026-10-23.md`.
- The 25 are not "Wikipedia and a fact-checker agreed." They are the signed conflict false statements: 10 pro-India, 13 pro-Pakistan, 2 neutral. Eleven disputed claims are in neither group. Source: `data/derived/claims/claim_coding_2026-10-23.json` and `data/derived/claims/CODEBOOK.md`.
- The picture is 585 editors and 687 ties (`rq1_v2_revert_edges.csv`) and 551 editors and 1,547 replies (`talk_reply_edges.csv`). `rq1_v2.json` is a different object: 1,646 editors and 740 signed edges. `talk_network.json` has 3,987 reply edges. Those files are not subtracted from each other.
- Country signs were already looked up. On the revert picture, 45 point toward India and 1 toward Pakistan. The reply test has 40 and 2. A sign is not a nationality. Power is 0 on both tests.

## What this pass wrote

The deck was patched in place. `build()` was not used. It is now 22 slides.

- The picture is two edged graphs. Undo: 585 editors, 687 lines, largest component 354, density 0.0040, mean degree 2.35, no country color. Replies: 551 editors, 1,547 lines, largest component 545, density 0.0102, mean degree 5.62. A reply node is colored only when the stored sign exists: 40 toward India, 2 toward Pakistan, 509 with no sign. 38 people wrote on the talk page and have no reply line. They are counted and not drawn. `rq1_v2.json` stays a separate count, 1,646 editors and 740 signed edges. No isolate total is printed. Matplotlib drew the figure. Gephi was not used. The file for Gephi is `figures/tales/reply_ties.gexf`.
- The breakdown slide uses the signed 23 October summary and the signed keyword-hit review. It does not recode them.
- The longevity slide says these clocks are not spread. The 1,082,150 views are the English conflict page in the stored window.
- Views per edit now has seven rows: War, Pahalgam, Indus, Rafale, BrahMos, Indian Air Force, Pakistan Air Force. None of the three new pages was skipped. Pakistan Air Force in Hindi has 9 edits, so that ratio is a thin count.
- The takeaways slide is the five sentences already supported by those files. The speaker note says this is not a finding that Wikipedia sided against India.

## What this pass will not treat as settled

- A median difference is not a test while either group has fewer than 10.
- Page views on the English conflict article are not the spread of the Karachi sentence or the JF-17 sentence.
- No new country lookup. No new claim coding. `user_verified` stays false on anything this pass writes.
- Gephi is not used to draw the slide. A `.gexf` file is written so it can be opened later.
- "Terrorism" and "internal conflict" are not new topic codes. The unassigned bar stays 184 of 231 pairs.
- The two sentences that flattered India are not a finding that Wikipedia sided against India, and not a finding that it sided with India. Thirteen of the 25 false statements flatter Pakistan. The fact-checkers are Alt News, BOOM, and DFRAC.
