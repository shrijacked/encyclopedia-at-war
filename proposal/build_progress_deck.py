"""Build the Tales of Two Sides progress deck.

Every number on a slide comes from a file already in the repo.
The words on the slide are the explanation. A reader who has never
opened Wikipedia should still be able to follow them.

Run: .venv/bin/python proposal/build_progress_deck.py
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "proposal" / "research_proposal_slides.pptx"
FIGURE = ROOT / "figures" / "tales" / "revert_ties.png"

NAVY = RGBColor(0x1B, 0x3A, 0x5F)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x5C, 0x63, 0x70)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

W = Inches(13.333)
H = Inches(7.5)


SLIDES = [
    {
        "kicker": "Social Computing  ·  Plaksha  ·  27 October 2026",
        "title": "Tales of Two Sides",
        "body": (
            "In May 2025, India and Pakistan were fighting.\n\n"
            "Both sides put out reports. Newsrooms that check viral reports later said many of those reports were false or misleading.\n\n"
            "This project asks what happened when those reports had to be written down on Wikipedia."
        ),
        "notes": (
            "The title, Tales of Two Sides, is the one we settled on. "
            "I start with the fighting, not with Wikipedia. "
            "The question is what happened to false reports once they had to be written into the encyclopedia."
        ),
    },
    {
        "title": "First, the fighting.",
        "body": (
            "On 22 April 2025, gunmen attacked tourists in Pahalgam, a town in Kashmir. Twenty-six people were killed.\n\n"
            "On the night of 6 May, India struck targets in Pakistan. The fighting lasted about four days. On 10 May the two sides agreed to stop.\n\n"
            "During those weeks, television, social media, and government accounts on both sides spread claims about ports destroyed, jets shot down, and leaders surrendering.\n\n"
            "Some of those claims were later shown to be false. Some were only a mislabeled video. Some are still disputed."
        ),
        "notes": (
            "I walk through the dates so nobody has to already know the war. "
            "Pahalgam is the attack. The strikes start on 6 May. The stop comes on 10 May. "
            "Then I say the reports came from both sides, and not every report is the same kind of false."
        ),
    },
    {
        "title": "Then, the encyclopedia.",
        "body": (
            "Wikipedia is a public encyclopedia. Anyone can change a page. Other people can change it back.\n\n"
            "Its own rules say a page should not take a side. That rule is called Neutral point of view.\n\n"
            "Researchers have also asked whether each language really stays neutral. One study compared pages about the same war, written in several languages, and asked: is the page neutral, or does it take a national side?\n\n"
            "We are not studying posts on Reddit or X. We are studying the people who write the encyclopedia, in English, Hindi, and Urdu."
        ),
        "notes": (
            "I say what Wikipedia is before I use it. "
            "Neutral point of view is Wikipedia's own rule. "
            "The Srebrenica study is Rogers and Sendijarević, 2012. "
            "I am not studying the crowd on social media. I am studying the editors."
        ),
    },
    {
        "title": "Four words, before any result.",
        "body": (
            "Editor. A person who changes a Wikipedia page. In our files the real name is replaced with a code, Editor 1, Editor 2, and so on. We never say the real name.\n\n"
            "Revert. One person undoes another person's change, so the page goes back to the older words. We draw a line between those two people. The line only means: this person undid that person's edit.\n\n"
            "Claim. One sentence that a fact-checker says is false. A fact-checker is a newsroom whose job is to look at a viral report and say whether it is true. A video, a headline, or a quote from a grieving relative is not yet a claim.\n\n"
            "Edition. The same encyclopedia in one language. We use three: English, Hindi, and Urdu."
        ),
        "notes": (
            "I read the four words slowly. "
            "A revert is not a friendship and it is not a national side. "
            "A claim is one false sentence, not a whole article and not a video."
        ),
    },
    {
        "title": "What we are asking.",
        "body": (
            "1. On the English pages, when one person undoes another's edit, do those fights stay inside one country, or do they cross between India and Pakistan?\n\n"
            "2. After a fact-checker said a sentence was false, how long did the page keep stating that sentence as if it were true?\n\n"
            "3. Which country's news sites does each language cite?\n\n"
            "4. Are the Hindi and Urdu pages their own writing, or a translation of the English page?\n\n"
            "Question 1 is read together with question 3. Question 2 is read together with question 4. A fifth idea, that Hindi pages are opened a lot and edited very little, is only something we noticed. It is not one of the tests."
        ),
        "notes": (
            "Four questions, in ordinary words. "
            "The first goes with the third, because both ask which side shows up on the page. "
            "The second goes with the fourth, because a sentence on a pasted translation is not the same as a sentence written during the war. "
            "The Hindi readers-and-editors gap stays an observation."
        ),
    },
    {
        "title": "Each dot is a person. A line means one person undid the other's edit.",
        "body": (
            "We do not color the dots by country. Wikipedia does not tell us a country for almost anyone. "
            "Only 8 lines join two people who both have a public country sign: 23 signs point to India and 1 points to Pakistan. "
            "That is too few to decide. We do not say the editors split into two camps, and we do not say they did not."
        ),
        "image": FIGURE,
        "notes": (
            "I point at the picture. Each dot is an editor. Each line is a revert. "
            "The right-hand chart compares the few labelled lines with what chance would produce. "
            "I say the numbers: 487 people, 445 lines, 8 labelled pairs, 23 India signs and 1 Pakistan sign. "
            "Then I stop. We cannot decide."
        ),
    },
    {
        "title": "A false sentence counts only if the page states it as fact.",
        "body": (
            "We copied lines from fact-check pages and searched the Wikipedia history for them.\n\n"
            "If the page says the report is false, the words are there, but Wikipedia is correcting the report. That does not count as the false sentence surviving.\n\n"
            "If the page says \"Pakistan claimed this,\" it is quoting someone. That does not count either.\n\n"
            "It counts only when the page itself says the false thing as though it were true. We then record the minute it was added, and the minute it was taken out."
        ),
        "notes": (
            "This is the rule that keeps us from calling a correction a survival. "
            "I give the two cases that do not count: the page debunking a claim, and the page quoting a claim. "
            "Then the one case that does count: the page stating it as fact."
        ),
    },
    {
        "title": "We started with 113 copied lines. Twenty-five of them are false sentences.",
        "body": (
            "The 113 lines came off fact-check pages. Some are a relative's quote. Some are about a recycled video, not a false sentence. Some are the same claim printed by two outlets.\n\n"
            "After reading each line, 25 are false sentences that could actually appear in an encyclopedia article. Ten of them make India look right. Thirteen make Pakistan look right. Two flatter neither side.\n\n"
            "The newsrooms are Alt News, BOOM, and DFRAC. All three are Indian. PIB, an Indian government site, is a fourth source, but many of its checks are short videos and we have not watched them. No Pakistani fact-checker is in the list.\n\n"
            "So this list can tell us what these outlets debunked. It cannot, by itself, tell us the full story of what each side claimed."
        ),
        "notes": (
            "I separate copied lines from real claims. 113 is not the number of claims. 25 is. "
            "Then I say the source limit out loud: Indian fact-checkers, government videos we did not watch, and no Pakistani fact-checker. "
            "I will not pretend this list speaks for both sides equally."
        ),
    },
    {
        "title": "Two of those 25 sentences were stated as fact. Both were gone within a day.",
        "body": (
            "On the English page about the war, on 9 May, just before 1 in the afternoon India time, the page said Pakistani authorities had admitted that the port in Karachi was badly damaged. The next save, 39 seconds later, took that sentence out. After 21 May the port is mentioned only in a list of stories the page calls false.\n\n"
            "On 8 May the same page said Pakistan's army spokesperson had admitted losing two JF-17 fighter jets. That sentence was removed within a few minutes, put back twice in the same hour, and removed again each time.\n\n"
            "None of the 25 sentences is still written as fact in the last saved version of the page.\n\n"
            "Both of the sentences we did find make India look right. We did not find a sentence that makes Pakistan look right stated as fact. Given who our fact-checkers are, we report that as a count. We do not turn it into a conclusion about the two countries."
        ),
        "notes": (
            "Two cases, told as stories, with the clock. "
            "Karachi port, 39 seconds. "
            "Two jets, removed three times inside an hour. "
            "Then the limit: both flatter India, and our fact-checkers are Indian, so this is a count, not a verdict on the countries."
        ),
    },
    {
        "title": "The Hindi page and the Urdu page are not the same kind of page.",
        "body": (
            "The Hindi page about the war was created on 12 May, two days after the fighting stopped. The first save was already a long page, because someone translated the English page and pasted it in. Only 27 edits came after that. The 39-second Karachi sentence was already gone before this page existed.\n\n"
            "The Urdu page was created on 7 May, while the fighting was still going on. It started as a short page and grew as people wrote it.\n\n"
            "Where Hindi or Urdu mentions Karachi, the sentence says Pakistan claimed that drones were sent toward the city. That is a different sentence. It is not the admission about the port.\n\n"
            "The Urdu page also has a line saying one JF-17 was shot down. That is not the sentence about the spokesperson admitting two losses."
        ),
        "notes": (
            "I contrast the two pages by when they were born. "
            "Hindi arrives after the ceasefire, as a paste. "
            "Urdu is being written during the war. "
            "Then I check the two English sentences against those pages, and they are not the same sentences."
        ),
    },
    {
        "title": "We listed the news sites. We do not yet know most of their countries.",
        "body": (
            "Each Wikipedia page names the websites it used as sources.\n\n"
            "We tried to mark each site Indian, Pakistani, international, or not yet known.\n\n"
            "On the count we already ran, more than half the sites had no country. Many of the Indian-looking counts came from ordinary pages, such as the page about the prime minister, not from links added during the war.\n\n"
            "We stopped. We will not guess a country. We will not say that Hindi avoids Pakistani newspapers, or that Urdu avoids Indian ones."
        ),
        "notes": (
            "This slide is a stop sign. "
            "I say we have the list of sites, and we do not have the countries. "
            "Guessing would produce a result we cannot stand behind."
        ),
    },
    {
        "title": "What we will not say.",
        "body": (
            "We will not say the editors split into an Indian side and a Pakistani side. We do not have the evidence.\n\n"
            "We will not say there were no sides. Missing evidence is not a finding that the sides were absent.\n\n"
            "We will not name a Wikipedia account. We will not call any person a nationalist.\n\n"
            "Wikipedia does not tell us an editor's age or city. We do not guess them."
        ),
        "notes": (
            "Four refusals. I read them as boundaries, not as modesty. "
            "The one I slow down on is the second: we also do not claim that camps were absent."
        ),
    },
    {
        "title": "Where the paper stands.",
        "body": (
            "The title is Tales of Two Sides.\n\n"
            "The opening is the fighting. Wikipedia is the place where the two stories had to be written down, under rules anyone can read, in three languages.\n\n"
            "What we can say today: on the English pages, people were undoing each other's edits. Two false sentences were stated as fact, and both were gone within a day.\n\n"
            "What we cannot say yet: whose news is cited, and how the Hindi and Urdu pages treat the full list of 25 sentences once those sentences are searched in Hindi and Urdu words, not only in English words."
        ),
        "notes": (
            "I close on the title, then one sentence of what we can say, then one sentence of what we cannot. "
            "I do not add a new question on this slide."
        ),
    },
]


def _set_run(paragraph, text, size, bold, color, font="Calibri"):
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    return run


def _box(slide, left, top, width, height):
    shape = slide.shapes.add_textbox(left, top, width, height)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame.margin_left = Emu(0)
    frame.margin_right = Emu(0)
    return frame


def _write(frame, blocks, size, color, bold=False, space_after=10, align=PP_ALIGN.LEFT):
    frame.clear()
    for index, block in enumerate(blocks):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_after = Pt(space_after)
        paragraph.line_spacing = 1.08
        _set_run(paragraph, block, size, bold, color)
    frame.paragraphs[0].space_before = Pt(0)


def _footer(slide, number, total):
    frame = _box(slide, Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.28))
    frame.clear()
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.LEFT
    _set_run(paragraph, f"Tales of Two Sides   ·   {number} / {total}", 12, False, MUTED)


def _notes(slide, text):
    notes = slide.notes_slide.notes_text_frame
    notes.text = text


def build() -> Path:
    if not FIGURE.exists():
        raise SystemExit(f"Missing figure: {FIGURE}")
    deck = Presentation()
    deck.slide_width = W
    deck.slide_height = H
    blank = deck.slide_layouts[6]
    total = len(SLIDES)
    for number, spec in enumerate(SLIDES, start=1):
        slide = deck.slides.add_slide(blank)
        background = slide.shapes.add_shape(1, Emu(0), Emu(0), W, H)
        background.fill.solid()
        background.fill.fore_color.rgb = WHITE
        background.line.fill.background()

        top = Inches(0.38)
        if spec.get("kicker"):
            kicker = _box(slide, Inches(0.55), top, Inches(12.2), Inches(0.32))
            _write(kicker, [spec["kicker"]], 14, NAVY, bold=True, space_after=0)
            top = Inches(0.72)

        title = _box(slide, Inches(0.55), top, Inches(12.2), Inches(0.95))
        title.word_wrap = True
        _write(title, [spec["title"]], 30, NAVY, bold=True, space_after=0)

        body_top = top + Inches(1.05)
        if spec.get("image"):
            body = _box(slide, Inches(0.55), body_top, Inches(12.2), Inches(0.95))
            _write(body, [p for p in spec["body"].split("\n\n") if p], 16, INK, space_after=2)
            slide.shapes.add_picture(str(spec["image"]), Inches(1.15), Inches(2.55), height=Inches(4.4))
        else:
            body = _box(slide, Inches(0.55), body_top, Inches(12.2), Inches(5.7))
            try:
                body._txBody.bodyPr.set("anchor", "t")
            except Exception:
                pass
            _write(body, [p for p in spec["body"].split("\n\n") if p], 20, INK, space_after=12)
        _footer(slide, number, total)
        _notes(slide, spec["notes"])
    deck.save(OUT)
    return OUT


if __name__ == "__main__":
    path = build()
    print(path)
