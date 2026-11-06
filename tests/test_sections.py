from src.sections import event_type_for_heading, first_diff_offset, heading_at
from src.week7 import cell_is_published, side_relation


PAGE = """Lead sentence about the war.
== Background ==
The attack happened in Pahalgam.
=== Aerial engagements ===
Jets were discussed here.
== Ceasefire ==
The fighting stopped.
"""


def test_text_before_the_first_heading_is_the_lead():
    found = heading_at(PAGE, 10)
    assert found["title"] == "Lead"
    assert found["level"] == 0


def test_a_nested_heading_wins_over_its_parent():
    offset = PAGE.index("Jets were discussed")
    found = heading_at(PAGE, offset)
    assert found["title"] == "Aerial engagements"
    assert found["level"] == 3


def test_a_renamed_heading_returns_the_new_name():
    old = "== Military actions ==\nOld text."
    new = "== Operation Sindoor ==\nOld text."
    offset = old.index("Old text")
    assert heading_at(old, offset)["title"] == "Military actions"
    assert heading_at(new, offset)["title"] == "Operation Sindoor"


def test_a_hindi_ceasefire_heading_is_drafted_and_urdu_uses_its_draft():
    assert event_type_for_heading("संघर्ष विराम", "hi")["event_type"] == "ceasefire"
    assert event_type_for_heading("7 May", "en")["event_type"] == "strikes"
    assert event_type_for_heading("فضائی جھڑپیں", "ur")["event_type"] == "air_war"
    assert event_type_for_heading("تجزیہ", "ur")["event_type"] is None
    assert event_type_for_heading("جنگ بندی", "ur")["event_type"] == "ceasefire"
    references = event_type_for_heading("حوالہ جات", "ur")
    assert references["event_type"] is None
    assert references["needs_reader"] is False


def test_urdu_headings_are_not_classified():
    found = event_type_for_heading("کراچی", "ur")
    assert found["event_type"] is None
    assert found["needs_reader"] is True


def test_the_lead_is_not_forced_into_one_event():
    assert event_type_for_heading("Lead", "en")["event_type"] is None
    assert event_type_for_heading("Aerial engagements", "en")["event_type"] == "air_war"


def test_the_first_difference_marks_where_a_revert_starts():
    assert first_diff_offset("abcdef", "abXdef") == 2
    assert first_diff_offset("same", "same") == 4


def test_hindi_pairs_with_india_and_english_is_not_a_side():
    assert side_relation("hi", "IN") == "own"
    assert side_relation("hi", "PK") == "other"
    assert side_relation("ur", "PK") == "own"
    assert side_relation("ur", "IN") == "other"
    assert side_relation("en", "IN") == "not_a_side_claim"
    assert side_relation("hi", "INTL") == "international"
    assert side_relation("hi", "UNK") == "unknown"


def test_the_gate_chart_rows_have_no_country_split():
    from src.runs.sourcing_by_type import cell_gate_rows

    rows = cell_gate_rows([
        {"edition": "ur", "event_type": "unassigned", "counts": {"own": 14, "other": 29, "international": 38, "unknown": 29}, "published": False},
    ])
    assert rows == [{
        "edition": "ur",
        "event_type": "unassigned",
        "n_labelled": 81,
        "n_unknown": 29,
        "unknown_share": 29 / 110,
        "published": False,
    }]
    assert "own" not in rows[0]


def test_stored_hindi_and_urdu_pages_are_counted_and_other_english_pages_are_not():
    from src.runs.sourcing_by_type import source_pages

    pages = source_pages()
    assert ("en", "2025 India–Pakistan conflict") in pages
    assert ("hi", "नरेन्द्र मोदी") in pages
    assert ("en", "Dassault Rafale") not in pages
    assert sum(1 for edition, _title in pages if edition == "hi") > 2
    assert sum(1 for edition, _title in pages if edition == "ur") > 2


def test_a_cell_under_twenty_labelled_refs_is_not_published():
    assert cell_is_published(19, 0) is False
    assert cell_is_published(20, 4) is True
    assert cell_is_published(20, 5) is False
