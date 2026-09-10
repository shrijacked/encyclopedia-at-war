# Rationale: How the Project Idea Was Selected

**Course:** Social Computing (CS, 5th semester, Plaksha University, Monsoon 2026 — Prof. Rajesh Sharma)
**Deliverable weight:** Project 80%, Paper presentations 20%
**Date of selection:** 27 August 2026

**Selected project:**
> **Encyclopedia at War: Editor Conflict Networks, National Sourcing, and the Survival of Fact-Checked Misinformation on Wikipedia during the May 2025 India–Pakistan Conflict**

Full specification in [PROJECT.md](PROJECT.md).

> **Update (1 Sep 2026):** after instructor feedback, the design was revised — RQ2 scaled to ~100 claims with survival/"immortal claims"/case-study analyses, RQ3 sharpened with cross-citation avoidance and attribution hypotheses, a Stage-0 pilot gate added, and a new RQ5 on the Hindi-activity gap. This document records the original *selection* rationale and is kept as-is (figures below reflect the Aug 2026 checks; all resources were re-verified 1 Sep 2026). Current design: [PROJECT.md](PROJECT.md); feedback traceability: [FEEDBACK-REVISION.md](FEEDBACK-REVISION.md).

---

## 1. Selection requirements

Derived from the course outline and the realities of a one-semester undergrad research project:

| # | Requirement | Source |
|---|---|---|
| R1 | A **genuine, verifiable research gap** (not a re-run of an existing paper) | Course mandate: "find a research problem that actually has a gap" |
| R2 | Must exercise **both** Social Network Analysis (Barabási-style) **and** NLP/LLM methods | Course methods: SNA, sentiment/emotion analysis, topic modeling, LLMs |
| R3 | Sits inside instructor themes: misinformation, polarization, hate speech, online movements, echo chambers, AI ethics | Course description |
| R4 | **Ethically collectable public data** with zero mid-semester collection risk | Course's explicit emphasis on ethical collection; 2026 API reality (X paywalled, Reddit API restricted) |
| R5 | Finishable by one 5th-semester undergrad in ~13 weeks, laptop-scale compute | Semester constraint |
| R6 | **Distinctive** — many classmates will ask AI tools for ideas; the obvious ideas (BERT hate-speech, election sentiment) are worthless | User's own requirement ("many people would ask you") |

## 2. Where the problem space came from

Before ideation, I scanned external research-agenda sources for open problems in social computing:

