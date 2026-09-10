# Speaker script — read verbatim (synced to PPTX notes)


## Slide 1 — Encyclopedia at War

Good morning, Professor. So let me start with a small thing I noticed. Back in May last year, when everyone was searching for Operation Sindoor, if you typed it into Wikipedia, there was no page for it. It just redirected you to an article called 2025 India–Pakistan conflict. And that article was being fought over, live, while the conflict was still going on.
That's what my project is about. I'm not studying the operation itself — I'm studying how Wikipedia wrote the operation, in English, Hindi, and Urdu, on the same days. The way I picture it is three newsrooms covering the same war. The English newsroom is packed, with people arguing over every sentence. The Hindi and Urdu newsrooms are almost empty.
I want to know who shows up to fight, which news sources they cite, and whether a lie that fact-checkers have already debunked still survives inside the article. Last time, you asked me to run a pilot before scaling anything. I ran it. The rest of this deck is what came out of it — not results yet, just what the pilot actually showed.


## Slide 2 — The problem

So, a quick recap of the event itself. In May 2025 we had the Pahalgam attack, then Operation Sindoor, then the ceasefire. And along with it came a storm of fake videos, recycled footage, and AI content — and through all of that, someone still had to write the Wikipedia page in real time.
The English article is the packed room. I checked these numbers live: three hundred and sixty-one editors, close to four thousand revisions, and around six thousand eight hundred posts on the talk page — just for the main article. The Hindi conflict page, on the other hand, has twenty-seven edits. Twenty-seven, total.
My hunch — and it's still just a hunch — is that a false claim survives longest on the quiet pages, because nobody is watching them. And what makes this measurable is that the fact-checkers actually made lists. BOOM, AltNews, DFRAC, and PIB all published debunks, and BOOM's May report says sixty-eight percent of everything they fact-checked that month was about this conflict. That kind of ready-made ground truth is rare — we usually never get a list like that.
To be clear, I don't have survival numbers yet. All I'm saying today is that the problem is sitting right there, in three languages.


## Slide 3 — Research questions

I have five research questions, and I'll go through them quickly.
The first one is about English Wikipedia only: when the war hit the article, did the editors split into two national camps, India versus Pakistan, or did experienced Wikipedians sit in the middle and keep the peace? One thing the pilot already taught me is that I can't mix in pages like Dassault Rafale with twenty years of history — I have to cut the network down to just the conflict weeks.
The second is the survival question: take a claim that BOOM has already called false, and ask how long it lasts inside the article. Does it die on the first day, or is it still sitting there a year later? And I mean the actual claim sentence, not just a keyword from a headline.
The third is about sources: whose newspapers do the different language editions cite? For that I'll look at what the article cites as it stands today, rather than stacking up every old version.
The fourth one I'm treating as secondary — is the Hindi article basically a translation of the English one? And the fifth one I'd like to lock today: comparing pageviews to edits, which is the Hindi gap question. I'm deliberately not trying to test editor age or which city they're from — we simply don't have that data, and I don't want to pretend we do.
One more thing: if it turns out most of these claims never even made it into the article text, that's still a result — it would mean Wikipedia blocked them at the door. And I'm not locking questions one, two, and three until you're okay with the changes I just described.


## Slide 4 — Gap and literature

On the literature — I checked this carefully in August. Nobody has studied Wikipedia's coverage of this war. There are military analysis papers and some papers on TV fake news, but nothing on the editors. And nobody, anywhere, has timed how long a fact-checked war lie survives on Wikipedia.
The closest work on the event side is Dammak and Lemmerich, who looked at editor activity and reverts on the Russian, Ukrainian, and English Wikipedias during the Russia–Ukraine war. The closest work on the method side is Shi and colleagues, who measured how long citations to retracted papers hang around on English Wikipedia. Same math, completely different domain.
So I want to be careful here: I'm not going to claim I'm the first to compare enemy-language Wikipedias during a war — that's been done. What's actually new in my project is this event, using fact-checks as the clock, covering Hindi and Urdu, and the contrast between the packed desk and the empty desk.


## Slide 5 — Data, already live

Now the data, which is honestly the best part — it's all already there, public, and free. The English conflict page, the one Operation Sindoor redirects to, has three thousand nine hundred and twenty-three revisions from three hundred and sixty-one editors. It exists in thirty-eight languages — I recounted that live from the API. There's one wrinkle: the page was renamed at some point, and Sindoor was never its own article, so I have to stitch the history together across those moves.
Here's the thing that changed my plan, though. That one article alone is four hundred and forty-nine megabytes of raw revision text. That's why I'm asking to drop the three-to-four-hundred full histories idea. What I'd do instead is collect metadata on the wide set of articles, and full text on around sixty core ones. If I download every sentence of every related page, this stops fitting into a laptop semester — and I'm not being dramatic, I genuinely hit that number on a single page.
Meanwhile Hindi is still twenty-seven edits, eighteen of them during the event window. Everything runs on a laptop, no GPU, and I wait about a second between requests so Wikipedia doesn't block me.


## Slide 6 — Method

