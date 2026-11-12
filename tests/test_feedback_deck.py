import shutil
from pathlib import Path

from pptx import Presentation

from proposal.build_progress_deck import fix_feedback_slides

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
    assert "The disagreement rule is not signed" in blob
    assert "not a claim corrected or reverted" in blob
