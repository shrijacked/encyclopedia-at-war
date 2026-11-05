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


def test_turnover_keeps_only_the_large_edits():
    from src.runs.hiur_independence import turnover_rows

    revisions = [
        {"timestamp": "t1", "content": "One sentence stays. Two go away now. Three go away too."},
        {"timestamp": "t2", "content": "One sentence stays. Four is new here. Five is new here."},
        {"timestamp": "t3", "content": "One sentence stays. Four is new here. Six is a tweak."},
    ]
    # The fixture sentences need the real splitter, so use short wikitext with stops.
    rows = turnover_rows(
        [
            {"timestamp": "t1", "content": "Alpha stayed here today. Beta went away today. Gamma went away today."},
            {"timestamp": "t2", "content": "Alpha stayed here today. Delta arrived today now. Epsilon arrived today now."},
            {"timestamp": "t3", "content": "Alpha stayed here today. Delta arrived today now. Zeta is a small tweak."},
        ],
        threshold=1,
    )
    assert len(rows) == 1
    assert rows[0]["timestamp"] == "t2"
    assert rows[0]["gone"] == 2
    assert rows[0]["added"] == 2
    assert rows[0]["kept"] == 1


def test_a_near_copy_is_split_from_new_wording():
    first = ["the port was badly damaged by the strike on the city."]
    new = [
        "the port was badly damaged by the strike on the town.",
        "a completely different sentence about the ceasefire talks.",
    ]
    assert near_copy_split(new, first) == {"edited_copy": 1, "new_wording": 1}
