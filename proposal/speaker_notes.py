"""Spoken notes for Tales of Two Sides.

Each note is what to say while the slide is up. Numbers are the ones already
on that slide. The deck builder calls apply() after a patch so a rebuild
does not put the cue-card notes back.
"""

from __future__ import annotations

# Unique text on the slide, then the note.
TALK = (
    (
        "This project asks what happened when those reports had to be written down on Wikipedia.",
        "I start with the fighting, not with Wikipedia. In May 2025 India and Pakistan were fighting, both sides were putting reports out, and newsrooms that check viral claims later said a lot of those reports were false or misleading. This talk is about what happened when those reports had to be written down on Wikipedia. The title is Tales of Two Sides.",
    ),
    (
        "First, the fighting.",
        "I walk through the dates so nobody has to already know the war. On 22 April 2025 gunmen attacked tourists in Pahalgam and 26 people were killed. On the night of 6 May, India struck targets in Pakistan. The fighting lasted about four days, and on 10 May the two sides agreed to stop. In those weeks, television, social media, and government accounts on both sides spread claims about ports, jets, and leaders. Some of those claims were later shown to be false. Some were a mislabeled video. Some are still disputed.",
    ),
    (
        "Then, the encyclopedia.",
        "Wikipedia is public. Anyone can change a page, and someone else can change it back. Its own rule is called Neutral point of view: a page is not supposed to take a side. I am citing that rule. I am not claiming a reader experiences the pages as neutral. Rogers and Sendijarevic asked this kind of question in 2012 about the Srebrenica pages. That was their study. Mine is the editors of this war, in English, Hindi, and Urdu. I left Reddit and X alone.",
    ),
    (
        "Four words, before any result.",
        "Four words, then I can talk about results. An editor is a person who changes a page. In the files the name is a code. I never say the real name. A revert is one person undoing another person's save, so the page goes back to the older words. The line between two people only means that. It is not a friendship, and it is not a national side. A claim is one sentence a fact-checker says is false. A video or a headline is not yet a claim. An edition is the encyclopedia in one language. I use English, Hindi, and Urdu.",
    ),
    (
        "What we are asking.",
        "Four questions, and they pair up. The first goes with the third: who undoes whose edit, and whose news the Hindi and Urdu pages cite. The second goes with the fourth: how long a false sentence stayed, and whether the Hindi or Urdu page was written during the war or pasted afterwards. A sentence on a pasted translation is not the same as a sentence written during the fighting. How often the Hindi pages were read and edited is a finding beside those four. It is not a fifth question.",
    ),
    (
        "Each dot is a person.",
        "Each dot is a person. On the left, who undid whom: 585 editors and 687 lines, with no country color. The largest component is 354 people. On the right, who replied to whom: 551 editors and 1,547 replies. A color there is a public sign, not a home address, and it does not show two camps. Power stays 0. Matplotlib drew this. Gephi was suggested for a clearer layout. Gephi was not used. The drawn panel is the largest component. The same graph has 1,646 editors and 740 directed lines. 1,061 people edited and have no undo line, so they sit as grey dots beside the panel. 38 people wrote on the talk page and have no reply line.",
    ),
    (
        "How to read these pictures.",
        "A dot is a person. A line on the left is an undo, not a friendship. A line on the right is a reply, which is an answer, not an undo. A sign is not a nationality. I do not know anyone's country or where they live. Wikipedia does not list a country for an editor. The only mark I can see is which other language Wikipedias they also edit, and only after at least five edits. One stray edit does not count. India-side languages are Hindi, Bengali, Tamil, Telugu, Marathi, Malayalam, Kannada, Gujarati, Odia, Sanskrit, Nepali, and Assamese. Pakistan-side languages are Urdu, Punjabi, Sindhi, and Pashto. I looked up all 585 people. 46 have a sign: 45 toward India, 1 toward Pakistan. The other 539 have no sign.",
    ),
    (
        "What those 16 lines are.",
        "The chart does not count every line. It counts a line only when both people have a sign. Only 16 lines pass. Two of those 16 join an India sign to the Pakistan sign. The other 14 join two India signs. Because 45 of the 46 signs say India, chance would draw a cross on fewer than 1 of these 16 lines. I saw 2. p equals 0.33, so a gap this size would still show up about one time in three. Power equals 0, so the test is too weak to answer either way. On the talk page, 29 replies join two people with a sign, p equals 0.82, and power is 0 again. That is too weak to call an echo chamber.",
    ),
    (
        "What changes if we color the dots by country.",
        "This is the undo network, not the reply network. The only change is color. Grey means no sign, and there are 539 grey dots. Dark blue is the India editing sign, 45 dots, and blue is not a nationality. The one rust dot is the Pakistan editing sign. Almost every dot stays grey. Coloring the dots does not make two camps.",
    ),
    (
        "Undo lines, without country colours.",
        "Read the picture from the bottom, then up. The bottom is the kind of event: Pahalgam, strikes, air war, leaders, ceasefire, and the lead. The lead is not one event. A pair is two people who each undid the other's edit. It is not a friendship, and it is not a false sentence being corrected. There are 231 pairs on these six pages, 41.4 per 1,000 edits. The Pope Francis page, counted the same way, is 58.8. Do not compare this with 77.0. That was a different set of pages. The tall bar is 184 pairs, and the lead is 117. Most undos do not sit in one kind of event. These bars are editor pairs, not a claim corrected or reverted. That split is only the two English sentences. Hindi and Urdu have none.",
    ),
    (
        "A false sentence counts only if the page states it as fact.",
        "I copied lines from fact-check pages and searched the Wikipedia history for them. Two cases do not count. If the page says the report is false, Wikipedia is correcting it. If the page says Pakistan claimed this, it is quoting someone. The one case that counts is the page stating the false thing as though it were true. Then I write down the minute it went in and the minute it came out.",
    ),
    (
        "113 copied lines. 25 of them are false sentences.",
        "113 is every line I copied. It is not 113 claims. The pages are Alt News, BOOM, and DFRAC, three Indian newsrooms, from 22 April to 30 June 2025. After reading each line, 25 are false sentences that could appear in an article. Ten make India look right. Thirteen make Pakistan look right. Two flatter neither side. Soch, in Pakistan, published 34 pages in the same weeks. 20 are videos or pictures and were not searched. 12 sentences were searched. None was stated as fact, so they are not part of the 25. PIB's videos were not watched. AFP returned HTTP 403. This list can say what these outlets debunked. It cannot, by itself, tell the full story of what each side claimed.",
    ),
    (
        "Where the page and the fact-checker meet.",
        "113 lines are not 113 claims. Of the 25 conflict false statements, 10 flatter India, 13 flatter Pakistan, and 2 flatter neither. Two of the 25 were stated as fact, L020 and L038, four clocks, and both flattered India. 23 of the 25 have no Wikipedia sentence. That is not an agreement, and it is not a conflict. Agreement inside the 25 is 0. The 21 keyword hits are not a second coding. 11 disputed lines are inconclusive. They are not called true or false. The fact-checkers are Indian newsrooms, so this is a count, not a conclusion about the two countries.",
    ),
    (
        "Two of the 25 were stated as fact. Both were gone within a day.",
        "Two sentences, and both were gone the day they were written. On 9 May the English page said Pakistani authorities had admitted heavy damage at Karachi port. The next save took it out. It lasted 39 seconds. On 8 May the same page said Pakistan's army spokesperson had admitted losing two JF-17s. That sentence was removed, put back twice in the same hour, and removed again each time within minutes. None of the 25 is still written as fact. Both sentences make India look right. I did not find one that makes Pakistan look right stated as fact. Hindi and Urdu wording for these two was searched and not found. I do not turn that into a verdict on the countries.",
    ),
    (
        "How long a false sentence and a correct sentence stayed.",
        "I wrote down how many seconds each sentence stayed unchanged, then took the middle of the list. Both groups are under 10, so this is not a test. False median 50.5 seconds. Two sentences, four clocks. True median 28 minutes, n equals 7. This does not say false news lasts shorter. The true sentences are unsigned background facts, not the Karachi or JF-17 kind. Those sentences are not called true. The blue line is the same-day median, 47 minutes. The rule on the count slide is the rule used here. Karachi was a revert. The JF-17 line was one revert and two edits. These clocks measure how long a sentence stayed, not how far it travelled. The English conflict page had 1,082,150 views in the stored window. That number is the page, not either sentence. On 8 May the page had 2,247 views, on 9 May 1,798, and the Karachi sentence has no view count of its own. On 10 May it had 66,034 views. The public count is one number per day, so it is not the sentence's reach. The 28 minutes is how long the exact sentence stayed unchanged. It is not how long the wider episode stayed open. One Pahalgam row is unchanged for 145 seconds. That row's episode runs from 23 April to 29 April. Do not read the left chart as six days.",
    ),
    (
        "The Hindi page and the Urdu page are not the same kind of page.",
        "These are not the same kind of page. The Hindi war page was created on 12 May, two days after the fighting stopped. The first save was already 124,693 bytes, and it cited 91 websites. All 91 were already on the English page 27 minutes earlier. It is not tagged as Wikipedia's translation tool. A few edits that day reworded most sentences, one section at a time, and the cited sites stayed the same 91. That is rewording of the pasted text, not new sources. 26 edits came after the first save. The Urdu page started on 7 May, during the fighting, at 1,472 bytes, with no citations, and then grew. Where Hindi or Urdu mentions Karachi, the sentence says Pakistan claimed drones were sent toward the city. That is not the admission about the port.",
    ),
    (
        "Hindi pages had fewer readers. Edits per reader are not one result.",
        "This is a pilot count, not a test. Read the rows that are actually in the figure. The Hindi war page is about the same as English, 267 against 276. Indus Waters has more views per edit than English, 1,766 against 677, so that page was edited less per reader. Pakistan Air Force in Hindi has 9 edits, so that ratio is a thin count. Do not say Hindi was edited less as a language. Views per edit are not one language result.",
    ),
    (
        "Two counts of news sites. They are not the same count.",
        "A news site counts only if it was added between 22 April and 30 June, and only if the link sits in a reference. There are two counts, and they are not the same count. The older whole-set count still has 29 percent with no country. That count is not the event-type chart. The event-type chart is unsigned. One Hindi cell is under 20 percent unknown. Do not read 14 own and 0 other as Hindi avoids Pakistani newspapers.",
    ),
    (
        "Whose news, one kind of event at a time.",
        "The bottom is the kind of event: Pahalgam, strikes, air war, leaders, ceasefire. The lead is not on this chart. Blue is own, red is the other side, green is international, and grey is a site whose country I do not know. The labels are unsigned. This is not a nationality finding. Hindi Pahalgam meets the rule: 14 own, 0 other, 8 international, 5 unknown. The star marks that cell. Do not read this as Hindi avoids Pakistani newspapers. English is not on this chart.",
    ),
    (
        "What we will not say.",
        "Four things I will not say. I will not say the editors split into an Indian side and a Pakistani side. I do not have the evidence. I will also not say there were no sides. Missing evidence is not proof that the sides were absent. I will not name a Wikipedia account, and I will not call any person a nationalist. Wikipedia does not tell me an editor's age or city. I do not guess them.",
    ),
    (
        "Five things this work can say.",
        "Five things, and then I stop. Coloring editors does not make two camps, because most dots have no country sign. Two false sentences were stated as fact and removed within minutes. The false middle is 50.5 seconds. The true middle is 28 minutes. Not a test, and not how far it travelled. Do not offer the work as a finding that Wikipedia sided against India. The two short sentences flattered India, and 13 of the 25 false statements flatter Pakistan. The Hindi war page was created on 12 May, after the fighting, with 91 of 91 sites already on the English page. The Urdu page started on 7 May, small, with no citations. Views per edit are not one language result. 113 lines became 25 conflict false statements. Disputed and inconclusive lines were not called true or false.",
    ),
    (
        "Readers are not two camps.",
        "The edition with the most views is not the same topic to topic. On Pahalgam, English is far ahead: 2,326,691 views, Hindi 46,371, Urdu 271. On the Indian Air Force page, English is ahead again: 579,099, Hindi 10,763, Urdu 167. On the Pakistan Air Force page, Urdu has more views than Hindi, 1,883 against 1,490, and Hindi has 9 edits. That views-per-edit ratio is a thin count. A star on the figure marks a thin edit count. The ranking is not a national camp.",
    ),
    (
        "Themes come from the words on the page.",
        "I read the lead first, then fit a word list for each language on its own. Negation stays in the text. English uses 3 topics, because that count had the highest coherence. The words include Pakistan, India, attack, Kashmir, strikes, and aircraft. Hindi uses 2 topics and Urdu uses 2. The lists overlap, and Hindi and Urdu still contain grammar words. The Hindi word for not is still in the list, so that part of the preprocessing did what I asked. I would not name a theme off these lists. A label is the words the fit returned. It is not a name I brought in, and it is not a camp. Sentences whose top two topics are close: English 30, Hindi 12, Urdu 10. This is unsigned.",
    ),
    (
        "Stance is not the same as sentiment.",
        "Stance asks which account a sentence lines up with. I read the sentence before it, the sentence, and the sentence after it. The cue list is English. Out of 695 English sentences, Indian-account cues hit 1 and Pakistani-account cues hit 3. 417 sentences name the conflict without a side cue. Hindi, 351 sentences, and Urdu, 241, fired no side cue. That is the limit of an English list, not a finding that the pages agree. The idea that English and Hindi line up while Urdu differs was not tested. Emotion is a separate count, anger 1, excitement 0, low mood 0, and it is not a method I chose. Sentiment of a neighbor does not set the target.",
    ),
    (
        "A sentence can stay, or it can come back.",
        "The left side is how long one wording stayed. False middle 50.5 seconds, n equals 4. True middle 28 minutes, n equals 7. Both groups are under 10. Not a test. That clock is not how far a sentence travelled. Wikipedia edits are not posts passed along. A second look follows at most 5 claims through later saves. Embeddings were not computed. L020 came back as 1 wording, L038 as 1, T04 as 4, T10 as 3, and T02 as 4. Same-string returns: 4. Similar later wordings: 2. This is a proxy, not a measure of travel. The handful of versions is exploratory.",
    ),
    (
        "Three pages, not one translation.",
        "Keep the three pages separate. The Hindi war page was created on 12 May 2025. Its first save shares 91 of 91 cited sites with English, and the translation tag is false. Of 265 sentences on the last Hindi save, 233 were not on the first save, and 232 are new wording. So the page began from English sources and was then rewritten. The Urdu war page was created on 7 May 2025 with 8 sentences and 0 citations. The last save has 235 sentences. It started smaller, earlier, and with no citations. Pahalgam was opened during the attack in each language, and the last save is a different size: English 330 sentences, Hindi 86, Urdu 6. Do not call these translations.",
    ),
    (
        "Where the paper stands.",
        "This is where the paper stands. Coloring the dots does not make two camps. The false median is 50.5 seconds, two sentences and four clocks, and the true median is 28 minutes, n equals 7. The two medians are not a test. The Hindi war page began as a copy of English sources, and per reader it was not edited less than English. Hindi and Urdu sourcing by event type is on the chart. The labels are unsigned. It is not a nationality result. I do not give country counts.",
    ),
)


def apply(deck) -> None:
    """Replace speaker notes. Does not touch slide text or pictures."""
    from proposal.build_progress_deck import _notes

    blobs = []
    for slide in deck.slides:
        parts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                parts.append(shape.text_frame.text)
        blobs.append("\n".join(parts))
    for needle, note in TALK:
        hits = [index for index, blob in enumerate(blobs) if needle in blob]
        if len(hits) != 1:
            raise SystemExit(f"Speaker note matched {len(hits)} slides: {needle[:60]}")
        _notes(deck.slides[hits[0]], note, donor=deck.slides[0])
