# Tales of Two Sides

Paper title for the Social Computing project (Plaksha, Monsoon 2026). Repository name: **encyclopedia-at-war**. Local folder may still be `social_computing`.

The study follows the two sides of the May 2025 India–Pakistan conflict onto Wikipedia: who undid whose edit, and how long a fact-checked false statement stayed on the page.

**Spec:** [docs/design/PROJECT.md](docs/design/PROJECT.md) · **State:** [docs/status/PROGRESS.md](docs/status/PROGRESS.md)

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pytest -q
```

Optional: `export EAW_CONTACT='you@college.edu'` so the Wikipedia User-Agent includes a real email.

## Stage-0 pilot

```bash
.venv/bin/python -m src.runs.pilot
```

That will, in order:

1. Re-verify §5 resources (F10) → `data/derived/pilot/f10_resource_checks.json`
2. Collect 5 English seeds × hi/ur langlinks, stitch redirects/moves
3. Build a mini English revert network, citation table, pageview/edit ratios
4. Scope a claim catalogue from **fetched** BOOM/AltNews/DFRAC/PIB URLs (F1)
5. Keyword-match those titles with second-precision timestamps (F2/F3)

Raw revisions stay in `data/raw/` (gitignored, contains usernames). The editor map `data/derived/editor_map.json` is gitignored. Derived tables are pseudonymized.

## Layout

Design and status notes are under `docs/`. Code and outputs are grouped by stage:

| Path | What it holds |
|---|---|
| `src/` | Library: download, matching, networks, citations |
| `src/runs/` | Entry points: `pilot`, `week5`, `week6`, `week7`, `rq1_rebuild`, `fetch_labels`, `talk_network`, `hindi_overlap`, `soch_census`, `code_soch`, `recall_check`, `baseline_article`, `wikidata_labels` |
| `data/derived/pilot/` | Stage-0 tables |
| `data/derived/corpus/` | Frozen article list |
| `data/derived/claims/` | Fact-check census and catalogue |
| `data/derived/week5/` `week6/` `week7/` | That week's tables |
| `figures/pilot/` `week5/` `week6/` `week7/` `tales/` | That week's figures, and the Tales of Two Sides revert figure |
| `figures/real/` | Pilot figures kept as real measurements |
| `proposal/` | Slides |

## Hard rules

- Public data only. Editors become `Editor_001` at ingestion.
- Do not invent fact-check claims. The user verifies the catalogue and every match.
- Controversial findings follow `docs/design/PROJECT.md` §10 before they appear in any slide.

## Tests

```bash
.venv/bin/pytest -q
```
