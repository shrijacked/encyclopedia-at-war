# Encyclopedia at War

### Editor Conflict Networks, National Sourcing, and the Survival of Fact-Checked Misinformation on Wikipedia during the May 2025 India–Pakistan Conflict

**Course:** Social Computing (5th sem, Plaksha University, Monsoon 2026) · **Weight:** Project 80%
**Companion document:** [RATIONALE.md](RATIONALE.md) — how and why this idea was selected.

---

## 1. One-paragraph pitch

The May 2025 India–Pakistan conflict (Pahalgam attack → Operation Sindoor → ceasefire) produced one of the most intense documented misinformation storms in South Asian history — and it all had to be written down, in real time, on "the encyclopedia anyone can edit," simultaneously in English, Hindi, and Urdu. This project uses Wikipedia's complete public revision record to answer: **where does the epistemic fight actually happen when a two-sided nationalist information war hits a crowdsourced knowledge institution, and how long does fact-checked war misinformation survive inside it?** English Wikipedia is analyzed as the high-attention *arbitration arena* (360+ editors, 298 reverted edits, a 6,796-revision talk page on the main article alone — verified via live API); Hindi and Urdu editions as *low-attention dependencies* (8 and 13 editors on their main articles) where, per hypothesis, false claims survive longest. The external ground truth — a luxury misinformation research almost never has — is the itemized catalogue of false claims debunked in real time by BOOM Live, AltNews, DFRAC, and PIB Fact Check.

## 2. Research questions and hypotheses

**Master RQ.** When a two-sided nationalist information war strikes a multilingual crowdsourced encyclopedia, where does the epistemic conflict concentrate, and how long does externally fact-checked misinformation survive, per language edition?

| ID | Question | Hypothesis | Method family |
|---|---|---|---|
| **RQ1** (Arena structure) | On English conflict articles, does the editor revert network polarize into two national camps, or is conflict brokered by a neutral core of policy-enforcing veterans? Camp alignment inferred **only** from public on-wiki signals (home-edition activity, editing-hour circadian profiles, self-declared userboxes). | **H1:** Signed-network analysis reveals two antagonistic clusters bridged by a high-betweenness broker core with long pre-conflict tenure. | SNA: signed revert networks, community detection, k-core, brokerage |
| **RQ2** (Misinformation survival) | For **~100** false claims catalogued by BOOM/AltNews/DFRAC/PIB (Apr 22–Jun 30, 2025): what is survival time from insertion to stable removal, per edition — including within the **first 24 hours** after insertion, and including claims **never removed at all**? | **H2a:** Survival is inversely related to editor attention — longest on Hindi/Urdu, shortest on English. **H2b:** Claims flattering an edition's national in-group survive longer in that edition. **H2c ("immortal claims"):** a measurable fraction of in-group-flattering claims on low-attention editions is *still live* ~16 months later (still-alive rate reported by edition × valence). | Survival analysis: Kaplan–Meier, Cox regression, 24h-checkpoint, still-alive census + **5–6 flagship case studies** traced end-to-end |
| **RQ3** (Sourcing) | Do citation networks show national-media skew per edition — and do editions **avoid citing the adversary nation's media**, or cite it only to attribute claims rather than support facts? On English, are insertions of unreliable/state-affiliated sources reverted faster than international wire sources? | **H3a:** hi skews Indian outlets, ur skews Pakistani outlets, en converges to international sources over time. **H3b:** Unreliable-source insertions on en have shorter half-lives. **H3c (avoidance):** cross-national citation-rate matrix shows hi cites Pakistani media ≈ never, ur cites Indian media ≈ never. **H3d (attribution vs. endorsement):** when adversary media *is* cited, its function is near-exclusively attribution ("Pakistan claimed…"), not factual support. | Bipartite article–domain networks + survival + citation-function classification (LLM-assisted, human-validated) |
| **RQ4** (Dependency, secondary) | Are the Hindi/Urdu editions independent narratives or downstream translations of English? | **H4:** High text overlap with machine-translated en versions + positive insertion lag → dependency, not parallel reality. | Embedding/n-gram overlap, lag analysis |
| **RQ5** (The Hindi gap, explanatory) | Why does Hindi Wikipedia — ~600M potential readers — muster 8 editors on its main conflict article vs. English's 361? | **H5:** India's editing attention drains to English: hi articles have high *pageviews* but near-zero *edits* (readers-without-editors), and India-associated editors demonstrably edit en over hi (public cross-wiki contribution patterns). Demographic explanations (urban/English-educated editor class) enter the **discussion only** — editor age/urbanity is not observable from public data (see §7.5). | Pageview-to-edit ratios, cross-wiki editor behavior, secondary survey literature |

