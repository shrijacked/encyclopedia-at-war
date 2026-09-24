"""Build the professor-facing deck with speaker notes.

Visual source: research_proposal_slides.tex
Content sources (nothing invented): PILOT-REPORT.md, PROF-UPDATE-2026-09-01.md,
PROGRESS.md (incl. Week-2 gate maintainer review), data/derived/pilot/pilot_claims.json,
data/derived/pilot/claim_catalogue_scope.json, data/derived/pilot/pilot_pageview_edit.csv,
figures/pilot/pilot_en_degree_hist.png.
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
TOTAL = 21
ROOT = Path(__file__).resolve().parent.parent
FIG_RQ5 = ROOT / "figures" / "real" / "rq5_views_vs_edits.png"
FIG_RQ3 = ROOT / "figures" / "real" / "rq3_label_coverage.png"
FIG_DEGREE = ROOT / "figures" / "week5" / "event_window_en_degree_hist.png"
FIG_SURV = ROOT / "figures" / "projections" / "rq2_survival_projection.png"
FIG_NET = ROOT / "figures" / "projections" / "rq1_network_projection.png"
FIG_SKEW = ROOT / "figures" / "projections" / "rq3_skew_projection.png"
OUT = ROOT / "proposal" / "research_proposal_slides.pptx"

NOTES = {
    1: (
        "Good morning, Professor. I'll start the same way I did last time, because the hook is still the project. "
        "Last May, when everyone was searching Operation Sindoor, you type it into Wikipedia and there is no page. "
        "It dumps you onto an article called 2025 India–Pakistan conflict. That article was being written, and fought over, while the war was still on.\n\n"
        "I'm not studying the operation. I'm studying how three Wikipedias wrote it, in English, Hindi, and Urdu, on the same days. "
        "Picture three newsrooms. The English one is packed. The Hindi and Urdu ones are almost empty. "
        "I want to know where the fight happens, which newspapers get cited, and how long a lie that fact-checkers already killed still sits inside the article.\n\n"
        "Last time this deck was the pilot, and you said it was too short and too thin on explanation. "
        "Today I'm further along. Weeks 1 through 4 of the plan have their gates met. "
        "I will not call any of that a finding. The slides stay short on purpose. The explanation is in what I'm saying now."
    ),
    2: (
        "Quick reminder of the event, then the contrast that makes the project possible. "
        "Pahalgam, then Operation Sindoor, then the ceasefire. Alongside that, a storm of recycled video and fake claims, and somebody still had to write the encyclopedia page in real time.\n\n"
        "The English conflict article is the packed room. Live check: 361 editors, 3,923 revisions, and 6,807 posts on the talk page of that one article. "
        "The Hindi conflict article has 27 edits in its whole history. Twenty-seven.\n\n"
        "My hunch is still a hunch. A false claim should last longest where almost nobody is editing. "
        "What makes it measurable is that BOOM, AltNews, DFRAC, and PIB published debunks. "
        "BOOM's May report said 68 percent of their fact-checks that month were about this conflict. "
        "I still do not have a survival curve. I'm not going to pretend the hunch is a result."
    ),
    3: (
        "Five questions. I'll say what each one is asking, and what I changed after the pilot, because you asked me not to scale the wrong thing.\n\n"
        "RQ1 is English only. When the war hit, did editors split into an India camp and a Pakistan camp, or did experienced editors sit in the middle? "
        "The pilot taught me I cannot mix in Dassault Rafale's twenty years of edits. The network has to be the conflict weeks only, 22 April to 30 June 2025, and only the conflict article and the Pahalgam article.\n\n"
        "RQ2 is survival. Take a sentence a fact-checker has already called false. How long does it last inside the article? Does it die in the first 24 hours, or is it still there when I download the page? "
        "I mean the actual claim, not a keyword from a headline.\n\n"
        "RQ3 is sources. Whose newspapers does each language edition cite? I count what is on one revision, not the same website added up across every old version. "
        "RQ4, whether Hindi is basically a translation of English, stays secondary. "
        "RQ5 is the Hindi gap: lots of readers, almost no editors. I am not testing age or city. That data is not in public Wikipedia, and you agreed it stays a discussion point only.\n\n"
        "If most false claims never enter the article at all, that is still an answer. It means the encyclopedia filtered them at the door."
    ),
    4: (
        "On the literature, I want to be careful, because last time I almost overclaimed novelty.\n\n"
        "Nobody has published on Wikipedia's editors for this particular war. There are military papers and papers on TV misinformation. "
        "Nobody has timed how long a fact-checked war claim survives on Wikipedia.\n\n"
        "The closest event paper is Dammak and Lemmerich, on Russian, Ukrainian, and English Wikipedia during the Russia–Ukraine war. "
        "So I will not say I am the first person to compare enemy-language Wikipedias in a war. That is already done.\n\n"
        "The closest method paper is Shi and colleagues, on how long citations to retracted papers stay on English Wikipedia. Same survival math, different subject, English only.\n\n"
        "What is actually new here is this event, fact-checks as the clock, Hindi and Urdu, and the packed-desk versus empty-desk contrast."
    ),
    5: (
        "These six points are no longer questions. You agreed to them when we talked. I'm using them, and I'm not reopening them today.\n\n"
        "First, 24 hours. The primary question is whether a claim is removed within 24 hours of being inserted. "
        "Daily edit intensity is the attention measure I put next to that, not a third study. Half-life, if I report one, comes out of the survival curve. It is not a separate project.\n\n"
        "Second, case studies. Six, if I can trace each one from insertion to whatever happens to it, in all three languages. If the sixth one is only a video and never becomes a sentence, I stop at five.\n\n"
        "Third, scale. One English article was 449 megabytes. I am not downloading 300 to 400 full histories. "
        "Metadata on the wide set, full text on about 60 event articles. That is what I have now done. I'll show you the exact numbers on the next slides.\n\n"
        "Fourth, the Stage-0 pilot is the micro-analysis you asked for. It is done. "
        "Fifth, age and city stay in the discussion. I will not estimate them from Wikipedia. "
        "Sixth, the claim list. I aimed at about 100 text claims. If the real list had been smaller, I would have kept every text claim and not padded it with videos. "
        "It came out larger than 100. I'll show you that count, and I have not signed the list myself yet."
    ),
    6: (
        "This is the corpus, and it is the thing that closes week 3.\n\n"
        "I froze the full-text set with a rule, not by picking favorite pages. "
        "Start from the English article 2025 India–Pakistan conflict. Keep a page only if that article links to it and the page links back. Then add the conflict article itself. "
        "That is 62 English titles. All 62 now have revision text on disk.\n\n"
        "The long pages did not get every historical sentence. If a page has more than 2,500 revisions, I store the full count and the text only from 1 April 2025. "
        "Narendra Modi is the extreme: 12,555 revisions in total, 386 stored from April. "
        "The conflict article itself was already the 449-megabyte download from the pilot.\n\n"
        "The wide set is different. 858 English pages link to the conflict article. I saved title, length, and last revision id for those. I did not download their full text. That would have been the 300-to-400 problem again.\n\n"
        "Of the 62, 32 have a Hindi language link and 43 have an Urdu one. The others simply do not exist in that language. "
        "Each file also has the talk-page count and the rename log. Seventeen pages were renamed at some point. The history stayed on the current title, which is how Wikipedia works, so I did not have to glue a second download on, except I should mention the Pakistan Super League page: in August 2024 it was sent to draft space, and the mainspace history starts later."
    ),
    7: (
        "Week 4's first job was the claim list. Here is the count, and here is what it is not.\n\n"
        "I searched AltNews, BOOM, and the DFRAC Operation Sindoor tag for pages published from 22 April to 30 June 2025. "
        "91 fact-check pages fall in that window. From those pages I copied 113 sentences. "
        "35 are the line BOOM itself labels as the claim. 75 are AltNews paragraphs that say what was claimed. 3 are DFRAC.\n\n"
        "That is over 100, so I did not need the fallback, and I did not stuff the list with extra videos to hit a number. "
        "A May 2025 PIB fact-check PDF did download, but there was no text in it for me to copy, so PIB sentences are not in the 113.\n\n"
        "Please don't hear 113 as 113 clean false claims I have personally signed. "
        "Some AltNews lines are the fact-checker describing the scene, and they happen to contain the word claimed. "
        "I have not set user_verified. That flag stays false until I have read the list as the catalogue we will actually match.\n\n"
        "What I can say today is that the door is no longer a sample of 13 URLs. The page census is 91, and the copied sentences are 113."
    ),
    8: (
        "Matching is where I almost fooled myself, so I want to walk you through it slowly.\n\n"
        "The tool looks for the claim's words in the article history. A hit is not a survival time. "
        "Every hit is still unverified. If the words sit next to discredited or false reports, I label the frame mentioned as false. "
        "If there is no denial word nearby, the label is stated as fact. That second label only means no denial cue. It does not mean I read the sentence and decided the encyclopedia is asserting the lie.\n\n"
        "On the original 10 coded claims, the fixed matcher found 12 insertion hits. Several of those are the article denying the claim, or a URL that happens to contain the words, not the false sentence being added as fact.\n\n"
        "I then matched 10 newer claims on the same 13 pilot pages. Nine hits. Five of the ten claims never appear. "
        "Two of the nine hits are false alarms I want to say out loud. "
        "One is the word nasr matching the Navy's acronym NASR, Naval Air Staff Requirements, on the Rafale page. That is not the missile video. "
        "The other is the name Ishaq Dar. The real claim was a fake Telegraph line about the Pakistan Air Force. The matcher fired on his name alone.\n\n"
        "So the matcher runs, and it is strict enough that coup does not match inside the word couple. It is not yet a result about how long lies survive."
    ),
    9: (
        "Week 4's second job was the revert check. I took the 100 earliest edits, in the event window, on the English conflict article and the Pahalgam article, whose text hash matches an older version of the same article.\n\n"
        "Then I did the check that actually matters. I compared the stored article text of that edit with the earlier revision that has the same hash. "
        "All 100 match. The words on the page were put back to an older wording. This is not just the hash field agreeing with itself.\n\n"
        "The edit summary is a different question. 72 of the 100 read as a content revert. That includes the word Reverting, which my first detector missed because it only knew the word revert, not reverting. "
        "It also includes summaries that say restored revision.\n\n"
        "The other 28 put the old text back without a revert summary. Some are blank. One is a page protection. One is a rename of the Pahalgam article from attack to massacre, which does not change the prose, so the hash matches, but a person would not call it undoing a claim.\n\n"
        "Usernames are stripped out of the file I saved. I will not say account names in this room. "
        "This is the detector agreement. It is not yet the network of who fought whom."
    ),
    10: (
        "Citations are the place I can show you a mistake and the correction, which is more useful than a big number.\n\n"
        "My first table counted a website once for every revision it appeared in. "
        "The English conflict article has about 3,900 revisions, so a site that sits in the article the whole time got counted about 3,900 times. "
        "That made Pakistani outlets look like tens of thousands of citations. That number is not usable.\n\n"
        "The correction is one revision per page, the last revision on or before 30 June 2025, and each domain once. "
        "On the English conflict article that snapshot has 165 domains. "
        "9 are labeled Indian, 7 Pakistani, 7 international, and 142 are unlabeled, because my label list is still a short hand list. Unknown does not mean a third country. It means I have not labeled that site.\n\n"
        "So I am not claiming Hindi avoids Pakistani media, or that Urdu cites India more than Pakistan. "
        "The snapshot is only on the 13 pages from the pilot, not yet on all 62. "
        "The point of the slide is the method. Count the page once."
    ),
    11: (
        "These are the attention numbers, and I need the caveat before the numbers.\n\n"
        "They are from the pilot pages, for 22 April to 30 June 2025. They are not a finding about the whole war, and they are not a survival result.\n\n"
        "English conflict article: about 1.08 million views, 3,340 edits in the window, and on 7 May alone, 692 edits. That is the packed newsroom, on the day of the heaviest editing.\n\n"
        "Hindi conflict article: about 7,200 views and 18 edits in the window. "
        "Urdu conflict article: 281 edits in the window, so more editing than Hindi. "
        "The Hindi Indus Waters Treaty article was read about 143,000 times and edited 11 times in the window. People are reading Hindi Wikipedia. They are not writing it.\n\n"
        "That is RQ5's shape, on a small set. Scaling it means adding the other Hindi and Urdu pages, not changing the question."
    ),
    12: (
        "Three things I will not say are results, even if a table in my folder looks like one.\n\n"
        "First, survival. I have timestamps on keyword hits. I did not fit a Kaplan–Meier curve. "
        "A hit can be the article denying the claim, or a URL that contains the words. Until I have signed the matches, there is no survival time.\n\n"
        "Second, camps. I rebuilt an English revert graph for the event window only, conflict article plus Pahalgam. "
        "It has 500 editors and 139 revert edges. I have not labeled India and Pakistan on those editors. The graph is a description of the data, not RQ1.\n\n"
        "Third, the old citation totals, and any sentence that says Urdu cites India more than Pakistan. "
        "The unlabeled pile is bigger than both labeled piles. I won't headline a national skew off that.\n\n"
        "If I slip into any of those three while I'm talking, I'd rather you stop me."
    ),
    13: (
        "Where the semester actually is.\n\n"
        "Weeks 1 and 2 were the pilot. Done. "
        "Week 3 was the corpus. The 62 articles are downloaded, and the 858-page pool has metadata only. That gate is met. "
        "Week 4 was the claim count and the revert check. The count is 113 copied sentences from 91 pages, and the 100 reverts match the earlier text. That gate is met. I have not started week 5.\n\n"
        "Week 5 is the English revert network, properly, on the event window, with the figures. "
        "Week 9 is still the midpoint, where survival would make this a complete project. I am not fitting that curve early.\n\n"
        "If I run out of time later, the cut order is still talk-page labels, then Urdu, then revert speed, then the Hindi-translation question. "
        "I do not cut the claim list, the 24-hour check, the case studies, or the Hindi gap.\n\n"
        "Ethics stays the same. Editors are pseudonyms. I won't name accounts. Camps, when I get there, are groups. "
        "Anything politically sharp comes to you before I put it on a slide as a result."
    ),
    14: (
        "What I do next, and what I am not asking you to re-decide.\n\n"
        "The six decisions from our conversation stay as they are. I'm not putting them back on the table.\n\n"
        "Next is week 5. English revert network on the event window. Conflict article and Pahalgam article. No Rafale history from 2005. No camp labels until the graph is real and I've checked it.\n\n"
        "In parallel I still owe the claim list a personal sign-off. user_verified is false. "
        "I also still owe a slower read of the 100 revert diffs beyond the hash check, if you want that called hand-checked in the strict sense. "
        "What I did today is compare the full stored text, which is stronger than trusting the hash field alone, and read the summaries.\n\n"
        "I will not present a survival curve until those matches are ones I am willing to sign."
    ),
    15: (
        "I'll stop there.\n\n"
        "The short version, if you remember one minute of this. "
        "The packed English article and the quiet Hindi article are real, and I can already show you the attention gap on the pilot pages. "
        "The fact-check list is no longer a sample. The article set is downloaded at the scale you agreed to. "
        "The revert detector puts the old text back, and I checked that on 100 edits. "
        "I do not yet know how long a debunked claim survives, and I am not going to invent that number.\n\n"
        "Week 5 is the network. Thank you. I'm happy to take questions on any slide, especially the claim list and the two false matcher hits, because those are the places I most want a second pair of eyes."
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
            {"t": "How long does a fact-checked lie survive on Wikipedia", "sz": 20, "c": NAVY, "after": 2},
            {"t": "while English, Hindi, and Urdu editors write the same war?", "sz": 20, "c": NAVY, "after": 10},
            {
                "t": "May 2025: Pahalgam, Operation Sindoor, then the ceasefire.",
                "sz": 16,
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
            {"t": "Instructor: Prof. Rajesh Sharma  ·  Progress  ·  22 September 2026", "sz": 14, "c": MUTED},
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
            {"t": "The same war was written, at the same time, in English, Hindi, and Urdu.", "sz": 18, "after": 4},
            {"t": "English is where editors argue. Hindi and Urdu are where almost nobody edits.", "sz": 16, "c": MUTED},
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
            {"t": "English is the crowded article", "sz": 20, "b": True, "c": WHITE, "after": 10},
            {"t": "361 editors wrote the English conflict article.", "sz": 16, "c": WHITE, "after": 4},
            {"t": "They saved 3,923 versions of that page.", "sz": 16, "c": WHITE, "after": 4},
            {"t": "The talk page has 6,807 posts.", "sz": 16, "c": WHITE},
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
            {"t": "Hindi is almost empty", "sz": 20, "b": True, "after": 10},
            {"t": "The Hindi conflict article has 27 edits in its whole history.", "sz": 16, "after": 8},
            {"t": "The hunch: a false claim lasts longest where nobody is watching.", "sz": 16},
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
                "t": "BOOM, AltNews, DFRAC, and PIB already published the debunks. 68% of BOOM’s May 2025 fact-checks were about this conflict.",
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

    cw, ch = Inches(5.9), Inches(1.85)
    rq_card(
        slide,
        Inches(0.5),
        Inches(1.12),
        cw,
        ch,
        "RQ1    Who fights",
        "Do English editors split into an India camp and a Pakistan camp?",
        "Only 22 Apr–30 Jun 2025. Not years of old Rafale edits.",
        "Changed after the pilot",
    )
    rq_card(
        slide,
        Inches(6.9),
        Inches(1.12),
        cw,
        ch,
        "RQ2    How long a lie lasts",
        "After a fact-checker calls it false, how long does that sentence stay?",
        "From the edit that adds it. First 24 hours, and whether it is still there.",
        "Changed after the pilot",
    )
    rq_card(
        slide,
        Inches(0.5),
        Inches(3.0),
        cw,
        ch,
        "RQ3    Whose newspaper",
        "Does each language edition cite its own country’s press?",
        "Count each website once, on one version of the page.",
        "Changed after the pilot",
    )
    rq_card(
        slide,
        Inches(6.9),
        Inches(3.0),
        cw,
        ch,
        "RQ4    Copied or written",
        "Is the Hindi article mostly a translation of the English one?",
        "Secondary. Compare the texts. Not the main result.",
        "Kept, but not the main result",
        MUTED,
    )

    add_rect(slide, Inches(0.5), Inches(5.05), Inches(12.3), Inches(0.7), ICE, radius=0.08)
    add_text_box(
        slide,
        Inches(0.72),
        Inches(5.15),
        Inches(12.0),
        Inches(0.65),
        [
            {
                "t": "RQ5    Hindi has readers and almost no editors. Pageviews versus edits. Age and city are not in the data, so they stay a discussion point.",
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
            {"t": "If a debunked claim never enters the article, that is still an answer: Wikipedia filtered it out.", "sz": 14, "c": MUTED},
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
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "Where the semester is", "sz": 28, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))

    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.15),
        Inches(6.4),
        Inches(4.5),
        [
            {"t": "Week by week", "sz": 18, "b": True, "after": 8},
            {"t": "Weeks 1–2: the pilot is done. I tested the pipeline on 13 pages.", "sz": 15, "after": 6},
            {"t": "Week 3 is done: the 62 core articles are downloaded.", "sz": 15, "after": 6},
            {"t": "Week 4 is done: the fact-check list and the 100-revert check.", "sz": 15, "after": 6},
            {"t": "Week 5 has not started. It is the English revert network.", "sz": 15, "after": 12},
            {"t": "If time runs out, I drop these, in this order:", "sz": 16, "b": True, "after": 6},
            {"t": "talk-page analysis, then Urdu, then the second citation test, then whether Hindi depends on English.", "sz": 15},
        ],
    )
    add_text_box(
        slide,
        Inches(7.1),
        Inches(1.15),
        Inches(5.7),
        Inches(4.5),
        [
            {"t": "How I handle editors", "sz": 18, "b": True, "after": 8},
            {"t": "Usernames become Editor_001 as soon as the data is saved.", "sz": 15, "after": 6},
            {"t": "A real account name never appears on a slide.", "sz": 15, "after": 6},
            {"t": "If I talk about a camp, I talk about the group, not a person.", "sz": 15, "after": 6},
            {"t": "A controversial result is shown to you before it is called a finding.", "sz": 15},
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
                "t": "I compared this design with other projects before locking it. The backup project is: Does the Annotator Change the Map?",
                "sz": 13,
                "c": MUTED,
            }
        ],
    )
    footer(slide, 19)
    set_notes(slide, NOTES[13])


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
            {"t": "Pilot pages only. Not the 62-article set.", "sz": 15, "after": 8},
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
    footer(slide, 11)
    set_notes(slide, NOTES[11])


def feedback_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.28),
        Inches(12),
        Inches(0.5),
        [{"t": "Not a result", "sz": 28, "b": True}],
    )
    add_bar(slide, Inches(0.5), Inches(0.82))

    rows = [
        "There is no survival curve. The keyword matches are still unverified, so I will not say how long a claim lasted.",
        "I have a graph of who reverted whom during the conflict. I have not labeled any editor as India or Pakistan.",
        "Do not use the old totals that counted a website on every past version. On the corrected count, 142 of 165 websites still have no country.",
    ]
    y = 1.25
    for line in rows:
        add_rect(slide, Inches(0.5), Inches(y), Inches(12.3), Inches(1.45), ICE, radius=0.08)
        add_text_box(slide, Inches(0.75), Inches(y + 0.25), Inches(11.8), Inches(1.05), [{"t": line, "sz": 18}])
        y += 1.7
    footer(slide, 18)
    set_notes(slide, NOTES[12])


def decisions_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.28),
        Inches(12),
        Inches(0.5),
        [{"t": "Rules for the rest of the semester", "sz": 28, "b": True}],
    )
    add_bar(slide, Inches(0.5), Inches(0.82))
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.95),
        Inches(12),
        Inches(0.35),
        [{"t": "We agreed these in person. This presentation does not reopen them.", "sz": 15, "c": MUTED}],
    )

    items = [
        "The main test is whether a false claim is still in the article one day after it was added. Daily edit counts measure how much attention the page is getting.",
        "I will follow a claim through six articles. If the sixth one exists only as a video, I stop at five.",
        "I download the full text of about 60 core articles. The wider set keeps only the title and the date, not 300 full histories.",
        "The September pilot tested the method on 13 pages. I am keeping it. Those numbers are not a result.",
        "Public Wikipedia data does not include an editor’s age or city. I can only study what they actually edit.",
        "If I cannot write 100 claims as text, I report the real list. I do not add videos just to reach 100.",
    ]
    y = 1.4
    for line in items:
        add_text_box(slide, Inches(0.5), Inches(y), Inches(12.2), Inches(0.78), [{"t": line, "sz": 16}])
        y += 0.88
    footer(slide, 5)
    set_notes(slide, NOTES[5])


def _big_pair(slide, left_title, left_lines, right_title, right_lines):
    add_rect(slide, Inches(0.5), Inches(1.35), Inches(6.0), Inches(4.6), NAVY, radius=0.08)
    add_text_box(
        slide,
        Inches(0.78),
        Inches(1.6),
        Inches(5.45),
        Inches(4.1),
        [{"t": left_title, "sz": 18, "b": True, "c": WHITE, "after": 12}] + left_lines,
    )
    add_rect(slide, Inches(6.8), Inches(1.35), Inches(6.0), Inches(4.6), ICE, radius=0.08)
    add_text_box(
        slide,
        Inches(7.08),
        Inches(1.6),
        Inches(5.45),
        Inches(4.1),
        [{"t": right_title, "sz": 18, "b": True, "after": 12}] + right_lines,
    )


def corpus_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "Which Wikipedia articles I downloaded", "sz": 26, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))
    _big_pair(
        slide,
        "62 articles, with the full text",
        [
            {"t": "English pages that link to the conflict article, and that the conflict article links back to.", "sz": 16, "c": WHITE, "after": 10},
            {"t": "Very long pages keep the text from 1 April 2025 on, not the entire history.", "sz": 15, "c": WHITE, "after": 10},
            {"t": "Example: Narendra Modi’s page has 12,555 revisions. I stored 386 of them.", "sz": 15, "c": WHITE},
        ],
        "858 pages, title only",
        [
            {"t": "Every English page that links to the conflict article.", "sz": 16, "after": 10},
            {"t": "I stored the title, the length, and the latest revision. Not the article text.", "sz": 15, "after": 10},
            {"t": "Of the 62 core articles, 32 have a Hindi version and 43 have an Urdu version.", "sz": 15},
        ],
    )
    footer(slide, 11)
    set_notes(slide, NOTES[6])


def catalogue_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "The fact-checks I collected", "sz": 28, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))
    _big_pair(
        slide,
        "91 fact-check pages",
        [
            {"t": "Published between 22 April and 30 June 2025.", "sz": 16, "c": WHITE, "after": 10},
            {"t": "Taken from AltNews, BOOM, and DFRAC.", "sz": 15, "c": WHITE, "after": 10},
            {"t": "The government PIB file is a scanned PDF. I could not extract the words.", "sz": 15, "c": WHITE},
        ],
        "113 quoted sentences",
        [
            {"t": "A sentence from each page that says what someone claimed.", "sz": 16, "after": 10},
            {"t": "35 are BOOM’s own claim lines. 75 are AltNews paragraphs. 3 are DFRAC.", "sz": 15, "after": 10},
            {"t": "I have not yet checked that every sentence is one clean false claim.", "sz": 15, "c": WINE},
        ],
    )
    footer(slide, 12)
    set_notes(slide, NOTES[7])


def match_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "A keyword match is not a survival time", "sz": 26, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))
    _big_pair(
        slide,
        "The first 10 claims",
        [
            {"t": "The matcher found the words in 12 places in the articles.", "sz": 16, "c": WHITE, "after": 10},
            {"t": "I have not read those 12 by hand.", "sz": 15, "c": WHITE, "after": 8},
            {"t": "Some of them are the article denying the claim, or only a web address.", "sz": 15, "c": WHITE},
        ],
        "The next 10 claims",
        [
            {"t": "Nine places matched. Five of these claims never appear at all.", "sz": 16, "after": 10},
            {"t": "One hit is the Navy acronym NASR, not the missile people were talking about.", "sz": 15, "after": 8},
            {"t": "Four hits are only the name Ishaq Dar, not the slogan attached to him.", "sz": 15},
        ],
    )
    footer(slide, 13)
    set_notes(slide, NOTES[8])


def revert_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "Did those 100 edits really undo a change?", "sz": 26, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))
    _big_pair(
        slide,
        "All 100 put the old text back",
        [
            {"t": "I compared the saved article text with an earlier version of the same page.", "sz": 16, "c": WHITE, "after": 10},
            {"t": "Every one of the 100 really restored that older text.", "sz": 15, "c": WHITE, "after": 8},
            {"t": "English conflict article and Pahalgam, 22 April to 30 June 2025.", "sz": 15, "c": WHITE},
        ],
        "72 of the 100 say “revert”",
        [
            {"t": "The edit note also says the person was undoing a change.", "sz": 16, "after": 10},
            {"t": "The other 28 restored old text without using the word revert.", "sz": 15, "after": 8},
            {"t": "That second group includes a page protection and a rename.", "sz": 15},
        ],
    )
    footer(slide, 14)
    set_notes(slide, NOTES[9])


def cite_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "Each website is counted once", "sz": 28, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))
    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.1),
        Inches(12.2),
        Inches(0.45),
        [{"t": "English conflict article, one version, the page as it stood on 30 June 2025.", "sz": 16, "c": MUTED}],
    )
    nums = [
        ("165", "websites, each counted once"),
        ("9", "labeled as Indian outlets"),
        ("7", "labeled as Pakistani outlets"),
        ("7", "labeled as international"),
        ("142", "still have no country label"),
    ]
    x = 0.5
    for num, label in nums:
        add_rect(slide, Inches(x), Inches(2.0), Inches(2.35), Inches(2.5), ICE, radius=0.08)
        add_text_box(
            slide,
            Inches(x + 0.15),
            Inches(2.25),
            Inches(2.05),
            Inches(2.05),
            [
                {"t": num, "sz": 32, "b": True, "c": NAVY, "after": 6},
                {"t": label, "sz": 12, "c": MUTED},
            ],
        )
        x += 2.5
    add_text_box(
        slide,
        Inches(0.5),
        Inches(5.0),
        Inches(12.2),
        Inches(1.2),
        [
            {
                "t": "An older table counted the same website again on every past version of the page. Those huge totals are wrong. Use these.",
                "sz": 16,
            }
        ],
    )
    footer(slide, 15)
    set_notes(slide, NOTES[10])


def next_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.5), Inches(0.28), Inches(12), Inches(0.5), [{"t": "What comes next", "sz": 28, "b": True}])
    add_bar(slide, Inches(0.5), Inches(0.82))
    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.4),
        Inches(12.2),
        Inches(4.5),
        [
            {"t": "Week 5 has not started.", "sz": 20, "b": True, "c": WINE, "after": 10},
            {"t": "Build the English revert network.", "sz": 26, "b": True, "after": 10},
            {"t": "Only the conflict article and the Pahalgam article, and only 22 April to 30 June 2025.", "sz": 18, "after": 12},
            {"t": "I will not label editors as India or Pakistan yet.", "sz": 18, "after": 8},
            {"t": "I will not draw a survival curve until I have read the matches myself.", "sz": 18},
        ],
    )
    footer(slide, 20)
    set_notes(slide, NOTES[14])


def close_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bar(slide, Inches(0.7), Inches(2.3), Inches(0.72), Pt(3.6))
    add_text_box(
        slide,
        Inches(0.7),
        Inches(2.15),
        Inches(11.8),
        Inches(3.2),
        [
            {"t": "Nobody has measured how long a debunked claim survives on these three Wikipedias.", "sz": 26, "b": True, "after": 12},
            {"t": "I do not have that survival time yet.", "sz": 26, "b": True, "c": WINE},
        ],
    )
    footer(slide, 21)
    set_notes(slide, NOTES[15])


def rq_map_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(
        slide,
        Inches(0.45),
        Inches(0.22),
        Inches(12.2),
        Inches(0.42),
        [{"t": "Each question has one dataset", "sz": 26, "b": True}],
    )
    add_bar(slide, Inches(0.45), Inches(0.68))
    headers = [("Question", 0.45, 2.3), ("Dataset", 2.85, 5.3), ("Figure", 8.25, 4.5)]
    for label, x, w in headers:
        add_text_box(
            slide,
            Inches(x),
            Inches(0.9),
            Inches(w),
            Inches(0.32),
            [{"t": label, "sz": 13, "b": True, "c": MUTED}],
        )
    rows = [
        ("Who is fighting?", "Who undid whose edit, 22 Apr–30 Jun 2025", "Network picture is simulated"),
        ("How long does a lie last?", "Fact-check sentences inside the article", "Survival curve is simulated"),
        ("Whose newspaper is cited?", "Each website counted once, on one version", "Coverage bar chart is real"),
        ("Is Hindi a translation?", "The English, Hindi, and Urdu texts", "No figure yet. This is secondary."),
        ("Who reads, and who edits?", "Pageviews set next to edit counts", "Scatter plot is real"),
    ]
    y = 1.35
    for i, (q, data, fig) in enumerate(rows):
        fill = ICE if i % 2 == 0 else WHITE
        add_rect(slide, Inches(0.4), Inches(y), Inches(12.5), Inches(0.95), fill, radius=0.04)
        add_text_box(slide, Inches(0.55), Inches(y + 0.18), Inches(2.2), Inches(0.62), [{"t": q, "sz": 14, "b": True}])
        add_text_box(slide, Inches(2.85), Inches(y + 0.18), Inches(5.2), Inches(0.62), [{"t": data, "sz": 15}])
        add_text_box(slide, Inches(8.25), Inches(y + 0.18), Inches(4.4), Inches(0.62), [{"t": fig, "sz": 15, "c": WINE if "simulated" in fig else NAVY}])
        y += 1.02
    footer(slide, 4)
    set_notes(
        slide,
        "This is the map you asked for. One research question, one dataset, one picture. "
        "Nothing on this slide is a new data source. These are files already in the project.\n\n"
        "RQ1, camps versus brokers, uses revert edges. Who undid whose edit. Only the event window, 22 April to 30 June 2025, and only the English conflict article and Pahalgam. "
        "The picture for that question is still simulated. You will see it later in the deck with a watermark. The real degree histogram is the picture I can show today, and it does not have camps on it.\n\n"
        "RQ2, survival, uses the fact-check sentences plus the full article text. "
        "The clock is insertion to removal. The picture is the simulated survival curve, also watermarked. I have not fit the real curve.\n\n"
        "RQ3, sources, uses the websites cited on one revision of each page, each site counted once. "
        "The real figure is the bar chart of how many of those sites I can label by country. The heatmap of who cites whom is simulated, and I will not show it as a result until most sites are labeled.\n\n"
        "RQ4, whether Hindi is a translation of English, uses the article text in the three languages. It is secondary. There is no figure for it yet, and I am not building one before the others.\n\n"
        "RQ5, the Hindi gap, uses pageviews and edits. That scatter is real, from the thirteen pilot pages. It is the next real chart in the deck.\n\n"
        "So when I turn the page, the real charts and the fake charts are not mixed up. The map says which is which.",
    )


def section_slide(prs, n, part, title, blurb, note):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(
        slide,
        Inches(0.7),
        Inches(1.9),
        Inches(11.5),
        Inches(0.4),
        [{"t": part, "sz": 16, "b": True, "c": WINE}],
    )
    add_text_box(
        slide,
        Inches(0.7),
        Inches(2.4),
        Inches(11.5),
        Inches(1.6),
        [{"t": title, "sz": 32, "b": True}],
    )
    add_text_box(
        slide,
        Inches(0.7),
        Inches(4.3),
        Inches(11.5),
        Inches(1.4),
        [{"t": blurb, "sz": 18, "c": MUTED}],
    )
    footer(slide, n)
    set_notes(slide, note)


def figure_slide(prs, n, title, path, caption, note):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(slide, Inches(0.4), Inches(0.18), Inches(12.4), Inches(0.42), [{"t": title, "sz": 24, "b": True}])
    add_bar(slide, Inches(0.4), Inches(0.64))
    if path.exists():
        slide.shapes.add_picture(str(path), Inches(1.6), Inches(0.82), Inches(10.1), Inches(5.15))
    add_text_box(
        slide,
        Inches(0.45),
        Inches(6.08),
        Inches(12.4),
        Inches(0.95),
        [{"t": caption, "sz": 14, "c": MUTED}],
    )
    footer(slide, n)
    set_notes(slide, note)


def projection_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text_box(
        slide,
        Inches(0.4),
        Inches(0.16),
        Inches(12.4),
        Inches(0.4),
        [{"t": "The shape of a result  ·  simulated", "sz": 24, "b": True}],
    )
    add_bar(slide, Inches(0.4), Inches(0.58))
    add_text_box(
        slide,
        Inches(0.4),
        Inches(0.7),
        Inches(12.4),
        Inches(0.32),
        [{"t": "These are sketches of a future result. Every number on them is invented. A real chart will replace each one later.", "sz": 14, "b": True, "c": WINE}],
    )
    pics = [
        (FIG_SURV, "How long a claim might last. Not measured."),
        (FIG_NET, "What editor camps might look like. Not measured."),
        (FIG_SKEW, "Whose press might dominate. Not measured."),
    ]
    x = 0.35
    for path, label in pics:
        if path.exists():
            slide.shapes.add_picture(str(path), Inches(x), Inches(1.15), Inches(4.2), Inches(4.7))
        add_text_box(
            slide,
            Inches(x),
            Inches(5.95),
            Inches(4.15),
            Inches(0.7),
            [{"t": label, "sz": 13, "c": MUTED}],
        )
        x += 4.3
    footer(slide, 17)
    set_notes(
        slide,
        "These three pictures are the ones I drew so you could see the shape of a result before the result exists. "
        "They are simulated. The watermark says that. None of the numbers on them are measurements.\n\n"
        "The left one is the survival hunch. English claims die fast, within the first day. "
        "Hindi claims flatten, still sitting in the article months later. Urdu is in between. "
        "That is the picture I will replace with a real Kaplan–Meier curve at week 9, after I have signed the matches. I have not fit that curve.\n\n"
        "The middle one is what an English revert network might look like if camps and brokers show up. "
        "I have a real degree histogram on the previous slides. I do not have camps. I will not point at a colored cluster and call it India or Pakistan.\n\n"
        "The right one is what a citation-skew heatmap would look like if I could label most websites. "
        "I cannot. The bar chart before this showed that most domains are still unlabeled. "
        "So this heatmap is a placeholder, not a finding about whose newspapers get cited.",
    )


def main():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    title_slide(prs)
    problem_slide(prs)
    questions_slide(prs)
    rq_map_slide(prs)
    decisions_slide(prs)
    section_slide(
        prs,
        6,
        "Part 1  ·  The pictures",
        "Two of these charts are real. The third is a warning.",
        "The first chart is readers versus editors. The second is who reverted whom. The third shows why I will not yet say which country’s newspapers Wikipedia cites.",
        "You asked to see figures, not only bullets. This part is the real plots from the pilot. "
        "The next part is what I collected after that. The part after that is explicitly not a result, including the simulated curves.\n\n"
        "So the deck is three movements. First, what the thirteen pages already look like. "
        "Second, the corpus, the claim list, and the revert check. "
        "Third, the shapes I expect later, marked as fake, and where the semester is.",
    )
    figure_slide(
        prs,
        7,
        "Hindi is read a lot and edited almost never",
        FIG_RQ5,
        "Each dot is one article in one language, from the 13-page pilot, 22 April to 30 June 2025. Right means more readers. Up means more edits. Hindi sits low: people read it, almost nobody edits it.",
        "This is the packed room and the empty room on one chart. Horizontal axis is pageviews. Vertical axis is edits. Both are log scales, so the gaps are even bigger than they look.\n\n"
        "Blue is English. The conflict article and the Pahalgam article sit at the top right: lots of readers and thousands of edits. "
        "Orange is Hindi. The conflict article is low. The Indus Waters Treaty point is the one with the arrow: about 143,000 views and 11 edits. Read a lot, barely edited.\n\n"
        "Green is Urdu. The conflict article is the interesting one. Fewer readers than English, but a few hundred edits, more editing than Hindi. "
        "I am not turning that into a theory today. I am showing you the shape RQ5 is about, on the pilot pages only.",
    )
    figure_slide(
        prs,
        8,
        "Most editors reverted nobody",
        FIG_DEGREE,
        "Each bar is how many other editors one person reverted, on the English conflict and Pahalgam articles, 22 April to 30 June 2025. The tall bar on the left means most people were in one fight, or none. This is not a result about India and Pakistan camps.",
        "This is the event window only. 22 April to 30 June 2025. English conflict article and the Pahalgam article. Rafale's old history is not in here.\n\n"
        "The horizontal axis is how many revert-ties an editor has. The bar at zero and one is huge. Almost 400 editors barely touch anyone. "
        "A handful of editors are in more fights. The maximum in this graph is small. 500 editors, 139 edges.\n\n"
        "I have not colored these people as India or Pakistan. A tall bar on the left means most people show up once. "
        "It does not mean there is no camp. It means I have not done that test yet. Week 5 is that network, properly.",
    )
    figure_slide(
        prs,
        9,
        "I cannot yet say whose newspapers get cited",
        FIG_RQ3,
        "Each bar is the share of citation links I can label as Indian, Pakistani, or international. Most of every bar is missing, because the website has no country label. This chart is about that gap. It is not a result about which country Wikipedia cites.",
        "You asked for the citation figure. This is the honest one. It is not who cites India and who cites Pakistan. "
        "It is what fraction of the citation pile I can even assign to a country.\n\n"
        "The bars are short. English conflict is about 19 percent labeled. Hindi conflict about 22. Urdu Pahalgam looks high, 71 percent, because that page has very few citations, so a handful of known sites is a big share. "
        "Several Hindi and Urdu pages are at zero because nothing in my short label list appears.\n\n"
        "The source file behind this chart still counts a site once per revision, which inflates totals. "
        "The next numbers slide is the correction: one revision, each site once. "
        "Until the unlabeled pile shrinks, I will not draw the skew heatmap as a result.",
    )
    section_slide(
        prs,
        10,
        "Part 2  ·  What I collected",
        "After the pilot, I collected four things.",
        "The articles. The fact-check sentences. A check that 100 edits really restored older text. And the citations, counted once instead of once per old version.",
        "The pictures you just saw are the thirteen pilot pages. They answer a different question from what comes next. "
        "Those charts show attention, a first look at who reverts whom, and why a country chart would be premature.\n\n"
        "This part is the work after that meeting. First the article set you agreed to: sixty-two pages with text, eight hundred and fifty-eight with metadata only. "
        "Then the fact-check list, which is no longer a handful of URLs. "
        "Then the matcher, including the two hits that are not the claim. "
        "Then the hundred reverts, where I compared the actual article text, not only the hash. "
        "And then the citation count done the slow way, one revision, each website once.\n\n"
        "If the deck feels like it jumps, it is this seam on purpose. Pictures of the pilot, then the corpus those pictures will be redrawn on.",
    )
    corpus_slide(prs)
    catalogue_slide(prs)
    match_slide(prs)
    revert_slide(prs)
    cite_slide(prs)
    section_slide(
        prs,
        16,
        "Part 3  ·  Not a result",
        "The next pictures use made-up numbers.",
        "They show the shape a finished result would have. The watermark says the numbers were not measured. I have not fit a survival curve, named a camp, or shown whose press dominates.",
        "I want a hard break here, because the last few slides were real counts and a real text check. "
        "What follows is not another result.\n\n"
        "First, three simulated figures. They are the shapes you asked to see so the later paper has a target. "
        "The watermark is the point. English dies fast, Hindi lasts, a network with camps, a heatmap of who cites whom. None of those numbers were measured.\n\n"
        "Then I will say the three sentences I will not speak as findings: no survival time, no camps, no national citation skew. "
        "Then where the thirteen weeks actually are. Week 5 has not started. It is the real English network, on the event window, without those labels.",
    )
    projection_slide(prs)
    feedback_slide(prs)
    week_slide(prs)
    next_slide(prs)
    close_slide(prs)
    prs.save(str(OUT))
    script = ["# Speaker script — read with the slides\n"]
    for i, slide in enumerate(prs.slides, 1):
        title = ""
        for shape in slide.shapes:
            if shape.has_text_frame and shape.text_frame.text.strip():
                title = shape.text_frame.text.strip().split("\n")[0]
                break
        notes = slide.notes_slide.notes_text_frame.text.strip()
        script.append(f"\n## Slide {i} — {title}\n\n{notes}\n")
    (ROOT / "proposal" / "speaker_script.md").write_text("".join(script))
    print(OUT, "slides", len(prs.slides))


if __name__ == "__main__":
    main()
