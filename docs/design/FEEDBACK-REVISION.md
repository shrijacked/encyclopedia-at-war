# Feedback → Revision Map (Prof meeting, late Aug 2026)

Each feedback point from the meeting notes, how it was interpreted, what changed in [PROJECT.md](PROJECT.md), and what still needs the prof's confirmation. Items marked ⚠️ are interpretations of ambiguous notes — **confirm these with the prof before Week 3**.

## RQ2 (misinformation survival)

| # | Prof's note | Interpretation | Change made |
|---|---|---|---|
| F1 | "take 100 fact checked chunks from ind pak" | Scale the claim catalogue from 25–40 to **~100 fact-checked claims**, covering both India-targeted and Pakistan-targeted falsehoods | PROJECT.md §7.3: target = 100 claims pooled from BOOM + AltNews + DFRAC + PIB *individual* fact-checks (Apr 22–Jun 30, 2025), not just summary reports. Honest fallback documented: if <100 text-encodable claims exist, report the full census of what exists (the count itself is a finding) |
| F2 | "maybe indian cases would last forever yeah?" | Hypothesis: in-group-flattering claims on Indian-dominated editions may **never be removed** — infinite survival | New **H2c ("immortal claims")**: report the *still-alive rate* — fraction of claims still present ~16 months later — by edition and claim valence, alongside the KM curves (right-censored observations are exactly what KM handles) |
| F3 ⚠️ | "analyze avg high in the last 24 hrs" | Two readings, both added: (a) **first-24-hours dynamics** — what share of claims is contested/removed within 24h of insertion (most Wikipedia correction happens fast; the tail is the story); (b) **per-24h editing intensity** (average and peak edits per day per article) as the attention covariate in the Cox model | §7.3: 24h-survival checkpoint + daily-intensity covariate. **Ask prof which he meant** — or whether he meant average *half-life* |
| F4 | "Be careful for controversial results flag them specifically and investigate properly" | Any politically sensitive finding (e.g., "pro-India claims survive longer on Hindi Wikipedia") gets a special handling protocol before it is reported anywhere | New **Controversial-Findings Protocol** in §10: flag → re-verify matching by hand → run all robustness variants → seek alternative explanations (attention, protection status, timing) → review wording with instructor **before** any presentation |
| F5 | "what datasets time scale time to verify" | Document each dataset's time window and the verification effort it needs | §5 now states time windows (main window Apr 22–Jun 30, 2025; survival tracked to Sep 2026) and per-dataset verification cost; the Stage-0 pilot (§6) produces the verification-time estimate empirically |
| F6 | "We can only take public info" | Reaffirm public-data-only scope | Already the design (§10); restated explicitly: only public revision histories, public talk pages, public logs, published fact-checks. Nothing requiring accounts, private data, or human subjects |
| F7 ⚠️ | "identify 5-6 I/ps or maybe the number is on you to decide" | Read as 5–6 flagship **incidents/case studies** traced end-to-end | §7.3: 5–6 case-study claims (candidates: Rafale/jet-loss counts, "Karachi port attack," airbase-damage claims, ceasefire-credit claims, AI-generated video items, Kirana Hills rumor) — each traced insertion→contest→resolution across all three editions with talk-page context. Final number ours to decide, as he said. **Confirm "I/ps" meant incidents/case studies** |
| F8 ⚠️ | "300-400 articles on each editors/evals? or whatever that is" | Read as: expand the article universe to **300–400 articles** (likely "on each edition") | §5: article set scaled from ~60 to 300–400 en articles via wider snowball (all pages with May-2025 pageview spikes + category crawl), with hi/ur mapped via langlinks (hi/ur will have far fewer — that asymmetry is itself RQ5 data). Gated on the Stage-0 pilot confirming per-article processing cost. **Confirm he meant article count** |
| F9 ⚠️ | "Micronal -> result" | Read as "micro-analysis → result": produce a small end-to-end pilot result **before** scaling | This is now **Stage 0** (§6, Weeks 1–2): 5 articles × 3 editions × 10 claims run through the entire pipeline to a mini-result. **Confirm reading** |
| F10 | "Verify all the resources again pls" | Re-verify every listed resource | **Done 1 Sep 2026, all pass:** en main article live via XTools (3,922 revisions / 361 editors); hi + ur articles confirmed via langlinks API (33 language editions; exact titles recorded in §5); Shi et al. arXiv:2509.18403 exists; `mwreverts` 0.1.5 on PyPI; WikiWho service HTTP 200; BOOM report confirmed — exact title *"BOOM Report: Recycled Footage And AI Fueled Operation Sindoor Disinfo"*, June 4, 2025. Langlinks: direct API count on 1 Sep confirms **38** editions (an intermediate summarized check misreported 33 — corrected) |

## RQ3 (citation networks)

| # | Prof's note | Interpretation | Change made |
|---|---|---|---|
| F11 | "there's something about the media of each nation - they might cite/refer the info they like… if india is critiquing pak it won't ever cite that thing" | Two sharper hypotheses about **cross-national citation behavior**: editions *avoid* the adversary's media entirely, and when they do cite it, it's to *attribute* a claim ("Pakistan claimed…") rather than to *support* a fact | New **H3c (avoidance):** cross-national citation-rate matrix (en/hi/ur × Indian/Pakistani/international outlets) — hi cites Pakistani media ≈ never, ur cites Indian media ≈ never, en cites both. New **H3d (attribution vs. endorsement):** classify each adversary-media citation's function (attribution / endorsement / debunk-target) — LLM-assisted with a human-validated sample. Prediction: adversary citations are near-exclusively attributional |

## General process feedback

