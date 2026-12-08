# Tales of Two Sides

Editor conflict on Wikipedia during the May 2025 India–Pakistan conflict.

The counts below are the counts in `paper/NUMBERS.md`. Several groups are smaller than 10. Those counts are not a test. New codes are unsigned.

## Abstract

In May 2025, India and Pakistan fought a short war that began with the killing of tourists in Pahalgam. Both sides put claims into public view. This project asks what happened when those claims had to be written on Wikipedia, in English, Hindi, and Urdu. On the English pages, 585 editors are tied by 687 undo lines, and 551 editors by 1,547 replies. Too few of those people have a public country sign to test a camp. Two false sentences were stated as fact. The middle of the four false clocks is 50.5 seconds. The middle of seven true clocks is 28 minutes. Neither group is large enough to test. Readers, topics, and wording are not the same in the three languages. The Hindi war page began from the same cited sites as English and was then rewritten. These results are counts. They are not a finding that one language took a side.

## The war and the encyclopedia

On 22 April 2025, gunmen attacked tourists in Pahalgam. On 7 May 2025, India struck targets in Pakistan. On 10 May 2025, the two sides agreed to stop. During those weeks, television and official accounts carried reports that fact-checkers later called false. Some of those reports were a video. Some were a sentence that could be written into an encyclopedia.

Wikipedia's own rule says a page should not take a side. That rule is Neutral point of view. In 2012, Richard Rogers and Emina Sendijarević asked a related question of the Srebrenica pages: is a language edition neutral, or does it take a national side? That was their study. This one is about the editors of this war, in three languages. It is not a study of posts on Reddit or X.

The people under study are editors. In the files, a person is a code. No account name is used here.

## Questions

Four questions organize the work. They are not four tests with a winner.

Who undid whose edit on the English pages, and do those ties stay inside one public sign? The signs are too uneven. The result is inconclusive.

How long did a fact-checked false sentence stay on the page, next to sentences that were not flagged false? The clocks exist. The groups are under 10.

Whose news is cited, by the kind of event, on the Hindi and Urdu pages? A cell is published only when the unknown share is low enough. That bar is not cleared here, so the nationality table stays off the page.

Are the Hindi and Urdu pages their own writing? The Hindi war page shares its first list of sites with English. Later edits rewrote the sentences. Urdu started on a different day, with no citations.

The last set of notes added four comparisons, and they are reported below as counts. Readership is not a camp. Topic names come from the words on the page. Stance is not the same thing as a positive or negative tone. A sentence coming back in a later edit is not the same thing as a sentence staying up for a few seconds.

## Data

The public revision histories are the record. The event window for page views is 22 April 2025 through 30 June 2025. The signed claim list has 25 conflict false statements: 10 that flatter India, 13 that flatter Pakistan, and 2 that flatter neither. Fact-checkers in that list are Alt News, BOOM, and DFRAC. Two of the 25 were stated as fact on the English conflict page. Their ids are L020, the Karachi port sentence, and L038, the JF-17 sentence.

The six pages read for topics and stance are the war page and the Pahalgam page in English, Hindi, and Urdu. Readership also uses the rows already stored for the Indus Waters Treaty, Rafale, BrahMos, the Indian Air Force, and the Pakistan Air Force. No new articles were downloaded for this pass.

A different revert file counts 1,646 editors and 740 signed edges. That file is not the picture of 585 editors and 687 lines. The two are not subtracted.

## Methods

Undo lines are edits in which one editor undoes another. A reply line is one editor answering another on the talk page. A country color is used only where a public sign was already stored. There is no new lookup of countries.

Persistence is how long one wording stayed. For the false sentences and the true sentences, the clock is the time the exact sentence stayed unchanged. A group under 10 is reported as a count. The middle of the list is a description. It is not a Kaplan–Meier median, because the stored status is counts_only and the median field is empty.

Recurrence is a different question. Five claims are followed through the English conflict history: L020, L038, and three true rows, T04, T10, and T02. A revision counts when the search words sit in one sentence. If that sentence comes back after a revision that did not have it, that is a same-string return. Two different wordings count as similar when their token overlap is at least 0.5. A second score, cosine similarity of embeddings, was not computed, because the local model was not installed. No score was filled in. The cap is five claims. This is a proxy for whether editors wrote a similar sentence again. It is not a measure of how far a sentence travelled. Wikipedia edits are not posts passed from reader to reader.

