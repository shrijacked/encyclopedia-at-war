# Speaker script — read with the slides

## Slide 1 — Encyclopedia at War

Good morning, Professor. I'll start the same way I did last time, because the hook is still the project. Last May, when everyone was searching Operation Sindoor, you type it into Wikipedia and there is no page. It dumps you onto an article called 2025 India–Pakistan conflict. That article was being written, and fought over, while the war was still on.
I'm not studying the operation. I'm studying how three Wikipedias wrote it, in English, Hindi, and Urdu, on the same days. Picture three newsrooms. The English one is packed. The Hindi and Urdu ones are almost empty. I want to know where the fight happens, which newspapers get cited, and how long a lie that fact-checkers already killed still sits inside the article.
Last time this deck was the pilot, and you said it was too short and too thin on explanation. Today I'm further along. Weeks 1 through 4 of the plan have their gates met. I will not call any of that a finding. The slides stay short on purpose. The explanation is in what I'm saying now.

## Slide 2 — The problem

Quick reminder of the event, then the contrast that makes the project possible. Pahalgam, then Operation Sindoor, then the ceasefire. Alongside that, a storm of recycled video and fake claims, and somebody still had to write the encyclopedia page in real time.
The English conflict article is the packed room. Live check: 361 editors, 3,923 revisions, and 6,807 posts on the talk page of that one article. The Hindi conflict article has 27 edits in its whole history. Twenty-seven.
My hunch is still a hunch. A false claim should last longest where almost nobody is editing. What makes it measurable is that BOOM, AltNews, DFRAC, and PIB published debunks. BOOM's May report said 68 percent of their fact-checks that month were about this conflict. I still do not have a survival curve. I'm not going to pretend the hunch is a result.

## Slide 3 — Research questions

Five questions. I'll say what each one is asking, and what I changed after the pilot, because you asked me not to scale the wrong thing.
RQ1 is English only. When the war hit, did editors split into an India camp and a Pakistan camp, or did experienced editors sit in the middle? The pilot taught me I cannot mix in Dassault Rafale's twenty years of edits. The network has to be the conflict weeks only, 22 April to 30 June 2025, and only the conflict article and the Pahalgam article.
RQ2 is survival. Take a sentence a fact-checker has already called false. How long does it last inside the article? Does it die in the first 24 hours, or is it still there when I download the page? I mean the actual claim, not a keyword from a headline.
RQ3 is sources. Whose newspapers does each language edition cite? I count what is on one revision, not the same website added up across every old version. RQ4, whether Hindi is basically a translation of English, stays secondary. RQ5 is the Hindi gap: lots of readers, almost no editors. I am not testing age or city. That data is not in public Wikipedia, and you agreed it stays a discussion point only.
If most false claims never enter the article at all, that is still an answer. It means the encyclopedia filtered them at the door.

## Slide 4 — Each question has one dataset

This is the map you asked for. One research question, one dataset, one picture. Nothing on this slide is a new data source. These are files already in the project.
RQ1, camps versus brokers, uses revert edges. Who undid whose edit. Only the event window, 22 April to 30 June 2025, and only the English conflict article and Pahalgam. The picture for that question is still simulated. You will see it later in the deck with a watermark. The real degree histogram is the picture I can show today, and it does not have camps on it.
RQ2, survival, uses the fact-check sentences plus the full article text. The clock is insertion to removal. The picture is the simulated survival curve, also watermarked. I have not fit the real curve.
RQ3, sources, uses the websites cited on one revision of each page, each site counted once. The real figure is the bar chart of how many of those sites I can label by country. The heatmap of who cites whom is simulated, and I will not show it as a result until most sites are labeled.
RQ4, whether Hindi is a translation of English, uses the article text in the three languages. It is secondary. There is no figure for it yet, and I am not building one before the others.
RQ5, the Hindi gap, uses pageviews and edits. That scatter is real, from the thirteen pilot pages. It is the next real chart in the deck.
So when I turn the page, the real charts and the fake charts are not mixed up. The map says which is which.

## Slide 5 — Rules for the rest of the semester

