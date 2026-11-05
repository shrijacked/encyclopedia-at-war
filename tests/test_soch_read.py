import json
from pathlib import Path

from src.runs.soch_read import claim_quote, code_article


def test_claim_line_is_the_quote_and_a_video_is_not_searched():
    paragraphs = [
        "Claim: A video shows a fire at the PAF’s Nur Khan Airbase in Rawalpindi after India launched missile attacks.",
        "Fact: The video is from an earlier fire.",
    ]
    assert claim_quote(paragraphs).startswith("A video shows")
    coded = code_article(200, "This video of fire near Nur Khan Airbase is not from India’s May 2025 attack", paragraphs)
    assert coded["falsity_scope"] == "artifact"
    assert coded["patterns"] == []
    assert coded["search"] is False


def test_a_letter_claim_is_a_statement_and_karachi_is_the_known_sentence():
    paragraphs = [
        "Claim : India attacked Karachi Port on 8 May. Following the attack, the Karachi Port Trust (KPT) authorities admitted suffering major losses.",
    ]
    coded = code_article(200, "India did not attack Karachi port", paragraphs)
    assert coded["falsity_scope"] == "statement"
    assert coded["search"] is True
    assert coded["duplicate_of"] == "L020"
    assert coded["event_type"] == "strikes"
    assert coded["quote"].startswith("India attacked Karachi Port")


def test_a_blocked_page_is_unread_and_soch_own_reporting_is_not_a_false_claim():
    blocked = code_article(403, "Anything", [])
    assert blocked["falsity_scope"] == "unread"
    assert blocked["search"] is False
    own = code_article(
        200,
        "India sent Israeli Harop drones to Pakistan, debris analysis finds",
        [
            "Author and researcher: Anisa Shabir",
            "On 10 May, Pakistan and India announced a ceasefire after the most expansive military action between the two nuclear nations in decades.",
        ],
    )
    assert own["falsity_scope"] == "own_report"
    assert own["search"] is False


def test_a_reported_allegation_is_not_the_page_stating_the_claim():
    from src.runs.soch_read import keep_stated

    allegation = {
        "snippet": "Pakistan's first reaction, stating the attacks may have been orchestrated by India as a false flag.",
    }
    stated = {"snippet": "An Indian Sukhoi jet was shot down near Bahawalpur."}
    assert keep_stated(allegation) is False
    assert keep_stated(stated) is True


def test_a_stated_sentence_opens_an_episode_and_an_attribution_does_not(tmp_path: Path):
    from src.runs.soch_read import episodes_in_file

    page = {
        "revisions": [
            {
                "timestamp": "2025-05-08T12:00:00Z",
                "content": "Pakistan claimed that a Sukhoi was shot down near Bahawalpur.",
            },
            {
                "timestamp": "2025-05-08T13:00:00Z",
                "content": "An Indian Sukhoi jet was shot down near Bahawalpur.",
            },
            {
                "timestamp": "2025-05-08T14:00:00Z",
                "content": "The jet sentence was taken out.",
            },
        ]
    }
    path = tmp_path / "en__tiny.json"
    path.write_text(json.dumps(page))
    row = code_article(
        200,
        "Pakistan did not shoot down Indian jet in Bahawalpur after Pahalgam attack",
        ["Claim: Pakistan has shot down an Indian Sukhoi jet near Bahawalpur for violating the Line of Control."],
    )
    found = episodes_in_file("en", "tiny", path, [row])
    assert len(found) == 1
    assert found[0]["inserted_at"] == "2025-05-08T13:00:00Z"
    assert found[0]["removed_at"] == "2025-05-08T14:00:00Z"
    assert found[0]["user_verified"] is False