The method, in plain terms. First I pull the pages, including following the Sindoor redirect into the conflict article, and clean everything up. After that, three analyses run side by side, and then it all comes together in the write-up.
For the networks, I look at who undid whose edit, and only between the twenty-second of April and the thirtieth of June — not Rafale edits from 2005. And I'll test the structure properly with null models, not just point at a pretty cluster.
For survival, the plan is around a hundred claims, or a full census of whatever actually exists, and I personally check every single match. The code already records whether a claim died within twenty-four hours or whether it's still alive today.
For citations, I look at what's on the page right now rather than piling up every historical version. And the talk-page classification with an LLM is a nice-to-have — if we run short on time, that's the first thing we cut.


## Slide 7 — Feasible in 13 weeks

On timing: weeks one and two are done — that was the pilot — and we're going into week three now. Week nine is my midpoint, where the English networks and the survival analysis are complete. Even if everything after that slips, that midpoint alone is a defensible project.
If I do run out of time, I have a cut order: the talk-page labels go first, then the Urdu edition, then the source-speed analysis, then the Hindi-as-translation piece. What I will not cut are the claim list, the twenty-four-hour check, the case studies, and the Hindi gap.
A quick word on ethics, because this is a live India–Pakistan information fight. I rename every editor at ingestion, I won't say any usernames out loud in this room, camps are always groups and never individuals, and if any result looks politically explosive, you see the exact wording before I present it anywhere.
We vetted this design against several alternatives before committing, and there's a backup project on the slide if we ever need it.


## Slide 8 — Pilot: what we ran

Okay — so what did I actually run? I took five English articles and tried to fetch the Hindi and Urdu version of each. That gave me thirteen pages, because PL-15 doesn't exist in Hindi or Urdu. One of the five is the conflict page itself, and eighteen automated tests pass on the pipeline.
And the pipeline genuinely works end to end. It detected one thousand four hundred and forty-four reverts, it extracted two hundred and sixty-six cited websites from the English conflict article, it pulled pageviews for all thirteen pages, and the claim matcher timestamps everything down to the second.
One caution about the chart on the right: please don't read it as the Sindoor network. It's every revert that ever happened on those pages, including years of old Rafale activity. It's messy on purpose — it's exactly why research question one has to be restricted to the event weeks.


## Slide 9 — Early observations — all provisional

This is the slide where I need to be the most careful, so let me say it upfront: nothing here is a finding. This is five articles. I'm showing you the shape of the data so we don't scale the wrong thing.
During the event window, the English conflict article got about one point one million views and three thousand three hundred and forty edits — and on the seventh of May alone, editors made six hundred and ninety-two edits in a single day. That's the packed newsroom. The Hindi conflict article got about seven thousand views and eighteen edits. Urdu is interesting — two hundred and eighty-one edits in the window, so more editing than Hindi, on fewer readers. And the Hindi Indus Waters Treaty article was read by a hundred and forty-three thousand people and edited eleven times. So people are reading Hindi Wikipedia — they're just not writing it.
On the claims side: of the twelve fact-check pages I scoped, eight look like videos and deepfakes — the recycled footage BOOM wrote about. If that pattern holds, a lot of this misinformation may never have become a Wikipedia sentence at all, which is the blocked-at-the-door idea.
And there are two things I'm explicitly not presenting as results, because they're still flagged for verification: the Urdu citation counts, and those keyword-based survival times. If I accidentally overclaim either of those today, please stop me.


## Slide 10 — Feedback implemented (F1–F14)

Last time you gave me fourteen feedback points, so let me tell you where each of them landed.
I coded ten real claims from BOOM and AltNews, with the actual false sentence, not the headline — for example, the claim that the Indian Navy destroyed Karachi port. Seven of the ten read pro-India, three pro-Pakistan. On the catalogue, I've marked seven sources keep and six drop.
The twenty-four-hour and still-alive fields you asked about are built into the code. The controversial-findings protocol is switched on. I'm not testing demographics, as we discussed. The pilot you asked for ran — and that four-hundred-forty-nine-megabyte article is exactly why I want the smaller full-text set. I re-checked every resource you asked me to re-check, and everything is live except one PIB PDF link that's broken — I'll swap in a working one during the census. Sindoor is confirmed as a redirect, and the language count is thirty-eight.
One honest caveat: I still owe the claim list a careful read-through myself. I haven't signed off on it yet.


## Slide 11 — Decisions I need from you

And that brings me to the last slide, which is me asking rather than reporting. I used default interpretations so the pilot could run, but I need your actual decisions before week three.
First: when you said twenty-four hours, did you mean whether the claim dies within its first day, how intense the editing gets in a day, or a half-life measure? I've built the first two — the peak, for reference, was six hundred and ninety-two edits on May seventh.
Second: for the case studies, are five or six big incidents still what you want?
Third, the scale question: are you okay with metadata on the wide article set and full text on around sixty pages, given that a single page came to four hundred and forty-nine megabytes?
Fourth: does this pilot count as the micro-analysis you asked for?
Fifth: demographics stay as discussion only, since Wikipedia doesn't record age or city — is that acceptable?
And finally: if we can't find a hundred claims that actually exist as text, because so much of this was video — can we run a full census of whatever does exist, and treat the rest as never made it onto the page?
That's everything from my side. Thank you.
