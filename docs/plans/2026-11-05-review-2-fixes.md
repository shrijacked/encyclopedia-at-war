# Fix plan — second review, 5 November 2026

Source: the second senior review, run at commit `072cbe1`. The suite was at 132 passed, and the tree was clean except for this file.

The executor reads this whole file first, then works R1 to R7 in order. One task, one commit. Nothing is pushed. The section "Needs the student" is not for the executor. It is a list of questions to hand back.

## Rules

- Read `docs/status/PROGRESS.md` before changing any number.
- Each R task is a bug fix. Write the test first, run it, and watch it fail. Then fix, and watch it pass. Name the failing test in the commit body.
- Run `.venv/bin/pytest -q` before every commit.
- Export `MPLCONFIGDIR=/tmp/mpl-eaw` before any script that draws a figure.
- Never call `build()` or `--rebuild`. Deck text goes through `fix_feedback_slides()` in `proposal/build_progress_deck.py` only.
- Never edit the four signed 23 October files in `data/derived/claims/`.
- New and regenerated JSON keep `"user_verified": false`.
- Do not invent a claim, a quote, a country, or a Hindi or Urdu search word.
- Indian-against-Pakistani outlet counts never go on a slide or a figure.

## Stop and report when

- A test still fails after two attempts.
- The R5 smoke check does not return `PK` for `dawn.com`.
- A number on a slide cannot be read back from its JSON file.
- A deck anchor sentence is missing.

## Order

```mermaid
flowchart TD
    r5[R5 Wikidata exact-URL lookup, wired into counting] --> r6[R6 deck patch]
    r4[R4 removal table split by group] --> r1[R1 true group on the slide, no double counting]
    r1 --> r2[R2 pre-registration amendment]
    r3[R3 Hindi turnover per edit] --> r6
    r2 --> r6
    r6 --> r7[R7 docs and review]
```

---

## R1 — The longevity slide does not show the true group, and true episodes are double counted

**What is wrong.**

- `figures/tales/longevity.png` and slide 14 show false against the same-day baseline only. The professor asked for false against correct.
- On the unchanged clock, 19 of 44 true episodes are timed. Values repeat (23,018 s four times, 79,519 s five times), because several stated-as-fact episodes land on the same sentence episode.
- Slide 14 says "0 contested facts later confirmed", which reads as if we searched and found none. We never added any.

**Test first** (`tests/test_longevity.py`): `dedupe_by_sentence(rows)`, new in `src/longevity.py`.

- It keeps one row per `(page, holding_sentence, unchanged_seconds)` and drops rows whose `unchanged_seconds` is `None`.
- On a fixture with three rows (two sharing page, sentence, and seconds, and one with `None`), it returns one row.

**Fix** (`src/runs/longevity_compare.py`).

1. Store `holding_sentence` on each true episode, as is already done for false.
2. Build `true_unchanged = dedupe_by_sentence(true_eps)`. Write these into the JSON:
   - `"true_unchanged_seconds"`: the list.
   - `"true_unchanged": counts_or_median(list, verified=False)`.
   - `"true_unchanged_timed_of"`: `{"timed": len(list), "episodes": len(true_eps)}`.
3. In the figure:
   - Left panel: true values as grey dots, with a legend that says "True draft (n=…)".
   - Right panel: the true stated-as-fact durations as grey dots, and a legend on both panels.
   - Keep the title "Counts, not a test. The false group has 4 episodes."
4. Slide 14, two lines, numbers read from the JSON:
   - "Same clock, how long the sentence stayed unchanged: false 39, 208, 53, 48 seconds. True draft: median {m} minutes over {k} sentences. Other sentences added that day: median 47 minutes."
   - "Not a test: the false group has 4. The true claims are unsigned background facts. No contested-but-confirmed claim has been added yet."
5. Speaker note for slide 14: say the true median is descriptive, the false group is 4, and nothing here says false news lasts shorter.

---