- **SPAR (Supervised Program for Alignment Research)** — [Spring 2026 projects](https://sparai.org/projects/sp26/): evaluating AI-assisted social engineering and its societal costs; testing whether LLMs replicate human behavioral phenomena; *Epistemic Impact, Truth-Seeking and Moral Progress with AI* (an explicit list of ~40 open ideas on AI's effect on epistemology).
- **MATS (ML Alignment Theory Scholars)** — [research directions](https://www.matsprogram.org/program/summer-2026): empirical LLM safety, societal-impact and epistemics tracks.
- **CSS + LLM survey literature (2025–26)** — documented open gaps: AI-generated misinformation "poorly understood"; **CSS is overwhelmingly English-language and Western** (multilingual/multicultural analysis is a named compounding gap); validity of LLM annotators unresolved; platform governance of AI-generated content a brand-new agenda (CHI 2026). Sources: [LLMs in CSS: prospects and challenges](https://link.springer.com/article/10.1007/s13278-025-01428-9), [Can LLMs Transform CSS?](https://arxiv.org/pdf/2305.03514), [Characterizing AI-Generated Misinformation](https://arxiv.org/pdf/2505.10266), [Governance of AI-Generated Content (CHI 2026)](https://dl.acm.org/doi/10.1145/3772318.3790415).

These scans seeded the ideation, and the "non-Western data, real ground truth, epistemic security" thread from SPAR/CSS-survey gaps runs directly through the winning idea.

## 3. The selection process: a two-round tournament

Exactly as requested, ideation ran **twice**, each round followed by a judged tournament (15 independent agents total, each doing its own live web verification):

### Round 1 — four generator lenses, 12 ideas
Generators worked from four deliberately different angles: **network science**, **NLP/LLM**, **AI-safety/epistemics (SPAR/MATS-flavored)**, and **India/multilingual (non-Western CSS gap)**.

### Round 1 — judge panel
Three adversarial judges scored every idea 1–10 on five axes (gap genuineness, feasibility, data access, distinctiveness, course fit):
1. a **feasibility skeptic** (kills anything one undergrad can't finish in 13 weeks),
2. a **gap verifier** (web-searched each claimed gap for prior art),
3. an **impact judge** (thinks like the instructor: is it publishable, does it exercise both SNA and NLP?).

**Round 1 finalists** (of 12):
1. *Does the Annotator Change the Map?* — LLM vs. human Hinglish toxicity annotation, network-level consequences (41.3/50)
2. *Detection Deserts* — AI-text detectors on code-mixed Hinglish (39.3)
3. *Is Hinglish a Bridge?* — code-mixing as a cross-community register on political YouTube (38.3)

### Round 2 — "think again": four fresh anti-generic lenses, 12 new ideas
Because classmates asking AI tools will converge on similar ideas, round 2 generators were explicitly primed with the finalists + judges' criticisms and told to **beat them**: a **contrarian** lens (what nobody will propose), an **intersection** lens (combine finalist strengths), a **data-first** lens (start from uniquely accessible 2026 data), and a **measurement/method-gap** lens.

### Round 2 — final tournament (15 ideas: 12 challengers + 3 finalists, equal terms)

| Rank | Idea | Avg /50 |
|---|---|---|
| **1** | **Encyclopedia at War (Wikipedia × May 2025 India–Pakistan conflict)** | **41.7** |
| 2 | Delegitimization by Accusation: "You're AI" accusations on Bluesky | 41.3 |
| 3 | The Great Indian Reddit Schism: voluntary community splits and echo chambers | 41.0 |
| 4 | Ghost Maps: ground-truth audit of co-engagement network projections | 41.0 |
| 5 | Toxic Exit or Ideological Sorting? Bluesky's public block graph | 40.0 |

A round-2 challenger beat all round-1 finalists — the second ideation round demonstrably paid off.

### Deep-dive verification of the winner
A final agent ran 10+ literature searches **and queried the live MediaWiki API** to stress-test the winner before committing a semester to it. Verdict: **keep, with a mandatory reframe** (details below and in PROJECT.md §3).

## 4. Why this idea won

1. **The gap is real and was independently verified (R1).** As of Aug 2026, *no published study* examines any Wikipedia edition's coverage of the May 2025 conflict, and *no study anywhere* measures survival time of externally fact-checked war misinformation on Wikipedia. The nearest methodological neighbor — Shi et al. 2025 ([arXiv:2509.18403](https://arxiv.org/abs/2509.18403)), Kaplan–Meier survival of retracted-paper citations on English Wikipedia — proves the method is publishable and leaves this application untouched.
2. **Bulletproof data (R4, R5).** Wikimedia revision histories are a permanent, open, keyless public commons — the only data source in the entire pool with *zero* mid-semester collection risk. Total corpus ≈ 60K revisions: laptop-scale. The go/no-go check was already run during selection (live API counts: 3,920 edits / 360 editors / 298 reverted edits on the English conflict article alone; 6,796-revision talk page).
3. **Rare external ground truth.** Indian fact-checkers (BOOM, AltNews, DFRAC, PIB) published itemized false-claim catalogues for this exact event — BOOM reports 68% of its May 2025 fact-checks were conflict-related. Misinformation studies almost never get an independent ground truth like this.
4. **Dead-center course fit (R2, R3).** Editor revert networks, signed ties, community detection, bipartite citation networks (pure Barabási material) + multilingual LLM-assisted classification with human validation (NLP/LLM) + misinformation as the substantive theme — the instructor's own agenda.
5. **Maximum distinctiveness (R6).** No classmate will touch Wikipedia edit histories; everyone will pitch Twitter-replacement sentiment or hate-speech classifiers. The student's Hindi literacy and India-based context are genuine comparative advantages (reading Hindi talk pages, contextualizing the claims).
6. **Cannot come up empty.** If few fact-checked claims ever entered Wikipedia, *that is itself the headline finding* ("Wikipedia's filter at the door"). Every branch of the analysis yields a reportable result.

## 5. What the verification corrected (honesty log)

The deep-dive **confirmed two judge objections** and forced a design pivot — reasons to trust the process, and the selected design already incorporates them:

- **Overstated novelty claim, corrected.** "First adversary-pair language-edition comparison during a live war" is false — Dammak & Lemmerich (Wiki Workshop 2023) did ru/uk/en during the Russia–Ukraine war. Novelty now rests on four verified pillars: first study of this event; first fact-check-anchored misinformation *survival* analysis on Wikipedia; first Global-South language-pair case; the attention-asymmetry framing.
- **Empirical pivot forced by live data.** Hindi and Urdu editions are too thin for standalone revert networks (hi conflict article: 27 edits / 8 editors / 0 reverts — yet 176KB of text). The design was reframed: **English Wikipedia is the arena** where both national camps demonstrably collide at scale; **Hindi/Urdu become the low-attention condition**, turning sparsity into the second headline hypothesis — *misinformation survives longest where nobody is watching* (a 176KB war narrative maintained by 8 editors).

## 6. Why the runners-up lost

- **"You're AI" accusations on Bluesky (41.3):** genuinely novel and a very strong alternate, but everything hinges on an accusation-vs-joke classifier surviving sarcasm, the 12-month keyword backfill is rate/coverage-uncertain, and Bluesky is the one platform every CSS lab is currently mining — real scoop risk within the semester.
- **Indian Reddit Schism (41.0):** zero collection risk (offline dumps) and a real gap, but the causal claim is permanently capped by migrant self-selection ("sorting vs. escalation" only), and the ban/deplatforming literature crowds its edges.
- **Ghost Maps (41.0):** the most scoop-proof methods gap (named by Neal himself), but a pure methods-calibration study with no misinformation/polarization phenomenon — weak legibility to this instructor; one judge voted kill on course fit.
- **Bluesky block graph (40.0):** the space is closing fast — WWW'26 mapped the block ecosystem and a 2026 arXiv paper already does dyad-level friend/foe toxicity; high scoop probability.
- **Round-1 finalists (Hinglish annotation-validity family):** strong, and *Does the Annotator Change the Map?* remains the designated backup (see PROJECT.md §12) — but they carry annotation-budget burdens (building gold-standard human label sets is expensive for one student) and sit in the increasingly crowded LLM-annotator-validity space, where the winner's event-scoped data monopoly is safer.

## 7. Alignment with external research agendas

The winner is legible beyond the course: it is an **epistemic-security study** (how a knowledge institution metabolizes an information war — the SPAR "Epistemic Impact" agenda), a **non-Western CSS study** (the named multilingual gap), and a **platform-governance study** (how Wikipedia's institutions performed under nationalist pressure, at the moment Wikipedia's neutrality in India is under live legal challenge — ANI v. Wikimedia). This gives the student credible material for SPAR/MATS-style program applications later.

---

*Process artifacts: tournament ran as a 15-agent two-round workflow (4 generators + 3 judges per round + 1 deep-dive verifier), all 24 ideas and full judge verdicts preserved in the workflow output. Sources: [SPAR Spring 2026 projects](https://sparai.org/projects/sp26/), [SPAR Spring 2026 announcement](https://www.lesswrong.com/posts/AacKhcv3r3DKybyMB/spar-spring-2026-130-research-projects-now-accepting), [MATS Summer 2026](https://www.matsprogram.org/program/summer-2026), [LLMs in CSS (SNAM 2025)](https://link.springer.com/article/10.1007/s13278-025-01428-9), [Characterizing AI-Generated Misinformation](https://arxiv.org/pdf/2505.10266), [Governance of AI-Generated Content (CHI 2026)](https://dl.acm.org/doi/10.1145/3772318.3790415).*
