# Encyclopedia at War

Stage-0 pilot for a Social Computing project (Plaksha, Monsoon 2026): Wikipedia editor conflict, national sourcing, and survival of fact-checked misinformation during the May 2025 India–Pakistan conflict.

Repository name: **encyclopedia-at-war**. Local folder may still be `social_computing`.

**Spec:** [PROJECT.md](PROJECT.md) · **Feedback map:** [FEEDBACK-REVISION.md](FEEDBACK-REVISION.md) · **State:** [PROGRESS.md](PROGRESS.md)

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

Course files stay at the repo root (`PROJECT.md`, `PROGRESS.md`, `FEEDBACK-REVISION.md`). Code and outputs are grouped by stage:

| Path | What it holds |
|---|---|
| `src/` | Library: download, matching, networks, citations |
| `src/runs/` | Entry points: `pilot`, `week5`, `week6`, `week7` |
| `data/derived/pilot/` | Stage-0 tables |
| `data/derived/corpus/` | Frozen article list |
| `data/derived/claims/` | Fact-check census and catalogue |
| `data/derived/week5/` `week6/` `week7/` | That week's tables |
| `figures/pilot/` `week5/` `week6/` `week7/` | That week's figures |
| `figures/real/` `figures/projections/` | Deck figures. Projections are simulated |
| `proposal/` | Slides |

## Hard rules

- Public data only. Editors become `Editor_001` at ingestion.
- Do not invent fact-check claims. The user verifies the catalogue and every match.
- Controversial findings follow PROJECT.md §10 before they appear in any slide.

## Tests

```bash
.venv/bin/pytest -q
```