## R2 — The headline measure moved without a pre-registration amendment

**What is wrong.** `docs/design/RQ-DATA-MAP.md` row H2d names the stated-as-fact clock as the statistic. Slide 14 now headlines the unchanged-sentence clock.

**Test first** (`tests/test_week7.py` or a new `tests/test_prereg.py`): read `RQ-DATA-MAP.md` and assert it contains "Amendment, 5 November 2026" in the H2d area.

**Fix.** Add one line directly under the pre-registration table:

> **Amendment, 5 November 2026 (H2d).** The headline comparison uses how long the sentence stayed unchanged, because it is the only clock with a same-day baseline. Stated-as-fact stays as a secondary clock for false against true. This was changed after the first look at the data, and is recorded here for that reason. The minimum of 10 per group is unchanged.

---

## R3 — "232 sentences were new wording" reads as new writing

**What is wrong.** The Hindi turnover happened in a few edits on 12 May, each replacing 24–58 sentences section by section. The cited sites stayed the same 91 as English. The slide also says "1 were".

**Test first** (`tests/test_hiur.py`): `turnover_rows(revisions)`, new in `src/runs/hiur_independence.py`.

- Fixture: three revisions where the second replaces two sentences.
- Expected: one row `{"timestamp": ..., "kept": k, "gone": 2, "added": 2}`. Only edits with `added > 20` or `gone > 20` are kept in the real run, so the test passes `threshold=1`.

**Fix.**

1. Write `"turnover"` for the Hindi page into `hiur_independence_2026-11-05.json`. For each large edit, also store `shared_sites_with_english`, using `english_text_at` from `src/runs/hindi_overlap.py` at that edit's timestamp, and `extract_urls`.
   - Expected from the review check: 2025-05-12T14:34:20Z, gone 25, added 33, shared 91. Then 14:58:33Z, gone 58, added 58, shared 91.
   - `english_text_at` reads the 471 MB file each call. Four calls are fine.
2. Slide 15 line, replacing `_hindi_wording_line()`'s text:
   - "On 12 May, a few edits reworded most sentences, one section at a time. The cited sites stayed the same 91 as English. That is rewording of the pasted text, not new sources. Unverified draft."
3. `PROGRESS.md` "Show on Monday or Tuesday", item 4: same correction.

---

## R4 — The removed-by-revert table adds false and true episodes together

**Test first** (`tests/test_longevity.py`): `removal_by_type(false_rows, true_rows, type_of)`, new in `src/longevity.py`.

- It returns `{"false": {event: counts}, "true": {event: counts}}`.
- Fixture: one false revert in `strikes` and one true edit in `strikes` give separate cells.

**Fix.** Replace the mixed `by_event_type` in `longevity_compare.py` with `removal_by_type`. The real false result should read: `strikes` 1 revert (Karachi); `air_war` 1 revert and 2 edits (JF-17). Not on a slide.

---

## R5 — Wikidata lookup is the wrong method, and sourcing never uses it

**What is wrong.**

- `wikidata_country` in `src/citations.py` uses `list=exturlusage`, which returns items that *cite* a site (for example biographies citing dawn.com), not the outlet's own item.
- `src/runs/sourcing_by_type.py` still calls its old `_wikidata_country` (`haswbstatement`, which cannot search URLs), and fetches labels *after* counting.

**Test first** (`tests/test_wikidata_lookup.py`, rewrite; mock the HTTP call, no network).

1. `wikidata_country("dawn.com", get=fake)` sends one SPARQL query to `https://query.wikidata.org/sparql`. The query lists exact official-website values:

   ```sparql
   SELECT ?item ?country WHERE {
     VALUES ?site { <https://www.dawn.com/> <https://dawn.com/> <http://www.dawn.com/> <http://dawn.com/> <https://www.dawn.com> <https://dawn.com> }
     ?item wdt:P856 ?site .
     OPTIONAL { ?item wdt:P17 ?c17 } OPTIONAL { ?item wdt:P495 ?c495 }
     BIND(COALESCE(?c17, ?c495) AS ?country)
   } LIMIT 5
   ```

   On a mocked result with country `http://www.wikidata.org/entity/Q843`, it returns `label == "PK"` and the item QID.
