# Fix plan — the 5 November review

Source of every item: the senior review on 5 November 2026, run on commits `f3fab9a..6b9a381`. The working tree was clean at `6b9a381` when this plan was written.

The executor reads this whole file first, then works the tasks in order. One task, one commit. Nothing is pushed.

## Rules the executor must follow

- Read `docs/status/PROGRESS.md` and `docs/audits/2026-11-04-reaudit.md` before changing any number.
- Every fix below is a bug fix. Write the test first, run it, and watch it fail. Then fix, and watch it pass. Name the failing test in the commit body.
- Run `.venv/bin/pytest -q` before every commit. The suite was at 120 passed.
- Export `MPLCONFIGDIR=/tmp/mpl-eaw` before any script that draws a figure.
- Never call `build()` or `--rebuild`. Deck changes go through `fix_feedback_slides()` only.
- Never edit the four signed 23 October files in `data/derived/claims/` (`claim_coding`, `match_review`, `revert_review`, `assertion_scan` dated 2026-10-23).
- Every new or regenerated JSON keeps `"user_verified": false`.
- Do not invent a country, a claim, a quote, or a Hindi or Urdu search word. If a fetch fails, store the HTTP status and move on.
- A politically chargeable count (for example, Indian against Pakistani outlets on Urdu) does not go on a slide. It goes in the controversial-findings log in `PROGRESS.md`. See `docs/design/PROJECT.md` §10.

## Stop and report, do not continue, when

- A test still fails after two attempts.
- A network fetch is blocked, or Wikidata returns 429 twice in a row.
- A new number contradicts a signed file or the published 4 November numbers.
- A deck patch cannot find its anchor sentence.
- Task F1 leaves fewer than 10 true claims in the comparison. That is allowed. Report it and continue with counts only. Do not loosen the rule to get back to 10.

## Order

```mermaid
flowchart TD
    f2[F2 sentence splitter] --> rerun[rerun sentence lifetimes, about 15 min]
    rerun --> f1[F1 same clock for every group]
    f1 --> f7[F7 removed by revert or edit]
    f6[F6 working Wikidata lookup] --> f4[F4 sourcing gate chart]
    f5[F5 revert rate in distinct pairs]
    f3[F3 Hindi views slide]
    rerun --> f8[F8 Hindi and Urdu wording]
    f1 --> f9[F9 deck patch and notes]
    f4 --> f9
    f5 --> f9
    f3 --> f9
    f8 --> f9
    f9 --> f10[F10 render and look]
    f10 --> f11[F11 docs, 687 vs 740 check, review]
```

---

## F2 — The sentence splitter treats a heading or a footnote label as wording

**What is wrong.** `plain_sentences` in `src/sentences.py` keeps section heading text, so a heading is glued onto the first sentence under it. It also keeps literal footnote labels. The Hindi first save has literal text such as `}}[ख]` after a template, and later edits removed those labels. So "234 of 265 sentences reworded" mostly counts removed labels and glued headings.

**Test first** (`tests/test_sentences.py`):

1. `"== 8 मई ==\nभारत ने कहा कि हमले हुए।"` gives exactly `["भारत ने कहा कि हमले हुए।"]`. The heading text is gone.
2. `"[ख] भारत ने कहा कि यह कार्रवाई थी।"` and `"भारत ने कहा कि यह कार्रवाई थी।"` give the same list.
3. `"The strike happened.[a] Then it ended."` and the same text without `[a]` give the same list.
4. `"See [[Karachi|the port]] today."` still gives `["see the port today."]`. A link label is kept.

**Fix.**

- Before `mwparserfromhell.parse`, remove heading lines with `re.sub(r"^=+[^=\n]+=+\s*$", "", wikitext, flags=re.M)`.
- After `strip_code`, remove short bracket labels with `re.sub(r"\[\s*[^\]\s]{1,3}\s*\]", " ", text)`. Only 1 to 3 characters, so a real bracketed phrase stays.

