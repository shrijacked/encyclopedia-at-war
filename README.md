# Tales of Two Sides

Editor conflict on Wikipedia during the May 2025 India–Pakistan conflict.

**Shrijak Kumar** · Social Computing, Plaksha University, Monsoon 2026

The war began with the 22 April 2025 attack in Pahalgam and ran through the 7–10 May strikes and the ceasefire. Both sides put claims into public view. This repository follows those claims onto Wikipedia, in English, Hindi, and Urdu: who undid whose edit, whose news the pages cite, and how long a fact-checked sentence stayed on the page.

The paper is [paper/ieee/tales.pdf](paper/ieee/tales.pdf). The plain-language draft is [paper/TALES.md](paper/TALES.md). The full design is [docs/design/PROJECT.md](docs/design/PROJECT.md).

## Questions

| | Question | What is measured |
|---|---|---|
| RQ1 | Who fought | Revert ties and talk-page replies on the English pages. A side label is used only when it is already public on-wiki. |
| RQ2 | How long a sentence lasted | How long a fact-checked false sentence stayed stated as fact, next to sentences that were not flagged false. |
| RQ3 | Whose news is cited | Cited sites on the Hindi and Urdu pages, split by event type. A nationality table is published only when the unknown share is low enough. |
| RQ4 | Translation or a second draft | Whether the Hindi and Urdu pages were written during the war, or pasted from English afterwards. |
| RQ5 | Readership | Views next to edits. This is a count, not a camp test. |

A keyword inside a debunk is not treated as the page stating the claim. A group smaller than 10 is reported as a count, not a test.

## Repository

| Path | What it holds |
|---|---|
| [paper/](paper/) | Conference draft, IEEE source, and the Overleaf bundle |
| [proposal/](proposal/) | Slides (`tales_of_two_sides.pptx`) and the script that builds them |
| [figures/tales/](figures/tales/) | Figures used in the paper and the talk |
| [src/](src/) | Download, matching, networks, citations, sentences, survival |
| [src/runs/](src/runs/) | Scripts that write a dated table or a figure |
| [data/derived/](data/derived/) | Pseudonymized tables: corpus, claims, networks, topics |
| [tests/](tests/) | Tests for the measurements |
| [docs/design/](docs/design/) | Spec, rationale, and the ethics memo |
| [docs/status/](docs/status/) | Running state and the stage-0 pilot report |
| [docs/literature/](docs/literature/) | Reading list |

Raw revision dumps stay in `data/raw/` and are not in git. They contain account names. The editor map, `data/derived/editor_map.json`, is also left out. Derived tables use `Editor_001` and the rest of that series.

## Setup

Python 3.9 or newer.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pytest -q
```

Wikipedia returns 403 without a descriptive User-Agent. Set a contact address before any live download:

```bash
export EAW_CONTACT='you@college.edu'
```

Requests are cached under `data/cache/` and paced at about one every 1.25 seconds.

The stage-0 pilot checks the data sources, collects the English seeds and their Hindi and Urdu language links, and writes the first tables:

```bash
.venv/bin/python -m src.runs.pilot
```

Later scripts live in `src/runs/`. Each one reads stored files and writes a dated JSON or a figure. They do not need to be run in week order if the derived tables are already present.

## Data rules

- Public Wikipedia revisions, talk pages, logs, pageviews, and published fact-checks only.
- No account names in write-ups. No inferred age or city.
- Fact-check sentences come from the fetched Alt News, BOOM, DFRAC, and PIB pages. They are not invented.
- A result that could be read as a national accusation is flagged in [docs/design/PROJECT.md](docs/design/PROJECT.md) before it goes on a slide. The short version is [docs/design/ethics-memo.md](docs/design/ethics-memo.md).

## Further reading

- [docs/design/PROJECT.md](docs/design/PROJECT.md) — questions, data, and method
- [docs/design/RATIONALE.md](docs/design/RATIONALE.md) — why this case
- [docs/literature/REFERENCES.md](docs/literature/REFERENCES.md) — related work
- [docs/status/PROGRESS.md](docs/status/PROGRESS.md) — what has been run, and what is still unsigned