These six points are no longer questions. You agreed to them when we talked. I'm using them, and I'm not reopening them today.
First, 24 hours. The primary question is whether a claim is removed within 24 hours of being inserted. Daily edit intensity is the attention measure I put next to that, not a third study. Half-life, if I report one, comes out of the survival curve. It is not a separate project.
Second, case studies. Six, if I can trace each one from insertion to whatever happens to it, in all three languages. If the sixth one is only a video and never becomes a sentence, I stop at five.
Third, scale. One English article was 449 megabytes. I am not downloading 300 to 400 full histories. Metadata on the wide set, full text on about 60 event articles. That is what I have now done. I'll show you the exact numbers on the next slides.
Fourth, the Stage-0 pilot is the micro-analysis you asked for. It is done. Fifth, age and city stay in the discussion. I will not estimate them from Wikipedia. Sixth, the claim list. I aimed at about 100 text claims. If the real list had been smaller, I would have kept every text claim and not padded it with videos. It came out larger than 100. I'll show you that count, and I have not signed the list myself yet.

## Slide 6 — Part 1  ·  The pictures

You asked to see figures, not only bullets. This part is the real plots from the pilot. The next part is what I collected after that. The part after that is explicitly not a result, including the simulated curves.
So the deck is three movements. First, what the thirteen pages already look like. Second, the corpus, the claim list, and the revert check. Third, the shapes I expect later, marked as fake, and where the semester is.

## Slide 7 — Hindi is read a lot and edited almost never

This is the packed room and the empty room on one chart. Horizontal axis is pageviews. Vertical axis is edits. Both are log scales, so the gaps are even bigger than they look.
Blue is English. The conflict article and the Pahalgam article sit at the top right: lots of readers and thousands of edits. Orange is Hindi. The conflict article is low. The Indus Waters Treaty point is the one with the arrow: about 143,000 views and 11 edits. Read a lot, barely edited.
Green is Urdu. The conflict article is the interesting one. Fewer readers than English, but a few hundred edits, more editing than Hindi. I am not turning that into a theory today. I am showing you the shape RQ5 is about, on the pilot pages only.

## Slide 8 — Most editors reverted nobody

This is the event window only. 22 April to 30 June 2025. English conflict article and the Pahalgam article. Rafale's old history is not in here.
The horizontal axis is how many revert-ties an editor has. The bar at zero and one is huge. Almost 400 editors barely touch anyone. A handful of editors are in more fights. The maximum in this graph is small. 500 editors, 139 edges.
I have not colored these people as India or Pakistan. A tall bar on the left means most people show up once. It does not mean there is no camp. It means I have not done that test yet. Week 5 is that network, properly.

## Slide 9 — I cannot yet say whose newspapers get cited

You asked for the citation figure. This is the honest one. It is not who cites India and who cites Pakistan. It is what fraction of the citation pile I can even assign to a country.
The bars are short. English conflict is about 19 percent labeled. Hindi conflict about 22. Urdu Pahalgam looks high, 71 percent, because that page has very few citations, so a handful of known sites is a big share. Several Hindi and Urdu pages are at zero because nothing in my short label list appears.
The source file behind this chart still counts a site once per revision, which inflates totals. The next numbers slide is the correction: one revision, each site once. Until the unlabeled pile shrinks, I will not draw the skew heatmap as a result.

## Slide 10 — Part 2  ·  What I collected

The pictures you just saw are the thirteen pilot pages. They answer a different question from what comes next. Those charts show attention, a first look at who reverts whom, and why a country chart would be premature.
This part is the work after that meeting. First the article set you agreed to: sixty-two pages with text, eight hundred and fifty-eight with metadata only. Then the fact-check list, which is no longer a handful of URLs. Then the matcher, including the two hits that are not the claim. Then the hundred reverts, where I compared the actual article text, not only the hash. And then the citation count done the slow way, one revision, each website once.
If the deck feels like it jumps, it is this seam on purpose. Pictures of the pilot, then the corpus those pictures will be redrawn on.

## Slide 11 — Which Wikipedia articles I downloaded

This is the corpus, and it is the thing that closes week 3.
I froze the full-text set with a rule, not by picking favorite pages. Start from the English article 2025 India–Pakistan conflict. Keep a page only if that article links to it and the page links back. Then add the conflict article itself. That is 62 English titles. All 62 now have revision text on disk.
The long pages did not get every historical sentence. If a page has more than 2,500 revisions, I store the full count and the text only from 1 April 2025. Narendra Modi is the extreme: 12,555 revisions in total, 386 stored from April. The conflict article itself was already the 449-megabyte download from the pilot.
The wide set is different. 858 English pages link to the conflict article. I saved title, length, and last revision id for those. I did not download their full text. That would have been the 300-to-400 problem again.
Of the 62, 32 have a Hindi language link and 43 have an Urdu one. The others simply do not exist in that language. Each file also has the talk-page count and the rename log. Seventeen pages were renamed at some point. The history stayed on the current title, which is how Wikipedia works, so I did not have to glue a second download on, except I should mention the Pakistan Super League page: in August 2024 it was sent to draft space, and the mainspace history starts later.

