import json
import shutil
from pathlib import Path

from pptx import Presentation

from proposal.build_progress_deck import fix_feedback_slides, fix_meeting_slides

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "proposal" / "tales_of_two_sides.pptx"
TITLES = (
    "Undo lines, without country colours.",
    "How long a false sentence and a correct sentence stayed.",
    "Whose news, one kind of event at a time.",
    "Hindi pages had fewer readers. Edits per reader are not one result.",
)


def _bold_runs(slide) -> int:
    count = 0
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                if run.font.bold:
                    count += 1
    return count


def _texts(deck) -> list[str]:
    found = []
    for slide in deck.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                found.append(shape.text_frame.text)
    return found


def test_feedback_patch_is_idempotent_and_keeps_bold(tmp_path: Path):
    dest = tmp_path / "deck.pptx"
    shutil.copy(SOURCE, dest)
    before = Presentation(dest)
    cover_bold = _bold_runs(before.slides[0])
    fighting = next(
        shape.text_frame.text
        for shape in before.slides[1].shapes
        if shape.has_text_frame and shape.text_frame.text.startswith("On 22 April")
    )
    before_blob = "\n".join(_texts(before))
    already = sum(title in before_blob for title in TITLES)
    start_count = len(before.slides)

    fix_feedback_slides(dest)
    fix_feedback_slides(dest)

    after = Presentation(dest)
    blob = "\n".join(_texts(after))
    # The current deck already has the four slides. A renamed title must not add a fifth.
    expected = start_count if start_count >= 20 else start_count + (len(TITLES) - already)
    assert len(after.slides) == expected
    for title in TITLES:
        assert blob.count(title) == 1
    assert "views per edit" in blob
    assert "How long a false sentence and a correct sentence stayed." in blob
    assert "How long a false sentence stayed up." not in blob
    assert "Karachi was a revert. The JF-17 line was one revert and two edits." in blob
    assert "28 minutes" in blob
    assert "50.5 seconds" in blob
    assert "Not a test" in blob
    assert "does not say false news lasts shorter" in blob
    assert "12 November 2026" in blob
    assert "27 October 2026" not in blob
    assert "That count is not the event-type chart" in blob
    assert "Do not read this as Hindi avoids Pakistani newspapers" in blob
    assert "14 own, 0 other" in blob
    assert "Coloring the dots does not make two camps" in blob
    assert "Urdu headings outside the draft are not typed" in blob
    assert "Urdu sections are not typed" not in blob
    assert "background facts" in blob
    assert "145 s to 234430" not in blob
    assert "14 Indian" not in blob
    assert "0 Pakistani" not in blob
    assert "14 Pakistani" not in blob
    assert "29 Indian" not in blob
    assert "0 contested facts" not in blob
    assert "and 1 were" not in blob
    assert "rewording of the pasted text" in blob
    assert "barely edited" not in blob
    assert "fewer people" not in blob
    assert "reported as a finding, not a fifth question" in blob
    assert "how long did a correct sentence stay" in blob
    assert _bold_runs(after.slides[0]) == cover_bold
    fighting_after = next(
        shape.text_frame.text
        for shape in after.slides[1].shapes
        if shape.has_text_frame and shape.text_frame.text.startswith("On 22 April")
    )
    assert fighting_after == fighting
    notes = []
    for slide in after.slides:
        frame = slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
        notes.append(frame.text if frame is not None else "")
    note_blob = "\n".join(notes)
    assert "does not say false news lasts shorter" in note_blob
    assert "table stays unpublished" not in note_blob
    assert "not the event-type chart" in note_blob
    assert "One sentence we can say" not in note_blob
    assert "I do not give country counts" in note_blob
    assert "Do not read this as Hindi avoids Pakistani newspapers" in note_blob
    assert "have not been read" not in blob
    assert "no Pakistani fact-checker" not in blob
    assert "no Pakistani fact-checker" not in note_blob
    assert "12 sentences were searched" in blob
    assert "20 are videos or pictures" in blob
    assert "None was stated as fact" in blob
    assert "AFP returned HTTP 403" in blob
    assert "not fewer edits per reader" not in blob
    assert "same-day median" in note_blob
    assert "Those sentences are not called true" in note_blob
    assert "edited less per reader" in note_blob
    assert "inside one country" not in blob
    assert "one editing sign" in blob
    assert "Two sentences, four clocks" in blob
    assert "The rule on the count slide is the rule used here." in blob
    assert "The disagreement rule is not signed" not in blob
    assert "not a claim corrected or reverted" in blob