**Why it can't come up empty:** if far fewer than the targeted ~100 catalogued claims ever entered Wikipedia text, the headline becomes *"Wikipedia's filter at the door"* — measuring what fraction of a documented misinformation storm penetrated the encyclopedia at all. Every branch yields a reportable finding.

> **Status: RQs are provisional until the Week-2 pilot gate** (Stage 0, §6). Per instructor feedback, each RQ is checked against the dataset's actual features on a small sample before being locked or modified — the RQ × feature checklist is in §7.5. Feedback traceability: [FEEDBACK-REVISION.md](FEEDBACK-REVISION.md).

## 3. The gap (verified August 2026)

1. **No published study of any Wikipedia edition's coverage of the May 2025 conflict exists.** Searches return only military-strategy papers, TV-news disinformation studies, and one cyber-warfare arXiv paper — none touch Wikipedia editing.
2. **No study anywhere measures survival of externally fact-checked misinformation on Wikipedia.** Closest: Shi et al. 2025 (arXiv:2509.18403) — Kaplan–Meier survival of *retracted-paper citations* on English Wikipedia (median 3.68 years). Same method, different domain, English-only, no conflict. It proves the method publishes and leaves this application open.
3. The wartime-Wikipedia literature exists but is **Europe-focused and misses this design**: Dammak & Lemmerich (Wiki Workshop 2023) compared ru/uk/en *activity and revert rates* only — no misinformation ground truth, no citation networks; "Wikipedia in Wartime" (CSCW 2025) is qualitative interviews.
4. **Novelty pillars (post-verification):** (a) first study of this event; (b) first fact-check-anchored misinformation survival analysis on Wikipedia; (c) first Global-South / South-Asian language-pair wartime case; (d) the attention-asymmetry framing (arena vs. low-attention dependencies).

> ⚠️ **Known correction from verification:** do *not* claim "first adversary-pair edition comparison during a live war" (Dammak & Lemmerich did ru/uk/en). And the original three-parallel-revert-networks design is dead on arrival — Hindi/Urdu have single-digit reverts. The design below already incorporates the pivot: **English = arena; Hindi/Urdu = low-attention conditions.**

## 4. Closest related work (all verified to exist — starting reading list & presentation material)

| Paper | Venue/Year | Relation |
|---|---|---|
| Keegan, Gergle & Contractor — *Staying in the Loop: Wikipedia's Breaking News Collaborations* | WikiSym 2012 | Canonical breaking-news editor-network method this project updates (English-only, pre-2015) |
| Twyman, Keegan & Shaw — *Black Lives Matter in Wikipedia* | CSCW 2017 | Contested-event collaboration; single-sided movement, English-only |
| Yasseri, Spoerri, Graham & Kertész — *The Most Controversial Topics in Wikipedia* | Global Wikipedia 2014 / arXiv:1305.5566 | Multilingual revert-based controversy measurement; static, pre-2015 |
| Rogers & Sendijarević — *Neutral or National Point of View? Srebrenica across language versions* | Wikipedia Academy 2012 | The national-POV thesis this project quantifies |
| Dammak & Lemmerich — *Effects of the Russo-Ukrainian War on ua/ru/en Wikipedia editor activity* | Wiki Workshop 2023 | **Closest design**; activity/reverts only, no ground truth, no citations |
| *Wikipedia in Wartime* (Russia–Ukraine articles) | CSCW 2025 / arXiv:2409.02304 | Qualitative complement; establishes wartime Wikipedia as live CSCW agenda |
| Kharazian, Starbird & Hill — *Governance Capture in Self-Governing Communities* (Balkan Wikipedias) | CSCW 2024 | Nationalist capture of small editions → motivates the low-attention-vulnerability hypothesis |
| Shi, Yu, Romero & Horvát — *Persistence of Retracted Papers on Wikipedia* | arXiv:2509.18403 (2025) | **Nearest methodological analog** — survival of bad content vs. external ground truth |
| Baigutanova et al. — *Reference Reliability across Language Editions* | CIKM 2023 | Cross-lingual unreliable-source persistence; platform-wide, not event-scoped |
| *Language-Agnostic Modeling of Source Reliability on Wikipedia* | ACM TWEB 2025 / arXiv:2410.18803 | Ready-made domain-reliability scores → features for RQ3 |