Readership uses the view and edit counts already stored. A row with fewer than 20 edits is marked thin. A missing view is skipped. It is not written as zero. The report sets camp_claim to false. Nothing in the code maps the language with the most views to a national camp.

Topics start with the first eight sentences of each focus page. Theme words have to occur in those sentences. Each language is then fit on its own. Negation tokens stay in the text, so "not" is not removed from "not unhappy," and नहीं stays in the Hindi list. LDA is fit for two, three, four, five, and six topics. The count with the highest average pairwise NPMI of its top words is kept. A sentence whose two strongest topics are close is marked as overlap rather than forced into one topic. A label is two to four of the topic's own words, and only when at least three of the top ten words also appear in that language's lead quotes. Otherwise the label is unlabeled_candidate. The name "economy" is not applied to a topic whose words are not about a lead that mentions Pahalgam.

Stance is alignment toward the conflict, not a cheerful or angry tone. The window is the previous sentence, the target, and the next sentence. The label is read from the target. A neighbor's tone does not set it. The cues are English phrases, including a negation that can flip "destroyed" to "did not destroy." Hindi and Urdu text is still scored, but the side cues do not fire there. Sentiment is a separate lexicon on the target, with negation covering only the next token. Emotion, mapped to anger, excitement, or low mood, is computed and then set aside. The file says it is not a selected method. The hypothesis that English and Hindi align while Urdu differs is stored as not_tested. Unsigned codes are not allowed to mark it supported.

The language comparison keeps three columns. Shared cited domains do not set is_translation to true. For the Hindi war page, a Jaccard of 1.0 on the first save still leaves is_translation false, with the note that the first save copied sources and later edits reworded the page.

## Results

### Who fought

The undo picture has 585 editors and 687 lines. The largest component has 354 editors. On that picture, 45 signs point toward India and 1 toward Pakistan. 16 lines join two signed people. Power is 0. The reply picture has 551 editors and 1,547 replies, with 40 signs toward India and 2 toward Pakistan. Power is 0. Coloring the dots does not show two camps.

### How long a wording stayed

The four false clocks are 39, 208, 53, and 48 seconds. The middle is 50.5 seconds. The seven true clocks have a middle of 1,689 seconds, which is 28 minutes. Both groups are under 10. The status is counts_only. This is not a test, and it is not how far either sentence travelled.

L020, the Karachi sentence, is one wording in one revision. It does not come back. L038, the JF-17 sentence, is one wording in 9 revisions, and it returns after an absence 2 times. Those returns are the same string, not a paraphrase. The similar-pair count for both false claims is 0.

Among the true rows, T04 has 4 wordings across 555 revisions, 2 same-string returns, and 1 pair of wordings with token overlap 0.722. That pair is two ways of saying India suspended the Indus Waters Treaty. A later sentence about Air India also matches the search words and does not clear 0.5 against those wordings. T10 has 3 wordings across 53 revisions and 1 pair at 0.882, both about the ceasefire announcement. T02 has 4 wordings across 1,376 revisions and 0 pairs at or above 0.5. Matching search words is not, by itself, the same idea coming back.

Embeddings were not computed.

### Readers

The language with the most views is not the same topic on every page. Pahalgam has 2,326,691 English views, 46,371 Hindi views, and 271 Urdu views. Urdu has 17 edits, so that row is thin. The Indian Air Force page has 579,099 English views, 10,763 Hindi views, and 167 Urdu views. The Pakistan Air Force page has 492,500 English views, 1,490 Hindi views, and 1,883 Urdu views. Hindi has 9 edits there, so the views-per-edit ratio is a thin count. Urdu has more views than Hindi on that one page. The war page itself has 1,082,150 English views, 7,222 Hindi views, and 4,404 Urdu views. camp_claim is false.

### What the pages talk about

English uses 3 topics, on 678 documents from 695 sentences. Coherence is highest at 3 topics, at 0.082, above 0.021 for 2 topics. The words include pakistan, india, attack, kashmir, strikes, aircraft, and terrorists. "Terrorists" is a word the fit returned. It is not a heading this project assigned. 30 English sentences sit near two topics at once.

Hindi uses 2 topics, on 342 documents from 351 sentences, with coherence 0.0688. The words include ने, गया, भारतीय, कि, पाकिस्तान, भारत, and नहीं. Grammar words are still in the list, and नहीं is still there, which is the check that negation was not stripped. 12 Hindi sentences overlap two topics.

