from src.runs.hiur_patterns import attested_spellings, first_attested


def test_a_pattern_is_kept_only_when_the_sentence_contains_every_word():
    revisions = [
        {"timestamp": "t1", "content": "जयपुर एक शहर है।"},
        {"timestamp": "t2", "content": "Explosions were reported at Jaipur airport after the strike."},
    ]
    found = first_attested(revisions, [["jaipur", "airport"], ["jaipur", "blast"]])
    assert found is not None
    assert found["patterns"] == [["jaipur", "airport"]]
    assert found["timestamp"] == "t2"
    assert "jaipur airport" in found["sentence"]


def test_a_wikilink_spelling_is_kept_only_when_the_sentence_has_it():
    linked = "[[Jaipur|जयपुर]] हवाई अड्डे पर विस्फोट।"
    assert "जयपुर" in attested_spellings(linked, "jaipur")
    assert attested_spellings("एक साधारण वाक्य।", "jaipur") == set()
    image = "[[File:x|thumb|300px|leaders in Delhi]]"
    assert attested_spellings(image, "delhi") == set()
    found = first_attested(
        [{"timestamp": "t", "content": linked}],
        [["जयपुर"]],
    )
    assert found is not None
    assert "जयपुर" in found["sentence"]


def test_a_name_with_no_sentence_is_not_a_pattern():
    revisions = [{"timestamp": "t1", "content": "The page talks about the ceasefire."}]
    assert first_attested(revisions, [["hazira"]]) is None
