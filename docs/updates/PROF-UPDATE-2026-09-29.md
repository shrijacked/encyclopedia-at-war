# Professor update — 29 September 2026

**Week:** 7 checkpoint · **Previous update:** [PROF-UPDATE-2026-09-01.md](PROF-UPDATE-2026-09-01.md)

## Status

Two audits of Weeks 1–7 (`docs/audits/`) found that one reported result was invalid and that several gates were not actually met. The Week 6 result "H1 refuted" is **withdrawn**. The test could not detect camps even in principle. The corpus, revert detector, claim catalogue and matcher have been rebuilt or re-checked. First-pass coding of the claims, reverts and matches is **not yet verified**. Every number below marked "draft" is pending review.

## Results since the last update

**RQ1 (arena structure).** The rebuilt network covers the full 62-page core in the event window: 1,646 editors and 481 revert ties (the old version used 2 pages and 500 editors). Community structure is not stronger than in a random graph with the same degrees (modularity z = −1.4). A camp test that can work at all needs national labels. Only 4.9% of editors carry a public signal, which leaves 8 labelled revert pairs, and the power to detect two camps is 0. **H1 is untested, not refuted.** A hand-check of 100 random reverts (draft) shows 97% are real interpersonal reverts. 83 are content or wording disputes, and 66 of those 83 concern India–Pakistan narratives: aircraft losses, who won, and "militant" vs "terrorist". Files: `data/derived/rq1_v2/`, `data/derived/claims/revert_handcheck_100_draft.json`.

**RQ2 (claim catalogue).** The "113 claims" were 113 quoted lines, not claims. After coding (draft), there are 56 distinct in-scope claims: 30 false statements, 21 where only the video or photo was false, and 5 disputed (mostly aircraft-loss claims). Only **25** are false statements that could appear in article prose. That is well under 100, so the agreed census fallback applies. Valence of the 25: 10 pro-India, 13 pro-Pakistan, 2 neutral. File: `data/derived/claims/claim_coding_draft.json`.

**RQ2 (matching).** Of 21 keyword hits, only 1 is a false claim stated as fact. The line "Pakistani authorities officially admitted that Karachi Port sustained heavy damage" was in the English article for **39 seconds** on 9 May. Most other hits are the article *reporting* a debunk. The keyword method therefore cannot measure survival as built. It will be rebuilt to track whether a claim is asserted in prose, not whether a phrase is present. File: `data/derived/claims/match_verification_draft.json`. Flagged under the controversial-findings protocol: this is a single unverified case, not a finding.

**RQ4/RQ5 (Hindi/Urdu).** All 75 Hindi and Urdu langlink pages are now downloaded. The Hindi conflict article was created on 12 May, after the ceasefire, as one 124 KB translated paste. The Urdu article grew live from 7 May. The Hindi Pahalgam article grew live from 24 April. File: `data/derived/corpus/hiur_provenance.json`.

## Decisions needed (yes / no)

1. **Move the midpoint from Week 9 to Week 10.** Week 8 goes to verifying the coded catalogue and rebuilding the matcher, both of which RQ2 depends on.
2. **Pool RQ2 cells when N is small.** With 25 claims, edition × valence cells will be tiny. Report pooled Kaplan–Meier curves, the 24-hour checkpoint and the still-alive census. Run Cox regression only if the pre-registered minimum N is met (`docs/design/RQ-DATA-MAP.md`).
3. **Move H3d and H3b onto the de-scope ladder. Keep Urdu and talk-page metadata in.** The talk page has more revisions than the article (7,177 vs 3,923), and Urdu is the only non-English edition that was live during the war.
4. **Withdraw "H1 refuted" and report H1 as untested.** A test with no power cannot refute. RQ1 can still report what the disputes are about (above).
5. **Treat Hindi as a post-ceasefire translation for the main article, and Urdu as the edition that was live during the war.** Hindi results for the main article would otherwise describe a pasted translation, not wartime editing.

## Not done yet

- Review of the draft claim, match and revert codes, including a blind 30-line agreement check.
- The matcher rebuild (asserted-in-prose survival).
- Survival analysis.
- The citation measure rebuild (RQ3).
- The RQ5 non-conflict baseline.
- Case studies.
