# Claim catalogue codebook (audit L3/L6)

The Week-4 catalogue is 113 quoted lines, not coded claims. This codebook defines the
fields. The hard rule was that a person codes them and `user_verified` stays false
until then.

On 23 October 2026 the catalogue was coded, with a written judgment on every row. The result is
`claim_coding_2026-10-23.json`. On 4 November 2026 the student signed that file,
the match reading, the revert reading, and the assertion scan. `user_verified`
is true on those four files. A row added after that date is not covered.

## Fields

- **is_claim** (true/false): Is the line a specific, checkable factual proposition?
  Scene descriptions, grief quotes, and "media reported X" framing without a concrete
  proposition are `false`.
- **proposition** (text): One edition-neutral sentence stating the claim, so the same
  claim in en/hi/ur maps to one row. Example: "The Pakistan Air Force shot down an
  Indian Rafale."
- **valence**: `pro_india` | `pro_pakistan` | `neutral` — who the claim flatters, not
  who published it.
- **media_type**: `text` | `video` | `image` | `audio` | `mixed`.
- **falsity_scope** (audit L6, critical):
  - `statement` — the proposition itself is false.
  - `artifact` — only the specific video/image is mis-captioned or recycled; the
    underlying event may be real or unknown. These belong to the "filter at the door"
    penetration count, NOT to survival of false statements.
  - `disputed` — the fact-check disputes framing/numbers but the core is contested or
    partly true (e.g. aircraft losses that were later partly acknowledged). Do not
    treat as a clean falsehood.
- **text_encodable** (true/false): Could this plausibly appear as a sentence in an
  encyclopedia article? (A raw viral video usually cannot; its claimed content might.)
- **duplicate_of**: `line_id` of the canonical row when several outlets debunk the
  same claim; else null.

## What counts toward the F1 target

Distinct claims with `is_claim=true`, `falsity_scope=statement`, `text_encodable=true`,
and `duplicate_of=null`. Only this count decides whether the ~100 target is met or the
census/penetration fallback triggers. The current `fallback` field in
`claim_catalogue.json` is not authoritative.

## Control set (audit L7) — separate file, same fields

`claim_control_template.json`: fact-checked **true** claims from the same outlets and
window (a fact-check that *confirms* a claim, or a widely-reported true event). Needed
so survival of false claims can be compared against survival of true content on the
same pages in the same weeks. Without it, a short survival time cannot be read as
"Wikipedia removed a falsehood" rather than "the page churned during the war".

## Extended discovery still owed (audit L3) — needs network + reading

- Pahalgam-era searches (22 Apr – 6 May): the "operation sindoor" query misses these.
- Page through the full DFRAC tag (only the first page was read: 3 lines).
- PIB fact-check listing (0 lines so far; the May PDF had no extractable text).
- Add AFP/Reuters fact-checks and at least one Pakistani fact-checker (e.g. Soch Fact
  Check) so the source pool is not exclusively Indian.

## Event types (5 November 2026) — draft, not signed

Five kinds of event. A statement gets one. The assignment is
`event_types_2026-11-05.json`. `user_verified` is false.

1. **pahalgam** — the Pahalgam attack and who was blamed.
2. **strikes** — strikes, damage, and the home front.
3. **air_war** — aircraft, pilots, and losses.
4. **leaders** — leaders, admissions, and surrender.
5. **ceasefire** — the ceasefire, diplomacy, and foreign roles.

## When a fact-checker and the Wikipedia sentence disagree

An attributed sentence ("Pakistan said") is not the page stating the claim.
A sentence the page calls false is not the page stating the claim.
A fact-check marked `disputed` is in neither the true group nor the false group.
Only `stated as fact` opens a longevity episode. This is the working rule for the
5 November pass. The meeting did not finalize it.

## What counts as a true claim

A true claim needs a quote, stored before anyone searches Wikipedia, from either:

- both governments' own statements, or
- two international wires.

Reuters returned HTTP 401 and AP returned HTTP 403 on 5 November 2026. The draft
`true_claims_2026-11-05.json` uses BBC News and The Guardian instead, and it says
so. That is two international newsrooms, not two wires. A row with one source
stays out of the comparison. `user_verified` is false.