## Slide 12 — The fact-checks I collected

Week 4's first job was the claim list. Here is the count, and here is what it is not.
I searched AltNews, BOOM, and the DFRAC Operation Sindoor tag for pages published from 22 April to 30 June 2025. 91 fact-check pages fall in that window. From those pages I copied 113 sentences. 35 are the line BOOM itself labels as the claim. 75 are AltNews paragraphs that say what was claimed. 3 are DFRAC.
That is over 100, so I did not need the fallback, and I did not stuff the list with extra videos to hit a number. A May 2025 PIB fact-check PDF did download, but there was no text in it for me to copy, so PIB sentences are not in the 113.
Please don't hear 113 as 113 clean false claims I have personally signed. Some AltNews lines are the fact-checker describing the scene, and they happen to contain the word claimed. I have not set user_verified. That flag stays false until I have read the list as the catalogue we will actually match.
What I can say today is that the door is no longer a sample of 13 URLs. The page census is 91, and the copied sentences are 113.

## Slide 13 — A keyword match is not a survival time

Matching is where I almost fooled myself, so I want to walk you through it slowly.
The tool looks for the claim's words in the article history. A hit is not a survival time. Every hit is still unverified. If the words sit next to discredited or false reports, I label the frame mentioned as false. If there is no denial word nearby, the label is stated as fact. That second label only means no denial cue. It does not mean I read the sentence and decided the encyclopedia is asserting the lie.
On the original 10 coded claims, the fixed matcher found 12 insertion hits. Several of those are the article denying the claim, or a URL that happens to contain the words, not the false sentence being added as fact.
I then matched 10 newer claims on the same 13 pilot pages. Nine hits. Five of the ten claims never appear. Two of the nine hits are false alarms I want to say out loud. One is the word nasr matching the Navy's acronym NASR, Naval Air Staff Requirements, on the Rafale page. That is not the missile video. The other is the name Ishaq Dar. The real claim was a fake Telegraph line about the Pakistan Air Force. The matcher fired on his name alone.
So the matcher runs, and it is strict enough that coup does not match inside the word couple. It is not yet a result about how long lies survive.

## Slide 14 — Did those 100 edits really undo a change?

Week 4's second job was the revert check. I took the 100 earliest edits, in the event window, on the English conflict article and the Pahalgam article, whose text hash matches an older version of the same article.
Then I did the check that actually matters. I compared the stored article text of that edit with the earlier revision that has the same hash. All 100 match. The words on the page were put back to an older wording. This is not just the hash field agreeing with itself.
The edit summary is a different question. 72 of the 100 read as a content revert. That includes the word Reverting, which my first detector missed because it only knew the word revert, not reverting. It also includes summaries that say restored revision.
The other 28 put the old text back without a revert summary. Some are blank. One is a page protection. One is a rename of the Pahalgam article from attack to massacre, which does not change the prose, so the hash matches, but a person would not call it undoing a claim.
Usernames are stripped out of the file I saved. I will not say account names in this room. This is the detector agreement. It is not yet the network of who fought whom.

## Slide 15 — Each website is counted once

Citations are the place I can show you a mistake and the correction, which is more useful than a big number.
My first table counted a website once for every revision it appeared in. The English conflict article has about 3,900 revisions, so a site that sits in the article the whole time got counted about 3,900 times. That made Pakistani outlets look like tens of thousands of citations. That number is not usable.
The correction is one revision per page, the last revision on or before 30 June 2025, and each domain once. On the English conflict article that snapshot has 165 domains. 9 are labeled Indian, 7 Pakistani, 7 international, and 142 are unlabeled, because my label list is still a short hand list. Unknown does not mean a third country. It means I have not labeled that site.
So I am not claiming Hindi avoids Pakistani media, or that Urdu cites India more than Pakistan. The snapshot is only on the 13 pages from the pilot, not yet on all 62. The point of the slide is the method. Count the page once.

