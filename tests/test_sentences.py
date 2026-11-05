import json
from pathlib import Path

from src.sentences import iter_revisions, plain_sentences, sentence_lifetimes


def test_a_wording_edit_ends_the_sentence_and_a_reference_edit_does_not():
    first = "The port was badly damaged. The sky was clear."
    edited = "The port was badly spared. The sky was clear."
    ref_a = "The sky was clear.<ref>https://example.com/a</ref>"
    ref_b = "The sky was clear.<ref>https://example.com/b</ref>"
    assert "the port was badly damaged." in plain_sentences(first)
    assert "the port was badly damaged." not in plain_sentences(edited)
    assert plain_sentences(ref_a) == plain_sentences(ref_b)


def test_a_citation_template_change_does_not_end_the_sentence():
    first = "The sky was clear. {{cite web|url=https://example.com/a|title=A}}"
    second = "The sky was clear. {{cite web|url=https://example.com/b|title=B}}"
    assert plain_sentences(first) == plain_sentences(second)


def test_a_sentence_still_present_at_the_end_is_censored():
    rows = [("2025-05-01T00:00:00Z", "The sky was clear. Another sentence stays.")]
    episodes = sentence_lifetimes(rows)
    assert len(episodes) == 2
    assert all(ep["censored"] for ep in episodes)
    assert all(ep["removed_at"] is None for ep in episodes)
    assert all(ep["left_censored"] for ep in episodes)


def test_an_edit_closes_one_sentence_and_a_return_is_a_new_episode():
    rows = [
        ("2025-05-01T00:00:00Z", "The port was badly damaged. The sky was clear."),
        ("2025-05-01T01:00:00Z", "The port was badly spared. The sky was clear."),
        ("2025-05-01T02:00:00Z", "The port was badly damaged. The sky was clear."),
    ]
    episodes = sentence_lifetimes(rows)
    port = [ep for ep in episodes if ep["sentence"] == "the port was badly damaged."]
    sky = [ep for ep in episodes if ep["sentence"].startswith("the sky")]
    assert len(port) == 2
    assert port[0]["removed_at"] == "2025-05-01T01:00:00Z"
    assert port[0]["censored"] is False
    assert port[0]["returned"] is False
    assert port[1]["returned"] is True
    assert port[1]["censored"] is True
    assert len(sky) == 1
    assert sky[0]["censored"] is True


def test_missing_text_does_not_close_an_open_sentence():
    rows = [
        ("2025-05-01T00:00:00Z", "The sky was clear."),
        ("2025-05-01T01:00:00Z", None),
        ("2025-05-01T02:00:00Z", "The sky was clear."),
    ]
    episodes = sentence_lifetimes(rows)
    assert len(episodes) == 1
    assert episodes[0]["censored"] is True
    assert episodes[0]["returned"] is False


def test_a_heading_and_a_footnote_label_are_not_wording():
    headed = "== 8 मई ==\nभारत ने कहा कि हमले हुए।"
    assert plain_sentences(headed) == ["भारत ने कहा कि हमले हुए।"]
    labelled = "[ख] भारत ने कहा कि यह कार्रवाई थी।"
    plain = "भारत ने कहा कि यह कार्रवाई थी।"
    assert plain_sentences(labelled) == plain_sentences(plain)
    with_mark = "The strike happened.[a] Then it ended."
    without = "The strike happened. Then it ended."
    assert plain_sentences(with_mark) == plain_sentences(without)
    assert plain_sentences("See [[Karachi|the port]] today.") == ["see the port today."]


def test_an_urdu_full_stop_ends_a_sentence():
    rows = plain_sentences("پہلا جملہ یہاں ختم ہوتا ہے۔ دوسرا جملہ بھی مکمل ہے۔")
    assert rows == ["پہلا جملہ یہاں ختم ہوتا ہے۔", "دوسرا جملہ بھی مکمل ہے۔"]


def test_iter_revisions_yields_one_revision_at_a_time(tmp_path: Path):
    payload = {
        "title": "Example",
        "revisions": [
            {"timestamp": "2025-05-01T00:00:00Z", "content": "One sentence here."},
            {"timestamp": "2025-05-01T01:00:00Z", "content": None},
        ],
    }
    path = tmp_path / "page.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    rows = list(iter_revisions(path))
    assert [row["timestamp"] for row in rows] == [
        "2025-05-01T00:00:00Z",
        "2025-05-01T01:00:00Z",
    ]
    assert rows[0]["content"] == "One sentence here."
    assert rows[1]["content"] is None