| # | Prof's note | Interpretation | Change made |
|---|---|---|---|
| F12 | "there must be some sort of sample analysis… maybe if we can get more data / or if the same dataset is sufficient… then we map the rq (or modify if needed)… check the dataset maybe" | Required flow: **RQ → investigate with dataset + methodology → check the dataset actually has the needed features → then lock or modify RQs** | New **Stage 0 pilot** (§6, §8 Weeks 1–2) with an explicit **RQ × dataset-feature checklist** (§7.5). RQs are formally *provisional until the Week-2 pilot gate*; each RQ has its feature requirements listed and is confirmed/modified based on what the pilot finds |
| F13 | "why is hindi so less in number?" (prof's observation) | The Hindi-activity gap is promoted from a side-observation to a question the project must address | New **RQ5**: why does Hindi Wikipedia — with ~600M potential readers — have 8 editors on its main conflict article vs. English's 361? Measured via observable proxies: hi-article pageviews vs. edit counts (readers-without-editors ratio), cross-wiki behavior of India-linked editors (do they edit en instead of hi?), translation-dependency of hi content (RQ4), plus secondary literature on English dominance of the Indian internet |
| F14 ⚠️ | Student's own hypothesis: "urban and younger people are the ones who read English newspaper and they're older too? Idk why I put this hypothesis" | Demographic explanation for RQ5: India's Wikipedia-editing class operates in English (urban, English-educated), so editing attention drains to en | **Partially untestable — flagged honestly in §7.5:** editor age/urbanity is *not observable* from public Wikipedia data, so this can never be tested directly (and doing so would violate F6). What we CAN do: (a) test the *behavioral* core — India-associated editors preferentially edit en over hi (cross-wiki contribution patterns, public); (b) cite secondary survey data (Indian internet language-use studies, Wikimedia community surveys) in the discussion section. Recommend to prof: keep it as a *discussion-level interpretation*, not a tested hypothesis. The note's internal contradiction ("younger… and they're older too") suggests it needs one more conversation |

## Open questions for the prof (take to next meeting)

1. **F3:** "avg high in the last 24 hrs" — did you mean (a) claim survival within the first 24h after insertion, (b) average/peak daily editing intensity, or (c) average half-life of claims?
2. **F7:** "5-6 I/ps" — confirmed as 5–6 flagship incidents/case studies?
3. **F8:** "300-400 articles on each" — article-corpus size per edition, correct? (Hindi/Urdu won't have 300 conflict articles — is en-only scale-up + full hi/ur coverage acceptable?)
4. **F9:** "Micronal -> result" — confirmed as micro/pilot analysis first?
5. **F14:** the demographic hypothesis can only be a discussion point, not a tested claim (no age/urbanity data in public Wikipedia records) — OK to scope it that way?
6. **F1:** if fewer than 100 text-encodable fact-checked claims exist across all four fact-checkers, is a full census (e.g., ~60 claims + the penetration-rate finding) acceptable?

## Student lock (2026-09-22)

Shrijak approved these readings on 2026-09-22. He reported the same day that the professor agreed to them in conversation. The repo has no written countersignature. Code uses these readings from this date.

| Item | Locked reading |
|---|---|
| F3 | First-24h survival is primary. Daily edit intensity is the attention covariate. Half-life is a Kaplan–Meier output, not a third study. |
| F7 | Six case studies if each can be traced end to end. Stop at five if the sixth is visual-only. Both valences, three editions. |
| F8 | Metadata on the wide set. Full text on about 60 event-core articles. Not 300–400 full histories. |
| F9 | The Stage-0 pilot is the micro-analysis. It is done. |
| F14 | Age and city stay discussion-only. The testable piece is whether India-linked editors write English instead of Hindi. |
| F1 | Aim for 100 text claims. If the census is smaller, take every text-encodable claim and report penetration. Do not pad with videos. |

## What did NOT change

The core design survives the feedback intact: English-as-arena network analysis (RQ1), fact-check-anchored survival analysis (RQ2), citation skew (RQ3), hi/ur dependency (RQ4), ethics protocol, de-scope ladder, and backup plan. The feedback *scaled* RQ2 (100 claims, case studies, 24h dynamics), *sharpened* RQ3 (avoidance + attribution hypotheses), *added* RQ5 (the Hindi gap), and *front-loaded* a pilot gate before anything is locked.

## Feedback round 2 (early Sep 2026)

| # | Prof's note | Interpretation | Change made |
|---|---|---|---|
| F15 | "map RQs to dataset" | An explicit, single-page RQ → dataset → fields → transformation → decision-rule map | **RQ-DATA-MAP.md** created — every RQ mapped to a pilot-verified dataset file in the repo, with the exact statistic and a pre-agreed figure per RQ |
| F16 | "start doing some things/plots… knowing how the possible results would look like… some graphs that i can show" | Produce real plots where data allows NOW, and watermarked projection mockups showing the expected shape of every headline result | 2 REAL figures (`figures/real/`): RQ5 readers-vs-editors scatter (a real result already), RQ3 coverage diagnostic. 3 PROJECTIONS (`figures/projections/`): RQ1 camps-and-brokers network, RQ2 survival curves with 24h line + immortal-claims plateaus, RQ3 skew heatmap — all diagonally watermarked "SIMULATED DATA — NOT RESULTS" per F4/Rule-2 discipline |
| F17 | "solidify and make things intact… no more confusions, now we get going" | Freeze datasets, fix one pre-agreed figure per RQ, fix analysis order, add nothing without a gate | "Solidified — no more pivots" section in RQ-DATA-MAP.md; Week-9 progress = replacing projection figures with real ones, same axes/statistics |