**Then rerun** `.venv/bin/python -m src.runs.sentence_longevity`. It takes about 15 minutes, mostly the English war page. Start it in the background and do F3, F5, and F6 while it runs.

**Record, do not claim.** The literal `[ख]` labels look like a pasted, rendered footnote marker. That is one observation for the student to read. It is not a provenance finding.

---

## F8 — The Hindi and Urdu wording on slide 15 (after the F2 rerun)

**What is wrong.**

- The "234 of 265 reworded" figure comes from F2's bug.
- "The Urdu first save shares none of the 30 sites" is empty: that save had no citations at all.

**Test first** (`tests/test_hiur.py`, new):

- `sentence_share` on a two-revision fixture, where the second revision only removes a `[ख]` label, reports 0 sentences added.
- `near_copy_split`, a new function in `src/runs/hiur_independence.py`, splits "not on first save" sentences in two. A sentence counts as an edited copy when `difflib.SequenceMatcher(None, a, b).ratio() >= 0.9` against some first-save sentence. Anything else is new wording. A fixture with one near-copy and one new sentence gives `{"edited_copy": 1, "new_wording": 1}`.

**Fix.**

- Add `near_copy_split` and write both counts into `hiur_independence_2026-11-05.json`.
- For Urdu, add `"first_save_citations": 0` and a `note`: "The first save had no citations, so the source overlap says nothing."

**Slide 15 text** (in `fix_feedback_slides`, the block that starts `hindi = _slide_has(...)`):

- Keep the 12 May, 124,693-byte, 26-edit, and 91-of-91 lines.
- Replace the "234 of 265" line with: "After the first save, N sentences were new wording and M were small edits of the pasted text. Unverified draft." Use the F8 counts for N and M.
- Replace the Urdu sources line with: "The Urdu page started on 7 May at 1,472 bytes, with no citations, and grew during the fighting."

---

## F1 — The longevity comparison uses two different clocks

**What is wrong.**

- The false episodes are timed on the stated-as-fact clock. The baseline is timed on the unchanged-sentence clock. The slide compares them.
- The true-claim patterns are too broad. `T01` alone has 26 episodes.
- `counts_or_median` returns `"tested"` for unverified data.
- The true claims are background facts, while the false claims are contested battle claims. Nothing on the slide says so.

**Test first** (`tests/test_longevity.py`):

1. `counts_or_median([...10 values...], verified=False)` returns `status == "descriptive"`. With `verified=True` it returns `"km_median"`. The word `"tested"` is gone everywhere.
2. `holding_sentence(text, patterns)`, new in `src/longevity.py`, returns the one plain sentence that contains every word of a pattern group. On a fixture with two such sentences it returns `None`, and the episode is then counted as "sentence not unique".
3. `unchanged_seconds(sentence, page, inserted_at, lifetimes)` returns the lifetime of the matching sentence episode. Match on page and exact sentence, with the episode open at `inserted_at`. On a fixture it returns that episode's duration, and `None` when no episode is open.
4. `too_broad(patterns, last_text)` is true when the patterns match more than 3 sentences of `last_text`.

**Fix.**

1. In `src/runs/longevity_compare.py`, compute the **unchanged** clock for every group:
   - **False:** for each of the 4 signed episodes, read the page revision at `inserted_at` (stream with `iter_revisions` and stop at that timestamp). Find `holding_sentence` with the signed patterns from `src.runs.assertion_scan.STATEMENTS`, then `unchanged_seconds`.
   - **True:** the same, for each true episode.
   - **Baseline:** unchanged.
   - The headline comparison uses only this clock.
