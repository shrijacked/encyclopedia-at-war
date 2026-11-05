# Cheaper-model plan — third review, 6 November 2026

The executor reads this whole file first, then works S1 to S7 in order. One task, one commit. Nothing is pushed. The section "Needs the student" is not for the executor.

HEAD at plan time: `bb48ef9`. Tests: 133 passed. Do not invent claims, quotes, countries, or Hindi/Urdu search words. Do not set `user_verified` true. Do not call `build()`. Do not edit the four signed 23 October claim files. Country counts stay off slides.

Read before touching numbers: `docs/status/PROGRESS.md`, `docs/audits/2026-11-06-review.md`.

```mermaid
flowchart LR
    s1[S1 slide 14 title] --> s6[S6 deck patch]
    s2[S2 drop T01 flicker from the stated clock] --> s6
    s3[S3 corrected-or-reverted line] --> s6
    s4[S4 JSON denominator] --> s2
    s5[S5 caption length] --> s6
    s6 --> s7[S7 docs]
```

## Hard stops

- The false group is 4. A median test needs 10. Do not hunt extra false episodes.
- If a live command needs `full_network` and it fails, stop that task and record the response. Do not guess.
- LibreOffice is not installed. Do not `brew install` it.
- `--rebuild` is forbidden.

---

## S1 — Slide 14's title still only names the false sentence

**What is wrong.** The professor asked how long a false sentence **and** a correct sentence stayed. The body already has both. The title is still "How long a false sentence stayed up."

**Test first** (`tests/test_feedback_deck.py`): after `fix_feedback_slides` twice,

- the blob contains "How long a false sentence and a correct sentence stayed."
- the blob does **not** contain "How long a false sentence stayed up." as a title (the old string must be gone).
- slide count stays 20.

**Fix.** In `proposal/build_progress_deck.py`, in `fix_feedback_slides`:

- Add the old title to the in-place rename, the same way the views title is renamed (`_replace_run_text` when the shape starts with the old title).
- Change the spec tuple that currently uses `"How long a false sentence stayed up."` so both the lookup and the new title are `"How long a false sentence and a correct sentence stayed."`
- Speaker-note key must follow the new title, or the note will not attach.

Do not change slides 6 or 8.

---

## S2 — The right-hand true group is 44 because T01 flickers

**What is wrong.** `too_broad` only scans the **last** revision. `T01` patterns `["pahalgam", "26"]` stay in the comparison, then `_track` opens 26 stated-as-fact episodes. `true_by_claim` in `longevity_2026-11-05.json` is `T01: 26`. The left panel was deduped to 12 sentences. The right panel still plots 44.

**Test first** (`tests/test_longevity.py`):

```python
def test_too_broad_uses_every_matching_sentence_not_only_the_last_text():
    from src.longevity import too_broad
    patterns = [["pahalgam", "26"]]
    last = "On 22 April 2025, 26 people were killed in Pahalgam."
    history = last + " A later sentence also says Pahalgam 26. And a third. And a fourth."
    assert too_broad(patterns, last) is False
    assert too_broad(patterns, history) is True
```

That documents the rule. Then change `too_broad` **or** the caller, not both blindly.

**Fix, pick this one:** keep `too_broad(patterns, text)` as "more than 3 matching sentences in this text". In `src/runs/longevity_compare.py`, before keeping a true claim, run it against **every scanned page's last text AND against the joined holding sentences already in `true_eps`**. Simpler and enough:

After `_track(statements)`, drop a claim from the comparison when its episode count on the stated clock is greater than 3 **distinct** `holding_sentence` values, or when `true_by_claim[id] > 10`. Do **not** invent a new threshold. Use the existing too-broad rule on the **union of all revision texts that produced a hit**, not only the last save.

Practical implementation that stays small:

1. In `longevity_compare.py`, after `_track`, for each claim id, collect unique `holding_sentence` (skip None). If that set has more than 3, set `in_comparison` False with the existing note `"Search words match more than 3 sentences; too broad to time one sentence."` and drop those episodes.
2. Rebuild `stated_true` from what remains.
3. Re-run `python -m src.runs.longevity_compare` (`MPLCONFIGDIR=/tmp/mpl-eaw`). This rescans. Several minutes. Not 15.
4. Expected: `T01` leaves the comparison. `true_by_claim` no longer has 26. Right-panel n falls. False group stays `[39, 208, 53, 48]`. Left-panel unique true sentences will likely fall below 12; **read the new JSON** and put that number on the slide. Do not keep 263 minutes if the median moved.
5. If after the drop the true unchanged group has n < 10, status stays `counts_only` and the slide lists the seconds, same as false. Do not say "tested".

`true_claims_2026-11-05.json` may be rewritten by this script, as it already is. Keep BBC and Guardian quotes. Do not add claims.

---

## S3 — "Corrected or reverted" is not on the deck

**What is wrong.** The professor asked, for each kind of event, whether a claim was corrected or reverted. The counts already exist:

