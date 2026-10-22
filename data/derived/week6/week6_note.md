# Week 6 RQ1 note

> **AUDIT CORRECTION (2026-09-29):** the `refuted_publishable` verdict below is **WITHDRAWN**.
> H1 is **UNTESTED**, not refuted. The camp-alignment test cannot detect camps in principle here:
> only 8 of 111 revert-tied editors carry a national signal, Louvain on negative (revert) ties
> groups antagonists into the *same* community, no null model was run, and the 21 communities are
> not distinguishable from a degree-preserving random graph (modularity 0.665 vs null mean ~0.695).
> A between-group revert test with a power simulation and an `inconclusive` verdict replaces this
> (see `src/week6.py` v2 and the corrected roadmap). Numbers below are retained for the record only.

Same English arena as Week 5. Cluster shares only. No person is called a nationalist.
Editing hour cannot separate India and Pakistan.

- H1: refuted_publishable (`week6_rq1.json` → `h1.h1`)
- Communities of size at least 2: 21 (`week6_rq1.json` → `community_count_size_at_least_2`)
- Aligned communities: 0 (`week6_rq1.json` → `alignment.observed_aligned_communities`)
- Alignment p-value: 1.0 (`week6_rq1.json` → `alignment.pvalue`)
- Main k-core k: 3 (`week6_rq1.json` → `k_core.max_k`)
- Main k-core editors: 16 (`week6_rq1.json` → `k_core.core_nodes`)
- Editors on both articles: 84 (`week6_rq1.json` → `bipartite.editors_on_both_articles`)

~~No national clustering of that kind. The revert graph is a small core plus many editors who revert nobody. That is still a result.~~ **(Withdrawn — see audit correction above. "No clustering" cannot be concluded from a test that had no power to detect clustering.)**
