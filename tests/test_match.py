from src.match import (
    assertion_code,
    assertion_episodes,
    claim_local_contest,
    edition_patterns,
    first_content_revid,
    first_hit,
    last_presence_then_gone,
    match_claim_on_bundle,
    mention_frame,
)
from src.survival import event_row, within_first_24h


def test_claim_local_contest_ignores_unrelated_cn_and_reverts():
    """Audit L10: a {{cn}} or revert elsewhere on the page is not a contest."""
    revs = [
        {"revid": 1, "timestamp": "2025-05-08T10:00:00Z", "content": "karachi port attack happened"},
        # unrelated cn far from the claim + a revert of something else: NOT a contest
        {"revid": 2, "timestamp": "2025-05-08T11:00:00Z",
         "content": "karachi port attack happened. " + ("x " * 300) + "the weather {{citation needed}}",
         "comment": "rv unrelated vandalism"},
    ]
    assert claim_local_contest(revs, 1, ["karachi port"]) is None


def test_claim_local_contest_flags_cn_next_to_claim():
    revs = [
        {"revid": 1, "timestamp": "2025-05-08T10:00:00Z", "content": "karachi port attack happened"},
        {"revid": 2, "timestamp": "2025-05-08T11:00:00Z",
         "content": "karachi port attack happened {{citation needed}}", "comment": "tag"},
    ]
    hit = claim_local_contest(revs, 1, ["karachi port"])
    assert hit and hit["kind"] == "citation_needed_near_claim"


def test_left_censor_flag_on_first_stored_revision():
    bundle = {
        "edition": "en", "title": "Dassault Rafale",
        "revisions": [
            {"revid": 10, "timestamp": "2025-04-01T00:00:00Z", "content": "rafale shot down earlier"},
            {"revid": 11, "timestamp": "2025-04-02T00:00:00Z", "content": "rafale shot down earlier still"},
        ],
    }
    row = match_claim_on_bundle({"claim_id": "c", "patterns": [["rafale shot down"]]}, bundle)
    assert row["left_censored"] is True
    assert first_content_revid(bundle["revisions"]) == 10


def test_assertion_episode_closes_before_a_later_debunk():
    """The Karachi shape: stated as fact, removed, then only mentioned as discredited."""
    patterns = [["karachi port", "heavy damage"]]
    revs = [
        {
            "revid": 1,
            "timestamp": "2025-05-09T07:28:56Z",
            "content": (
                "On 9 May, Pakistani authorities officially admitted that "
                "Karachi Port sustained heavy damage due to India's strikes."
            ),
        },
        {
            "revid": 2,
            "timestamp": "2025-05-09T07:29:35Z",
            "content": "The port sentence is gone.",
        },
        {
            "revid": 3,
            "timestamp": "2025-05-21T05:34:05Z",
            "content": (
                "Indian media had circulated stories such as the Indian Navy "
                "attacking Karachi Port, which have since been discredited."
            ),
        },
    ]
    episodes = assertion_episodes(revs, patterns)
    assert len(episodes) == 1
    assert episodes[0]["within_24h"] is True
    assert episodes[0]["still_asserted"] is False
    assert episodes[0]["removed_at"] == "2025-05-09T07:29:35Z"


def test_attribution_and_denial_do_not_open_an_episode():
    patterns = [["karachi port"]]
    revs = [
        {
            "revid": 1,
            "timestamp": "2025-05-08T19:00:00Z",
            "content": "A television channel claimed the navy destroyed Karachi Port.",
        },
        {
            "revid": 2,
            "timestamp": "2025-05-08T20:00:00Z",
            "content": "The Karachi Port story was later debunked as a false report.",
        },
    ]
    assert assertion_episodes(revs, patterns) == []


def test_following_sentence_does_not_reclassify_the_claim():
    text = (
        "On 9 May, Pakistani authorities officially admitted that Karachi Port "
        "sustained heavy damage due to India's strikes. "
        "They stated that recovery work was underway."
    )
    assert assertion_code(text, [["karachi port", "heavy damage"]]) == "asserted"


def test_a_different_kataria_is_not_the_pilot_claim():
    text = (
        "The accused has been identified as Mohammad Yousuf Kataria. "
        "Police said he gave support to terrorists killed in the operation."
    )
    assert assertion_code(text, [["rohit kataria", "killed"]]) == ""
    commander = "Group Captain Rohit Kataria took command of the squadron."
    assert assertion_code(commander, [["rohit kataria", "killed"]]) == ""


def test_negation_and_fake_news_title_are_not_assertions():
    assert assertion_code(
        "The agency affirmed that there had been no radiation leak in Pakistan.",
        [["radiation leak"]],
    ) == "denied"
    assert assertion_code(
        "Fake news of a radiation leak at the depot was shared online.",
        [["radiation leak"]],
    ) == "denied"


def test_next_section_does_not_reclassify_the_sentence():
    text = (
        "=== 9 May ===\n"
        "On 9 May, Pakistani authorities officially admitted that Karachi Port "
        "sustained heavy damage due to India's strikes.\n"
        "== Casualties ==\n"
        "According to Pakistan, the Indian missile attacks killed 31 people."
    )
    assert assertion_code(text, [["karachi port", "heavy damage"]]) == "asserted"