From `longevity_2026-11-05.json` `by_event_type.false` (do not mix in true):

- strikes: 1 episode, 1 revert (Karachi, L020)
- air_war: 3 episodes, 1 revert and 2 edits (JF-17, L038)

From `sourcing_by_type_2026-11-05.json` `claim_state_on_last_text`: none of the 25 false statements is `asserted` on the last text of the six pages. Slide 13 already says they are gone. Hindi and Urdu do not have the two English stated-as-fact sentences as fact.

**Test first.** In `tests/test_feedback_deck.py`, after the patch:

- blob contains "Karachi was a revert. The JF-17 line was one revert and two edits."
- blob does not contain a country split ("14 Pakistani", "29 Indian").

**Fix.** Add a third line to slide 14 `long_lines`, numbers read from JSON `by_event_type.false`, not hardcoded if the JSON is present:

> "Karachi was a revert. The JF-17 line was one revert and two edits. That is a count, not a test. Unverified draft."

If the JSON is missing, keep the two existing lines. Do not add a new slide. Stay at 20.

Do **not** put `claim_state_on_last_text` true-claim rows on a slide. T01/T02 flickering "asserted" is the too-broad problem.

---

## S4 — The JSON denominator is 51 against a 44-row true group

**What is wrong.** `"true_unchanged_timed_of": {"timed": 12, "episodes": 51}` counts every tracked true episode, including open ones. `"true": {"n": 44}` counts removed stated-as-fact rows. A reader will think the group size moved.

**Test first.** After the S2 rerun, assert in a small test or in the longevity script's payload:

- `true_unchanged_timed_of` has keys `timed`, `stated_removed`, `tracked`.
- `timed` equals `len(true_unchanged_seconds)`.
- `stated_removed` equals `true.n`.
- `tracked` equals `len(true_episodes)`.

**Fix.** In `src/runs/longevity_compare.py` payload, replace the field. Do not keep the old key. Re-run is the S2 rerun; do not run the 15-minute sentence file.

---

## S5 — Slide 14 and 18 captions may overflow the 1.45-inch box

**What is wrong.** Slide 14 body is two long sentences in a 12.05 × 1.45 in box at 16 pt, then the figure at y=3.15. Slide 18 is the same box. They were not rendered to PNG.

**Fix, no new test beyond the deck test.** Shorten. After S1–S3 the slide 14 lines should be at most:

1. "Unchanged: false 39, 208, 53, 48 s. True draft: median {m} min over {k} sentences. Same-day others: 47 min."
2. "Not a test. False group is 4. True claims are unsigned background facts. No contested-but-confirmed claim has been added."
3. The S3 revert line.

If `{m}` is missing because n<10, write the true seconds list instead of a median, same style as false.

Slide 18 stays two lines. Do not add a sixth event-type sentence.

Do not install LibreOffice. If `soffice` still exits 127, measure text vs box as before and stop.

---

## S6 — Deck patch

- Run `.venv/bin/python -m proposal.build_progress_deck --feedback-slides` twice.
- Stay at 20 slides. Cover bold unchanged. Slides 6 and 8 unchanged.
- Assert in `tests/test_feedback_deck.py` the S1 and S3 strings.
- Second run adds nothing.

---

## S7 — Docs

- `PROGRESS.md` t13: tests are 133, not 120. Queue lines for t6: after S2, write the new true n and median from JSON, not 12 / 263 if they moved.
- `docs/audits/2026-11-05-review.md` Gaps: delete the "234 of 265" line. That wording claim was already replaced.
- `docs/audits/2026-11-06-review.md`: add "Third review, fixed" with each S commit hash.
- Full `pytest -q`. Then reread the diff on `bb48ef9..HEAD`.
- Do not push.

---

## Needs the student (do not do these; hand them back)

1. **More false episodes.** Code Soch Fact Check's 34 listed pages, and/or supply Hindi and Urdu search words for the 23 statements that have none.
2. **Contested-but-true control.** Approve fetching two quotes each for India's defence chief admitting aircraft losses (around 31 May 2025) and Pakistan acknowledging the Nur Khan strike.
3. **Urdu headings.** About 25 headings need a reader. Until then every Urdu source is unassigned.
4. **Sign-off.** Read and sign, or correct, `event_types_2026-11-05.json` and `_HI_DRAFT` in `src/sections.py`.
5. **Widen Hindi and Urdu pages?** Even with perfect labels, no Hindi cell on these two war pages reaches 20 labelled sites.
6. **Look at the slides.** Approve `brew install --cask libreoffice`, then check slides 5, 10, 14, 15, 16, 18 as images.

## Done means

- S1–S7 each have a commit that names the failing test (S5 and S7 may share the deck test / docs).
- All tests pass.
- Deck stays at 20 slides.
- Right-panel true n is not 44 unless a comment in the JSON says why T01 is still in.
- False seconds are still 39, 208, 53, 48.
- Country counts are still off the slides.
- The "Needs the student" list is handed back unchanged.