These ten papers also cover the course's **paper-presentation (20%)** requirement with directly project-relevant choices.

## 5. Data (all resources re-verified live on 1 September 2026 — per instructor request)

**Time scale of the data:** primary event window Apr 22 – Jun 30, 2025 (Pahalgam attack → conflict → extended fact-check window); survival outcomes tracked through data-collection date (~Sep 2026, i.e., ~16 months of observation); article histories complete and stable (main en article: created May 6, 2025, 3,922 revisions / 361 editors as of the 1 Sep 2026 re-check).

| Source | Contents | Access notes (empirically tested) |
|---|---|---|
| MediaWiki Action + REST APIs (en/hi/ur.wikipedia.org) | Full revision histories, talk pages, langlinks, protection/move/block logs, global-user info | Free, keyless. **403 without a descriptive User-Agent; 429 on bursts → pace ~1 req/s, cache locally** |
| Wikimedia XML dumps (dumps.wikimedia.org) | Full revision *text* (pages-meta-history slices, Special:Export) | No rate limits; hiwiki/urwiki full-history dumps < 5 GB compressed each |
| Python tooling | `mwreverts` 0.1.5 (SHA1 identity reverts, language-agnostic), `mwxml`, `mwclient`, `mwparserfromhell`; WikiWho/WhoColor at wikiwho.wmcloud.org (en-only token authorship) | All verified on PyPI / live |
| Fact-check catalogues | BOOM Live report (**re-verified 1 Sep 2026:** *"BOOM Report: Recycled Footage And AI Fueled Operation Sindoor Disinfo"*, June 4, 2025 — 68% of May fact-checks conflict-related) **plus individual fact-check articles** from BOOM, AltNews, DFRAC, PIB Fact Check, Apr 22–Jun 30 window | Public, citable. **Target: ~100 claims** (instructor). BOOM has one dedicated summary report, so reaching 100 requires pooling the four outlets' individual fact-checks; if <100 text-encodable claims exist, take the full census and report the count itself as a finding |
| Meta-artifacts | `Talk:2025 India–Pakistan conflict` (6,796 revisions), protection logs, move logs, WP:Perennial sources list (machine-readable) | **History stitching required:** article renamed standoff→conflict; "Operation Sindoor" is a 48-edit redirect |
| Pageviews API | Attention time series per article per edition | Free, for article-set validation and attention covariates |

**Verified article-set seed (en):** 2025 India–Pakistan conflict (3,922 edits / 361 editors as of 1 Sep 2026 re-check), 2025 Pahalgam attack (2,160 / 330 / 87 reverted), Dassault Rafale (7,609 edits), Indus Waters Treaty (1,509), PL-15 (503), Pakistan and state-sponsored terrorism (1,109). Langlinks re-verified by direct API count (1 Sep 2026): main article exists in **38** language editions (an earlier summarized check misreported 33); hi = *2025 भारत-पाकिस्तान संघर्ष*, ur = *پاک بھارت تنازعہ 2025ء*.

**Article-set scale (per instructor feedback):** expand from ~60 to **300–400 en articles** via wider snowball — category crawl, "main article" links, and *all* articles with May-2025 pageview spikes (weapons, airbases, personalities, treaties, fact-checking orgs). hi/ur mapped via langlinks; those editions will have far fewer conflict articles — that asymmetry is itself RQ5 data, not a defect. Scale-up is **gated on the Stage-0 pilot** confirming per-article processing cost; core analyses remain valid on the ~60-article core set if 300–400 proves too heavy.