def test_meeting_patch_is_idempotent_and_keeps_signed_numbers(tmp_path: Path):
    dest = tmp_path / "deck.pptx"
    shutil.copy(SOURCE, dest)
    before = Presentation(dest)
    cover_bold = _bold_runs(before.slides[0])
    before_blob = "\n".join(_texts(before))
    new_titles = (
        "Where the page and the fact-checker meet.",
        "Five things this work can say.",
    )
    extra = 0 if "Five things this work can say." in before_blob else 1
    start_count = len(before.slides)

    fix_meeting_slides(dest)
    fix_meeting_slides(dest)

    after = Presentation(dest)
    blob = "\n".join(_texts(after))
    assert len(after.slides) == start_count + extra
    for title in new_titles:
        assert blob.count(title) == 1
    assert "113 lines, and where the sources agree." not in blob
    assert "50.5 seconds" in blob
    assert "50.5 minutes" not in blob
    assert "28 minutes" in blob
    assert "Not a test" in blob
    assert "remained presented as facts" not in blob
    assert "25 of 25" not in blob
    assert "2 of 25" in blob
    assert "13 flatter Pakistan" in blob
    assert "10 flatter India" in blob
    assert "not how far it travelled" in blob
    assert "That is not an agreement" in blob
    assert "23 of the 25 have no Wikipedia sentence" in blob
    assert "11 disputed lines are inconclusive" in blob
    assert "1 flatters India, 1 flatters Pakistan, 5 flatter neither" in blob
    assert "Unsigned" in blob
    assert "drawn in Gephi" not in blob
    assert "1646" in blob and "740" in blob
    proof_path = ROOT / "data/derived/rq1_v2/revert_isolates_2026-11-19.json"
    if proof_path.exists():
        proof = json.loads(proof_path.read_text())
        if proof.get("same_graph_as_csv"):
            assert str(proof["isolates"]) in blob
            assert "drawn as grey dots beside the panel" in blob
            assert "No isolate total is given." not in blob
        else:
            assert proof["isolates"] is None
            assert "No isolate total is given." in blob
    assert _bold_runs(after.slides[0]) == cover_bold
    notes = []
    for slide in after.slides:
        frame = slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
        notes.append(frame.text if frame is not None else "")
    note_blob = "\n".join(notes)
    assert "Gephi was not used" in note_blob
    assert "sided against India" in note_blob
    assert "not how far it travelled" in note_blob


def test_gap_patch_keeps_the_day_count_and_one_rule(tmp_path: Path):
    from proposal.build_progress_deck import fix_gap_slides

    dest = tmp_path / "deck.pptx"
    shutil.copy(SOURCE, dest)
    before = Presentation(dest)
    cover_bold = _bold_runs(before.slides[0])
    start_count = len(before.slides)

    fix_gap_slides(dest)
    fix_gap_slides(dest)

    after = Presentation(dest)
    blob = "\n".join(_texts(after))
    assert len(after.slides) == start_count
    assert "not the sentence's reach" in blob
    assert "Agreement inside the 25 is 0" in blob
    assert "These 7 are not part of the 25" in blob
    assert "145 seconds" in blob
    assert "23 April to 29 April" in blob
    assert "66,034" in blob
    assert "no view count of its own" in blob
    assert "India closes Attari" in blob
    assert "The disagreement rule is not signed" not in blob
    assert "The room did not sign the disagreement rule" not in blob
    assert "The rule on the count slide is the rule used here." in blob
    assert "50.5 seconds" in blob
    assert "50.5 minutes" not in blob
    assert "28 minutes" in blob
    assert "Not a test" in blob
    assert "The drawn panel is the largest component" in blob
    assert _bold_runs(after.slides[0]) == cover_bold
    note = (ROOT / "figures/tales/revert_ties.md").read_text()
    assert "The drawn panel is the largest component" in note
    assert "1,061 with no undo line are drawn as a strip" in note
    assert "38 with no reply line are drawn as a strip" in note
    assert "Gephi is not installed" in note
