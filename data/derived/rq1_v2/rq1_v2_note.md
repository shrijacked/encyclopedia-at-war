# RQ1 v2 note (audit L9 rebuild)

Full 62-page English core, event window, instant-based phases (IST event times).
Co-edit ties are same-article edits within 24h, not whole-article cliques.
Descriptive only. Camp verdict: see camp_test_v2.json. No camp labels here.

- Core pages with event-window revisions: 61 (`rq1_v2.json` -> `n_core_pages_with_event_revisions`)
- Revert nodes: 1646 (`rq1_v2.json` -> `revert.nodes`)
- Revert edges: 481 (`rq1_v2.json` -> `revert.signed_revert_edges`)
- SHA1 reverts (raw): 658 (`rq1_v2.json` -> `revert.sha1_reverts`)
- Co-edit (<=24h) nodes/edges: 1646/47183 (`rq1_v2.json` -> `coedit`)
- Community count vs degree-preserving null (modularity z): -1.3961930048648772 (`rq1_v2.json` -> `community_null_model.z_score`)

Per-day edit rate by phase:
- buildup (2025-04-22T00:00:00Z..2025-05-06T19:35:00Z, 14.816d): 2627 edits, 177.31/day (`rq1_v2.json` -> `phases_instant.buildup`)
- war (2025-05-06T19:35:00Z..2025-05-10T11:30:00Z, 3.663d): 2514 edits, 686.29/day (`rq1_v2.json` -> `phases_instant.war`)
- after_ceasefire (2025-05-10T11:30:00Z..2025-06-30T23:59:59Z, 51.521d): 4469 edits, 86.74/day (`rq1_v2.json` -> `phases_instant.after_ceasefire`)