def test_assertion_code_three_way():
    assert assertion_code("Pakistan claimed it shot down a rafale jet", [["rafale"]]) == "attributed"
    assert assertion_code("the rafale story was later debunked as false reports", [["rafale"]]) == "denied"
    assert assertion_code("a rafale was destroyed in the strike", [["rafale"]]) == "asserted"


def test_edition_patterns_fall_back_and_override():
    claim = {"patterns": [["rafale"]], "patterns_by_edition": {"hi": [["राफेल"]]}}
    assert edition_patterns(claim, "en") == [["rafale"]]
    assert edition_patterns(claim, "hi") == [["राफेल"]]


def test_first_hit_requires_all_patterns():
    revs = [
        {"revid": 1, "timestamp": "2025-05-07T10:00:00Z", "content": "only rafale mentioned"},
        {"revid": 2, "timestamp": "2025-05-07T11:00:00Z", "content": "rafale jets shot down"},
    ]
    hit = first_hit(revs, ["rafale", "shot down"])
    assert hit["revid"] == 2


def test_removal_timestamp_is_first_absent_revision():
    revs = [
        {"revid": 1, "timestamp": "2025-05-07T10:00:00Z", "content": "karachi port attack"},
        {"revid": 2, "timestamp": "2025-05-07T12:00:00Z", "content": "karachi port attack still"},
        {"revid": 3, "timestamp": "2025-05-08T09:00:00Z", "content": "no such sentence"},
    ]
    last, gone = last_presence_then_gone(revs, ["karachi", "port"])
    assert last["revid"] == 2
    assert gone["revid"] == 3
    row = event_row("x", "en", last["timestamp"], None, gone["timestamp"], "2026-09-01")
    assert row["still_alive"] is False
    assert within_first_24h(last["timestamp"], gone["timestamp"]) is True


def test_radiation_leak_is_the_phrase_not_the_word_radiation():
    revs = [
        {
            "revid": 1,
            "timestamp": "2025-05-13T08:00:00Z",
            "content": "The article discusses radiation from a reactor.",
        },
        {
            "revid": 2,
            "timestamp": "2025-05-13T09:00:00Z",
            "content": "A memo claimed a radiation leak in northern Pakistan.",
        },
    ]
    assert first_hit(revs, [["radiation leak"]])["revid"] == 2


def test_coup_does_not_match_inside_couple():
    revs = [
        {
            "revid": 1,
            "timestamp": "2025-05-01T21:48:24Z",
            "content": "Asim Munir spoke. The couple was having snacks.",
        }
    ]
    assert first_hit(revs, ["coup"]) is None
    assert first_hit(revs, ["asim munir", "coup"]) is None


def test_alternate_phrases_match_if_any_group_hits():
    revs = [
        {
            "revid": 1,
            "timestamp": "2025-05-26T13:25:51Z",
            "content": "False reports of Pakistan capturing Indian pilot Shivangi Singh were circulated.",
        }
    ]
    hit = first_hit(revs, [["shivangi"], ["female pilot"]])
    assert hit["revid"] == 1


def test_removal_ignores_a_gap_if_the_phrase_returns():
    revs = [
        {"revid": 1, "timestamp": "2025-05-08T19:12:44Z", "content": "Karachi port on alert"},
        {"revid": 2, "timestamp": "2025-05-08T19:14:16Z", "content": "sentence removed"},
        {"revid": 3, "timestamp": "2025-05-08T19:30:58Z", "content": "Karachi port discredited"},
        {"revid": 4, "timestamp": "2026-08-31T20:51:48Z", "content": "Karachi port still here"},
    ]
    last, gone = last_presence_then_gone(revs, ["karachi port"])
    assert last["revid"] == 4
    assert gone is None


def test_and_terms_must_sit_near_each_other():
    far = "Asim Munir spoke. " + ("word " * 150) + "a coup was reported elsewhere."
    near = "Pakistan army chief Asim Munir was deposed in a coup, which have since been discredited."
    revs_far = [{"revid": 1, "timestamp": "2025-05-21T08:00:53Z", "content": far}]
    revs_near = [{"revid": 2, "timestamp": "2025-05-21T08:00:53Z", "content": near}]
    assert first_hit(revs_far, ["asim munir", "coup"]) is None
    assert first_hit(revs_near, ["asim munir", "coup"])["revid"] == 2
    assert mention_frame(near, "coup") == "mentioned_as_false"
    denied = "Pakistan army chief Asim Munir was deposed in a coup, which have since been discredited."
    stated = "Karachi (Port areas) – Naval assets placed on alert, unconfirmed reports of drone threats."
    assert mention_frame(denied, "coup") == "mentioned_as_false"
    assert mention_frame(stated, "Karachi") == "stated_as_fact"


def test_frame_uses_the_nearby_denial_not_an_earlier_name():
    from src.match import frame_and_snippet

    text = (
        "Asim Munir gave a speech about the army. "
        + ("pad " * 80)
        + "Pakistan army chief Asim Munir was deposed in a coup, which have since been discredited."
    )
    frame, _snippet = frame_and_snippet(text, ["asim munir", "coup"])
    assert frame == "mentioned_as_false"