2. Keep the **stated-as-fact** clock as a second block, with false and true only, labelled "secondary". The baseline never appears on this clock.
3. **True-claim specificity.** For each comparison claim, run `too_broad` against the last stored text of the English war page and of the Pahalgam page. If it is true on either page, set `"in_comparison": false` in `true_claims_2026-11-05.json` with `"note": "Search words match more than 3 sentences; too broad to time one sentence."` Do not rewrite the patterns to rescue a claim.
4. **Confound.** Add contested claims that were later confirmed, only if two fetched quotes agree (same rule as the other true claims):
   - **C1:** India's Chief of Defence Staff, Anil Chauhan, said around 31 May 2025 that India lost aircraft, without giving a number. Valence: `pro_pakistan`, `event_type`: `air_war`.
   - **C2:** Pakistan's leadership said Indian missiles struck Nur Khan air base. Valence: `pro_india`, `event_type`: `strikes`.
   - Search with WebSearch, then fetch with `curl -A "<browser UA>"`, as on 5 November. BBC and The Guardian worked; Reuters returned 401 and AP returned 403.
   - If either claim cannot be quoted twice, store it with `"in_comparison": false` and the HTTP statuses. Do not write a quote from memory.
   - Put the contested-true rows in their own group, `"true_contested"`, so the slide can say which comparison is fair.
5. `counts_or_median` takes `verified: bool`. Every group except the signed false episodes is `verified=False`. `verdict.h2d` stays `"inconclusive"` while the false group is under 10.

**Figure** `figures/tales/longevity.png`, two panels:

- **Left:** "How long the sentence stayed unchanged." Baseline as a box plot, true and true-contested as dots or a box, false as rust dots.
- **Right:** "How long it stayed stated as fact. Secondary." False and true only.
- Title: "Counts, not a test. The false group has 4 episodes."

**Slide 14 text** (the `long_lines` block). Exactly two lines, numbers from the JSON:

- "On the same clock, how long the sentence stayed unchanged: false {list} seconds; other sentences added the same day, median {m} minutes. Not a test: the false group has 4."
- "The true claims are a draft of background facts and {k} contested facts later confirmed. Not signed."

---

## F7 — Was each claim corrected or reverted? (not delivered)

**What is wrong.** The plan asked whether a claim was removed by a revert or by an ordinary edit, by event type. Only the last-revision state per page was written.

**Test first** (`tests/test_longevity.py`):

- `removal_kind(removed_at, revisions, tags)`, new in `src/longevity.py`, returns:
  - `"revert"` when the revision at `removed_at` carries `mw-undo`, `mw-rollback`, or `mw-manual-revert`, or when its SHA1 equals an earlier SHA1 on the page;
  - `"edit"` otherwise;
  - `"open"` when `removed_at` is `None`.
- Three fixtures, one per case.

**Fix.**

- For every false and true episode, add `removal_kind`. Tags are in `data/raw/tags__en__<title>.json`, keys are revision ids as strings. The signed scan has no revision ids, so match `removed_at` to the revision with that timestamp in the stream.
- Write `by_event_type` into `longevity_2026-11-05.json`: for each type, the episode count, removed by revert, removed by edit, and still open. Event types come from `event_types_2026-11-05.json` (false) and from the `event_type` field (true).
- Do not put this on a slide. It goes in the JSON and as one line in `PROGRESS.md`.

---

## F6 — The Wikidata lookup could never return a country

**What is wrong.**

- `haswbstatement:P856=<domain>` returns nothing even for `dawn.com`, because URL values are not searchable that way.
- `sourcing_by_type.py` also fetches labels *after* counting, so even a good label would never be used.

**Test first** (`tests/test_wikidata_lookup.py`, new; mock `requests.get`, no network in tests):

1. The new `wikidata_country(domain, get=requests.get)` calls `list=exturlusage` with `euquery=<domain>` and `eunamespace=0`, takes the first item, calls `wbgetentities`, and checks that P856 contains the domain.
   - Country comes from P17. If P17 is missing, it falls back to P495.
   - `Q668` gives `IN`, `Q843` gives `PK`, any other country gives `INTL`.
   - On mocked responses for `dawn.com` it returns `PK`, with the QID as the source.
2. A mocked 429 returns `{"status": 429}` and the caller stops.
3. A website mismatch returns `"website_mismatch"` and no label.

**Fix.**

