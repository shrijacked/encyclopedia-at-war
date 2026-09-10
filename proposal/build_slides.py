"""Build the professor-facing deck with speaker notes.

Visual source: research_proposal_slides.tex
Content sources (nothing invented): PILOT-REPORT.md, PROF-UPDATE-2026-09-01.md,
PROGRESS.md (incl. Week-2 gate maintainer review), data/derived/pilot_claims.json,
data/derived/claim_catalogue_scope.json, data/derived/pilot_pageview_edit.csv,
figures/pilot_en_degree_hist.png.
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

NAVY = RGBColor(0x1B, 0x3A, 0x5F)
WINE = RGBColor(0x9B, 0x2D, 0x3B)
ICE = RGBColor(0xEE, 0xF2, 0xF6)
MUTED = RGBColor(0x5A, 0x65, 0x70)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Helvetica Neue"

W = Inches(13.333)
H = Inches(7.5)
TOTAL = 11
ROOT = Path(__file__).resolve().parent.parent
FIG_DEGREE = ROOT / "figures" / "pilot_en_degree_hist.png"
OUT = ROOT / "proposal" / "research_proposal_slides.pptx"

NOTES = {
    1: (
        "Good morning, Professor. So let me start with a small thing I noticed. "
        "Back in May last year, when everyone was searching for Operation Sindoor, "
        "if you typed it into Wikipedia, there was no page for it. It just redirected "
        "you to an article called 2025 India\u2013Pakistan conflict. And that article was "
        "being fought over, live, while the conflict was still going on.\n\n"
        "That's what my project is about. I'm not studying the operation itself \u2014 "
        "I'm studying how Wikipedia wrote the operation, in English, Hindi, and Urdu, "
        "on the same days. The way I picture it is three newsrooms covering the same "
        "war. The English newsroom is packed, with people arguing over every sentence. "
        "The Hindi and Urdu newsrooms are almost empty.\n\n"
        "I want to know who shows up to fight, which news sources they cite, and "
        "whether a lie that fact-checkers have already debunked still survives inside "
        "the article. Last time, you asked me to run a pilot before scaling anything. "
        "I ran it. The rest of this deck is what came out of it \u2014 not results yet, "
        "just what the pilot actually showed."
    ),
    2: (
        "So, a quick recap of the event itself. In May 2025 we had the Pahalgam "
        "attack, then Operation Sindoor, then the ceasefire. And along with it came a "
        "storm of fake videos, recycled footage, and AI content \u2014 and through all of "
        "that, someone still had to write the Wikipedia page in real time.\n\n"
        "The English article is the packed room. I checked these numbers live: three "
        "hundred and sixty-one editors, close to four thousand revisions, and around "
        "six thousand eight hundred posts on the talk page \u2014 just for the main "
        "article. The Hindi conflict page, on the other hand, has twenty-seven edits. "
        "Twenty-seven, total.\n\n"
        "My hunch \u2014 and it's still just a hunch \u2014 is that a false claim survives "
        "longest on the quiet pages, because nobody is watching them. And what makes "
        "this measurable is that the fact-checkers actually made lists. BOOM, AltNews, "
        "DFRAC, and PIB all published debunks, and BOOM's May report says sixty-eight "
        "percent of everything they fact-checked that month was about this conflict. "
        "That kind of ready-made ground truth is rare \u2014 we usually never get a list "
        "like that.\n\n"
        "To be clear, I don't have survival numbers yet. All I'm saying today is that "
        "the problem is sitting right there, in three languages."
    ),
    3: (
        "I have five research questions, and I'll go through them quickly.\n\n"
        "The first one is about English Wikipedia only: when the war hit the article, "
        "did the editors split into two national camps, India versus Pakistan, or did "
        "experienced Wikipedians sit in the middle and keep the peace? One thing the "
        "pilot already taught me is that I can't mix in pages like Dassault Rafale "
        "with twenty years of history \u2014 I have to cut the network down to just the "
        "conflict weeks.\n\n"
        "The second is the survival question: take a claim that BOOM has already "
        "called false, and ask how long it lasts inside the article. Does it die on "
        "the first day, or is it still sitting there a year later? And I mean the "
        "actual claim sentence, not just a keyword from a headline.\n\n"
        "The third is about sources: whose newspapers do the different language "
        "editions cite? For that I'll look at what the article cites as it stands "
        "today, rather than stacking up every old version.\n\n"
        "The fourth one I'm treating as secondary \u2014 is the Hindi article basically a "
        "translation of the English one? And the fifth one I'd like to lock today: "
        "comparing pageviews to edits, which is the Hindi gap question. I'm "
        "deliberately not trying to test editor age or which city they're from \u2014 we "
        "simply don't have that data, and I don't want to pretend we do.\n\n"
        "One more thing: if it turns out most of these claims never even made it into "
        "the article text, that's still a result \u2014 it would mean Wikipedia blocked "
        "them at the door. And I'm not locking questions one, two, and three until "
        "you're okay with the changes I just described."
    ),
    4: (
        "On the literature \u2014 I checked this carefully in August. Nobody has studied "
        "Wikipedia's coverage of this war. There are military analysis papers and "
        "some papers on TV fake news, but nothing on the editors. And nobody, "
        "anywhere, has timed how long a fact-checked war lie survives on Wikipedia.\n\n"
        "The closest work on the event side is Dammak and Lemmerich, who looked at "
        "editor activity and reverts on the Russian, Ukrainian, and English "
        "Wikipedias during the Russia\u2013Ukraine war. The closest work on the method "
        "side is Shi and colleagues, who measured how long citations to retracted "
        "papers hang around on English Wikipedia. Same math, completely different "
        "domain.\n\n"
        "So I want to be careful here: I'm not going to claim I'm the first to "
        "compare enemy-language Wikipedias during a war \u2014 that's been done. What's "
        "actually new in my project is this event, using fact-checks as the clock, "
        "covering Hindi and Urdu, and the contrast between the packed desk and the "
        "empty desk."
    ),
    5: (
        "Now the data, which is honestly the best part \u2014 it's all already there, "
        "public, and free. The English conflict page, the one Operation Sindoor "
        "redirects to, has three thousand nine hundred and twenty-three revisions "
        "from three hundred and sixty-one editors. It exists in thirty-eight "
        "languages \u2014 I recounted that live from the API. There's one wrinkle: the "
        "page was renamed at some point, and Sindoor was never its own article, so I "
        "have to stitch the history together across those moves.\n\n"
        "Here's the thing that changed my plan, though. That one article alone is "
        "four hundred and forty-nine megabytes of raw revision text. That's why I'm "
        "asking to drop the three-to-four-hundred full histories idea. What I'd do "
        "instead is collect metadata on the wide set of articles, and full text on "
        "around sixty core ones. If I download every sentence of every related page, "
        "this stops fitting into a laptop semester \u2014 and I'm not being dramatic, I "
        "genuinely hit that number on a single page.\n\n"
        "Meanwhile Hindi is still twenty-seven edits, eighteen of them during the "
        "event window. Everything runs on a laptop, no GPU, and I wait about a second "
        "between requests so Wikipedia doesn't block me."
    ),
    6: (
        "The method, in plain terms. First I pull the pages, including following the "
        "Sindoor redirect into the conflict article, and clean everything up. After "
        "that, three analyses run side by side, and then it all comes together in the "
        "write-up.\n\n"
        "For the networks, I look at who undid whose edit, and only between the "
        "twenty-second of April and the thirtieth of June \u2014 not Rafale edits from "
        "2005. And I'll test the structure properly with null models, not just point "
        "at a pretty cluster.\n\n"
        "For survival, the plan is around a hundred claims, or a full census of "
        "whatever actually exists, and I personally check every single match. The "
        "code already records whether a claim died within twenty-four hours or "
        "whether it's still alive today.\n\n"
        "For citations, I look at what's on the page right now rather than piling up "
        "every historical version. And the talk-page classification with an LLM is a "
        "nice-to-have \u2014 if we run short on time, that's the first thing we cut."
    ),
    7: (
        "On timing: weeks one and two are done \u2014 that was the pilot \u2014 and we're "
        "going into week three now. Week nine is my midpoint, where the English "
        "networks and the survival analysis are complete. Even if everything after "
        "that slips, that midpoint alone is a defensible project.\n\n"
        "If I do run out of time, I have a cut order: the talk-page labels go first, "
        "then the Urdu edition, then the source-speed analysis, then the "
        "Hindi-as-translation piece. What I will not cut are the claim list, the "
        "twenty-four-hour check, the case studies, and the Hindi gap.\n\n"
        "A quick word on ethics, because this is a live India\u2013Pakistan information "
        "fight. I rename every editor at ingestion, I won't say any usernames out "
        "loud in this room, camps are always groups and never individuals, and if any "
        "result looks politically explosive, you see the exact wording before I "
        "present it anywhere.\n\n"
        "We vetted this design against several alternatives before committing, and "
        "there's a backup project on the slide if we ever need it."
    ),
    8: (
        "Okay \u2014 so what did I actually run? I took five English articles and tried "
        "to fetch the Hindi and Urdu version of each. That gave me thirteen pages, "
        "because PL-15 doesn't exist in Hindi or Urdu. One of the five is the "
        "conflict page itself, and eighteen automated tests pass on the pipeline.\n\n"
        "And the pipeline genuinely works end to end. It detected one thousand four "
        "hundred and forty-four reverts, it extracted two hundred and sixty-six "
        "cited websites from the English conflict article, it pulled pageviews for "
        "all thirteen pages, and the claim matcher timestamps everything down to the "
        "second.\n\n"
        "One caution about the chart on the right: please don't read it as the "
        "Sindoor network. It's every revert that ever happened on those pages, "
        "including years of old Rafale activity. It's messy on purpose \u2014 it's "
        "exactly why research question one has to be restricted to the event weeks."
    ),
    9: (
        "This is the slide where I need to be the most careful, so let me say it "
        "upfront: nothing here is a finding. This is five articles. I'm showing you "
        "the shape of the data so we don't scale the wrong thing.\n\n"
        "During the event window, the English conflict article got about one point "
        "one million views and three thousand three hundred and forty edits \u2014 and on "
        "the seventh of May alone, editors made six hundred and ninety-two edits in a "
        "single day. That's the packed newsroom. The Hindi conflict article got about "
        "seven thousand views and eighteen edits. Urdu is interesting \u2014 two hundred "
        "and eighty-one edits in the window, so more editing than Hindi, on fewer "
        "readers. And the Hindi Indus Waters Treaty article was read by a hundred and "
        "forty-three thousand people and edited eleven times. So people are reading "
        "Hindi Wikipedia \u2014 they're just not writing it.\n\n"
        "On the claims side: of the twelve fact-check pages I scoped, eight look like "
        "videos and deepfakes \u2014 the recycled footage BOOM wrote about. If that "
        "pattern holds, a lot of this misinformation may never have become a "
        "Wikipedia sentence at all, which is the blocked-at-the-door idea.\n\n"
        "And there are two things I'm explicitly not presenting as results, because "
        "they're still flagged for verification: the Urdu citation counts, and those "
        "keyword-based survival times. If I accidentally overclaim either of those "
        "today, please stop me."
    ),
    10: (
        "Last time you gave me fourteen feedback points, so let me tell you where "
        "each of them landed.\n\n"
        "I coded ten real claims from BOOM and AltNews, with the actual false "
        "sentence, not the headline \u2014 for example, the claim that the Indian Navy "
        "destroyed Karachi port. Seven of the ten read pro-India, three "
        "pro-Pakistan. On the catalogue, I've marked seven sources keep and six "
        "drop.\n\n"
        "The twenty-four-hour and still-alive fields you asked about are built into "
        "the code. The controversial-findings protocol is switched on. I'm not "
        "testing demographics, as we discussed. The pilot you asked for ran \u2014 and "
        "that four-hundred-forty-nine-megabyte article is exactly why I want the "
        "smaller full-text set. I re-checked every resource you asked me to "
        "re-check, and everything is live except one PIB PDF link that's broken \u2014 "
        "I'll swap in a working one during the census. Sindoor is confirmed as a "
        "redirect, and the language count is thirty-eight.\n\n"
        "One honest caveat: I still owe the claim list a careful read-through "
        "myself. I haven't signed off on it yet."
    ),
    11: (
        "And that brings me to the last slide, which is me asking rather than "
        "reporting. I used default interpretations so the pilot could run, but I "
        "need your actual decisions before week three.\n\n"
        "First: when you said twenty-four hours, did you mean whether the claim dies "
        "within its first day, how intense the editing gets in a day, or a half-life "
        "measure? I've built the first two \u2014 the peak, for reference, was six "
        "hundred and ninety-two edits on May seventh.\n\n"
        "Second: for the case studies, are five or six big incidents still what you "
        "want?\n\n"
        "Third, the scale question: are you okay with metadata on the wide article "
        "set and full text on around sixty pages, given that a single page came to "
        "four hundred and forty-nine megabytes?\n\n"
        "Fourth: does this pilot count as the micro-analysis you asked for?\n\n"
        "Fifth: demographics stay as discussion only, since Wikipedia doesn't record "
        "age or city \u2014 is that acceptable?\n\n"
        "And finally: if we can't find a hundred claims that actually exist as text, "
        "because so much of this was video \u2014 can we run a full census of whatever "
        "does exist, and treat the rest as never made it onto the page?\n\n"
        "That's everything from my side. Thank you."
    ),
}


def _set_run(run, text, size, color, bold=False):
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = False


def add_text_box(slide, l, t, w, h, lines, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    try:
        tf._txBody.bodyPr.set(
            "anchor",
            {MSO_ANCHOR.TOP: "t", MSO_ANCHOR.MIDDLE: "ctr", MSO_ANCHOR.BOTTOM: "b"}[valign],
        )
    except Exception:
        pass
    first = True
    for item in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.space_before = Pt(item.get("before", 0))
        p.space_after = Pt(item.get("after", 0))
        p.line_spacing = item.get("lh", 1.05)
        run = p.add_run()
        _set_run(run, item["t"], item.get("sz", 16), item.get("c", NAVY), item.get("b", False))
    return box


def add_rect(slide, l, t, w, h, fill, line=None, radius=None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, l, t, w, h
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1.25)
    if radius is not None:
        shape.adjustments[0] = radius
    return shape


def add_bar(slide, l, t, w=Inches(0.63), h=Pt(3.2)):
    return add_rect(slide, l, t, w, h, WINE, radius=None)


def footer(slide, n, total=TOTAL):
    add_text_box(
        slide,
        Inches(0.45),
        Inches(7.12),
        Inches(10.2),
        Inches(0.28),
        [{"t": "Encyclopedia at War    Shrijak Kumar (U20230037)    Social Computing", "sz": 10, "c": MUTED}],
    )
    add_text_box(
        slide,
        Inches(11.55),
        Inches(7.12),
        Inches(1.3),
        Inches(0.28),
        [{"t": f"{n} / {total}", "sz": 10, "c": MUTED}],
        align=PP_ALIGN.RIGHT,
    )


def set_notes(slide, text):
    notes = slide.notes_slide
    tf = notes.notes_text_frame
    tf.clear()
    paras = [p.strip() for p in text.strip().split("\n\n") if p.strip()]
    first = True
    for para in paras:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(8)
        run = p.add_run()
        run.text = para
        run.font.name = FONT
        run.font.size = Pt(16)


def title_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bar(slide, Inches(0.7), Inches(1.85), Inches(0.72), Pt(3.6))
    add_text_box(
        slide,
        Inches(0.7),
        Inches(2.1),
        Inches(12.0),
        Inches(1.1),
        [{"t": "Encyclopedia at War", "sz": 40, "b": True, "c": NAVY}],
    )
    add_text_box(
        slide,
        Inches(0.7),
        Inches(3.25),
        Inches(11.5),
        Inches(1.45),
        [
            {"t": "Editor conflict, national sourcing, and the survival", "sz": 20, "c": NAVY, "after": 2},
            {"t": "of fact-checked misinformation on Wikipedia", "sz": 20, "c": NAVY, "after": 10},
            {
                "t": "Pahalgam → Operation Sindoor → ceasefire  ·  English, Hindi, Urdu",
                "sz": 15,
                "c": WINE,
            },
        ],
    )
    add_text_box(
        slide,
        Inches(0.7),
        Inches(4.7),
        Inches(11.5),
        Inches(1.5),
        [
            {"t": "Shrijak Kumar  ·  U20230037", "sz": 14, "c": MUTED, "after": 4},
            {"t": "Social Computing  ·  Plaksha University  ·  Monsoon 2026", "sz": 14, "c": MUTED, "after": 4},
            {"t": "Instructor: Prof. Rajesh Sharma  ·  Stage-0 update  1 September 2026", "sz": 14, "c": MUTED},
        ],
    )
    footer(slide, 1)
    set_notes(slide, NOTES[1])


def problem_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "The problem", "sz": 28, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))
    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.1),
        Inches(12.2),
        Inches(0.95),
        [
            {"t": "May 2025 conflict, written in real time on Wikipedia", "sz": 20, "after": 4},
            {"t": "English  ·  Hindi  ·  Urdu", "sz": 15, "c": MUTED},
        ],
    )

    add_rect(slide, Inches(0.5), Inches(2.25), Inches(5.85), Inches(3.15), NAVY, radius=0.08)
    add_text_box(
        slide,
        Inches(0.78),
        Inches(2.48),
        Inches(5.35),
        Inches(2.7),
        [
            {"t": "English = arena", "sz": 22, "b": True, "c": WHITE, "after": 10},
            {"t": "361 editors  (XTools, live)", "sz": 18, "c": WHITE, "after": 4},
            {"t": "3,923 revisions", "sz": 18, "c": WHITE, "after": 4},
            {"t": "6,807 talk revisions", "sz": 18, "c": WHITE},
        ],
    )

    add_rect(slide, Inches(6.95), Inches(2.25), Inches(5.85), Inches(3.15), ICE, radius=0.08)
    add_text_box(
        slide,
        Inches(7.23),
        Inches(2.48),
        Inches(5.35),
        Inches(2.7),
        [
            {"t": "Hindi / Urdu = low-attention", "sz": 22, "b": True, "after": 10},
            {"t": "Hindi conflict: 27 edits", "sz": 18, "after": 4},
            {"t": "Hypothesis: false claims", "sz": 18, "after": 4},
            {"t": "survive longest here", "sz": 18},
        ],
    )

    add_text_box(
        slide,
        Inches(0.5),
        Inches(5.65),
        Inches(12.2),
        Inches(0.7),
        [
            {
                "t": "Ground truth: BOOM  ·  AltNews  ·  DFRAC  ·  PIB      68% of BOOM's May fact-checks were conflict-related",
                "sz": 14,
                "c": MUTED,
            }
        ],
    )
    footer(slide, 2)
    set_notes(slide, NOTES[2])


def rq_card(slide, l, t, w, h, title, body, method, tag=None, tag_color=WINE):
    add_rect(slide, l, t, w, h, ICE, radius=0.08)
    lines = [
        {"t": title, "sz": 13, "b": True, "c": WINE, "after": 4},
        {"t": body, "sz": 15, "after": 4},
        {"t": method, "sz": 12, "c": MUTED, "after": 4},
    ]
    if tag:
        lines.append({"t": tag, "sz": 11, "b": True, "c": tag_color})
    add_text_box(slide, l + Inches(0.18), t + Inches(0.12), w - Inches(0.36), h - Inches(0.22), lines)


def questions_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.28),
        Inches(12),
        Inches(0.5),
        [{"t": "Research questions", "sz": 28, "b": True}],
    )
    add_bar(slide, Inches(0.5), Inches(0.82))

    cw, ch = Inches(5.9), Inches(1.72)
    rq_card(
        slide,
        Inches(0.5),
        Inches(1.12),
        cw,
        ch,
        "RQ1    Arena",
        "Two national camps, or a veteran broker core?",
        "Signed reverts on English, event window only",
        "Modified at pilot gate",
    )
    rq_card(
        slide,
        Inches(6.9),
        Inches(1.12),
        cw,
        ch,
        "RQ2    Survival",
        "How long do fact-checked claims last?",
        "Real claims only · 24h + still-alive",
        "Modified at pilot gate",
    )
    rq_card(
        slide,
        Inches(0.5),
        Inches(3.0),
        cw,
        ch,
        "RQ3    Sourcing",
        "National-media skew per edition?",
        "Current-snapshot citations, not summed history",
        "Modified at pilot gate",
    )
    rq_card(
        slide,
        Inches(6.9),
        Inches(3.0),
        cw,
        ch,
        "RQ4    Dependency",
        "Hindi / Urdu independent, or translated?",
        "Overlap with machine-translated English",
        "Secondary  ·  kept",
        MUTED,
    )

    add_rect(slide, Inches(0.5), Inches(4.88), Inches(12.3), Inches(0.85), ICE, radius=0.08)
    add_text_box(
        slide,
        Inches(0.72),
        Inches(5.0),
        Inches(12.0),
        Inches(0.65),
        [
            {
                "t": "RQ5    Hindi gap     Locked     pageviews vs edits. F14 demographics stay discussion-only.",
                "sz": 15,
                "b": True,
            },
        ],
    )
    add_text_box(
        slide,
        Inches(0.5),
        Inches(5.85),
        Inches(12.2),
        Inches(0.55),
        [
            {"t": "Cannot come up empty.  If few claims enter the text, that is the finding.", "sz": 14, "c": MUTED},
        ],
    )
    footer(slide, 3)
    set_notes(slide, NOTES[3])


def gap_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "Gap and literature", "sz": 28, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))

    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.2),
        Inches(6.5),
        Inches(5.3),
        [
            {"t": "Verified, August 2026", "sz": 18, "b": True, "after": 8},
            {"t": "No Wikipedia study of this event.", "sz": 16, "after": 4},
            {"t": "No fact-check survival study on Wikipedia.", "sz": 16, "after": 4},
            {"t": "Wartime Wikipedia is Europe-focused.", "sz": 16, "after": 18},
            {"t": "Novelty after correction", "sz": 18, "b": True, "after": 8},
            {"t": "This event. Fact-check-anchored survival.", "sz": 16, "after": 4},
            {"t": "Global-South language pair. Arena vs. low-attention.", "sz": 16},
        ],
    )

    add_rect(slide, Inches(7.2), Inches(1.2), Inches(5.6), Inches(3.15), ICE, radius=0.08)
    add_text_box(
        slide,
        Inches(7.42),
        Inches(1.38),
        Inches(5.2),
        Inches(2.85),
        [
            {"t": "Do not overclaim", "sz": 16, "b": True, "c": WINE, "after": 8},
            {"t": "Not the first adversary-pair wartime comparison. Dammak & Lemmerich already did ru / uk / en.", "sz": 14, "after": 10},
            {"t": "Hindi / Urdu have almost no reverts. English is the arena.", "sz": 14},
        ],
    )
    add_text_box(
        slide,
        Inches(7.2),
        Inches(4.55),
        Inches(5.6),
        Inches(1.8),
        [
            {"t": "Closest: Dammak & Lemmerich, 2023", "sz": 14, "c": MUTED, "after": 4},
            {"t": "Nearest method: Shi et al., 2025", "sz": 14, "c": MUTED, "after": 4},
            {"t": "Ten papers = 20% presentation pool", "sz": 14, "c": MUTED},
        ],
    )
    footer(slide, 4)
    set_notes(slide, NOTES[4])


def data_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "Data, already live", "sz": 28, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))

    stats = [
        ("3,923", "revisions, English conflict"),
        ("361", "editors (XTools)"),
        ("38", "langlinks (direct API)"),
        ("449 MB", "raw text, that one article"),
    ]
    for i, (n, lab) in enumerate(stats):
        x = Inches(0.45 + i * 3.2)
        add_text_box(slide, x, Inches(1.2), Inches(3.0), Inches(0.7), [{"t": n, "sz": 28, "b": True}], align=PP_ALIGN.CENTER)
        add_text_box(slide, x, Inches(1.95), Inches(3.0), Inches(0.7), [{"t": lab, "sz": 12, "c": MUTED}], align=PP_ALIGN.CENTER)

    add_rect(slide, Inches(0.5), Inches(2.8), Inches(12.3), Inches(1.35), ICE, radius=0.08)
    add_text_box(
        slide,
        Inches(0.72),
        Inches(2.95),
        Inches(11.9),
        Inches(1.1),
        [
            {"t": "F8 scale, after the pilot cost", "sz": 15, "b": True, "c": WINE, "after": 6},
            {
                "t": "Metadata-wide + full text on a ~60-article event core. Not 300–400 full histories. One article was 449 MB.",
                "sz": 15,
            },
        ],
    )

    add_text_box(
        slide,
        Inches(0.5),
        Inches(4.4),
        Inches(6.0),
        Inches(2.2),
        [
            {"t": "Sources", "sz": 16, "b": True, "after": 8},
            {"t": "MediaWiki APIs  ·  XML dumps", "sz": 15, "after": 4},
            {"t": "BOOM  ·  AltNews  ·  DFRAC  ·  PIB", "sz": 15, "after": 4},
            {"t": "Laptop  ·  no GPU  ·  1.25 s / request", "sz": 13, "c": MUTED},
        ],
    )
    add_text_box(
        slide,
        Inches(7.0),
        Inches(4.4),
        Inches(5.8),
        Inches(2.2),
        [
            {"t": "Hindi conflict, live", "sz": 16, "b": True, "after": 8},
            {"t": "27 edits  ·  18 in the event window", "sz": 15, "after": 4},
            {"t": "Not a standalone revert network.", "sz": 13, "c": MUTED},
        ],
    )
    footer(slide, 5)
    set_notes(slide, NOTES[5])


def method_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "Method", "sz": 28, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))

    boxes = [
        (0.5, 2.35, "Collect"),
        (2.55, 2.35, "Preprocess"),
        (5.15, 1.25, "SNA"),
        (5.15, 2.35, "Citations"),
        (5.15, 3.45, "Survival"),
        (7.75, 2.35, "Write"),
    ]
    bw, bh = Inches(1.85), Inches(0.72)
    for x, y, lab in boxes:
        add_rect(slide, Inches(x), Inches(y), bw, bh, ICE, line=NAVY, radius=0.12)
        add_text_box(
            slide,
            Inches(x),
            Inches(y),
            bw,
            bh,
            [{"t": lab, "sz": 15, "b": True}],
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

    for x in (2.38, 4.43, 7.03):
        add_rect(slide, Inches(x), Inches(2.66), Inches(0.14), Inches(0.06), NAVY)

    add_text_box(
        slide,
        Inches(0.4),
        Inches(4.55),
        Inches(4.1),
        Inches(2.0),
        [
            {"t": "RQ1", "sz": 16, "b": True, "c": WINE, "after": 6},
            {"t": "Event-windowed signed reverts", "sz": 13, "after": 2},
            {"t": "permutation tests", "sz": 13, "after": 2},
            {"t": "not raw modularity", "sz": 13},
        ],
        align=PP_ALIGN.CENTER,
    )
    add_text_box(
        slide,
        Inches(4.6),
        Inches(4.55),
        Inches(4.1),
        Inches(2.0),
        [
            {"t": "RQ2", "sz": 16, "b": True, "c": WINE, "after": 6},
            {"t": "~100 claims or a census", "sz": 13, "after": 2},
            {"t": "every match human-checked", "sz": 13, "after": 2},
            {"t": "24h + still-alive + KM/Cox", "sz": 13},
        ],
        align=PP_ALIGN.CENTER,
    )
    add_text_box(
        slide,
        Inches(8.8),
        Inches(4.55),
        Inches(4.1),
        Inches(2.0),
        [
            {"t": "RQ3", "sz": 16, "b": True, "c": WINE, "after": 6},
            {"t": "Current-snapshot domains", "sz": 13, "after": 2},
            {"t": "national-media skew", "sz": 13, "after": 2},
            {"t": "TWEB reliability scores", "sz": 13},
        ],
        align=PP_ALIGN.CENTER,
    )
    footer(slide, 6)
    set_notes(slide, NOTES[6])


def week_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "Feasible in 13 weeks", "sz": 28, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))

    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.15),
        Inches(6.4),
        Inches(4.5),
        [
            {"t": "Where we are", "sz": 18, "b": True, "after": 10},
            {"t": "•   Weeks 1–2  Stage-0 pilot   DONE", "sz": 16, "after": 6},
            {"t": "•   Entering Week 3", "sz": 16, "after": 6},
            {"t": "•   W9 midpoint: English nets + survival", "sz": 16, "after": 18},
            {"t": "Drop first, if needed", "sz": 18, "b": True, "after": 10},
            {"t": "talk  →  Urdu  →  H3b  →  Hindi dependency", "sz": 16},
        ],
    )
    add_text_box(
        slide,
        Inches(7.1),
        Inches(1.15),
        Inches(5.7),
        Inches(4.5),
        [
            {"t": "Ethics", "sz": 18, "b": True, "after": 10},
            {"t": "•   Pseudonymize at ingestion", "sz": 16, "after": 6},
            {"t": "•   Never name accounts", "sz": 16, "after": 6},
            {"t": "•   Camps at cluster level only", "sz": 16, "after": 6},
            {"t": "•   Instructor review before presenting", "sz": 16},
        ],
    )
    add_text_box(
        slide,
        Inches(0.5),
        Inches(5.7),
        Inches(12.2),
        Inches(0.85),
        [
            {
                "t": "Vetted against alternative designs before committing. Backup: Does the Annotator Change the Map?",
                "sz": 13,
                "c": MUTED,
            }
        ],
    )
    footer(slide, 7)
    set_notes(slide, NOTES[7])


def pilot_ran_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "Pilot: what we ran", "sz": 28, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))

    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.1),
        Inches(7.4),
        Inches(5.5),
        [
            {"t": "5 articles  ×  3 editions", "sz": 18, "b": True, "after": 4},
            {"t": "13 pages  (PL-15 has no hi/ur langlink)", "sz": 15, "after": 14},
            {"t": "18 tests passing", "sz": 18, "b": True, "after": 14},
            {"t": "Pipeline, end to end", "sz": 18, "b": True, "after": 8},
            {"t": "•   Reverts: 1,444 SHA1-detected", "sz": 15, "after": 4},
            {"t": "•   Citations: 266 domains on the en conflict article", "sz": 15, "after": 4},
            {"t": "•   Pageviews table for all 13 pages", "sz": 15, "after": 4},
            {"t": "•   Claim matcher, second-precision timestamps", "sz": 15, "after": 10},
            {"t": "Histogram: pooled English revert degrees. Not the event-window arena.", "sz": 12, "c": MUTED},
        ],
    )
    if FIG_DEGREE.exists():
        slide.shapes.add_picture(str(FIG_DEGREE), Inches(8.05), Inches(1.2), Inches(4.7), Inches(5.3))
    footer(slide, 8)
    set_notes(slide, NOTES[8])


def observations_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.22),
        Inches(12),
        Inches(0.45),
        [{"t": "Early observations — all provisional", "sz": 26, "b": True}],
    )
    add_bar(slide, Inches(0.5), Inches(0.72))
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.88),
        Inches(12.2),
        Inches(0.35),
        [{"t": "Pilot sample, not a finding.", "sz": 13, "b": True, "c": WINE}],
    )

    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.25),
        Inches(12.3),
        Inches(3.6),
        [
            {"t": "RQ5  pageviews vs event-window edits  (22 Apr–30 Jun 2025)", "sz": 14, "b": True, "after": 8},
            {"t": "en conflict     1.08M views     3,340 event edits     peak 692 on 7 May", "sz": 15, "after": 5},
            {"t": "hi conflict     7.2K views      18 event edits", "sz": 15, "after": 5},
            {"t": "ur conflict                     281 event edits", "sz": 15, "after": 5},
            {"t": "Hindi Indus Waters Treaty: read a lot, barely edited  (143,053 views / 11 event edits)", "sz": 15, "after": 14},
            {"t": "Fact-check scope     8 of 12 visual     filter-at-the-door is live", "sz": 15, "after": 8},
        ],
    )
    add_rect(slide, Inches(0.5), Inches(5.15), Inches(12.3), Inches(1.35), ICE, radius=0.08)
    add_text_box(
        slide,
        Inches(0.72),
        Inches(5.28),
        Inches(11.9),
        Inches(1.15),
        [
            {"t": "Flagged, under verification — not results", "sz": 13, "b": True, "c": WINE, "after": 6},
            {"t": "Urdu IN>PK citation counts. Keyword survival times. Neither is a finding.", "sz": 14},
        ],
    )
    footer(slide, 9)
    set_notes(slide, NOTES[9])


def feedback_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.28),
        Inches(12),
        Inches(0.5),
        [{"t": "Feedback implemented (F1–F14)", "sz": 26, "b": True}],
    )
    add_bar(slide, Inches(0.5), Inches(0.82))

    rows = [
        ("F1", "10 real fact-checked claims coded from BOOM/AltNews, valence-labeled (7 pro-India / 3 pro-Pakistan). Catalogue scoped 7 keep / 6 drop."),
        ("F2 / F3", "24h checkpoint and still-alive fields built, second precision. Which 24h reading you meant is still open."),
        ("F4", "Controversial-findings protocol active from the first result. Flagged items are not presented as findings."),
        ("F6 / F14", "Public data only. Demographics stay discussion-only. Never tested."),
        ("F8 / F9 / F12", "Stage-0 micro-analysis ran. Cost forced metadata-wide + ~60 full-text, not 300–400 histories."),
        ("F10", "Every listed §5 resource re-verified live. 12/12 pass. Langlinks = 38."),
    ]
    y = 1.12
    for code, line in rows:
        add_text_box(slide, Inches(0.5), Inches(y), Inches(1.7), Inches(0.7), [{"t": code, "sz": 14, "b": True, "c": WINE}])
        add_text_box(slide, Inches(2.2), Inches(y), Inches(10.5), Inches(0.85), [{"t": line, "sz": 14}])
        y += 0.88
    footer(slide, 10)
    set_notes(slide, NOTES[10])


def decisions_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.28),
        Inches(12),
        Inches(0.5),
        [{"t": "Decisions I need from you", "sz": 26, "b": True}],
    )
    add_bar(slide, Inches(0.5), Inches(0.82))
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.95),
        Inches(12),
        Inches(0.35),
        [{"t": "Defaults in use. All PROVISIONAL until you answer.", "sz": 13, "c": MUTED}],
    )

    items = [
        ("F3", "Which 24h reading: first-24h survival, daily intensity, or half-life? I implemented the first two."),
        ("F7", "5–6 flagship incidents as case studies — confirmed?"),
        ("F8", "Accept reduced scale? One article was 449 MB. Metadata-wide + ~60 full-text."),
        ("F9", "Is this Stage-0 run the micro-analysis you asked for?"),
        ("F14", "Demographics stay discussion-only. Age and city are not in public Wikipedia data."),
        ("F1", "If fewer than 100 text-encodable claims exist, is a full census + filter-at-the-door acceptable?"),
    ]
    y = 1.4
    for code, line in items:
        add_text_box(slide, Inches(0.5), Inches(y), Inches(1.3), Inches(0.7), [{"t": code, "sz": 16, "b": True, "c": WINE}])
        add_text_box(slide, Inches(1.9), Inches(y), Inches(10.8), Inches(0.75), [{"t": line, "sz": 15}])
        y += 0.85
    footer(slide, 11)
    set_notes(slide, NOTES[11])


def main():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    title_slide(prs)
    problem_slide(prs)
    questions_slide(prs)
    gap_slide(prs)
    data_slide(prs)
    method_slide(prs)
    week_slide(prs)
    pilot_ran_slide(prs)
    observations_slide(prs)
    feedback_slide(prs)
    decisions_slide(prs)
    prs.save(str(OUT))
    print(OUT)


if __name__ == "__main__":
    main()