**Scale:** ≈ 60K revisions + ≈ 7K talk posts on the core set; the 300–400-article expansion multiplies collection volume but most added articles are low-edit (metadata pass first, full text only where needed). Laptop-scale; no GPU (LLM use via API on small, human-validated subsets).

## 6. Architecture / pipeline

```mermaid
flowchart TD
    subgraph S0[Stage 0 · Pilot — 'micro-analysis → result']
        Z1[5 articles × 3 editions + 10 claims<br/>run through ENTIRE pipeline] --> Z2[RQ × dataset-feature checklist §7.5<br/>+ per-article cost estimate]
        Z2 --> Z3{Gate: lock, modify,<br/>or re-scope each RQ}
    end
    S0 --> S1
    subgraph S1[Stage 1 · Collection]
        A1[Define article set ~60 en articles<br/>snowball: categories, links, pageview spikes] --> A2[Map to hi/ur via langlinks]
        A2 --> A3[Download revision histories + text<br/>API @1req/s + dump slices]
        A3 --> A4[Talk pages, protection/move/block logs]
        A4 --> A5[Stitch histories across renames/redirects]
    end
    subgraph S2[Stage 2 · Preprocessing]
        B1[Parse: mwxml + mwparserfromhell] --> B2[Revert detection: mwreverts SHA1<br/>+ edit-summary regex + WikiWho en]
        B2 --> B3[Pseudonymize editors at ingestion<br/>drop bots, exclude oversighted]
    end
    subgraph S3[Stage 3 · SNA — RQ1, RQ4]
        C1[Editor–editor revert networks en<br/>signed negative ties] --> C2[Co-editing networks positive ties]
        C2 --> C3[Community detection Louvain/Leiden<br/>+ camp-alignment permutation tests]
        C3 --> C4[Broker/k-core/betweenness analysis<br/>+ Keegan-style editor–article bipartite]
        C4 --> C5[Temporal slices: buildup / war / post-ceasefire]
        C5 --> C6[Cross-edition editor overlap +<br/>hi/ur translation-dependency measure]
    end
    subgraph S4[Stage 4 · NLP/LLM — RQ3 + talk pages]
        D1[Extract cited domains per revision] --> D2[Label: country, perennial-sources,<br/>TWEB reliability scores]
        D2 --> D3[National-media-skew index<br/>per edition per week]
        D1 --> D4[Talk-page thread parsing<br/>LLM dispute classification + 200-thread<br/>human validation, Cohen's kappa]
    end
    subgraph S5[Stage 5 · Survival — RQ2]
        E1[Compile 25–40 claim catalogue<br/>BOOM/AltNews/DFRAC/PIB] --> E2[Claim→revision matching:<br/>keyword + LLM-assisted,<br/>100% human-verified]
        E2 --> E3[Insertion / contest / removal events<br/>per claim per edition]
        E3 --> E4[Kaplan–Meier by edition & valence<br/>Cox regression w/ covariates]
    end
    S1 --> S2
    S2 --> S3
    S2 --> S4
    S2 --> S5
    S3 --> F[Stage 6 · Integration, robustness,<br/>CSCW-format write-up + presentation]
    S4 --> F
    S5 --> F
```