- Move the lookup into `src/citations.py` as `wikidata_country`. One request per 1.25 seconds (`REQUEST_SLEEP_S`).
- In `sourcing_by_type.py`, collect the unknown domains first, look them up, and pass the resulting map as `label_country(domain, extra=labels)` in a second counting pass.
- Remove the 25-domain cap. Keep the stop on a second 429.
- `domain_country_draft_2026-11-05.json` keeps one row per domain: domain, QID, country QID, label, and status.

**Smoke check (network, with `full_network`).** The real `wikidata_country("dawn.com")` must return `PK`. If it does not, stop. Report the response, and do not run the full lookup.

**No guessed countries.** A domain Wikidata cannot resolve stays `UNK`. This replaces the earlier "draft labels with sources" idea, which would have been guessing.

---

## F4 — The sourcing chart shows a chargeable count and hides half the data

**What is wrong.**

- The Urdu bar shows only own and other, so it reads as 29 Indian against 14 Pakistani outlets and drops 38 international and 29 unknown.
- §10 says that count does not go on a slide.
- The chart says "references" but counts sites the first time they were added, and it mentions grey cells that aren't drawn.

**Test first** (`tests/test_sections.py`): `cell_gate_rows(cells)`, new in `src/runs/sourcing_by_type.py`, returns for each edition and event type `n_labelled`, `n_unknown`, `unknown_share`, and `published`, and **no country split**.

**Fix.**

- Rerun after F6.
- Replace `_figure` with a gate chart, one panel each for Hindi and Urdu. For each event type, draw two bars: labelled sites and unknown sites. Write the unknown share above them, and draw a dashed line at the 20% rule.
- Title: "Cited websites first added during the war. No cell meets the publication rule." If a cell does meet it after F6, say "N cells meet the rule". The split is still not drawn until the student and the instructor sign.
- The country split stays in `sourcing_by_type_2026-11-05.json` only.
- **Slide 18 text:** "Cited websites, counted the first time each was added during the war. Hindi pairs with India, Urdu with Pakistan." Then: "{x} of {y} cells meet the publication rule (under 20% unknown, at least 20 labelled). Country counts are held for review."
- In `PROGRESS.md`, update controversial-findings entry 6 with the post-F6 counts, and keep "Not on the slide", which is now true.

---

## F5 — The revert rate is in events, and the comparisons are in pairs

**What is wrong.** `revert_by_type.py` counts revert events (277). The Pope Francis rate (58.8) and the 62-page core rate (77.0) count distinct editor pairs (`signed_revert_edges`). On the English war page that is 190 events against 157 pairs.

**Test first** (`tests/test_sections.py`, or a new `tests/test_revert_by_type.py`): `revert_counts(edges)`, new, returns `{"events": 3, "pairs": 2}` for three edges where one pair repeats.

**Fix.**

- Write both `events` and `distinct_pairs` per page and in total.
- `ties_per_1000_edits` uses distinct pairs, computed per page and summed. The Pope file counts pairs on one page.
- Keep the `edits_in_window` definition (all revisions inside the window) and say so in `what_this_is`.
- Fix the clipped figure title: a short title, with the rates moved to a two-line caption under the axes.

**Slide 10 text:**

- "{pairs} pairs of editors undid each other on these six pages, {rate} per 1,000 edits. The Pope Francis page, counted the same way: 58.8."
- "These six pages are not the 62-page core, so its 77.0 is not compared here."
- Keep the unassigned line and the cross-page editor line.

**Expected check:** on the English war page alone, 157 pairs from 190 events.

---

## F3 — The Hindi finding slide claims a gap the numbers don't show

**What is wrong.** Per view, the Hindi war page was edited about as often as English: one edit per 267 views against 276. The Hindi Pahalgam page was edited more per view (499 against 1,077). Only Indus Waters fits (1,766 against 677). The slide also says "fewer people", but these are edit counts.

**Test first** (`tests/test_feedback_deck.py`): after the patch, the deck contains "views per edit" and does not contain "barely edited" or "fewer people".

**Fix.**

