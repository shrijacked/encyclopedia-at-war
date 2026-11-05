import json
from pathlib import Path

from src.runs.hiur_independence import near_copy_split, sentence_share


def test_removing_only_a_footnote_label_adds_no_sentence(tmp_path: Path):
    page = {
        "revisions": [
            {"content": "[ख] भारत ने कहा कि यह कार्रवाई थी।"},
            {"content": "भारत ने कहा कि यह कार्रवाई थी।"},
        ]
    }
    path = tmp_path / "page.json"
    path.write_text(json.dumps(page), encoding="utf-8")
    share = sentence_share(path)
    assert share["sentences_on_last_that_were_not_on_first"] == 0


def test_a_near_copy_is_split_from_new_wording():
    first = ["the port was badly damaged by the strike on the city."]
    new = [
        "the port was badly damaged by the strike on the town.",
        "a completely different sentence about the ceasefire talks.",
    ]
    assert near_copy_split(new, first) == {"edited_copy": 1, "new_wording": 1}
