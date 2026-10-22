# Week 7 citation note

> **AUDIT CORRECTION (2026-09-29):** blocking H3c at 58.5% unlabeled was correct, but the Week 7
> deliverable (RQ3a + H3c) is **NOT MET**. The measure below counts whole-page citation snapshots
> dominated by non-conflict pages (Narendra Modi, IAF, BrahMos supply most Indian-outlet counts;
> the two conflict articles supply only 55 of 634), counts every URL including archive copies, and
> uses a suffix match with no dot boundary (e.g. `pratidintime.com` mislabelled via `time.com`).
> The label table is also skewed (44 IN / 12 PK / 44 INTL). Rebuild required before any RQ3 claim
> (see audit L5 and the corrected roadmap). Numbers below are retained for the record only.

62 English core articles, plus Hindi and Urdu langlink pages that already have text on disk.
Each week uses the last wikitext that week. Each domain is counted once in that snapshot.

- H3c published: False (`week7_citations.json` → `h3c.published`)
- Unlabeled share: 0.5852495793606282 (`week7_citations.json` → `h3c.unk_share`)
- Hindi langlinks recorded: 32 (`week7_citations.json` → `hi_langlinks_recorded`)
- Hindi pages with text: 4 (`week7_citations.json` → `hi_pages_with_text`)
- Urdu langlinks recorded: 43 (`week7_citations.json` → `ur_langlinks_recorded`)
- Urdu pages with text: 4 (`week7_citations.json` → `ur_pages_with_text`)

Unlabeled domains are 20% or more of the citation snapshots, so the H3c matrix is not published.