Urdu uses 2 topics, on 238 documents from 241 sentences, with coherence 0.1063. The words include کہ, بھارت, پاکستان, حملے, and جنگ. 10 Urdu sentences overlap two topics.

The three fits were not pooled. A label is those words. No topic is named economy.

### Stance, sentiment, and emotion

Of 695 English sentences, 1 favors an Indian account and 3 favor a Pakistani account. 417 name the conflict without a side cue. 274 are not about the conflict. Hindi has 351 sentences and Urdu 241. Side cues fire 0 times in each. 99 Hindi sentences and 108 Urdu sentences name the conflict without a side cue. The cue list is English, so those zeros are the limit of the list. They are not evidence that the pages agree, and they are not evidence that Urdu differs. The hypothesis status is not_tested.

On the war pages, the total variation of the stance mix is 0.463 between English and Hindi, 0.345 between English and Urdu, and 0.118 between Hindi and Urdu. Those pages have 365, 265, and 235 sentences. On Pahalgam the distances are 0.246, 0.424, and 0.671, from 330, 86, and 6 sentences. Six Urdu sentences cannot carry a comparison.

The sentiment lexicon finds no positive, negative, or mixed sentence in any of the three languages. The emotion count is 1 anger, 0 excitement, 0 low mood, and 1,286 none. Emotion is not a selected method.

### Three pages

The English war page was created at 2025-05-06T20:28:49Z. It has 3,923 revisions and 365 sentences on the last save. The Hindi war page was created at 2025-05-12T11:40:51Z, after the ceasefire. The first save shares 91 of 91 cited sites with the English page from about half an hour earlier. The Content Translation tag is false. Of 265 sentences on the last Hindi save, 233 were not on the first save, and 232 of those are new wording. One is a close copy. The page has 27 revisions and 7,222 views.

The Urdu war page was created at 2025-05-07T03:00:22Z, with 8 sentences and 0 citations. The last save has 235 sentences, all new wording relative to that first save, 298 revisions, and 4,404 views. Source overlap on the empty first save says nothing.

Pahalgam was opened during the attack in each language. The English page was created at 2025-04-22T14:40:38Z and has 330 sentences on the last save. Hindi was created at 2025-04-24T03:11:29Z, grew from 3 sentences to 86, and has 46,371 views. Urdu was created at 2025-04-24T05:53:15Z, has 6 sentences at the start and 6 at the end, 17 revisions, and 271 views. The three Pahalgam pages are not the same size. is_translation is false for every column, including the Hindi war page whose first source list matches English exactly.

## What this does not show

Page views, topic words, and stance codes are not two India/Pakistan camps. Power on the signed undo lines is 0.

The stance hypothesis is not tested. An English cue list cannot show that Hindi and Urdu take different sides.

Sentiment is not stance. The emotion file is exploratory. Almost every sentence had no emotion word from the short list.

50.5 seconds and 28 minutes are how long a handful of wordings stayed. Both groups are under 10. They are not a test. They are not how far a sentence travelled. A similar later edit is a different measure. Five claims, with embeddings not computed, are not evidence of travel between readers. Wikipedia edits are not posts passed along.

The Hindi page is not the English page in another language. Urdu is not either. A shared list of 91 sites is the first save's sources, followed by a rewrite.

No citation nationality matrix is published. Unknown outlets are still too large a share. No editor is named. No age or city is inferred.

Dammak and Lemmerich, in 2023, measured editor activity and reverts during another war. They did not use a fact-check list. Shi, Yu, Romero, and Horvát, in 2025, measured how long retracted papers stay cited on Wikipedia. The method family is related. The subject here is a sentence in a war article. Kumar, West, and Leskovec, in 2016, found that most Wikipedia hoaxes were caught quickly. That study is about hoax articles, not these sentences. Vosoughi, Roy, and Aral, in 2018, measured how far news travelled on Twitter, and how fast. Their study is not a measure of how long a Wikipedia sentence stays up.

## Ethics

The revisions are public. Editors are stored as codes. A public sign is not a nationality, and it is not applied to a person in this paper. The writing describes content and edits. It does not accuse a community or a country. Findings that could be read as a national result were kept as counts, with the small sample and the unsigned codes stated in the same paragraph.
