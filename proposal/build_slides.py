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
        "I'm Shrijak Kumar. This is Encyclopedia at War: how Wikipedia wrote the "
        "May 2025 India–Pakistan conflict in English, Hindi, and Urdu. I look at "
        "who fought over the page, which sources they used, and how long "
        "fact-checked false claims lasted. Since we last met I ran the Stage-0 "
        "pilot you asked for. The later slides are that update, not new findings."
    ),
    2: (
        "The conflict produced a documented misinformation storm that had to be "
        "written, live, on Wikipedia in English, Hindi, and Urdu. English is the "
        "arena; Hindi and Urdu are quiet, and the hypothesis is that false claims "
        "last longest there. Ground truth is BOOM, AltNews, DFRAC, and PIB. "
        "Sixty-eight percent of BOOM's May fact-checks were about this conflict. "
        "I am not claiming we have survival results yet."
    ),
    3: (
        "Five questions now. RQ1 to RQ3 were modified at the pilot gate: "
        "event-windowed arena, real-claims-only matching, current-snapshot "
        "citations. RQ4 stays secondary. RQ5, the Hindi gap, is locked on "
        "pageviews versus edits. If few catalogued claims enter the text, that "
        "is still a finding: Wikipedia's filter at the door. I am not locking "
        "RQ1 to RQ3 until you are happy with those modifications."
    ),
    4: (
        "As of August 2026: no Wikipedia study of this event, no fact-check "
        "survival study on Wikipedia, and wartime Wikipedia work is Europe-focused. "
        "Closest design is Dammak and Lemmerich: Russia–Ukraine activity only. "
        "Closest method is Shi: survival of retracted papers. I will not claim "
        "first enemy-language wartime comparison. They already did Russian, "
        "Ukrainian, and English. Hindi and Urdu have almost no reverts, so "
        "English is the arena."
    ),
    5: (
        "Live re-check: the English conflict article is 3,923 revisions and 361 "
        "editors, and direct API langlinks are 38, not 33. That one article is "
        "449 megabytes of raw revision text, which is why I am asking to drop "
        "300 to 400 full histories. I can do metadata on a wide set and full "
        "text on about 60 event-core articles. Hindi is still 27 edits; that is "
        "designed around, not a surprise."
    ),
    6: (
        "Collect, then clean, then three strands in parallel: networks, citations, "
        "and survival. Then write. After the pilot, networks are event-windowed "
        "signed reverts, not the all-history Rafale graph. Survival is about 100 "
        "claims or a census, every match checked by hand, with 24-hour and "
        "still-alive fields. Citations are a current snapshot, not a sum over "
        "every old revision. Talk-page AI labels are extra and can be dropped."
    ),
    7: (
        "Weeks 1 and 2, the Stage-0 pilot, are done. We are entering Week 3. "
        "Midpoint is Week 9: English networks plus survival. Drop first if "
        "needed: talk labels, then Urdu, then source-speed, then Hindi dependency. "
        "I will not drop the 100-claim catalogue, the 24-hour analysis, case "
        "studies, or RQ5. Ethics: rename every editor, never name accounts, "
        "camps only as clusters, you review before I present."
    ),
    8: (
        "This is what we actually ran: five English seeds times three editions, "
        "13 pages because PL-15 has no Hindi or Urdu article, and eighteen tests "
        "passed. End to end: 1,444 SHA1 identity reverts, 266 unique domains on "
        "the English conflict article, a pageview table, and a claim matcher "
        "with second-precision timestamps. The histogram is the pooled English "
        "revert network. It is skewed because we included old articles, which is "
        "why RQ1 has to be event-windowed. I am not showing this as the May 2025 "
        "arena."
    ),
    9: (
        "These are pilot descriptives. I am not claiming findings. English "
        "conflict: 1.08 million views and 3,340 event-window edits; Hindi: "
        "7,222 views and 18 event edits; Urdu: 281 event edits; Hindi Indus "
        "Waters Treaty was read a lot and barely edited. Of 12 fetched "
        "fact-check pages, 8 look visual, which is why filter-at-the-door is "
        "live, and the peak was 692 edits on 7 May. Two items are flagged under "
        "verification and are not results: Urdu IN versus PK citation counts, "
        "and keyword survival times."
    ),
    10: (
        "This is how your F1 to F14 notes landed. Ten real fact-checked claims "
        "are coded from BOOM and AltNews, valence-labeled 7 pro-India and 3 "
        "pro-Pakistan, and the catalogue is scoped 7 keep and 6 drop. "
        "Twenty-four-hour and still-alive fields are built, and every listed "
        "resource was re-verified live. The controversial-findings protocol is "
        "on from the first result. I still owe you an eyeball pass: "
        "user_verified is still false until I sign the claim list myself."
    ),
    11: (
        "I need your call on six PROVISIONAL defaults, starting with F3: did "
        "you mean first-24-hours survival, daily intensity, or half-life — I "
        "implemented the first two. F7: 5 or 6 flagship case studies, yes? "
        "F8: please accept metadata-wide plus about 60 full-text, because one "
        "article was 449 megabytes. F9: is this pilot the micro-analysis you "
        "asked for? F14: demographics stay discussion-only, because age and "
        "city are not in public Wikipedia data. F1: if we cannot find 100 "
        "text-encodable claims, is a full census plus filter-at-the-door acceptable?"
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
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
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
        Inches(1.15),
        [
            {"t": "Editor conflict, national sourcing, and the survival", "sz": 20, "c": NAVY, "after": 2},
            {"t": "of fact-checked misinformation on Wikipedia", "sz": 20, "c": NAVY},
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
                "t": "Selected 41.7/50 in a two-round tournament. Backup: Does the Annotator Change the Map? (41.3).",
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