## Slide 16 — Part 3  ·  Not a result

I want a hard break here, because the last few slides were real counts and a real text check. What follows is not another result.
First, three simulated figures. They are the shapes you asked to see so the later paper has a target. The watermark is the point. English dies fast, Hindi lasts, a network with camps, a heatmap of who cites whom. None of those numbers were measured.
Then I will say the three sentences I will not speak as findings: no survival time, no camps, no national citation skew. Then where the thirteen weeks actually are. Week 5 has not started. It is the real English network, on the event window, without those labels.

## Slide 17 — The shape of a result  ·  simulated

These three pictures are the ones I drew so you could see the shape of a result before the result exists. They are simulated. The watermark says that. None of the numbers on them are measurements.
The left one is the survival hunch. English claims die fast, within the first day. Hindi claims flatten, still sitting in the article months later. Urdu is in between. That is the picture I will replace with a real Kaplan–Meier curve at week 9, after I have signed the matches. I have not fit that curve.
The middle one is what an English revert network might look like if camps and brokers show up. I have a real degree histogram on the previous slides. I do not have camps. I will not point at a colored cluster and call it India or Pakistan.
The right one is what a citation-skew heatmap would look like if I could label most websites. I cannot. The bar chart before this showed that most domains are still unlabeled. So this heatmap is a placeholder, not a finding about whose newspapers get cited.

## Slide 18 — Not a result

Three things I will not say are results, even if a table in my folder looks like one.
First, survival. I have timestamps on keyword hits. I did not fit a Kaplan–Meier curve. A hit can be the article denying the claim, or a URL that contains the words. Until I have signed the matches, there is no survival time.
Second, camps. I rebuilt an English revert graph for the event window only, conflict article plus Pahalgam. It has 500 editors and 139 revert edges. I have not labeled India and Pakistan on those editors. The graph is a description of the data, not RQ1.
Third, the old citation totals, and any sentence that says Urdu cites India more than Pakistan. The unlabeled pile is bigger than both labeled piles. I won't headline a national skew off that.
If I slip into any of those three while I'm talking, I'd rather you stop me.

## Slide 19 — Where the semester is

Where the semester actually is.
Weeks 1 and 2 were the pilot. Done. Week 3 was the corpus. The 62 articles are downloaded, and the 858-page pool has metadata only. That gate is met. Week 4 was the claim count and the revert check. The count is 113 copied sentences from 91 pages, and the 100 reverts match the earlier text. That gate is met. I have not started week 5.
Week 5 is the English revert network, properly, on the event window, with the figures. Week 9 is still the midpoint, where survival would make this a complete project. I am not fitting that curve early.
If I run out of time later, the cut order is still talk-page labels, then Urdu, then revert speed, then the Hindi-translation question. I do not cut the claim list, the 24-hour check, the case studies, or the Hindi gap.
Ethics stays the same. Editors are pseudonyms. I won't name accounts. Camps, when I get there, are groups. Anything politically sharp comes to you before I put it on a slide as a result.

## Slide 20 — What comes next

What I do next, and what I am not asking you to re-decide.
The six decisions from our conversation stay as they are. I'm not putting them back on the table.
Next is week 5. English revert network on the event window. Conflict article and Pahalgam article. No Rafale history from 2005. No camp labels until the graph is real and I've checked it.
In parallel I still owe the claim list a personal sign-off. user_verified is false. I also still owe a slower read of the 100 revert diffs beyond the hash check, if you want that called hand-checked in the strict sense. What I did today is compare the full stored text, which is stronger than trusting the hash field alone, and read the summaries.
I will not present a survival curve until those matches are ones I am willing to sign.

## Slide 21 — Nobody has measured how long a debunked claim survives on these three Wikipedias.

I'll stop there.
The short version, if you remember one minute of this. The packed English article and the quiet Hindi article are real, and I can already show you the attention gap on the pilot pages. The fact-check list is no longer a sample. The article set is downloaded at the scale you agreed to. The revert detector puts the old text back, and I checked that on 100 edits. I do not yet know how long a debunked claim survives, and I am not going to invent that number.
Week 5 is the network. Thank you. I'm happy to take questions on any slide, especially the claim list and the two false matcher hits, because those are the places I most want a second pair of eyes.