- New figure `figures/tales/views_per_edit.png`, read from `data/derived/pilot/pilot_pageview_edit.csv` (`pageviews_per_edit`). Pair English and Hindi for the war, Pahalgam, and Indus Waters pages, with the views-per-edit number written on each bar.
- Rename the slide. The new title is "Hindi pages: far fewer readers and edits, not fewer edits per reader." In `fix_feedback_slides`, before the spec loop, find the old title `"Hindi was opened, and barely edited."` and replace its text, so a re-run does not add a second slide. The deck test must cover this case: start from the current 20-slide deck, patch, and the slide count stays 20.
- Slide text:
  - "Hindi war page: 7,222 views and 27 edits, one edit per 267 views. English: one per 276."
  - "Pahalgam: Hindi one per 499, English one per 1,077. Indus Waters: Hindi one per 1,766, English one per 677."
  - "A pilot count, not a test. The comparison to ordinary Hindi pages is still missing."
- Slide 5 footer: "Questions 1 and 3 are read together, and so are 2 and 4. How often Hindi pages were read and edited is reported as a finding, not a fifth question."
- `docs/design/PROJECT.md` RQ5 row: replace "the gap between how often the Hindi pages were opened and how often they were edited" with "views and edits for the Hindi pages, next to English. Per view, the Hindi war page was edited about as often as English."

---

## F9 — Deck patch, titles, and speaker notes

**Fix.**

- Update `fix_feedback_slides` for F1, F3, F4, F5, and F8.
- Replace the generic note "Unverified draft. Read the sentences..." with one spoken note per new slide, three or four sentences each, using the slide's own numbers. Each note says what the slide does not show.
- Update `tests/test_feedback_deck.py`:
  - the new titles;
  - the old Hindi title is gone;
  - the slide count stays 20 on the current deck;
  - a second run adds nothing;
  - bold runs on the cover are unchanged.
- Run `.venv/bin/python -m proposal.build_progress_deck --feedback-slides` twice on the real deck.

---

## F10 — Look at the slides

LibreOffice.app is not installed. `/opt/homebrew/bin/soffice` points at a missing app, and PowerPoint automation hung on 5 November.

1. Ask the user to approve `brew install --cask libreoffice`. It needs the network and installs an app. If the user says no, stop here and say the slides were not looked at.
2. Run `soffice -env:UserInstallation=file:///tmp/lo-profile --headless --convert-to pdf --outdir /tmp/eaw-slides proposal/tales_of_two_sides.pptx`, then `pdftoppm -png -r 80 /tmp/eaw-slides/tales_of_two_sides.pdf /tmp/eaw-slides/slide`.
3. Open slides 5, 8, 10, 12, 13, 14, 15, 16, 17, and 18 with the Read tool. Check for text past a box edge, a figure covering text, or a clipped figure title.
4. Fix only through `fix_feedback_slides`. Re-render, look again, and paste the slide images in the final message.

---

## F11 — Docs, the 687-against-740 check, and review

1. `docs/status/PROGRESS.md`:
   - Correct the t5, t6, t8, t9, and t10 queue lines and the 5 November results-log line with the new numbers.
   - Replace "Wikidata action API: 16 lookups with no entity" with the post-F6 result.
   - Update the "Show on Monday or Tuesday" list.
   - Remove the "234 of 265" line.
2. `docs/audits/2026-11-05-review.md`: add a section "Fixed on <date>", one line per item F1 to F10, each with its commit hash.
3. **687 against 740 (report only).** `rq1_v2.json` has `signed_revert_edges = 740`, and the slides and `camp_test_v2.json` say 687 lines. Find which number the 77.0 rate used and why the counts differ (for example, directed against undirected, or bots). Write the answer in `PROGRESS.md`. **Do not change slide 6 or slide 8.** Tell the user.
4. Run the full `.venv/bin/pytest -q`, then reread the diff on `6b9a381..HEAD`.

## Done means

- All tests pass, including the new ones.
- Each of F1 to F10 has its own commit, with a commit body that names the failing test.
- The deck has 20 slides, passes the re-run test, and has been looked at as images (or the user declined the install).
- No new number reached a slide unless it was read back from its JSON file.
- Nothing is pushed.