**Dependency order (build sequence):** **Pilot →** Collection → Preprocessing → {SNA ∥ Citation-NLP ∥ Survival} → Integration. The three analysis strands are independent after Stage 2 — a delay in one never blocks the others. Nothing scales up until the Stage-0 gate passes (instructor's required flow: RQ → investigate with dataset + methodology → check the dataset has the features → lock or modify the RQ).

## 7. Method details

### 7.1 SNA (RQ1) — the Barabási-legible core
- **Networks:** per-article and pooled *directed signed* revert networks (negative ties) and time-windowed co-revision networks (positive ties) on English; nodes = pseudonymized editors.
- **Camp inference (public signals only):** cross-edition activity via global-user API (edits on hi/ur/other wikis), circadian editing-hour profiles as time-zone proxy, self-declared userboxes. Test community–camp alignment with **permutation null models** — never assert alignment from raw modularity.
- **Structure:** Louvain/Leiden on each layer; signed-network balance checks; k-core and betweenness to identify the hypothesized **broker core**; editor tenure (account age, pre-conflict edit count) as the veteran covariate.
- **Descriptives for course legibility:** degree distributions, component structure, network growth across the three temporal phases (Apr 22–May 6 buildup / May 7–10 war / post-ceasefire).

### 7.2 Citation networks (RQ3)
- Extract cited domains per revision → **bipartite article–domain networks** per edition over time.
- Label domains: country of outlet, WP:Perennial-sources reliability class, TWEB 2025 language-agnostic reliability score.
- Compute a weekly **national-media-skew index** per edition; for H3b, measure time-to-revert of revisions inserting unreliable vs. wire-service sources on en.
- **H3c (cross-citation avoidance):** build the 3×3 cross-national citation-rate matrix (edition × outlet nationality: Indian / Pakistani / international) and its evolution over the conflict phases. Prediction: near-zero adversary-media citation on hi and ur; en cites both sides.
- **H3d (attribution vs. endorsement):** for every citation of adversary-nation media, classify its *function* in the sentence it supports — **attribution** ("Pakistan claimed…", "according to Dawn…"), **endorsement** (cited as factual support), or **debunk-target** (cited as the thing being refuted). LLM-assisted classification against a written codebook, with a human-validated sample (≥150 citations double-coded, κ reported). Prediction: adversary citations are near-exclusively attributional — an edition will *report* the other side's claims but almost never *rely* on the other side's media for facts.

### 7.3 Misinformation survival (RQ2) — the novel contribution
- **Claim catalogue (Weeks 2–3, target set by instructor):** **~100 text-encodable claims** pooled from the *individual* fact-check articles of BOOM, AltNews, DFRAC, and PIB Fact Check over Apr 22–Jun 30, 2025 (jet-loss counts, airbase damage, "Karachi port attack," ceasefire credit, AI-video items, Kirana Hills rumor…), each with claim text, national valence (pro-India / pro-Pakistan / neutral), media type, fact-checker(s), provenance. *Honest fallback: if <100 text-encodable claims exist across all four outlets, take the full census — the penetration count is itself a finding.*
- **Matching:** keyword search over revision diffs + LLM-assisted semantic matching; **every match human-verified** (no unvalidated LLM judgments enter the survival data).
- **Events per claim per edition:** insertion revision → contest events (reverts, `{{cn}}` tags, talk mentions) → stable-removal revision; right-censor claims still present.
- **Analysis:**
  - Kaplan–Meier curves by edition and claim valence; Cox regression with covariates (edition attention = avg & peak edits per 24h window, page-protection status at insertion, claim type, source attached).
  - **First-24-hours checkpoint (instructor):** share of claims contested and share removed within 24h of insertion, by edition — Wikipedia's fast-correction regime vs. the long tail.
  - **Still-alive census (H2c, instructor's "last forever"):** fraction of claims still present at data-collection date (~16 months later), by edition × valence — the "immortal claims" table is a headline exhibit on its own.
  - Robustness: re-run excluding PIB (government-run) claims; re-run excluding single-fact-checker claims.
- **5–6 flagship case studies (instructor):** the most consequential incidents traced end-to-end across all three editions — insertion, who contested, talk-page fight, resolution — with timelines. Candidates: Rafale/jet-loss counts, "Karachi port attack," airbase-damage claims, ceasefire-credit claims, an AI-generated video item, Kirana Hills rumor. Exact number/selection decided after the catalogue exists.

### 7.4 NLP/LLM (talk pages + framing; secondary, droppable)
- Parse talk threads; LLM-classify dispute type (sourcing / neutrality-POV / nationalism accusation / procedure) against a written codebook; **200-thread double-coded validation set, report Cohen's κ** (student codes Hindi natively; Urdu via LLM translation with spot checks — Urdu talk corpus is only 18 revisions).
- Hindi/Urdu dependency (RQ4): sentence-embedding/n-gram overlap of hi/ur text with machine-translated en versions + insertion lag.

### 7.5 Stage-0 pilot, the RQ × feature checklist, and RQ5 (the Hindi gap)

**Pilot ("micro-analysis → result"):** Weeks 1–2, before anything scales — 5 articles × 3 editions + 10 catalogued claims run through the *entire* pipeline (download → reverts → mini-network → citations → claim matching → one KM curve). Output: a real mini-result, a per-article cost estimate (collection + verification time per unit), and the completed checklist below. Each RQ is then locked, modified, or re-scoped at the gate.

| RQ | Dataset feature required | How the pilot checks it |
|---|---|---|
| RQ1 | Enough reverts on en to form networks; camp signals (cross-wiki activity, editing hours, userboxes) retrievable | Build the mini revert network; pull global-user info for 20 editors |
| RQ2 | Claims findable in revision *text*; insertion/removal revisions identifiable; ≥ target claim count text-encodable | Match 10 claims end-to-end; measure hit rate and per-claim verification time |
| RQ3 | Citations extractable per revision; outlet nationality/reliability mappable; citation *sentences* recoverable for H3d | Extract + classify citations from the 5 pilot articles |
| RQ4 | hi/ur article text + revision timestamps sufficient for overlap/lag | Compute overlap for one article pair |
| RQ5 | Pageview API per edition; cross-wiki contribution data public | Pull pageview-vs-edit ratios for the 3 main articles |

**RQ5 method (instructor's observation: "why is Hindi so less in number?"):**
- **Readers-without-editors ratio:** pageviews vs. edit counts per article per edition — is hi read heavily but edited by almost nobody?
- **Attention drain (testable core of the demographic hypothesis):** for editors observably associated with India (public signals only — home-wiki, userboxes, editing hours), what share of their conflict-topic editing happens on en vs. hi? Public cross-wiki contribution records via the global-user API.
- **Dependency link:** RQ4's translation-overlap result feeds in — a bulk-translated hi article (176KB, 8 editors) is *consumption infrastructure*, not a community.
- **What we will NOT claim:** editor age, urbanity, or newspaper habits are unobservable in public Wikipedia data (and probing them would breach the public-info-only rule). The student's demographic hypothesis (English-educated urban editing class) is handled as a *discussion-level interpretation* supported by secondary sources (Indian internet language-use surveys, Wikimedia community surveys) — flagged as such to the instructor in [FEEDBACK-REVISION.md](FEEDBACK-REVISION.md) (open question 5).

## 8. Week-by-week plan (13 weeks)

| Week | Work | Gate / deliverable |
|---|---|---|
| 1 | **Stage-0 pilot, part 1:** 5 articles × 3 editions through the full pipeline (download → reverts → mini-network → citations); repo, pseudonymization scheme, ethics memo | Mini-result exists ("micro-analysis → result") |
| 2 | **Stage-0 pilot, part 2:** 10-claim matching trial; RQ × feature checklist (§7.5); per-article cost estimate | **GATE: lock/modify each RQ; review pilot outcome with instructor** |
| 3 | Full corpus download (300–400 en gated by pilot cost; all hi/ur conflict articles; talk + logs); stitch move histories; start claim-catalogue compilation | Corpus frozen |
| 4 | Finish **~100-claim catalogue** (four fact-checkers, Apr 22–Jun 30); revert detection + validation on 100 hand-checked reverts | Claim count known (fallback triggers if <100); detector agreement report |
| 5 | Revert + co-editing networks (en); temporal slices; Barabási descriptives | First network figures |
| 6 | Community detection; camp-alignment permutation tests; broker/k-core; editor–article bipartite | **RQ1 core results** |
| 7 | Citation extraction (all editions); domain labeling; skew time series; **H3c cross-national citation matrix** | RQ3a + H3c results |
| 8 | Claim→revision matching (100% human-verified); event logs per claim per edition | Matched claim table |
| 9 | Kaplan–Meier + Cox; **24h checkpoint; still-alive census (H2c)**; robustness excl. PIB / single-checker claims | **RQ2 results → MIDPOINT: a complete project exists** |
| 10 | **5–6 flagship case studies**; H3d citation-function classification (κ-validated); H3b revert-speed analysis | Case-study exhibits + RQ3 complete |
| 11 | RQ4 dependency analysis; **RQ5 Hindi-gap analysis** (pageview/edit ratios, attention drain); talk-page classification if time permits | RQ4 + RQ5 results |
| 12 | Integration; all robustness checks; **controversial-findings protocol pass (§10)**; freeze; CSCW-format write-up + figures; ethics section reviewed with instructor | Draft paper |
| 13 | Presentation + buffer | Final deliverables |

**De-scope ladder (drop in order under time pressure):** talk-page dispute classification → Urdu edition → H3b revert-speed analysis → RQ4 Hindi dependency strand. Instructor-requested items (100-claim catalogue, 24h/still-alive analyses, case studies, H3c/H3d, RQ5) are **not** on the ladder. **Irreducible core (done by Week 9):** en revert networks + fact-check-anchored survival analysis.

## 9. Risks and mitigations

| Risk | Status | Mitigation |
|---|---|---|
| hi/ur revert sparsity (hi: 27 edits/8 editors/0 reverts) | **Confirmed by live data** | Already designed around: hi/ur are low-attention *conditions* (survival, citation skew, dependency), never standalone networks; all network claims rest on verified-rich en data |
| Much May-2025 misinfo was visual (videos/AI images), may never enter article *text* | Real | Week-2 pre-screen for text-encodable claims (jet counts, strike claims dominated); if penetration is low, **that becomes the headline finding** |
| History fragmentation from page moves/merges | **Confirmed** (standoff→conflict rename; Operation Sindoor = redirect) | Follow move logs programmatically; stitch redirect histories; audit set completeness in Week 2 |
| API throttling | **Confirmed** (403 w/o User-Agent; 429 on bursts) | Descriptive User-Agent + contact email, 1 req/s, local caching, XML-dump fallback (no limits) |
| Urdu script barrier (student reads Devanagari, not Perso-Arabic) | Real | Urdu limited to script-light tasks (domain extraction, metadata, LLM-translated claim matching w/ spot checks); ur corpus tiny (~300 edits); droppable per ladder |
| LLM annotation validity (open problem field-wide) | Real | LLM only where human validation is affordable; survival matches 100% human-verified; 200-thread κ-reported validation; classification strand droppable |
| Ethics/legal sensitivity (nationalism attribution; ANI v. Wikipedia climate) | Real | See §10 — pseudonymization, community-level reporting, descriptive framing, instructor review |
| Fact-check catalogue selection bias (virality-driven) | Inherent | Pool 4 independent catalogues; code provenance; robustness excluding PIB; frame as survival of *prominent, debunked* claims |
| 100-claim target unreachable (BOOM has one dedicated report; the rest are scattered individual fact-checks) | Plausible | Pool individual fact-checks from all four outlets over the widened Apr 22–Jun 30 window; if <100 text-encodable claims exist, take the full census and report the count as a finding; flag shortfall to instructor at the Week-4 gate |
| 300–400-article scale-up too heavy for one student | Plausible | Metadata-first pass (edit counts, reverts) on the full set; full-text processing only on the active core; pilot's per-article cost estimate decides the final number at the Week-2 gate; ~60-article core is the guaranteed floor |
| Politically controversial findings mishandled | Design risk | Controversial-Findings Protocol (§10): flag → hand re-verify → robustness variants → alternative explanations → instructor review of wording before any presentation |

## 10. Ethics protocol

- Wikipedia contributions are published under CC BY-SA by editors expecting public scrutiny; revision analysis is a standard, typically IRB-exempt research genre. Nonetheless:
- **Pseudonymize all editors at ingestion** (`Editor_001`…); never link accounts to real identities; never name accounts in any write-up or presentation.
- Infer "national camp" **only from public on-wiki behavioral signals**, report **only at community/cluster level** — no individual is ever labeled a nationalist actor.
- Exclude oversighted/suppressed revisions; honor the project's descriptive framing ("what the networks did"), never accusatory.
- The topic is politically sensitive in India (ANI v. Wikimedia litigation): **instructor reviews the ethics section before any presentation**.
- Data handling: local storage only, no republication of raw editor-level data; released artifacts (if any) aggregate to network/statistical level.
- **Public information only** (instructor-affirmed scope): public revision histories, public talk pages, public logs, published fact-checks. No accounts, no private data, no human-subjects interaction, no attempts to infer unobservable demographics (age, location beyond public on-wiki signals).

**Controversial-Findings Protocol (instructor-mandated).** Any result that is politically chargeable — e.g., "pro-India claims survive longer on Hindi Wikipedia," "edition X sources from state-affiliated media" — is not reported casually. Required steps before such a finding appears in any draft or slide:
1. **Flag it explicitly** in the results log as controversial.
2. **Hand re-verify** every data point behind it (claim matches, revert attributions).
3. **Run all robustness variants** (alternative revert detectors, catalogue exclusions, protection-status controls).
4. **Actively seek benign alternative explanations** (attention asymmetry, article protection timing, translation lag) and report them alongside the finding.
5. **Review the exact wording with the instructor** before inclusion — findings are phrased descriptively about *content dynamics*, never as accusations against communities or nations.

## 11. Deliverables

1. **Code repository** — collection, preprocessing, network construction, survival analysis (clean commits, reproducible pipeline, README).
2. **Datasets (derived, ethics-compliant)** — pseudonymized network edge lists, claim–event tables, citation-skew series.
3. **CSCW-format paper** — the 80% project deliverable.
4. **Presentation** + network visualizations, Kaplan–Meier curves, skew time series.
5. **Paper presentations (20%)** — drawn from the §4 reading list.

## 12. Backup plan

If the Week-2 pilot gate fails structurally (claims not findable in revision text at any useful rate, per the §7.5 checklist) *and* the "filter at the door" reframe is judged too thin, fall back to the tournament's #2-ranked round-1 finalist: **"Does the Annotator Change the Map? Network-Level Consequences of LLM vs. Human Annotation of Code-Mixed Hinglish Toxicity"** (41.3/50; full idea preserved in the tournament record). The Stage-1/2 tooling (scraping, network construction, LLM-validation discipline) transfers directly. Probability of needing this: low — the primary design has no collection risk and its go/no-go has already effectively passed.

## 13. Task list with traceability

| # | Task | Weeks | RQ | Pipeline stage (§6) | Gate |
|---|---|---|---|---|---|
| T0 | **Stage-0 pilot + RQ×feature checklist + instructor review** | 1–2 | all | S0 | **RQs locked/modified** |
| T1 | Article-set definition (300–400 gated) + ethics memo | 1–3 | all | S0/S1 | set locked |
| T2 | Full corpus download + history stitching | 3 | all | S1 | corpus frozen |
| T3 | ~100-claim fact-check catalogue (4 outlets) | 3–4 | RQ2 | S5 | count known; fallback if <100 |
| T4 | Revert detection + validation | 4 | RQ1 | S2 | agreement ≥ target on 100 hand-checks |
| T5 | Revert/co-edit networks + descriptives | 5 | RQ1 | S3 | figures |
| T6 | Communities, camp tests, brokers | 6 | RQ1/H1 | S3 | RQ1 results |
| T7 | Citation extraction + skew index + H3c matrix | 7 | RQ3/H3a,H3c | S4 | RQ3a+H3c results |
| T8 | Claim→revision matching (human-verified) | 8 | RQ2 | S5 | matched table |
| T9 | KM + Cox + 24h checkpoint + still-alive census + robustness | 9 | RQ2/H2a-c | S5 | **midpoint complete** |
| T10 | 5–6 case studies + H3d function classification + H3b | 10 | RQ2/RQ3 | S4/S5 | exhibits + RQ3 complete |
| T11 | RQ4 dependency + RQ5 Hindi-gap (+ talk pages if time) | 11 | RQ4/RQ5 | S3/S4 | secondary results |
| T12 | Integration + robustness + controversial-findings pass + freeze | 12 | all | S6 | results frozen |
| T13 | Paper + figures + ethics review with instructor | 12 | all | S6 | draft |
| T14 | Presentation | 13 | all | S6 | final |