2. No rows gives `"no_entity"`. More than one distinct country gives `"ambiguous"` and no label. HTTP 429 or a timeout gives that status and no label.

**Fix.**

- Replace `wikidata_country` with the SPARQL version. Send `Accept: application/sparql-results+json` and the project `USER_AGENT`, with a timeout of 30 seconds.
- In `sourcing_by_type.py`, delete `_wikidata_country`, and order the steps:
  1. First pass: collect unknown domains.
  2. Look each one up with `wikidata_country`, pausing `REQUEST_SLEEP_S` between calls, and stop on a second 429.
  3. Second pass: count with `label_country(domain, extra=labels)`.
- Write every row to `domain_country_draft_2026-11-05.json`.

**Smoke check (needs `full_network`).** The real `wikidata_country("dawn.com")` must return `PK`. If it times out or returns anything else, stop. Delete `wikidata_country` and its test, keep the hand table only, and record the response in `PROGRESS.md`. A dead lookup must not stay in the code.

**Then** rerun `python -m src.runs.sourcing_by_type`. Report how many unknown domains got a label, and whether any cell now meets the rule. The figure stays labelled against unknown, with no country split.

---

## R6 — Deck patch

- Apply R1, R3, and R5 through `fix_feedback_slides`.
- Fix the double space in the slide 10 speaker note ("The rate is  pairs").
- Update `tests/test_feedback_deck.py` to assert:
  - "No contested-but-confirmed claim has been added yet" is present;
  - "0 contested facts" is absent;
  - "1 were" is absent;
  - "rewording of the pasted text" is present.
  - The slide count stays 20, and a second run adds nothing.
- Run `python -m proposal.build_progress_deck --feedback-slides` twice.

## R7 — Docs and review

- `PROGRESS.md`: update the queue lines for t6, t8, and t10, the results-log line, and the controversial-findings entry 6 if R5 changed any count.
- `docs/audits/2026-11-05-review.md`: add "Second review, fixed", one line per R task with its commit hash.
- Full `pytest`, then reread the diff on `072cbe1..HEAD`.

---

## Needs the student (do not do these; hand them back as questions)

1. **More false episodes (RQ2 can't be tested with 4).** Choose one or both:
   - Code Soch Fact Check's 34 listed pages, with the same codebook and a draft plus a note on every judgment.
   - Supply Hindi and Urdu search words for the 23 statements that have none.
2. **The contested-but-true control.** Approve fetching two quotes each for India's defence chief admitting aircraft losses (around 31 May 2025) and Pakistan acknowledging the Nur Khan strike. Without two fetched quotes, they are not added.
3. **Urdu headings.** About 25 Urdu headings need a reader before any Urdu source can be assigned an event type. Until then, every Urdu source is "unassigned".
4. **Sign-off.** Read and sign, or correct, `event_types_2026-11-05.json` (25 rows) and the Hindi heading list in `src/sections.py` (`_HI_DRAFT`), before these go in front of the professor.
5. **Widen the Hindi and Urdu page set for RQ3?** Even with perfect labels, no Hindi cell reaches 20 labelled sites on the two war pages. The other Hindi and Urdu langlink pages already in `data/raw/` could be added.
6. **Look at the slides.** Approve `brew install --cask libreoffice` so the deck can be rendered. Then the slides are checked as images (slides 5, 10, 14, 15, 16, 18).

## Done means

- R1 to R7 each have a commit naming the failing test.
- All tests pass.
- The deck stays at 20 slides, and slide 14 shows the true group.
- Either the Wikidata lookup returns PK for dawn.com and is wired into counting, or it is removed.
- The "Needs the student" list is handed back unchanged.
