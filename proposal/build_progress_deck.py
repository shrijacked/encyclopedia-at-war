"""Build the Tales of Two Sides deck.

The words stay plain. The slides are designed: a cover, a paper page,
cards, numbered questions, and the network figure.

Writes proposal/tales_of_two_sides.pptx.
Run: .venv/bin/python proposal/build_progress_deck.py
"""

from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "proposal" / "tales_of_two_sides.pptx"
FIGURE = ROOT / "figures" / "tales" / "revert_ties.png"

NAVY = RGBColor(0x1B, 0x3A, 0x5F)
INK = RGBColor(0x1C, 0x19, 0x17)
MUTED = RGBColor(0x5E, 0x58, 0x50)
RUST = RGBColor(0x8E, 0x3B, 0x2E)
PAPER = RGBColor(0xF6, 0xF1, 0xE7)
CREAM = RGBColor(0xFB, 0xF7, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RULE = RGBColor(0xD9, 0xD0, 0xC3)

W = Inches(13.333)
H = Inches(7.5)


def _run(paragraph, text, size, bold, color, font="Calibri"):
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
    frame.margin_top = Emu(0)
    frame.margin_bottom = Emu(0)
    return frame


def _fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    # PowerPoint otherwise draws a default shadow on some themes.
    effect = shape._element.find(qn("a:effectLst"))
    if effect is not None:
        shape._element.remove(effect)


def _rect(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    _fill(shape, color)
    return shape


def _write(frame, blocks, size, color, bold=False, space_after=8, align=PP_ALIGN.LEFT, spacing=1.05):
    frame.clear()
    for index, block in enumerate(blocks):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_after = Pt(space_after)
        paragraph.line_spacing = spacing
        _run(paragraph, block, size, bold, color)


def _ensure_notes_body(slide, donor):
    """Slides inserted later have notes pages with no body box. Copy one in."""
    from copy import deepcopy
    from pptx.oxml.ns import qn

    notes = slide.notes_slide
    if notes.notes_text_frame is not None:
        return notes.notes_text_frame
    source = None
    for shape in donor.notes_slide._element.iter(qn("p:sp")):
        ph = shape.find(".//" + qn("p:ph"))
        if ph is not None and ph.get("type") == "body":
            source = shape
            break
    if source is None:
        return None
    clone = deepcopy(source)
    name = clone.find(".//" + qn("p:cNvPr"))
    if name is not None:
        name.set("id", "900")
    tree = notes._element.find(qn("p:cSld")).find(qn("p:spTree"))
    tree.append(clone)
    return notes.notes_text_frame


def _notes(slide, text, donor=None):
    frame = slide.notes_slide.notes_text_frame
    if frame is None and donor is not None:
        frame = _ensure_notes_body(slide, donor)
    if frame is None:
        return
    frame.text = text


def _chrome(slide, number, total, label):
    _rect(slide, 0, 0, W, H, PAPER)
    _rect(slide, 0, 0, Inches(0.16), H, NAVY)
    mark = _box(slide, Inches(0.62), Inches(0.32), Inches(8), Inches(0.28))
    _write(mark, [f"{number:02d}    {label}"], 13, RUST, bold=True, space_after=0)
    foot = _box(slide, Inches(0.62), Inches(7.12), Inches(8), Inches(0.26))
    _write(foot, ["Tales of Two Sides"], 12, MUTED, space_after=0)
    num = _box(slide, Inches(11.2), Inches(7.12), Inches(1.5), Inches(0.26))
    _write(num, [f"{number}  /  {total}"], 12, MUTED, space_after=0, align=PP_ALIGN.RIGHT)


def _title(slide, text, top=Inches(0.68), height=Inches(1.15), size=32):
    frame = _box(slide, Inches(0.62), top, Inches(12.0), height)
    _write(frame, [text], size, NAVY, bold=True, space_after=0, spacing=0.95)
    return top + height


def _rule(slide, top):
    _rect(slide, Inches(0.64), top, Inches(1.35), Inches(0.045), RUST)


def cover(slide, spec, number, total):
    _rect(slide, 0, 0, W, H, NAVY)
    _rect(slide, 0, 0, Inches(0.18), H, RUST)
    kick = _box(slide, Inches(0.85), Inches(1.35), Inches(11), Inches(0.32))
    _write(kick, [spec["kicker"]], 15, RGBColor(0xE7, 0xD7, 0xC3), bold=True, space_after=0)
    title = _box(slide, Inches(0.82), Inches(2.05), Inches(11.5), Inches(1.35))
    _write(title, [spec["title"]], 60, WHITE, bold=True, space_after=0, spacing=0.92)
    _rect(slide, Inches(0.88), Inches(3.6), Inches(2.15), Inches(0.055), RUST)
    body = _box(slide, Inches(0.85), Inches(3.95), Inches(10.6), Inches(2.2))
    _write(body, spec["body"].split("\n\n"), 22, CREAM, space_after=12, spacing=1.05)
    foot = _box(slide, Inches(0.85), Inches(6.85), Inches(10), Inches(0.28))
    _write(foot, ["Plaksha  ·  Social Computing  ·  12 November 2026"], 14, RGBColor(0xC8, 0xB6, 0xA0), space_after=0)
    _notes(slide, spec["notes"])


def prose(slide, spec, number, total):
    _chrome(slide, number, total, spec["label"])
    bottom = _title(slide, spec["title"], height=Inches(1.25) if len(spec["title"]) > 42 else Inches(0.85))
    _rule(slide, bottom + Inches(0.08))
    body = _box(slide, Inches(0.62), bottom + Inches(0.32), Inches(12.0), Inches(5.3))
    _write(body, spec["body"].split("\n\n"), spec.get("size", 20), INK, space_after=12, spacing=1.08)
    _notes(slide, spec["notes"])


def cards(slide, spec, number, total):
    _chrome(slide, number, total, spec["label"])
    bottom = _title(slide, spec["title"], height=Inches(0.7))
    _rule(slide, bottom + Inches(0.02))
    gap = Inches(0.18)
    left0 = Inches(0.62)
    top0 = bottom + Inches(0.28)
    card_w = Inches(5.95)
    card_h = Inches(2.28)
    for index, card in enumerate(spec["cards"]):
        col = index % 2
        row = index // 2
        left = left0 + col * (card_w + gap)
        top = top0 + row * (card_h + gap)
        shape = _rect(slide, left, top, card_w, card_h, CREAM)
        shape.shadow.inherit = False
        word = _box(slide, left + Inches(0.28), top + Inches(0.22), card_w - Inches(0.5), Inches(0.42))
        _write(word, [card["word"]], 26, NAVY, bold=True, space_after=0)
        copy = _box(slide, left + Inches(0.28), top + Inches(0.72), card_w - Inches(0.5), Inches(1.4))
        _write(copy, [card["text"]], 15, INK, space_after=0, spacing=1.05)
    _notes(slide, spec["notes"])


def questions(slide, spec, number, total):
    _chrome(slide, number, total, spec["label"])
    bottom = _title(slide, spec["title"], height=Inches(0.55))
    top = bottom + Inches(0.12)
    for index, item in enumerate(spec["items"]):
        y = top + Inches(index * 1.05)
        numeral = _box(slide, Inches(0.62), y, Inches(0.7), Inches(0.5))
        _write(numeral, [f"{index + 1}"], 28, RUST, bold=True, space_after=0)
        text = _box(slide, Inches(1.4), y + Inches(0.04), Inches(11.1), Inches(1.0))
        _write(text, [item], 18, INK, space_after=0, spacing=1.02)
    band = _rect(slide, Inches(0.62), Inches(6.22), Inches(12.05), Inches(0.78), CREAM)
    band.shadow.inherit = False
    note = _box(slide, Inches(0.82), Inches(6.32), Inches(11.65), Inches(0.58))
    _write(note, [spec["footer"]], 14, NAVY, space_after=0)
    _notes(slide, spec["notes"])


def figure(slide, spec, number, total):
    _chrome(slide, number, total, spec["label"])
    _title(slide, spec["title"], height=Inches(0.95), size=26)
    caption = _box(slide, Inches(0.62), Inches(1.7), Inches(12.05), Inches(0.55))
    _write(caption, [spec["body"]], 15, INK, space_after=0, spacing=1.02)
    slide.shapes.add_picture(str(FIGURE), Inches(1.05), Inches(2.32), height=Inches(4.55))
    _notes(slide, spec["notes"])


def findings(slide, spec, number, total):
    _chrome(slide, number, total, spec["label"])
    _title(slide, spec["title"], height=Inches(0.85), size=28)
    gap = Inches(0.2)
    card_w = Inches(5.95)
    card_h = Inches(3.55)
    top = Inches(1.85)
    for index, card in enumerate(spec["cards"]):
        left = Inches(0.62) + index * (card_w + gap)
        shape = _rect(slide, left, top, card_w, card_h, CREAM)
        shape.shadow.inherit = False
        _rect(slide, left, top, card_w, Inches(0.08), RUST if index == 0 else NAVY)
        big = _box(slide, left + Inches(0.28), top + Inches(0.28), card_w - Inches(0.5), Inches(0.7))
        _write(big, [card["big"]], 32, NAVY, bold=True, space_after=0)
        copy = _box(slide, left + Inches(0.28), top + Inches(1.1), card_w - Inches(0.5), Inches(2.2))
        _write(copy, [card["text"]], 15, INK, space_after=0, spacing=1.05)
    foot = _box(slide, Inches(0.62), Inches(5.55), Inches(12.05), Inches(1.35))
    _write(foot, spec["after"].split("\n\n"), 16, INK, space_after=8, spacing=1.05)
    _notes(slide, spec["notes"])


BUILDERS = {
    "cover": cover,
    "prose": prose,
    "cards": cards,
    "questions": questions,
    "figure": figure,
    "findings": findings,
}


SLIDES = [
    {
        "layout": "cover",
        "kicker": "A PROGRESS TALK",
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
        "layout": "prose",
        "label": "THE FIGHTING",
        "title": "First, the fighting.",
        "body": (
            "On 22 April 2025, gunmen attacked tourists in Pahalgam, a town in Kashmir. Twenty-six people were killed.\n\n"
            "On the night of 6 May, India struck targets in Pakistan. The fighting lasted about four days. On 10 May the two sides agreed to stop.\n\n"
            "During those weeks, television, social media, and government accounts on both sides spread claims about ports destroyed, jets shot down, and leaders surrendering.\n\n"
            "Some of those claims were later shown to be false. Some were only a mislabeled video. Some are still disputed."
        ),
        "notes": (
            "I walk through the dates so nobody has to already know the war. "
            "Pahalgam is the attack. The strikes start on 6 May. The stop comes on 10 May."
        ),
    },
    {
        "layout": "prose",
        "label": "THE PLACE",
        "title": "Then, the encyclopedia.",
        "body": (
            "Wikipedia is a public encyclopedia. Anyone can change a page. Other people can change it back.\n\n"
            "Its own rules say a page should not take a side. That rule is called Neutral point of view.\n\n"
            "Other people have asked this before us. In 2012, Richard Rogers and Emina Sendijarević compared Wikipedia pages about one war, the war in Srebrenica, written in several languages. They asked: is the page neutral, or does it take a national side? That was their study. This project is ours.\n\n"
            "We are not studying posts on Reddit or X. We are studying the people who write the encyclopedia, in English, Hindi, and Urdu."
        ),
        "notes": (
            "Neutral point of view is Wikipedia's own rule. "
            "Richard Rogers and Emina Sendijarević, 2012, compared the Srebrenica pages. That is their study, not ours. "
            "I am studying the editors of this war, not the crowd on social media."
        ),
    },
    {
        "layout": "cards",
        "label": "THE WORDS",
        "title": "Four words, before any result.",
        "cards": [
            {
                "word": "Editor",
                "text": "A person who changes a Wikipedia page. In our files the real name becomes a code, Editor 1, Editor 2, and so on. We never say the real name.",
            },
            {
                "word": "Revert",
                "text": "One person undoes another person's change, so the page goes back to the older words. A line between two people only means: this person undid that person's edit.",
            },
            {
                "word": "Claim",
                "text": "One sentence a fact-checker says is false. A fact-checker is a newsroom that checks a viral report. A video, a headline, or a quote from a relative is not yet a claim.",
            },
            {
                "word": "Edition",
                "text": "The same encyclopedia in one language. We use three: English, Hindi, and Urdu.",
            },
        ],
        "notes": (
            "I read the four words slowly. "
            "A revert is not a friendship and it is not a national side. "
            "A claim is one false sentence."
        ),
    },
    {
        "layout": "questions",
        "label": "THE QUESTIONS",
        "title": "What we are asking.",
        "items": [
            "On the English pages, when one person undoes another's edit, do those fights stay inside one editing sign, or do they cross between an India sign and a Pakistan sign?",
            "After a fact-checker said a sentence was false, how long did the page keep stating that sentence as if it were true?",
            "Which country's news sites does each language cite?",
            "Are the Hindi and Urdu pages their own writing, or a translation of the English page?",
        ],
        "footer": "Question 1 is read with question 3. Question 2 is read with question 4. A fifth idea, that Hindi pages are opened a lot and edited very little, is only something we noticed. It is not one of the tests.",
        "notes": (
            "Four questions. The first goes with the third. The second goes with the fourth, "
            "because a sentence on a pasted translation is not the same as a sentence written during the war."
        ),
    },
    {
        "layout": "figure",
        "label": "THE PEOPLE",
        "title": "Each dot is a person.",
        "body": "A line means one person undid the other's edit. The dots are not colored by country. Only 8 lines join two people with a public country sign: 23 point to India, 1 to Pakistan. Too few to decide.",
        "notes": (
            "I point at the picture. 487 people, 445 lines, 8 labelled pairs. Then I stop. We cannot decide."
        ),
    },
    {
        "layout": "prose",
        "label": "THE RULE",
        "title": "A false sentence counts only if the page states it as fact.",
        "body": (
            "We copied lines from fact-check pages and searched the Wikipedia history for them.\n\n"
            "If the page says the report is false, the words are there, but Wikipedia is correcting the report. That does not count.\n\n"
            "If the page says “Pakistan claimed this,” it is quoting someone. That does not count either.\n\n"
            "It counts only when the page itself says the false thing as though it were true. We then record the minute it was added, and the minute it was taken out."
        ),
        "notes": (
            "Two cases do not count: the page correcting a claim, and the page quoting a claim. "
            "One case counts: the page stating it as fact."
        ),
    },
    {
        "layout": "prose",
        "label": "THE LIST",
        "title": "113 copied lines. 25 of them are false sentences.",
        "size": 18,
        "body": (
            "The 113 lines came off fact-check pages. Some are a relative's quote. Some are about a recycled video. Some are the same claim printed twice.\n\n"
            "After reading each line, 25 are false sentences that could appear in an encyclopedia article. Ten make India look right. Thirteen make Pakistan look right. Two flatter neither side.\n\n"
            "Alt News, BOOM, and DFRAC are Indian. PIB's videos were not watched. Soch Fact Check, in Pakistan, published 34 pages in the same weeks. 20 are videos or pictures and were not searched. 12 sentences were searched. None was stated as fact on these pages, so they are not part of the 25. AFP returned HTTP 403.\n\n"
            "This list can tell us what these outlets debunked. It cannot, by itself, tell the full story of what each side claimed."
        ),
        "notes": (
            "113 is not the number of claims. 25 is. "
            "Soch published 34 pages. 20 are videos or pictures and were not searched. "
            "12 sentences were searched. None was stated as fact, so they are not part of the 25. "
            "PIB's videos were not watched. AFP returned HTTP 403."
        ),
    },
    {
        "layout": "findings",
        "label": "WHAT WE FOUND",
        "title": "Two of the 25 were stated as fact. Both were gone within a day.",
        "cards": [
            {
                "big": "39 seconds",
                "text": "On 9 May, just before 1 in the afternoon India time, the English page said Pakistani authorities had admitted that the port in Karachi was badly damaged. The next save took that sentence out.",
            },
            {
                "big": "Three times",
                "text": "On 8 May the same page said Pakistan's army spokesperson had admitted losing two JF-17 fighter jets. The sentence was removed, put back twice in the same hour, and removed again each time within minutes.",
            },
        ],
        "after": (
            "None of the 25 sentences is still written as fact.\n\n"
            "Both sentences we found make India look right. We did not find one that makes Pakistan look right stated as fact. Our fact-checkers are Indian, so this is a count, not a conclusion about the two countries."
        ),
        "notes": (
            "Karachi port, 39 seconds. Two jets, removed three times inside an hour. "
            "Both flatter India. I do not turn that into a verdict on the countries."
        ),
    },
    {
        "layout": "prose",
        "label": "HINDI AND URDU",
        "title": "The Hindi page and the Urdu page are not the same kind of page.",
        "size": 18,
        "body": (
            "The Hindi page about the war was created on 12 May, two days after the fighting stopped. The first save was already a long page, because someone translated the English page and pasted it in. Only 27 edits came after that. The 39-second Karachi sentence was already gone before this page existed.\n\n"
            "The Urdu page was created on 7 May, while the fighting was still going on. It started short and grew as people wrote it.\n\n"
            "Where Hindi or Urdu mentions Karachi, the sentence says Pakistan claimed that drones were sent toward the city. That is not the admission about the port.\n\n"
            "The Urdu page also says one JF-17 was shot down. That is not the sentence about the spokesperson admitting two losses."
        ),
        "notes": (
            "Hindi arrives after the ceasefire, as a paste. Urdu is written during the war. "
            "The two English sentences are not the sentences on those pages."
        ),
    },
    {
        "layout": "prose",
        "label": "THE NEWS SITES",
        "title": "We listed the news sites. We do not yet know most of their countries.",
        "body": (
            "Each Wikipedia page names the websites it used as sources.\n\n"
            "We tried to mark each site Indian, Pakistani, international, or not yet known.\n\n"
            "On the count we already ran, more than half the sites had no country. Many of the Indian-looking counts came from ordinary pages, such as the page about the prime minister, not from links added during the war.\n\n"
            "We stopped. We will not guess a country. We will not say that Hindi avoids Pakistani newspapers, or that Urdu avoids Indian ones."
        ),
        "notes": "We have the list of sites. We do not have the countries. Guessing would invent a result.",
    },
    {
        "layout": "prose",
        "label": "THE LIMIT",
        "title": "What we will not say.",
        "body": (
            "We will not say the editors split into an Indian side and a Pakistani side. We do not have the evidence.\n\n"
            "We will not say there were no sides. Missing evidence is not proof that the sides were absent.\n\n"
            "We will not name a Wikipedia account. We will not call any person a nationalist.\n\n"
            "Wikipedia does not tell us an editor's age or city. We do not guess them."
        ),
        "notes": "Four boundaries. The second one matters: we also do not claim that camps were absent.",
    },
    {
        "layout": "prose",
        "label": "WHERE WE ARE",
        "title": "Where the paper stands.",
        "body": (
            "The title is Tales of Two Sides.\n\n"
            "The opening is the fighting. Wikipedia is where the two stories had to be written down, under rules anyone can read, in three languages.\n\n"
            "What we can say today: on the English pages, people were undoing each other's edits. Two false sentences were stated as fact, and both were gone within a day.\n\n"
            "What we cannot say yet: whose news is cited, and how Hindi and Urdu treat all 25 sentences once those sentences are searched in Hindi and Urdu words."
        ),
        "notes": "One sentence we can say. One sentence we cannot. I do not add a new question here.",
    },
]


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
        BUILDERS[spec["layout"]](slide, spec, number, total)
    deck.save(OUT)
    return OUT


COUNTRY_FIGURE = ROOT / "figures" / "tales" / "revert_ties_by_country.png"


def _renumber(deck):
    import re
    total = len(deck.slides)
    for index, slide in enumerate(deck.slides, start=1):
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    text = run.text or ""
                    page = re.fullmatch(r"\s*(\d+)\s*/\s*(\d+)\s*", text)
                    if page:
                        run.text = f"{index}  /  {total}"
                        continue
                    label = re.match(r"^(\d{2})(\s{2,})(\S.*)$", text)
                    if label and len(text) < 40:
                        run.text = f"{index:02d}{label.group(2)}{label.group(3)}"


def _slide_has(deck, needle: str) -> int | None:
    for index, slide in enumerate(deck.slides):
        for shape in slide.shapes:
            if shape.has_text_frame and needle in shape.text_frame.text:
                return index
    return None


def _append_and_move(deck, index: int):
    listing = deck.slides._sldIdLst
    element = listing[-1]
    listing.remove(element)
    listing.insert(index, element)


def _replace_run_text(shape, new_text: str) -> None:
    for paragraph in shape.text_frame.paragraphs:
        for run in paragraph.runs:
            if (run.text or "").strip():
                run.text = new_text
                return


def _fill_frame(shape, blocks, size, space_after=10, spacing=1.05):
    shape.text_frame.clear()
    shape.text_frame.word_wrap = True
    _write(shape.text_frame, blocks, size, INK, space_after=space_after, spacing=spacing)


NOTES_PICTURE = """This slide is only the picture where nobody is colored. Read it like this.

Each dot is one person who edited the English Wikipedia pages about this war. There are 487 dots. A line between two dots means one of those people undid the other's edit. There are 445 lines. The line is not friendship, and it is not a national side. It only means: this person undid that person's edit.

Say clearly: we did not color the dots by country on this slide. For almost everyone, Wikipedia does not tell us a country.

Then point at the sentence on the slide: only 8 lines join two people with a public country sign, 23 point to India, 1 to Pakistan. Say: the next slide says what that sentence means. It does not mean 23 Indians and 1 Pakistani. Stay here only long enough to show the picture."""

NOTES_SIGN = """Read this straight through. This slide answers the sentence on the previous slide.

Say: twenty-three point toward India, and one toward Pakistan, does not mean twenty-three people are Indian and one person is Pakistani. We do not know anyone's nationality. We do not know where they live.

Wikipedia does not list a country for an editor. The only mark we can see is public. It is which other language editions they also edit. We count a sign only after at least five edits. One stray edit does not count.

The sign points toward India when the person has those five edits on an Indian-language Wikipedia. Read the list slowly: Hindi, Bengali, Tamil, Telugu, Marathi, Malayalam, Kannada, Gujarati, Odia, Sanskrit, Nepali, or Assamese. And they do not also have five edits on a Pakistani-language Wikipedia.

The sign points toward Pakistan when the person has those five edits on Urdu, Punjabi, Sindhi, or Pashto Wikipedia, and they do not also have five edits on an Indian-language Wikipedia.

Then the count. Twenty-four people have one of these signs. Twenty-three fall on the India side of this rule. One falls on the Pakistan side. The other 463 people have no sign. If someone edits both sides enough, the two signs cancel, and that person also stays unlabelled.

Stop. The next slide uses this sign to explain the eight lines. Do not explain p or power here."""

NOTES_UNCOLORED = """The previous slide already said what the signs mean. Do not read the language list again. This slide is the chart.

The picture had 487 people and 445 lines. A line means one person undid the other's edit.

Using the sign from the previous slide: it exists for 24 people. Twenty-three point toward India. One points toward Pakistan. The other 463 people have no sign.

Now the chart beside the uncolored picture. It does not count every line. It counts a line only when both people have a sign. If either person has no sign, that line is left out. Only 8 lines pass that test. Two of those 8 connect an India sign to the Pakistan sign. The other 6 connect two India signs. That is the whole of the "only 8 lines" sentence.

Then the grey bar. That bar is the random guess. Because 23 of the 24 signs say India, if you paired the signs at random you would get a cross only about 1 time in 12. We saw 2 crosses in 8. That is a bit higher than the random guess.

Then read p slowly. p equals 0.326 means: if there were no real pattern, a gap this size would still show up about one time in three. One time in three is ordinary luck. We do not call that a discovery.

Then read power slowly. Power equals 0 means the test is too weak to answer either way. Even if two real sides existed, this test would almost never notice them, because 463 people have no sign. So we do not say the editors split into two camps, and we do not say they did not.

Stop. The next slide only adds color."""

NOTES_COLORED = """This slide is only the colored picture. Do not repeat p or power. Those belong to the chart slide.

Say: this is the same 487 people. The only change is color.

Grey means no country sign. There are 463 grey dots. Most of the picture stays grey. Say that twice if you need to.

Dark blue is the India editing sign from the earlier slide: at least five edits on an Indian-language Wikipedia, and not five edits on a Pakistani-language one. There are 23 blue dots. They are scattered. They do not sit together as one side. Blue is not a nationality.

The one rust dot is the Pakistan editing sign: at least five edits on Urdu, Punjabi, Sindhi, or Pashto Wikipedia, and not five on an Indian-language Wikipedia. One person.

Then the conclusion, slowly. Coloring the dots does not reveal two camps. It shows that we cannot see a country for almost anyone. A color is not a home address, and it is not a claim that the person is Indian or Pakistani.

Stop there."""


def fix_chart_slides(path: Path = OUT) -> Path:
    """Slide 7 explains the uncolored chart. Slide 8 explains country color only.

    Does not rewrite any other slide, so bold added in PowerPoint stays.
    """
    deck = Presentation(path)
    lines = _slide_has(deck, "What those 8 lines are")
    numbers = _slide_has(deck, "What changes if we color the dots by country")
    if numbers is None:
        numbers = _slide_has(deck, "What p = 0.326 and power = 0 mean")
    if lines is None or numbers is None:
        raise SystemExit("Could not find the chart slides to separate.")
    slide7 = deck.slides[lines]
    for shape in slide7.shapes:
        if not shape.has_text_frame:
            continue
        text = shape.text_frame.text
        if text.startswith("The previous picture") or text.startswith("A country color is not"):
            shape.width = Inches(12.05)
            _fill_frame(
                shape,
                [
                    "The previous picture has 487 people and 445 lines. A line means one person undid the other's edit. Those dots are not colored by country.",
                    "That sign is the editing rule on the previous slide. It is not a nationality. It exists for 24 people. 23 signs point toward India. 1 points toward Pakistan. The other 463 people have no sign.",
                    "The chart counts a line only when both people have a sign. A line with no sign on either end is left out. Only 8 lines pass. 2 of those 8 connect an India sign to the Pakistan sign. The other 6 connect two India signs.",
                    "The grey bar is the random guess. Because 23 of the 24 signs say India, chance would draw a cross on only about 1 line in 12. We saw 2 crosses in 8.",
                    "p = 0.326 means this: if there were no real pattern, a gap this size would still show up about one time in three. We do not call that a discovery.",
                    "Power = 0 means the test is too weak to answer either way. Even if two real sides existed, this test would almost never notice them, because 463 people have no sign.",
                ],
                16,
                space_after=8,
            )
    _notes(slide7, NOTES_UNCOLORED, donor=deck.slides[5])

    slide8 = deck.slides[numbers]
    for shape in list(slide8.shapes):
        if not shape.has_text_frame:
            # Pull the picture fully onto the slide. It was running off the right edge.
            shape.left = Inches(7.05)
            shape.width = Inches(5.45)
            shape.height = Inches(4.55)
            shape.top = Inches(1.85)
            continue
        text = shape.text_frame.text
        if text.startswith("What p ="):
            _replace_run_text(shape, "What changes if we color the dots by country.")
        elif (
            text.startswith("The grey bar")
            or text.startswith("A country color")
            or text.startswith("This is the same picture")
        ):
            shape.width = Inches(6.2)
            _fill_frame(
                shape,
                [
                    "This is the same picture. The only change is the color.",
                    "Grey means no country sign. There are 463 grey dots. Editing both sides enough also stays grey.",
                    "Dark blue is the India editing sign: at least 5 edits on an Indian-language Wikipedia, and not on a Pakistani-language one. 23 dots. Blue is not a nationality.",
                    "The one rust dot is the Pakistan editing sign: at least 5 edits on Urdu, Punjabi, Sindhi, or Pashto Wikipedia.",
                    "Coloring does not reveal two camps. Almost every dot stays grey. The blue dots are scattered. They do not form a side of their own.",
                ],
                15,
                space_after=8,
            )
    _notes(slide8, NOTES_COLORED, donor=deck.slides[5])
    picture = _slide_has(deck, "Each dot is a person.")
    if picture is not None:
        _notes(deck.slides[picture], NOTES_PICTURE)
    deck.save(path)
    return path


SIGN_TITLE = "What points toward India means."


def explain_country_sign(path: Path = OUT) -> Path:
    """Put the 23-and-1 rule on its own slide, just after the sentence that uses it."""
    deck = Presentation(path)
    if _slide_has(deck, SIGN_TITLE) is None and _slide_has(deck, "How to read these pictures.") is None:
        before = _slide_has(deck, "What those 8 lines are")
        if before is None:
            raise SystemExit("Could not find the slide that counts the 8 lines.")
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        _chrome(slide, before + 1, len(deck.slides), "THE COUNTRY SIGN")
        _title(slide, SIGN_TITLE, height=Inches(0.85), size=30)
        copy = _box(slide, Inches(0.62), Inches(1.7), Inches(12.05), Inches(5.15))
        _write(
            copy,
            [
                "This does not mean 23 people are Indian and 1 person is Pakistani. We do not know anyone's nationality, or where they live.",
                "Wikipedia does not list a country for an editor. The only mark we can see is which other language editions they also edit. A sign counts only after at least 5 edits. One stray edit does not count.",
                "It points toward India when those 5 edits are on an Indian-language Wikipedia: Hindi, Bengali, Tamil, Telugu, Marathi, Malayalam, Kannada, Gujarati, Odia, Sanskrit, Nepali, or Assamese. And the person does not also have 5 edits on a Pakistani-language Wikipedia.",
                "It points toward Pakistan when those 5 edits are on Urdu, Punjabi, Sindhi, or Pashto Wikipedia, and the person does not also have 5 edits on an Indian-language Wikipedia.",
                "24 people have one of these signs. 23 fall on the India side. 1 falls on the Pakistan side. The other 463 have no sign. Someone who edits both sides enough also stays unlabelled, because the two signs cancel.",
            ],
            18,
            INK,
            space_after=10,
            spacing=1.02,
        )
        _append_and_move(deck, before)
        _renumber(deck)
    picture = _slide_has(deck, "Each dot is a person.")
    sign = _slide_has(deck, SIGN_TITLE)
    donor = deck.slides[picture] if picture is not None else deck.slides[0]
    if sign is not None:
        _notes(deck.slides[sign], NOTES_SIGN, donor=donor)
    deck.save(path)
    return fix_chart_slides(path)


def add_country_slide(path: Path = OUT) -> Path:
    """Put the plain-language explanation on its own slides. Do not rewrite other slides."""
    deck = Presentation(path)
    if _slide_has(deck, "What those 8 lines are") is not None:
        deck.save(path)
        return path
    old = _slide_has(deck, "Coloring the dots by country")
    if old is None:
        raise SystemExit("Could not find the country slide to expand.")
    slide = deck.slides[old]
    for shape in list(slide.shapes):
        if not shape.has_text_frame:
            shape._element.getparent().remove(shape._element)
            continue
        text = shape.text_frame.text
        if "IF WE COLORED" in text:
            _replace_run_text(shape, "07    THE 8 LINES")
        elif text.startswith("Coloring the dots"):
            _replace_run_text(shape, "What those 8 lines are.")
        elif text.startswith("A country color"):
            shape.width = Inches(12.05)
            shape.text_frame.clear()
            shape.text_frame.word_wrap = True
            _write(
                shape.text_frame,
                [
                    "The previous picture has 487 people and 445 lines. A line means one person undid the other's edit.",
                    "A country color is not a home address. The only country mark we have is a public sign, such as the person also editing Hindi Wikipedia or Urdu Wikipedia.",
                    "That sign exists for 24 people. 23 signs point toward India. 1 sign points toward Pakistan. The other 463 people have no sign.",
                    "The chart counts a line only when both people have a sign. Lines with a grey end are left out. Only 8 lines pass. 2 of those 8 connect an India sign to the Pakistan sign. The other 6 connect two India signs.",
                ],
                20,
                INK,
                space_after=14,
                spacing=1.05,
            )
    _notes(slide, "I read the four sentences. The 8 lines are the only lines where both people have a public country sign.")

    blank = deck.slide_layouts[6]
    slide = deck.slides.add_slide(blank)
    _chrome(slide, 8, len(deck.slides), "WHAT THE NUMBERS MEAN")
    _title(slide, "What p = 0.326 and power = 0 mean.", height=Inches(0.85), size=28)
    copy = _box(slide, Inches(0.62), Inches(1.7), Inches(6.5), Inches(5.1))
    _write(
        copy,
        [
            "The grey bar is the random guess. Because 23 of the 24 signs say India, chance would draw a cross on only about 1 line in 12. We saw 2 crosses in 8.",
            "p = 0.326 means this: if there were no real pattern, a gap this size would still show up about one time in three. We do not call that a discovery.",
            "Power = 0 means the test is too weak to answer either way. Even if two real sides existed, this test would almost never notice them, because 463 people have no sign.",
            "The picture on the right is what coloring by country actually does. Almost every dot stays grey. It does not become two camps.",
        ],
        15,
        INK,
        space_after=8,
        spacing=1.02,
    )
    slide.shapes.add_picture(str(COUNTRY_FIGURE), Inches(7.15), Inches(1.75), height=Inches(4.85))
    _notes(
        slide,
        "p is the chance of seeing a gap this large by luck: about one time in three. "
        "Power 0 means we could not have detected two sides even if they were real."
    )
    _append_and_move(deck, 7)
    _renumber(deck)
    deck.save(path)
    return path


def fit_box(box_w: int, box_h: int, pixel_w: int, pixel_h: int) -> tuple[int, int]:
    """Largest size that fits in the box and keeps the picture's aspect ratio."""
    image_ratio = pixel_w / pixel_h
    if box_w / box_h > image_ratio:
        return int(box_h * image_ratio), box_h
    return box_w, int(box_w / image_ratio)


def _swap_picture(slide, left, top, width, height, image: Path) -> None:
    """Fit the picture inside the box without stretching it."""
    import struct

    from pptx.enum.shapes import MSO_SHAPE_TYPE

    for shape in list(slide.shapes):
        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
            shape._element.getparent().remove(shape._element)
    header = image.read_bytes()[16:24]
    pixel_w, pixel_h = struct.unpack(">II", header)
    box_w, box_h = int(width), int(height)
    new_w, new_h = fit_box(box_w, box_h, pixel_w, pixel_h)
    slide.shapes.add_picture(
        str(image),
        int(left) + (box_w - new_w) // 2,
        int(top) + (box_h - new_h) // 2,
        new_w,
        new_h,
    )


def fix_network_slides(path: Path = OUT) -> Path:
    """New revert graph: 585 people, 687 lines, 16 labelled lines. Still inconclusive."""
    deck = Presentation(path)
    people = _slide_has(deck, "Each dot is a person.")
    sign = _slide_has(deck, "How to read these pictures.") or _slide_has(deck, "What points toward India means.")
    lines = _slide_has(deck, "What those 16 lines are.") or _slide_has(deck, "What those 8 lines are.")
    colored = _slide_has(deck, "What changes if we color the dots by country.")
    if None in (people, sign, lines, colored):
        raise SystemExit("Could not find the network slides.")
    for shape in deck.slides[people].shapes:
        if shape.has_text_frame and shape.text_frame.text.startswith("A line means one person undid"):
            _fill_frame(
                shape,
                [
                    "A line means one person undid the other's edit. The dots are not colored by country. We looked up all 585 people. 46 have a public country sign: 45 point toward India, 1 toward Pakistan. Only 16 lines join two of those people. Too few to decide.",
                ],
                18,
                space_after=8,
            )
    _swap_picture(
        deck.slides[people], Inches(1.05), Inches(2.32), Inches(11.08), Inches(4.55),
        OUT.parent.parent / "figures/tales/revert_ties.png",
    )
    for shape in deck.slides[sign].shapes:
        if shape.has_text_frame and shape.text_frame.text.startswith("This does not mean"):
            _fill_frame(
                shape,
                [
                    "This does not mean 45 people are Indian and 1 person is Pakistani. We do not know anyone's nationality, or where they live.",
                    "Wikipedia does not list a country for an editor. The only mark we can see is which other language editions they also edit. A sign counts only after at least 5 edits. One stray edit does not count.",
                    "It points toward India when those 5 edits are on an Indian-language Wikipedia: Hindi, Bengali, Tamil, Telugu, Marathi, Malayalam, Kannada, Gujarati, Odia, Sanskrit, Nepali, or Assamese. And the person does not also have 5 edits on a Pakistani-language Wikipedia.",
                    "It points toward Pakistan when those 5 edits are on Urdu, Punjabi, Sindhi, or Pashto Wikipedia, and the person does not also have 5 edits on an Indian-language Wikipedia.",
                    "We looked up every person in the picture. 46 have one of these signs. 45 fall on the India side. 1 falls on the Pakistan side. The other 539 have no sign.",
                ],
                16,
                space_after=8,
            )
    for shape in deck.slides[lines].shapes:
        if not shape.has_text_frame:
            continue
        text = shape.text_frame.text
        if "THE 8 LINES" in text:
            _replace_run_text(shape, text.replace("THE 8 LINES", "THE 16 LINES"))
        elif text.startswith("What those 8 lines"):
            _replace_run_text(shape, "What those 16 lines are.")
        elif text.startswith("The previous picture"):
            _fill_frame(
                shape,
                [
                    "The previous picture has 585 people and 687 lines. A line means one person undid the other's edit. Those dots are not colored by country.",
                    "The sign on the previous slide is not a nationality. It exists for 46 people. 45 signs point toward India. 1 points toward Pakistan. The other 539 people have no sign.",
                    "The chart counts a line only when both people have a sign. Only 16 lines pass. 2 of those 16 connect an India sign to the Pakistan sign. The other 14 connect two India signs.",
                    "The grey bar is the random guess. Because 45 of the 46 signs say India, chance would draw a cross on fewer than 1 of these 16 lines. We saw 2.",
                    "p = 0.33 means a gap this size would still show up about one time in three. Power = 0 means the test is too weak to answer either way.",
                    "On the talk page a line is a reply, not a fight. 29 replies join two people with a sign. p = 0.82. Power = 0. With two Pakistan signs, the test is too weak to call an echo chamber.",
                ],
                15,
                space_after=6,
            )
    for shape in deck.slides[colored].shapes:
        if shape.has_text_frame and (
            shape.text_frame.text.startswith("This is the same picture")
            or shape.text_frame.text.startswith("Grey means")
        ):
            _fill_frame(
                shape,
                [
                    "This is the same picture. The only change is the color.",
                    "Grey means no country sign. There are 539 grey dots.",
                    "Dark blue is the India editing sign. 45 dots. Blue is not a nationality.",
                    "The one rust dot is the Pakistan editing sign.",
                    "Coloring does not reveal two camps. Almost every dot stays grey.",
                ],
                16,
                space_after=8,
            )
    _swap_picture(
        deck.slides[colored], Inches(7.05), Inches(1.85), Inches(5.45), Inches(4.55),
        OUT.parent.parent / "figures/tales/revert_ties_by_country.png",
    )
    donor = deck.slides[people]
    _notes(deck.slides[people], "585 people, 687 lines. 46 have a sign, 45 toward India and 1 toward Pakistan. 16 lines join two signed people. I do not decide from that.", donor=donor)
    _notes(deck.slides[sign], "45 and 1 are editing signs, not nationalities. We looked up every person in the picture. 539 have no sign.", donor=donor)
    _notes(deck.slides[lines], "16 labelled lines. 2 cross. p = 0.33. Power = 0. Talk replies: 29 signed replies, p = 0.82, power = 0. Too weak to call an echo chamber.", donor=donor)
    _notes(deck.slides[colored], "539 grey, 45 blue, 1 rust. Coloring does not make two camps.", donor=donor)
    deck.save(path)
    return path


def _patch_claim_list(deck) -> None:
    """Record the 6 November Soch read. Does not change the signed count of 25."""
    listed = _slide_has(deck, "113 copied lines. 25 of them are false sentences.")
    if listed is None:
        raise SystemExit("Could not find the claim-list slide.")
    slide = deck.slides[listed]
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        text = shape.text_frame.text
        if text.startswith("The 113 lines came off") or text.startswith("We copied these lines because"):
            _fill_frame(
                shape,
                [
                    "We copied these lines because fact-checkers had already written, during the fighting, what a viral report said. The pages are from Alt News, BOOM, and DFRAC, three Indian newsrooms, between 22 April and 30 June 2025. A BOOM line is the page's short claim sentence. An Alt News or DFRAC line is the paragraph that says what was claimed. We left out the wrap-up that starts with 'to sum up.'",
                    "113 is every line we copied. It is not 113 claims. Some are a relative's quote. Some are a recycled video. Some are the same claim printed twice.",
                    "After reading each line, 25 are false sentences that could appear in an encyclopedia article. Ten make India look right. Thirteen make Pakistan look right. Two flatter neither side.",
                    "PIB's videos were not watched. Soch Fact Check, in Pakistan, published 34 pages in the same weeks. 20 are videos or pictures and were not searched. 12 sentences were searched. None was stated as fact on these pages, so they are not part of the 25. AFP returned HTTP 403.",
                    "This list can tell us what these outlets debunked. It cannot, by itself, tell the full story of what each side claimed.",
                ],
                15,
                space_after=6,
            )
    _notes(
        slide,
        "113 is not the number of claims. 25 is. "
        "Soch published 34 pages. 20 are videos or pictures and were not searched. "
        "12 sentences were searched. None was stated as fact, so they are not part of the 25. "
        "PIB's videos were not watched. AFP returned HTTP 403.",
    )


def fix_claim_slides(path: Path = OUT) -> Path:
    """Soch census and the rewording check. Does not change the signed count of 25."""
    deck = Presentation(path)
    _patch_claim_list(deck)
    found = _slide_has(deck, "None of the 25 sentences is still written as fact")
    if found is not None:
        for shape in deck.slides[found].shapes:
            if shape.has_text_frame and shape.text_frame.text.startswith("None of the 25"):
                _fill_frame(
                    shape,
                    [
                        "None of the 25 sentences is still written as fact.",
                        "Both sentences we found make India look right. We did not find one that makes Pakistan look right stated as fact. Our first fact-checkers are Indian, so this is a count, not a conclusion about the two countries.",
                        "Hindi and Urdu wording for these two sentences was searched and not found.",
                    ],
                    16,
                    space_after=8,
                )
    deck.save(path)
    return path


def fix_citation_slide(path: Path = OUT) -> Path:
    """The news-site slide. Numbers are the rebuilt added-in-window count."""
    deck = Presentation(path)
    index = _slide_has(deck, "Each Wikipedia page names the websites")
    if index is None:
        raise SystemExit("Could not find the news-site slide.")
    slide = deck.slides[index]
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        if shape.text_frame.text.startswith("Each Wikipedia page names"):
            _fill_frame(
                shape,
                [
                    "A news site counts only if it was added between 22 April and 30 June, and only if the link sits in a reference. An archive link counts as the original site, not as the archive.",
                    "The older whole-set count still has 29% with no country. That count is not the event-type chart.",
                    "The event-type chart is unsigned. One Hindi cell is under 20% unknown. Do not read 14 own and 0 other as Hindi avoids Pakistani newspapers.",
                ],
                18,
                space_after=10,
            )
    _notes(
        slide,
        "The 29% figure is the older whole-set count. It is not the event-type chart. Do not read 14 own and 0 other as Hindi avoids Pakistani newspapers.",
        donor=deck.slides[5],
    )
    deck.save(path)
    return path


def fix_hindi_slide(path: Path = OUT) -> Path:
    """Slide about the Hindi war page. Uses the domain overlap, not a guess."""
    deck = Presentation(path)
    index = _slide_has(deck, "The Hindi page about the war was created")
    if index is None:
        raise SystemExit("Could not find the Hindi and Urdu slide.")
    slide = deck.slides[index]
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        text = shape.text_frame.text
        if text.startswith("The Hindi page about the war"):
            _fill_frame(
                shape,
                [
                    "The Hindi page about the war was created on 12 May, two days after the fighting stopped. The first save was already 124,693 bytes. 26 edits came after that.",
                    "That first save cited 91 websites. All 91 were already on the English page 27 minutes earlier. The sources match a copy. The save is tagged as a visual-editor edit, not as Wikipedia's translation tool, and the edit summary does not say translated.",
                    "The 39-second Karachi sentence was already gone before this page existed.",
                    "The Urdu page was created on 7 May, while the fighting was still going on. It started short and grew as people wrote it.",
                    "Where Hindi or Urdu mentions Karachi, the sentence says Pakistan claimed that drones were sent toward the city. That is not the admission about the port. The Urdu page also says one JF-17 was shot down. That is not the sentence about the spokesperson admitting two losses.",
                ],
                16,
                space_after=8,
            )
    _notes(
        slide,
        "The first Hindi save has the same 91 sources as the English page 27 minutes earlier. It is not tagged as Wikipedia's translation tool. 26 edits came after the first save. Urdu was written during the fighting.",
        donor=deck.slides[5],
    )
    deck.save(path)
    return path


def _shape_startswith(slide, prefixes: tuple[str, ...]):
    for shape in slide.shapes:
        if shape.has_text_frame and any(shape.text_frame.text.startswith(prefix) for prefix in prefixes):
            return shape
    return None


def _load_json(path: Path) -> dict | None:
    if not path.exists():
        return None
    return json.loads(path.read_text())


def _views_pair(edition: str, title: str) -> tuple[int, int] | None:
    import csv

    path = ROOT / "data/derived/pilot/pilot_pageview_edit.csv"
    if not path.exists():
        return None
    with path.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["edition"] == edition and row["title"] == title:
                return int(float(row["views"])), int(float(row["edits"]))
    return None


def _comma(value: int) -> str:
    return f"{value:,}"


def _hindi_wording_line() -> str:
    data = _load_json(ROOT / "data/derived/corpus/hiur_independence_2026-11-05.json")
    if not data:
        return "The later Hindi wording has not been counted yet."
    next(row for row in data["pages"] if row["overlap"]["edition"] == "hi")
    return (
        "On 12 May, a few edits reworded most sentences, one section at a time. "
        "The cited sites stayed the same 91 as English. That is rewording of the pasted text, not new sources. Unverified draft."
    )


def fix_feedback_slides(path: Path = OUT) -> Path:
    """Patch the 5 November slides in place. A second run adds nothing.

    Does not call build(), so bold set in PowerPoint on the other slides stays.
    """
    deck = Presentation(path)
    questions = _slide_has(deck, "What we are asking.")
    if questions is None:
        raise SystemExit("Could not find the questions slide.")
    q1 = _shape_startswith(
        deck.slides[questions],
        (
            "On the English pages, when one person undoes another's edit, do those fights stay inside one country",
            "On the English pages, when one person undoes another's edit, do those fights stay inside one editing sign",
        ),
    )
    q2 = _shape_startswith(
        deck.slides[questions],
        (
            "After a fact-checker said a sentence was false",
            "After a fact-checker said a sentence was false, how long did the page keep stating it, and how long did a correct sentence stay?",
        ),
    )
    q3 = _shape_startswith(
        deck.slides[questions],
        (
            "Which country's news sites",
            "On the Hindi and Urdu pages, whose news is cited",
        ),
    )
    footer = _shape_startswith(
        deck.slides[questions],
        (
            "Question 1 is read with question 3.",
            "Questions 1 and 3 are read together",
        ),
    )
    if q1 is None or q2 is None or q3 is None or footer is None:
        raise SystemExit("Could not find the question sentences to patch.")
    _fill_frame(
        q1,
        ["On the English pages, when one person undoes another's edit, do those fights stay inside one editing sign, or do they cross between an India sign and a Pakistan sign?"],
        18,
    )
    _fill_frame(
        q2,
        ["After a fact-checker said a sentence was false, how long did the page keep stating it, and how long did a correct sentence stay?"],
        18,
    )
    _fill_frame(
        q3,
        ["On the Hindi and Urdu pages, whose news is cited for each kind of event?"],
        18,
    )
    _fill_frame(
        footer,
        ["Questions 1 and 3 are read together, and so are 2 and 4. How often Hindi pages were read and edited is reported as a finding, not a fifth question."],
        14,
    )

    longevity = _load_json(ROOT / "data/derived/claims/longevity_2026-11-05.json")
    sourcing = _load_json(ROOT / "data/derived/claims/sourcing_by_type_2026-11-05.json")
    reverts = _load_json(ROOT / "data/derived/rq1_v2/revert_by_type.json")
    hi_views = _views_pair("hi", "2025 भारत-पाकिस्तान संघर्ष")
    en_views = _views_pair("en", "2025 India–Pakistan conflict")

    if longevity and longevity.get("false_unchanged_seconds") is not None:
        shown = ", ".join(f"{value:.0f}" for value in longevity["false_unchanged_seconds"]) or "not measured"
        base = (longevity.get("baseline_unchanged") or longevity.get("baseline") or {}).get("median_seconds")
        true_block = longevity.get("true_unchanged") or {}
        true_med = true_block.get("median_seconds")
        timed = (longevity.get("true_unchanged_timed_of") or {}).get("timed", 0)
        base_text = f"{round(base / 60)} min" if base else "unmeasured"
        values = list(longevity.get("true_unchanged_seconds") or [])
        if true_block.get("status") == "counts_only" or not true_med:
            ordered = sorted(values)
            if len(ordered) >= 5:
                middle = ordered[len(ordered) // 2]
                under_30 = sum(1 for value in ordered if value < 30 * 60)
                long_hours = round(max(ordered) / 3600)
                true_text = (
                    f"{len(ordered)} unsigned background facts, not the Karachi or JF-17 kind. "
                    f"{under_30} under 30 minutes. The middle one is {round(middle / 60)} minutes. "
                    f"One lasted about {long_hours} hours."
                )
            elif ordered:
                true_shown = ", ".join(f"{value:.0f}" for value in ordered)
                true_text = f"{true_shown} s over {timed} sentences. Unsigned background facts."
            else:
                true_text = "no timed sentence"
        else:
            true_text = f"median {round(true_med / 60)} min over {timed} sentences. Unsigned background facts."
        contested_note = longevity.get("contested_note") or "No contested-but-confirmed claim has been added yet."
        second_list = ", ".join(f"{value:.0f}" for value in sorted(values)) or "none"
        base_n = (longevity.get("baseline_unchanged") or {}).get("n")
        same_day = ""
        if base and base_n:
            same_day = (
                f"The blue line is the same-day median, {round(base / 60)} minutes, n={base_n}. "
                "Those sentences are not called true. "
            )
        longevity_spoken = (
            "This does not say false news lasts shorter. Not a test. "
            f"{same_day}"
            f"The seven seconds are {second_list}. "
            "False lasting shorter is the hypothesis. Vosoughi measured speed and reach, not lifespan. "
            "These are unsigned background facts, not the Karachi or JF-17 sentences. "
            "The rule on the count slide is the rule used here. A conflict or an inconclusive line stays out. This is not a signed test. "
            f"{contested_note} "
            "Karachi was a revert. The JF-17 line was one revert and two edits."
        )
        from src.longevity import descriptive_middle
        false_middle = descriptive_middle(list(longevity["false_unchanged_seconds"]))
        true_middle = descriptive_middle(values)
        true_minutes = round(true_middle / 60) if true_middle else 0
        same_day_minutes = round(base / 60) if base else None
        same_day_line = (
            f"Blue line: other sentences from the same day, middle {same_day_minutes} minutes. Those sentences are not called true."
            if same_day_minutes else
            "Blue line: other sentences from the same day. Those sentences are not called true."
        )
        long_lines = [
            "We wrote down how many seconds each sentence stayed unchanged, then took the middle of that list. That middle is the median. Both groups are under 10, so this is not a test.",
            f"False median {false_middle:g} seconds. Two sentences, four clocks. True median {true_minutes} minutes, n={len(values)}. Not a test. This does not say false news lasts shorter.",
            "The true sentences are unsigned background facts, not the Karachi or JF-17 kind. The rule on the count slide is the rule used here. A conflict or an inconclusive line stays out. This is not a signed test. Karachi was a revert. The JF-17 line was one revert and two edits. Hindi and Urdu have no stated-as-fact false episode to split.",
            "Left picture. The bottom axis is seconds the sentence stayed unchanged. The scale jumps by tens, so a minute and a day can sit on one line. There is no up-and-down measure. The dots are lifted so they do not cover each other. Red dashed line: false middle. Grey dashed line: true middle. " + same_day_line,
            "Right picture. A different clock: seconds the page stated the sentence as fact. No blue line. The height of a dot means nothing.",
        ]
    else:
        long_lines = ["The longevity comparison has not been written into the data file yet."]
        longevity_spoken = long_lines[0]

    if sourcing:
        published = sourcing.get("published_any_cell")
        gate_rows = []
        try:
            from src.runs.sourcing_by_type import cell_gate_rows
            gate_rows = cell_gate_rows(sourcing.get("cells") or [])
        except Exception:
            gate_rows = []
        event_rows = [row for row in gate_rows if row.get("event_type") != "unassigned"]
        met_event = sum(1 for row in event_rows if row.get("published"))
        cell_word = "cell" if met_event == 1 else "cells"
        verb = "meets" if met_event == 1 else "meet"
        from src.runs.sourcing_by_type import own_other_rows
        pahalgam = next(
            (
                row for row in own_other_rows(sourcing.get("cells") or [])
                if row["edition"] == "hi" and row["event_type"] == "pahalgam"
            ),
            None,
        )
        if pahalgam:
            split = (
                f"Hindi Pahalgam meets the rule: {pahalgam['own']} own, {pahalgam['other']} other, "
                f"{pahalgam['international']} international, {pahalgam['unknown']} unknown."
            )
        else:
            split = f"{met_event} event-type {cell_word} {verb} the publication rule."
        source_lines = [
            "Along the bottom are the kinds of event: Pahalgam, strikes, air war, leaders, ceasefire. The lead is not on this chart. Up the side is how many news sites were cited.",
            "Blue is own: a Hindi page with an Indian news site, or an Urdu page with a Pakistani news site. Red is the other side. Green is international. Grey is a site whose country we do not know. The labels are unsigned. This is not a nationality finding.",
            f"{split} The star marks that cell. The 0 is written on the chart. Do not read this as Hindi avoids Pakistani newspapers. English is not on this chart.",
        ]
    else:
        source_lines = ["The event-type source count has not been written into the data file yet."]

    if reverts:
        unassigned = (reverts.get("by_event_type") or {}).get("unassigned", 0)
        pairs = reverts.get("distinct_pairs", reverts.get("ties"))
        revert_lines = [
            "Read the picture from the bottom, then up. Along the bottom are the kinds of event: Pahalgam, strikes, air war, leaders, ceasefire, and the lead. The lead is not one event. Up the side is how many pairs of editors undid each other.",
            "A pair is two people who each undid the other's edit. The bar is not a friendship, and it is not a false sentence being corrected.",
            f"{pairs} pairs on these six pages, {reverts['ties_per_1000_edits']} per 1,000 edits. The Pope Francis page, counted the same way, is {reverts['comparison']['pope_francis_per_1000']}. The number 77.0 is a different set of pages, so it is not compared here.",
            f"The tall bar is the lead: {unassigned} pairs. Most undos do not sit in one kind of event. Urdu headings outside the draft are not typed. Editors on more than one page: {reverts['cross_page_editors']}.",
            "These bars are editor pairs, not a claim corrected or reverted. That split is only the two English sentences. Hindi and Urdu have none.",
        ]
    else:
        revert_lines = ["The undo-by-event count has not been written into the data file yet."]

    def _per_edit(edition: str, title: str) -> int | None:
        import csv

        path = ROOT / "data/derived/pilot/pilot_pageview_edit.csv"
        if not path.exists():
            return None
        with path.open(encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if row["edition"] == edition and row["title"] == title and row.get("pageviews_per_edit"):
                    return round(float(row["pageviews_per_edit"]))
        return None

    war_hi, war_en = _per_edit("hi", "2025 भारत-पाकिस्तान संघर्ष"), _per_edit("en", "2025 India–Pakistan conflict")
    pah_hi, pah_en = _per_edit("hi", "पहलगाम हमला 2025"), _per_edit("en", "2025 Pahalgam attack")
    ind_hi, ind_en = _per_edit("hi", "सिंधु जल समझौता"), _per_edit("en", "Indus Waters Treaty")
    if None not in (war_hi, war_en, pah_hi, pah_en, ind_hi, ind_en, hi_views, en_views):
        view_lines = [
            f"Hindi war page: {_comma(hi_views[0])} views and {_comma(hi_views[1])} edits, {war_hi} views per edit. English: {war_en} views per edit.",
            f"Pahalgam: Hindi {pah_hi} views per edit, English {pah_en}. Indus Waters: Hindi {ind_hi}, English {ind_en}.",
            "A pilot count, not a test. The comparison to ordinary Hindi pages is still missing.",
        ]
    else:
        view_lines = ["The view and edit counts are not in the pilot file."]

    views_title = "Hindi pages had fewer readers. Edits per reader are not one result."
    longevity_title = "How long a false sentence and a correct sentence stayed."
    old_longevity = _slide_has(deck, "How long a false sentence stayed up.")
    if old_longevity is not None:
        for shape in deck.slides[old_longevity].shapes:
            if shape.has_text_frame and shape.text_frame.text.startswith("How long a false sentence stayed up."):
                _replace_run_text(shape, longevity_title)
    for old_views_title in (
        "Hindi was opened, and barely edited.",
        "Hindi pages: far fewer readers and edits, not fewer edits per reader.",
    ):
        old_views = _slide_has(deck, old_views_title)
        if old_views is None:
            continue
        for shape in deck.slides[old_views].shapes:
            if shape.has_text_frame and shape.text_frame.text.startswith(old_views_title[:24]):
                _replace_run_text(shape, views_title)

    specs = [
        (
            "What changes if we color the dots by country.",
            "THE UNDOS",
            "Undo lines, without country colours.",
            revert_lines,
            ROOT / "figures/tales/revert_ties_by_type.png",
        ),
        (
            "Two of the 25 were stated as fact.",
            "HOW LONG",
            longevity_title,
            long_lines,
            ROOT / "figures/tales/longevity.png",
        ),
        (
            "We listed the news sites.",
            "WHOSE NEWS",
            "Whose news, one kind of event at a time.",
            source_lines,
            ROOT / "figures/tales/sourcing_own_other.png",
        ),
        (
            "The Hindi page and the Urdu page are not the same kind of page.",
            "A FINDING",
            views_title,
            view_lines,
            ROOT / "figures/tales/views_per_edit.png",
        ),
    ]
    for anchor, label, title, lines, image in specs:
        if _slide_has(deck, title) is not None:
            slide = deck.slides[_slide_has(deck, title)]
            body = None
            for shape in slide.shapes:
                if not shape.has_text_frame:
                    continue
                text = shape.text_frame.text
                if text and title not in text and "Tales of Two Sides" not in text and not (len(text) < 20 and text[:2].isdigit()):
                    body = shape
                    break
            if body is not None:
                if title in {
                    "Undo lines, without country colours.",
                    longevity_title,
                    "Whose news, one kind of event at a time.",
                }:
                    _fill_frame(body, lines, 13, space_after=2, spacing=1.0)
                    body.top = Inches(1.42)
                    body.height = Inches(2.55)
                else:
                    _fill_frame(body, lines, 16, space_after=8)
        else:
            at = _slide_has(deck, anchor)
            if at is None:
                raise SystemExit(f"Could not find the slide that holds: {anchor}")
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            _chrome(slide, at + 2, len(deck.slides), label)
            _title(slide, title, height=Inches(0.7), size=28)
            copy = _box(slide, Inches(0.62), Inches(1.6), Inches(12.05), Inches(1.45))
            _write(copy, lines, 16, INK, space_after=6, spacing=1.02)
            _append_and_move(deck, at + 1)
        placed = deck.slides[_slide_has(deck, title)]
        if image.exists():
            if title in {
                "Undo lines, without country colours.",
                longevity_title,
                "Whose news, one kind of event at a time.",
            }:
                _swap_picture(placed, Inches(0.55), Inches(4.05), Inches(12.2), Inches(2.9), image)
            else:
                _swap_picture(placed, Inches(0.9), Inches(3.15), Inches(11.5), Inches(3.55), image)
        spoken = {
            "Undo lines, without country colours.": (
                "These are pairs of editors, not every revert. The rate is "
                "pairs per thousand edits, the same unit as the Pope Francis page. "
                "Do not compare it with 77.0. That was a different set of pages. "
                "Most pairs start in the lead, so the event-type bars are a thin slice."
            ),
            "How long a false sentence and a correct sentence stayed.": longevity_spoken,
            "Whose news, one kind of event at a time.": (
                "This chart is own, other, international, and unknown. "
                "The labels are unsigned. "
                "Do not read this as Hindi avoids Pakistani newspapers. "
                "English is not on this chart."
            ),
            views_title: (
                "Read the three rows. The war page is about the same as English. "
                "Indus Waters has more views per edit than English, so that page was edited less per reader. "
                "Ordinary Hindi pages are still missing. This is a pilot count."
            ),
        }
        _notes(placed, spoken.get(title, "Unverified draft."), donor=deck.slides[questions])

    hindi = _slide_has(deck, "The Hindi page about the war was created")
    if hindi is not None:
        body = _shape_startswith(
            deck.slides[hindi],
            ("The Hindi page about the war was created",),
        )
        if body is not None:
            _fill_frame(
                body,
                [
                    "The Hindi page about the war was created on 12 May, two days after the fighting stopped. The first save was already 124,693 bytes. 26 edits came after that.",
                    "That first save cited 91 websites. All 91 were already on the English page 27 minutes earlier. It is not tagged as Wikipedia's translation tool.",
                    _hindi_wording_line(),
                    "The Urdu page started on 7 May at 1,472 bytes, with no citations, and grew during the fighting.",
                    "Where Hindi or Urdu mentions Karachi, the sentence says Pakistan claimed that drones were sent toward the city. That is not the admission about the port.",
                ],
                16,
                space_after=6,
            )

    news = _slide_has(deck, "Two counts of news sites. They are not the same count.")
    if news is None:
        news = _slide_has(deck, "We listed the news sites.")
    if news is not None:
        news_slide = deck.slides[news]
        for shape in news_slide.shapes:
            if not shape.has_text_frame:
                continue
            text = shape.text_frame.text
            if text.startswith("We listed the news sites."):
                _replace_run_text(shape, "Two counts of news sites. They are not the same count.")
            if text.startswith("A news site counts only"):
                _fill_frame(
                    shape,
                    [
                        "A news site counts only if it was added between 22 April and 30 June, and only if the link sits in a reference.",
                        "The older whole-set count still has 29% with no country. That count is not the event-type chart.",
                        "The event-type chart is unsigned. One Hindi cell is under 20% unknown. Do not read 14 own and 0 other as Hindi avoids Pakistani newspapers.",
                    ],
                    16,
                    space_after=8,
                )
        _notes(
            news_slide,
            "The 29 percent figure is the older whole-set count. That count is not the event-type chart. "
            "Do not say the event-type chart is unpublished. "
            "Do not read 14 own and 0 other as Hindi avoids Pakistani newspapers.",
        )
    for slide in deck.slides:
        for shape in slide.shapes:
            if shape.has_text_frame and "27 October 2026" in shape.text_frame.text:
                _replace_run_text(shape, shape.text_frame.text.replace("27 October 2026", "12 November 2026"))

    sign = _slide_has(deck, "How to read these pictures.") or _slide_has(deck, "What points toward India means.")
    if sign is not None:
        for shape in deck.slides[sign].shapes:
            if shape.has_text_frame and shape.text_frame.text.startswith("What points toward India means."):
                _replace_run_text(shape, "How to read these pictures.")
        sign_body = _shape_startswith(
            deck.slides[sign],
            (
                "This does not mean 45 people are Indian",
                "The picture you just saw is people.",
            ),
        )
        if sign_body is not None:
            _fill_frame(
                sign_body,
                [
                    "The picture you just saw is people. Each dot is one person. A line means one person undid the other person's edit. The line is not a friendship, and the dots are not colored by country.",
                    "The colored picture, two slides on, is the same people. Grey means no sign. Blue means the sign points toward India. The one rust dot points toward Pakistan. Blue is not a nationality. Color does not make two camps. Almost every dot stays grey.",
                    "The count between those pictures is lines, not people. A line is counted only when both people have a sign. 16 lines pass. 2 join an India sign to the Pakistan sign. The grey bar is the random guess. We saw 2. p = 0.33 and power = 0 mean too few to decide.",
                    "A reply is not that line. On the talk page, a reply means one person answered another person. It is not an undo. 29 replies join two people who have a sign. That count is also too weak to call an echo chamber.",
                    "A sign is not a nationality. We do not know anyone's country, or where they live. Wikipedia does not list a country for an editor. The only mark we can see is which other language Wikipedias they also edit. A sign counts only after at least 5 edits. One stray edit does not count.",
                    "It points toward India when those 5 edits are on Hindi, Bengali, Tamil, Telugu, Marathi, Malayalam, Kannada, Gujarati, Odia, Sanskrit, Nepali, or Assamese, and the person does not also have 5 edits on a Pakistani-language Wikipedia. It points toward Pakistan when those 5 edits are on Urdu, Punjabi, Sindhi, or Pashto, and not also 5 on an Indian-language Wikipedia.",
                    "We looked up all 585 people. 46 have a sign: 45 toward India, 1 toward Pakistan. The other 539 have no sign.",
                ],
                14,
                space_after=3,
                spacing=1.0,
            )
            _notes(
                deck.slides[sign],
                "Dots are people. A line is an undo, not a friendship. A reply on the talk page is an answer, not an undo. "
                "A sign is not a nationality. 45 toward India, 1 toward Pakistan, 539 with no sign.",
            )

    closing = _slide_has(deck, "Where the paper stands.")
    if closing is None:
        raise SystemExit("Could not find the closing slide.")
    body = _shape_startswith(
        deck.slides[closing],
        ("The title is Tales of Two Sides.", "The title is Tales of Two Sides. The opening is the fighting."),
    )
    if body is None:
        raise SystemExit("Could not find the closing paragraph.")
    _fill_frame(
        body,
        [
            "The title is Tales of Two Sides.",
            "Coloring the dots does not make two camps.",
            "False median 50.5 seconds. Two sentences, four clocks. True median 28 minutes, n=7. Not a test.",
            "The Hindi war page began as a copy of English sources. Per reader it was not edited less than English.",
            "Hindi and Urdu sourcing by event type is on the chart. The labels are unsigned. It is not a nationality result.",
        ],
        18,
        space_after=8,
    )
    _notes(
        deck.slides[closing],
        "Coloring the dots does not make two camps. The two medians are not a test. "
        "The Hindi war page began as a copy of English sources, and per reader it was not edited less. "
        "The sourcing chart is unsigned. It is not a nationality result. I do not give country counts.",
    )
    _patch_claim_list(deck)
    _renumber(deck)
    from proposal.speaker_notes import apply
    apply(deck)
    deck.save(path)
    return path


SPREAD = (
    "These clocks measure how long a sentence stayed, not how far it travelled. "
    "There is no retweet-like signal. The English conflict page had 1,082,150 views "
    "in the stored window. That number is the page, not the Karachi sentence or the JF-17 sentence."
)
BREAKDOWN_TITLE = "Where the page and the fact-checker meet."
OLD_BREAKDOWN_TITLE = "113 lines, and where the sources agree."
RULE_SENTENCE = (
    "The rule on the count slide is the rule used here. "
    "A conflict or an inconclusive line stays out. This is not a signed test."
)
CLOCK_SENTENCE = (
    "The 28 minutes is how long the exact sentence stayed unchanged. "
    "It is not how long the wider episode stayed open. "
    "One Pahalgam row is unchanged for 145 seconds. "
    "That row's episode runs from 23 April to 29 April. "
    "Do not read the left chart as six days."
)
TAKEAWAY_TITLE = "Five things this work can say."


def _append_paragraph(shape, text: str, size: int = 14) -> None:
    if text in shape.text_frame.text:
        return
    paragraph = shape.text_frame.add_paragraph()
    paragraph.space_after = Pt(4)
    paragraph.line_spacing = 1.02
    _run(paragraph, text, size, False, INK)


def _append_note(slide, text: str, donor) -> None:
    frame = slide.notes_slide.notes_text_frame
    if frame is None and donor is not None:
        frame = _ensure_notes_body(slide, donor)
    if frame is None:
        return
    current = frame.text or ""
    if text in current:
        return
    frame.text = (current.rstrip() + "\n" + text).strip()


def _signed_breakdown() -> list[str]:
    coding = json.loads((ROOT / "data/derived/claims/claim_coding_2026-10-23.json").read_text())
    summary = coding["summary"]
    scope = summary["scope_among_claims"]
    conflict = summary["conflict_false_statements"]
    valence = conflict["by_valence"]
    hits = json.loads((ROOT / "data/derived/claims/match_review_2026-10-23.json").read_text())
    counts = hits["verdict_counts"]
    expected = {
        "lines": coding["n_lines"] == 113,
        "not_claims": summary["is_claim_false"] == 22,
        "claims": summary["is_claim_true"] == 91,
        "statement": scope["statement"] == 47,
        "artifact": scope["artifact"] == 33,
        "disputed": scope["disputed"] == 11,
        "false": conflict["n"] == 25,
        "india": valence["pro_india"] == 10,
        "pakistan": valence["pro_pakistan"] == 13,
        "neutral": valence["neutral"] == 2,
        "hits": hits["n_hits"] == 21,
        "removed": counts["asserted_then_removed"] == 1,
        "denied": counts["denied"] == 7,
        "asserted_disputed": counts["asserted_disputed"] == 1,
        "true_underlying": counts["true_underlying"] == 2,
        "false_positive": counts["false_positive"] == 8,
        "attributed": counts["attributed"] == 2,
    }
    if not all(expected.values()):
        raise SystemExit(f"Signed claim summary does not match the slide text: {expected}")
    agreement = json.loads((ROOT / "data/derived/claims/source_agreement_2026-11-19.json").read_text())
    side = json.loads((ROOT / "data/derived/claims/true_side_2026-11-19.json").read_text())
    conflict_cell = agreement["conflict_page_stated_as_fact"]
    if conflict_cell["n"] != 2 or conflict_cell["line_ids"] != ["L020", "L038"]:
        raise SystemExit("The conflict cell is not the signed scan.")
    if agreement["factchecker_false_no_wikipedia_sentence"]["n"] != 23:
        raise SystemExit("The no-sentence cell is not 23.")
    if agreement["disputed_inconclusive"]["n"] != 11:
        raise SystemExit("The inconclusive cell is not 11.")
    sides = side["counts"]
    verdicts = counts
    return [
        (
            f"{conflict_cell['n']} conflicts. 2 of 25 were stated as fact. "
            f"The fact-checker says the line is false, and the page stated it as fact: "
            f"L020 and L038, {conflict_cell['clocks']} clocks."
        ),
        "23 of the 25 have no Wikipedia sentence. That is not an agreement, and it is not a conflict.",
        "Agreement inside the 25 is 0. The scan recorded a stated sentence or no sentence. It did not record a case where the page and the fact-checker both call the sentence false.",
        (
            f"Agreement inside the 21 keyword hits is {verdicts['denied']}. "
            "The page says the claim is false. These 7 are not part of the 25."
        ),
        "11 disputed lines are inconclusive. They are not called true or false.",
        "22 lines are not a checkable claim. 33 are a recycled picture or video. Those sit outside this table.",
        (
            "The 21 keyword hits are not a reading of all 113. "
            f"Asserted then removed: {verdicts['asserted_then_removed']}. "
            f"Denied: {verdicts['denied']}. Asserted disputed: {verdicts['asserted_disputed']}. "
            f"True underlying: {verdicts['true_underlying']}. False positive: {verdicts['false_positive']}. "
            f"Attributed: {verdicts['attributed']}."
        ),
        "The two sentences stated as fact both flattered India. Of the 25 conflict false statements, 10 flatter India, 13 flatter Pakistan, 2 flatter neither.",
        (
            f"Of the 7 timed true sentences, {sides['india']} flatters India, "
            f"{sides['pakistan']} flatters Pakistan, {sides['neither']} flatter neither. Unsigned."
        ),
        (
            "The 5 that flatter neither are government measures or the ceasefire, not a claim that one army won: "
            "India expels Pakistani diplomats and suspends visas and the Indus treaty. "
            "India suspends the Indus treaty. "
            "India closes Attari and cancels Pakistani visas. "
            "Trump announces a ceasefire. "
            "Both foreign ministers confirm the ceasefire."
        ),
    ]


def _network_lines() -> list[str]:
    report = json.loads((ROOT / "data/derived/rq1_v2/network_components_2026-11-19.json").read_text())
    if report.get("isolate_total_printed"):
        raise SystemExit("Refusing to print an isolate total.")
    left = report["revert_csv"]
    right = report["reply_csv"]
    other = report["other_revert_file"]
    if (left["nodes"], left["edges"], right["nodes"], right["edges"]) != (585, 687, 551, 1547):
        raise SystemExit("Network JSON is not the picture the room saw.")
    if other["editors"] != 1646 or other["signed_edges"] != 740 or other["edge_definitions_match_csv"]:
        raise SystemExit("The other revert file was combined with the picture.")
    proof_path = ROOT / "data/derived/rq1_v2/revert_isolates_2026-11-19.json"
    proof = json.loads(proof_path.read_text()) if proof_path.exists() else {}
    if proof.get("same_graph_as_csv") and proof.get("isolates") is not None:
        isolate_line = (
            f"The drawn panel is the largest component. The same graph has {proof['editors']} editors "
            f"and {proof['directed_edges']} directed lines. {proof['isolates']} edited and have no undo line. "
            "They are drawn as grey dots beside the panel. "
            f"With them included, density {proof['density_including_isolates']:.4f}, "
            f"mean degree {proof['mean_degree_including_isolates']:.2f}."
        )
    else:
        isolate_line = (
            f"Another file counts {other['editors']} editors and {other['signed_edges']} signed edges. "
            "That is not this picture. No isolate total is given."
        )
    whole = proof.get("reply_whole_set") or {}
    if whole:
        reply_note = (
            f"{whole['no_reply_line']} people wrote on the talk page and have no reply line. They are drawn as grey dots beside the panel. "
            f"Whole set {whole['nodes']} people, density {whole['density']:.4f}, "
            f"mean degree {whole['mean_degree']:.2f}."
        )
    else:
        reply_note = right["note"]
    return [
        (
            f"Left: who undid whom. {left['nodes']} editors, {left['edges']} lines. No country color. "
            f"Largest component {left['largest_component']}, density {left['density']:.4f}, "
            f"mean degree {left['mean_degree']:.2f}."
        ),
        (
            f"Right: who replied to whom. {right['nodes']} editors, {right['edges']} replies. "
            "A color is a public sign, not a home address. "
            f"Largest component {right['largest_component']}, density {right['density']:.4f}, "
            f"mean degree {right['mean_degree']:.2f}. Country coloring does not show two camps. Power stays 0."
        ),
        isolate_line,
        reply_note,
    ]


def _takeaway_lines() -> list[str]:
    from src.runs.views_more import shown_topics

    names = ", ".join(row["name"] for row in shown_topics())
    return [
        "Coloring editors does not make two camps. Most dots have no country sign.",
        "Two false sentences were stated as fact and removed within minutes. False middle 50.5 seconds. True middle 28 minutes. Not a test, and not a measure of spread.",
        "The Hindi war page was created on 12 May after the fighting, with 91 of 91 sites already on the English page. The Urdu page started on 7 May, small, with no citations.",
        f"Views per edit are not one language result. The figure has {names}. The Hindi war page is about the same as English.",
        "113 lines became 25 conflict false statements. Disputed and inconclusive lines were not called true or false.",
    ]


def _upsert_prose(deck, title: str, label: str, lines: list[str], at: int, notes: str, size: int = 15) -> None:
    existing = _slide_has(deck, title)
    if existing is None:
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        _chrome(slide, 1, len(deck.slides), label)
        _title(slide, title, height=Inches(0.72), size=26)
        frame = _box(slide, Inches(0.62), Inches(1.55), Inches(12.05), Inches(5.2))
        _write(frame, lines, size, INK, space_after=6, spacing=1.02)
        _append_and_move(deck, at)
        existing = _slide_has(deck, title)
    else:
        slide = deck.slides[existing]
        body = None
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            text = shape.text_frame.text
            if not text or title in text or "Tales of Two Sides" in text:
                continue
            if len(text) < 24 and text[:2].isdigit():
                continue
            body = shape
            break
        if body is None:
            frame = _box(slide, Inches(0.62), Inches(1.55), Inches(12.05), Inches(5.2))
            _write(frame, lines, size, INK, space_after=6, spacing=1.02)
        else:
            _fill_frame(body, lines, size, space_after=5, spacing=1.0)
    _notes(deck.slides[existing], notes, donor=deck.slides[0])


def fix_meeting_slides(path: Path = OUT) -> Path:
    """Patch the 19 November slides in place. A second run adds nothing.

    Does not call build().
    """
    import sys
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from src.runs.views_more import slide_lines

    deck = Presentation(path)
    donor = deck.slides[0]
    for slide in deck.slides:
        for shape in slide.shapes:
            if shape.has_text_frame and shape.text_frame.text.startswith(OLD_BREAKDOWN_TITLE):
                _replace_run_text(shape, BREAKDOWN_TITLE)
    people = _slide_has(deck, "Each dot is a person.")
    if people is None:
        raise SystemExit("Could not find the network picture.")
    network_lines = _network_lines()
    for shape in deck.slides[people].shapes:
        if shape.has_text_frame and (
            shape.text_frame.text.startswith("A line means one person undid")
            or shape.text_frame.text.startswith("Left: who undid whom.")
        ):
            _fill_frame(shape, network_lines, 12, space_after=1, spacing=1.0)
            shape.top = Inches(1.42)
            shape.height = Inches(1.7)
    _swap_picture(
        deck.slides[people], Inches(0.4), Inches(3.0), Inches(12.5), Inches(3.85),
        ROOT / "figures/tales/revert_ties.png",
    )
    _notes(
        deck.slides[people],
        "Matplotlib drew this slide. Gephi was suggested for a clearer layout. "
        "Gephi is not installed. Gephi was not used. The file is figures/tales/reply_ties.gexf. "
        "The drawn panel is the largest component. "
        "Left is 585 editors and 687 undo lines, not colored. "
        "Right is 551 editors and 1547 replies. A color is a public sign, not a home address. "
        + network_lines[2] + " " + network_lines[3],
        donor=donor,
    )

    sign = _slide_has(deck, "How to read these pictures.")
    if sign is not None:
        for shape in deck.slides[sign].shapes:
            if shape.has_text_frame and shape.text_frame.text.startswith("The picture you just saw"):
                parts = [part for part in shape.text_frame.text.split("\n") if part.strip()]
                parts[0] = (
                    "The picture you just saw has two sides. Left: each dot is one person, and a line means one person undid the other's edit. Those dots are not colored. "
                    "Right: a line means one person replied to another. A color there is a public sign, not a home address, and it does not show two camps."
                )
                if len(parts) > 1:
                    parts[1] = (
                        "The colored undo picture, two slides on, is the undo network only. Grey means no sign. Blue means the sign points toward India. "
                        "The one rust dot points toward Pakistan. Blue is not a nationality. Color does not make two camps. Almost every dot stays grey."
                    )
                _fill_frame(shape, parts, 14, space_after=3, spacing=1.0)

    lines_slide = _slide_has(deck, "What those 16 lines are.")
    if lines_slide is not None:
        for shape in deck.slides[lines_slide].shapes:
            if shape.has_text_frame and shape.text_frame.text.startswith("The previous picture"):
                parts = [part for part in shape.text_frame.text.split("\n") if part.strip()]
                parts[0] = (
                    "The left side of the earlier picture is who undid whom: 585 people and 687 lines, not colored by country. "
                    "The right side is who replied to whom: 551 people and 1547 lines. A color there is a public sign."
                )
                _fill_frame(shape, parts, 15, space_after=4, spacing=1.0)
            elif shape.has_text_frame and shape.text_frame.text.startswith("The left side of the earlier picture"):
                parts = [part for part in shape.text_frame.text.split("\n") if part.strip()]
                _fill_frame(shape, parts, 15, space_after=4, spacing=1.0)

    colored = _slide_has(deck, "What changes if we color the dots by country.")
    if colored is not None:
        for shape in deck.slides[colored].shapes:
            text = shape.text_frame.text if shape.has_text_frame else ""
            if text.startswith("This is the same picture") or text.startswith("This slide colors the undo"):
                parts = [part for part in text.split("\n") if part.strip()]
                parts[0] = "This slide colors the undo network. It is not the reply network."
                _fill_frame(shape, parts, 16, space_after=6, spacing=1.0)

    listed = _slide_has(deck, "113 copied lines. 25 of them are false sentences.")
    if listed is None:
        raise SystemExit("Could not find the 113-line slide.")
    _upsert_prose(
        deck,
        BREAKDOWN_TITLE,
        "THE COUNT",
        _signed_breakdown(),
        listed + 1,
        "113 lines are not 113 claims. 25 conflict false statements: 10 flatter India, 13 flatter Pakistan, 2 neither. "
        "11 disputed lines are in neither group. The 21 keyword hits are not a second coding. "
        "2 of 25 were stated as fact. Both flattered India. That is a count. The fact-checkers are Indian newsrooms.",
        size=13,
    )

    longevity = _slide_has(deck, "How long a false sentence and a correct sentence stayed.")
    if longevity is None:
        raise SystemExit("Could not find the longevity slide.")
    for shape in deck.slides[longevity].shapes:
        if shape.has_text_frame and "False median" in shape.text_frame.text:
            _append_paragraph(shape, SPREAD, 13)
    _append_note(deck.slides[longevity], SPREAD, donor)

    views = _slide_has(deck, "Hindi pages had fewer readers. Edits per reader are not one result.")
    if views is None:
        raise SystemExit("Could not find the views slide.")
    view_copy = slide_lines()
    for shape in deck.slides[views].shapes:
        if not shape.has_text_frame:
            continue
        text = shape.text_frame.text
        if text.startswith("Hindi war page") or text.startswith("A pilot count, not a test."):
            _fill_frame(shape, view_copy, 13, space_after=2, spacing=1.0)
            shape.top = Inches(1.42)
            shape.height = Inches(2.2)
    _swap_picture(
        deck.slides[views], Inches(0.45), Inches(3.7), Inches(12.4), Inches(3.15),
        ROOT / "figures/tales/views_per_edit.png",
    )
    _notes(
        deck.slides[views],
        "Read the rows that are actually in the figure. The Hindi war page is about the same as English. "
        "Indus Waters has more views per edit than English. "
        "Pakistan Air Force in Hindi has 9 edits, so that ratio is a thin count. "
        "This is a pilot count, not a test. Do not say Hindi was edited less as a language.",
        donor=donor,
    )

    closing = _slide_has(deck, "Where the paper stands.")
    if closing is None:
        raise SystemExit("Could not find the closing slide.")
    _upsert_prose(
        deck,
        TAKEAWAY_TITLE,
        "TAKEAWAYS",
        _takeaway_lines(),
        closing,
        "Do not offer the work as a finding that Wikipedia sided against India. "
        "The two short sentences flattered India. Thirteen of the 25 false statements flatter Pakistan. "
        "No nationality result is claimed. "
        "False middle 50.5 seconds. True middle 28 minutes. Not a test, and not how far it travelled.",
        size=18,
    )
    _renumber(deck)
    from proposal.speaker_notes import apply
    apply(deck)
    deck.save(path)
    return path


def _heading_line(payload: dict) -> str:
    rows = payload.get("headings") or []
    lead = next((row["n"] for row in rows if row["title"] == "Lead"), 0)
    named = [row for row in rows if row["title"] != "Lead"][:5]
    bits = ", ".join(f"{row['title']} {row['n']}" for row in named)
    special = [
        f"{row['title']} {row['n']}"
        for row in rows
        if "terror" in row["title"].lower() or "internal conflict" in row["title"].lower()
    ]
    line = f"The tall bar is {payload['unassigned_pairs']} pairs. The lead is {lead}."
    if bits:
        line += f" Other headings: {bits}."
    if any(row["title"] in {"Pakistan", "India", "Rest of India"} for row in named):
        line += " These are section titles, not a country count."
    if special:
        line += " " + ". ".join(special) + "."
    return line + " Most undos do not sit in one kind of event."


def _replace_run_containing(deck, needle: str, new: str) -> None:
    for slide in deck.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame or needle not in shape.text_frame.text or new in shape.text_frame.text:
                continue
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    if needle in (run.text or ""):
                        run.text = new


def _replace_phrase(deck, old: str, new: str) -> None:
    for slide in deck.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame or old not in shape.text_frame.text:
                continue
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    if old in (run.text or ""):
                        run.text = run.text.replace(old, new)
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
            frame = slide.notes_slide.notes_text_frame
            if old in (frame.text or ""):
                frame.text = frame.text.replace(old, new)


def fix_gap_slides(path: Path = OUT) -> Path:
    """Close the five review gaps. A second run adds nothing. Does not call build()."""
    import sys
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from src.runs.spread_proxy import slide_sentence
    from src.runs.tales_figure import draw_two_panel, write_note

    report = json.loads((ROOT / "data/derived/rq1_v2/network_components_2026-11-19.json").read_text())
    draw_two_panel(report)
    write_note(report)
    fix_meeting_slides(path)
    deck = Presentation(path)
    donor = deck.slides[0]
    for old in (
        "The disagreement rule is not signed.",
        "The room did not sign the disagreement rule.",
    ):
        _replace_phrase(deck, old, RULE_SENTENCE)
    from src.config import EVENT_END, EVENT_START
    from src.pageviews import daily_pageviews

    spread = json.loads((ROOT / "data/derived/claims/spread_proxy_2026-11-19.json").read_text())
    daily = daily_pageviews("en", "2025 India–Pakistan conflict", EVENT_START, EVENT_END)
    may10 = None
    if isinstance(daily, list):
        may10 = next((row["views"] for row in daily if row["day"] == "2025-05-10"), None)
    sentence = slide_sentence(spread, may10)
    longevity = _slide_has(deck, "How long a false sentence and a correct sentence stayed.")
    if longevity is None:
        raise SystemExit("Could not find the longevity slide.")
    _replace_run_containing(deck, "On 9 May the English conflict page had", sentence)
    _replace_run_containing(deck, "On 8 May the English conflict page had", sentence)
    for shape in deck.slides[longevity].shapes:
        if shape.has_text_frame and "False median" in shape.text_frame.text:
            if sentence not in shape.text_frame.text:
                _append_paragraph(shape, sentence, 12)
            _append_paragraph(shape, CLOCK_SENTENCE, 12)
    _append_note(deck.slides[longevity], sentence, donor)
    _append_note(deck.slides[longevity], CLOCK_SENTENCE, donor)
    headings_path = ROOT / "data/derived/rq1_v2/unassigned_headings_2026-11-19.json"
    if headings_path.exists():
        _replace_run_containing(
            deck,
            "The tall bar is the lead",
            _heading_line(json.loads(headings_path.read_text())),
        )
        _replace_run_containing(
            deck,
            "The tall bar is ",
            _heading_line(json.loads(headings_path.read_text())),
        )
    for shape in deck.slides[longevity].shapes:
        if shape.has_text_frame and "False median" in shape.text_frame.text:
            shape.top = Inches(1.35)
            shape.height = Inches(3.75)
    _swap_picture(
        deck.slides[longevity],
        Inches(0.55), Inches(5.15), Inches(12.2), Inches(1.85),
        ROOT / "figures/tales/longevity.png",
    )
    _swap_picture(
        deck.slides[_slide_has(deck, "Each dot is a person.")],
        Inches(0.4), Inches(3.25), Inches(12.5), Inches(3.55),
        ROOT / "figures/tales/revert_ties.png",
    )
    _renumber(deck)
    deck.save(path)
    return path


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _finalize_lines() -> list[tuple[str, str, list[str], str]]:
    """Five slides from the 30 Nov files. A missing file stops the patch."""
    readers = _load(ROOT / "data/derived/pilot/readership_2026-11-30.json")
    topics = _load(ROOT / "data/derived/topics/topics_2026-11-30.json")
    stance = _load(ROOT / "data/derived/topics/stance_2026-11-30.json")
    emotion = _load(ROOT / "data/derived/topics/emotion_2026-11-30.json")
    recurrence = _load(ROOT / "data/derived/claims/recurrence_2026-11-30.json")
    pages = _load(ROOT / "data/derived/corpus/language_differences_2026-11-30.json")
    independence = _load(ROOT / "data/derived/corpus/hiur_independence_2026-11-05.json")
    if readers.get("camp_claim") is not False:
        raise SystemExit("Readership file is missing camp_claim false.")
    if stance.get("status") != "not_tested":
        raise SystemExit("Stance status is not not_tested.")
    if emotion.get("selected_method") is not False:
        raise SystemExit("Emotion was marked as a selected method.")

    def topic_row(name: str) -> dict:
        return next(row for row in readers["topics"] if row["name"] == name)

    def views(name: str, edition: str) -> int:
        row = next(item for item in topic_row(name)["rows"] if item["edition"] == edition)
        return int(row["views"])

    def edits(name: str, edition: str) -> int:
        row = next(item for item in topic_row(name)["rows"] if item["edition"] == edition)
        return int(row["edits"])

    hindi = next(page for page in independence["pages"] if page["overlap"]["edition"] == "hi")
    urdu = next(page for page in independence["pages"] if page["overlap"]["edition"] == "ur")
    hindi_sentences = hindi["sentences"]
    urdu_overlap = urdu["overlap"]
    urdu_sentences = urdu["sentences"]

    def page_cell(family: str, edition: str) -> dict:
        topic = next(row for row in pages["topics"] if row["name"] == family)
        return next(row for row in topic["editions"] if row["edition"] == edition)

    en_topics = topics["editions"]["en"]
    hi_topics = topics["editions"]["hi"]
    ur_topics = topics["editions"]["ur"]
    en_counts = stance["by_edition"]["en"]["stance_counts"]
    note = recurrence["persistence_note"]
    version_bits = ", ".join(
        f"{row['line_id']} {row['n_versions']} wording{'s' if row['n_versions'] != 1 else ''}"
        for row in recurrence["claims"]
    )
    returns = sum(len(row.get("same_string_returns") or []) for row in recurrence["claims"])
    pairs = sum(len(row.get("similar_pairs") or []) for row in recurrence["claims"])
    war_en = page_cell("war", "en")
    pah_en = page_cell("pahalgam", "en")
    pah_hi = page_cell("pahalgam", "hi")
    pah_ur = page_cell("pahalgam", "ur")
    return [
        (
            "Readers are not two camps.",
            "READERS",
            [
                readers["note"],
                (
                    f"Pahalgam views: English {views('Pahalgam', 'en'):,}, "
                    f"Hindi {views('Pahalgam', 'hi'):,}, Urdu {views('Pahalgam', 'ur'):,}."
                ),
                (
                    f"Indian Air Force views: English {views('Indian Air Force', 'en'):,}, "
                    f"Hindi {views('Indian Air Force', 'hi'):,}, Urdu {views('Indian Air Force', 'ur'):,}."
                ),
                (
                    f"Pakistan Air Force views: English {views('Pakistan Air Force', 'en'):,}, "
                    f"Hindi {views('Pakistan Air Force', 'hi'):,} with {edits('Pakistan Air Force', 'hi')} edits, "
                    f"Urdu {views('Pakistan Air Force', 'ur'):,}."
                ),
                "A star on the figure marks a thin edit count. The ranking is not a national camp.",
            ],
            "Read the rows. English is ahead on Pahalgam and the Indian Air Force page. "
            "On the Pakistan Air Force page, Urdu has more views than Hindi, and Hindi has 9 edits. "
            "That ratio is a thin count. This is not two camps.",
        ),
        (
            "Themes come from the words on the page.",
            "TOPICS",
            [
                "The lead was read first. Then each language got its own word list and its own LDA. Negation stays in the text.",
                (
                    f"English uses {en_topics['chosen_k']} topics, chosen because that count had the highest coherence. "
                    f"The words include pakistan, india, attack, kashmir, strikes, and aircraft."
                ),
                (
                    f"Hindi uses {hi_topics['chosen_k']} topics. Urdu uses {ur_topics['chosen_k']}. "
                    "The lists overlap, and Hindi and Urdu still contain grammar words such as ने, कि, and کہ."
                ),
                "A label is those words. It is not a name brought in from outside, and it is not a camp.",
                f"Sentences whose top two topics are close: English {en_topics['n_overlap']}, Hindi {hi_topics['n_overlap']}, Urdu {ur_topics['n_overlap']}.",
            ],
            "I do not call a topic economy or terrorism. The label is the words the fit returned. "
            "Hindi still shows नहीं, so negation was not stripped. Topics overlap. This is unsigned.",
        ),
        (
            "Stance is not the same as sentiment.",
            "STANCE",
            [
                "Stance asks which account a sentence lines up with. The window is the sentence before, the sentence, and the sentence after.",
                (
                    f"The cue list is English. Out of {stance['by_edition']['en']['n']} English sentences, "
                    f"Indian-account cues: {en_counts['favors_indian_account']}. "
                    f"Pakistani-account cues: {en_counts['favors_pakistani_account']}. "
                    f"Sentences that name the conflict without a side cue: {en_counts['attributes_both_or_neither']}."
                ),
                (
                    f"Hindi {stance['by_edition']['hi']['n']} and Urdu {stance['by_edition']['ur']['n']} "
                    "fired no side cue. That is the limit of an English list, not a finding that the pages agree."
                ),
                "The idea that English and Hindi align while Urdu differs is not tested.",
                (
                    f"Emotion is a separate exploratory count: anger {emotion['counts']['anger']}, "
                    f"excitement {emotion['counts']['excitement']}, low mood {emotion['counts']['low_mood']}. "
                    "It is not a chosen method."
                ),
            ],
            "A method example: India's strikes destroyed the port, and India's strikes did not destroy the port, are different stances. "
            "The page counts are unsigned. Sentiment of a neighbor does not set the target. "
            "Do not say the Urdu hypothesis was supported.",
        ),
        (
            "A sentence can stay, or it can come back.",
            "TIME",
            [
                (
                    f"How long one wording stayed: false middle {note['false_middle_seconds']} seconds, n={note['false_n']}. "
                    f"True middle {note['true_middle_minutes']} minutes, n={note['true_n']}. "
                    "Both groups are under 10. Not a test."
                ),
                "That clock is not how far a sentence travelled. Wikipedia edits are not posts passed along.",
                f"A second look compares at most {recurrence['n_claims']} claims across later edits. Embeddings: {recurrence['embeddings']}.",
                f"Wordings found: {version_bits}.",
                f"Same-string returns: {returns}. Similar later wordings: {pairs}. This is a proxy, not a measure of travel.",
            ],
            "Left is persistence. Right would be the version timeline. "
            "50.5 seconds and 28 minutes are the middles of two short lists. "
            "They are not a test, and they are not how far the sentence travelled. "
            "The handful of versions is exploratory.",
        ),
        (
            "Three pages, not one translation.",
            "LANGUAGES",
            [
                (
                    f"The Hindi war page was created on 12 May 2025. Its first save shares "
                    f"{hindi['overlap']['shared_domains']} of {hindi['overlap']['english_domains']} cited sites with English. "
                    "The translation tag is false."
                ),
                (
                    f"Of {hindi_sentences['sentences_on_last_save']} sentences on the last Hindi save, "
                    f"{hindi_sentences['sentences_on_last_that_were_not_on_first']} were not on the first save. "
                    f"{hindi_sentences['wording']['new_wording']} are new wording."
                ),
                (
                    f"The Urdu war page was created on 7 May 2025 with {urdu_sentences['sentences_on_first_save']} sentences "
                    f"and {urdu_overlap.get('first_save_citations', 0)} citations. "
                    f"The last save has {urdu_sentences['sentences_on_last_save']} sentences."
                ),
                (
                    f"Pahalgam was opened during the attack in each language. Last-save sentences: "
                    f"English {pah_en['last_sentence_count']}, Hindi {pah_hi['last_sentence_count']}, "
                    f"Urdu {pah_ur['last_sentence_count']}."
                ),
                "The English war page has "
                f"{war_en['last_sentence_count']} sentences on the last save. Keep the three pages separate.",
            ],
            "The Hindi page began from English sources and was then rewritten. "
            "Urdu started smaller, earlier, and with no citations. "
            "Pahalgam is a different size in each language. Do not call these translations.",
        ),
    ]


def add_finalize_slides(path: Path = OUT) -> Path:
    """Insert the 30 Nov slides before the close. A second run updates them in place.

    Does not call build().
    """
    deck = Presentation(path)
    if _slide_has(deck, "Where the paper stands.") is None:
        raise SystemExit("Could not find the closing slide.")
    for title, label, lines, notes in _finalize_lines():
        closing = _slide_has(deck, "Where the paper stands.")
        _upsert_prose(deck, title, label, lines, closing, notes, size=14)
    _renumber(deck)
    deck.save(path)
    return path


if __name__ == "__main__":
    import sys
    if "--network-slides" in sys.argv:
        print(fix_network_slides())
    elif "--feedback-slides" in sys.argv:
        print(fix_feedback_slides())
    elif "--claim-slides" in sys.argv:
        print(fix_claim_slides())
    elif "--citation-slide" in sys.argv:
        print(fix_citation_slide())
    elif "--hindi-slide" in sys.argv:
        print(fix_hindi_slide())
    elif "--explain-sign" in sys.argv:
        print(explain_country_sign())
    elif "--fix-chart-slides" in sys.argv:
        print(fix_chart_slides())
    elif "--add-country-slide" in sys.argv:
        print(add_country_slide())
    elif "--meeting-slides" in sys.argv:
        print(fix_meeting_slides())
    elif "--gap-slides" in sys.argv:
        print(fix_gap_slides())
    elif "--finalize-slides" in sys.argv:
        print(add_finalize_slides())
    elif "--rebuild" in sys.argv:
        print(build())
    else:
        raise SystemExit(
            "Refusing to rebuild the deck. A full rebuild erases bold added in PowerPoint. "
            "Use --add-country-slide to insert one slide, or --rebuild on a copy."
        )
