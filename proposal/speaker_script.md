# Speaker script — Encyclopedia at War

Notes match `research_proposal_slides.pptx` (Presenter View, or View → Notes). 11 slides.

---

**1 · Title**

I'm Shrijak Kumar. This is Encyclopedia at War: how Wikipedia wrote the May 2025 India–Pakistan conflict in English, Hindi, and Urdu. I look at who fought over the page, which sources they used, and how long fact-checked false claims lasted. Since we last met I ran the Stage-0 pilot you asked for. The later slides are that update, not new findings.

**2 · The problem**

The conflict produced a documented misinformation storm that had to be written, live, on Wikipedia in English, Hindi, and Urdu. English is the arena; Hindi and Urdu are quiet, and the hypothesis is that false claims last longest there. Ground truth is BOOM, AltNews, DFRAC, and PIB. Sixty-eight percent of BOOM's May fact-checks were about this conflict. I am not claiming we have survival results yet.

**3 · Research questions**

Five questions now. RQ1 to RQ3 were modified at the pilot gate: event-windowed arena, real-claims-only matching, current-snapshot citations. RQ4 stays secondary. RQ5, the Hindi gap, is locked on pageviews versus edits. If few catalogued claims enter the text, that is still a finding: Wikipedia's filter at the door. I am not locking RQ1 to RQ3 until you are happy with those modifications.

**4 · Gap and literature**

As of August 2026: no Wikipedia study of this event, no fact-check survival study on Wikipedia, and wartime Wikipedia work is Europe-focused. Closest design is Dammak and Lemmerich: Russia–Ukraine activity only. Closest method is Shi: survival of retracted papers. I will not claim first enemy-language wartime comparison. They already did Russian, Ukrainian, and English. Hindi and Urdu have almost no reverts, so English is the arena.

**5 · Data, already live**

Live re-check: the English conflict article is 3,923 revisions and 361 editors, and direct API langlinks are 38, not 33. That one article is 449 megabytes of raw revision text, which is why I am asking to drop 300 to 400 full histories. I can do metadata on a wide set and full text on about 60 event-core articles. Hindi is still 27 edits; that is designed around, not a surprise.

**6 · Method**

Collect, then clean, then three strands in parallel: networks, citations, and survival. Then write. After the pilot, networks are event-windowed signed reverts, not the all-history Rafale graph. Survival is about 100 claims or a census, every match checked by hand, with 24-hour and still-alive fields. Citations are a current snapshot, not a sum over every old revision. Talk-page AI labels are extra and can be dropped.

**7 · Feasible in 13 weeks**

Weeks 1 and 2, the Stage-0 pilot, are done. We are entering Week 3. Midpoint is Week 9: English networks plus survival. Drop first if needed: talk labels, then Urdu, then source-speed, then Hindi dependency. I will not drop the 100-claim catalogue, the 24-hour analysis, case studies, or RQ5. Ethics: rename every editor, never name accounts, camps only as clusters, you review before I present.

**8 · Pilot: what we ran**

This is what we actually ran: five English seeds times three editions, 13 pages because PL-15 has no Hindi or Urdu article, and eighteen tests passed. End to end: 1,444 SHA1 identity reverts, 266 unique domains on the English conflict article, a pageview table, and a claim matcher with second-precision timestamps. The histogram is the pooled English revert network. It is skewed because we included old articles, which is why RQ1 has to be event-windowed. I am not showing this as the May 2025 arena.

**9 · Early observations — all provisional**

These are pilot descriptives. I am not claiming findings. English conflict: 1.08 million views and 3,340 event-window edits; Hindi: 7,222 views and 18 event edits; Urdu: 281 event edits; Hindi Indus Waters Treaty was read a lot and barely edited. Of 12 fetched fact-check pages, 8 look visual, which is why filter-at-the-door is live, and the peak was 692 edits on 7 May. Two items are flagged under verification and are not results: Urdu IN versus PK citation counts, and keyword survival times.

**10 · Feedback implemented (F1–F14)**

This is how your F1 to F14 notes landed. Ten real fact-checked claims are coded from BOOM and AltNews, valence-labeled 7 pro-India and 3 pro-Pakistan, and the catalogue is scoped 7 keep and 6 drop. Twenty-four-hour and still-alive fields are built, and every listed resource was re-verified live. The controversial-findings protocol is on from the first result. I still owe you an eyeball pass: user_verified is still false until I sign the claim list myself.

**11 · Decisions I need from you**

I need your call on six PROVISIONAL defaults, starting with F3: did you mean first-24-hours survival, daily intensity, or half-life — I implemented the first two. F7: 5 or 6 flagship case studies, yes? F8: please accept metadata-wide plus about 60 full-text, because one article was 449 megabytes. F9: is this pilot the micro-analysis you asked for? F14: demographics stay discussion-only, because age and city are not in public Wikipedia data. F1: if we cannot find 100 text-encodable claims, is a full census plus filter-at-the-door acceptable?
