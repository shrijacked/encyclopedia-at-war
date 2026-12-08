import json
from pathlib import Path

import pytest

from src.language_pages import build_report, translation_fields
from src.readership import build_report as readership_report
from src.readership import merge_rows
from src import readership
from src.recurrence import (
    build_payload,
    is_similar,
    jaccard,
    reject_banned,
    scan_claims,
    select_claims,
)
from src.stance import (
    classify_stance,
    emotion_of,
    emotion_report,
    hypothesis_block,
    lock_status,
    sentiment_of,
    sentiment_window,
)
from src.textprep import neighbor_window, token_records, tokens
from src.topics import best_k, grounded_label, labeling_npmi, npmi_coherence, theme_phrases

ROOT = Path(__file__).resolve().parents[1]


def test_feedback_note_records_the_corrections():
    text = (ROOT / "docs/updates/PROF-FEEDBACK-2026-11-30.md").read_text(encoding="utf-8")
    assert "50.5 seconds" in text
    assert "28 minutes" in text
    assert "not a translation" in text
    assert "not_tested" in text
    assert "camp" in text.lower()


def test_readership_is_not_a_camp_and_skips_missing_views():
    assert not hasattr(readership, "national_camp")
    rows = [
        {"edition": "en", "title": "2025 Pahalgam attack", "views": "100", "edits": "40", "pageviews_error": ""},
        {"edition": "hi", "title": "पहलगाम हमला 2025", "views": "40", "edits": "10", "pageviews_error": ""},
        {"edition": "ur", "title": "پہلگام حملہ 2025ء", "views": "", "edits": "4", "pageviews_error": "missing"},
        {"edition": "en", "title": "Indian Air Force", "views": "80", "edits": "30", "pageviews_error": ""},
        {"edition": "hi", "title": "भारतीय वायुसेना", "views": "20", "edits": "25", "pageviews_error": ""},
        {"edition": "en", "title": "Pakistan Air Force", "views": "50", "edits": "30", "pageviews_error": ""},
        {"edition": "hi", "title": "पाकिस्तान वायुसेना", "views": "9", "edits": "9", "pageviews_error": ""},
        {"edition": "ur", "title": "پاک فضائیہ", "views": "12", "edits": "40", "pageviews_error": ""},
    ]
    report = readership_report(rows)
    assert report["camp_claim"] is False
    assert report["user_verified"] is False
    pahalgam = next(topic for topic in report["topics"] if topic["name"] == "Pahalgam")
    assert [row["edition"] for row in pahalgam["rows"]] == ["en", "hi"]
    assert all(row["views"] != 0 for row in pahalgam["rows"])
    hindi = next(row for row in pahalgam["rows"] if row["edition"] == "hi")
    assert hindi["thin_count"] is True
    air = next(row for row in report["topics"] if row["name"] == "Pakistan Air Force")
    hindi_air = next(row for row in air["rows"] if row["edition"] == "hi")
    assert hindi_air["thin_count"] is True
    assert "English above Hindi" in report["note"]
    assert "Urdu views above Hindi" in report["note"]
    assert "thin count" in report["note"]
    added = [{"edition": "en", "title": "Only in added", "views": "1", "edits": "1"}]
    merged = merge_rows(rows, added)
    assert any(row["title"] == "Only in added" for row in merged)


def test_negation_stays_and_a_missing_neighbor_is_empty():
    records = token_records("I am not unhappy")
    words = [row["text"] for row in records]
    assert "not" in words
    assert "unhappy" in words
    assert any(row["text"] == "not" and row["kept_negation"] for row in records)
    assert "not" in tokens("not unhappy")
    window = neighbor_window(["Only this."], 0)
    assert window["previous"] == ""
    assert window["next"] == ""
    assert window["target"] == "Only this."


def test_topic_label_comes_from_the_words_and_coherence_prefers_a_real_split():
    quotes = ["pahalgam tourists were killed in the valley."]
    assert "economy" not in theme_phrases(quotes)
    assert all(phrase in " ".join(quotes) for phrase in theme_phrases(quotes))
    label = grounded_label(["economy", "gdp", "market", "trade"], " ".join(quotes))
    assert label == "unlabeled_candidate"
    assert label != "economy"
    attack = ["pahalgam", "tourists", "killed", "valley"]
    talks = ["ceasefire", "trump", "talks", "night"]
    documents = [attack] * 20 + [talks] * 20
    coherent = npmi_coherence(documents, attack)
    mixed = npmi_coherence(documents, ["pahalgam", "ceasefire", "tourists", "trump"])
    assert coherent > mixed
    true_labels = [0] * 20 + [1] * 20
    shuffled = [index % 2 for index in range(40)]
    assert labeling_npmi(documents, true_labels, top_n=8) > labeling_npmi(documents, shuffled, top_n=8)
    fitted = best_k(documents, candidates=(1, 2), min_df=1, max_df=1.0)
    by_k = {row["requested_k"]: row["npmi"] for row in fitted["by_k"]}
    assert by_k[2] > by_k[1]


def test_stance_uses_the_target_and_stays_unsigned():
    neutral = "The page was saved."
    assert classify_stance(neutral, "India's strikes destroyed the port.", neutral) == "favors_indian_account"
    assert (
        classify_stance(neutral, "India's strikes did not destroy the port.", neutral)
        != "favors_indian_account"
    )
    supported = classify_stance("", "Trump supported the strikes.", "")
    opposed = classify_stance("", "Trump opposed the strikes.", "")
    assert supported != opposed
    angry = "The crowd was angry and furious."
    assert classify_stance(angry, "Pakistan's strikes destroyed the port.", "People were happy.") == (
        "favors_pakistani_account"
    )
    assert classify_stance("", "The weather was fine today.", "") == "not_about_the_conflict"
    assert (
        classify_stance("", "Pakistan claimed the port was destroyed and India called it a false report.", "")
        == "attributes_both_or_neither"
    )
    assert sentiment_of("not unhappy") != "negative"
    window = sentiment_window("The crowd was angry.", "The port is a harbor.", "")
    assert window["sentiment"] == "none"
    assert window["neighbor_sentiment"] == "negative"
    assert emotion_of("The crowd was angry.") == "anger"
    report = emotion_report([{"target": "The crowd was angry."}])
    assert report["selected_method"] is False
    assert report["role"] == "exploratory"
    block = hypothesis_block(False)
    assert block["status"] == "not_tested"
    assert block["hypothesis"] == "english_and_hindi_align_urdu_differs"
    with pytest.raises(ValueError):
        lock_status(False, "supported")


def test_recurrence_similarity_and_banned_words():
    left = "pakistani authorities admitted that karachi port sustained heavy damage"
    right = "pakistani authorities admitted karachi port sustained heavy damage"
    other = "on 10 may the two sides agreed to a ceasefire after talks"
    assert jaccard(left, right) >= 0.5
    assert is_similar(left, right)
    assert jaccard(left, other) < 0.5
    assert not is_similar(left, other)
    longevity = {
        "false_unchanged_seconds": [39, 208, 53, 48],
        "true_unchanged_seconds": [145, 152, 1104, 1689, 5014, 15762, 234430],
        "false_episodes": [
            {"line_id": "L020", "page": "2025 India–Pakistan conflict", "edition": "en", "holding_sentence": left},
            {"line_id": "L038", "page": "2025 India–Pakistan conflict", "edition": "en", "holding_sentence": "jf-17 admitted"},
        ],
        "true_episodes": [
            {"line_id": "T04", "page": "2025 India–Pakistan conflict", "holding_sentence": "india suspended the indus waters treaty."},
            {"line_id": "T10", "page": "2025 India–Pakistan conflict", "holding_sentence": "a ceasefire was mediated."},
            {"line_id": "T01", "page": "2025 India–Pakistan conflict", "holding_sentence": "one more sentence."},
            {"line_id": "T02", "page": "2025 India–Pakistan conflict", "holding_sentence": "should not be selected."},
        ],
    }
    chosen = select_claims(longevity)
    assert [row["line_id"] for row in chosen] == ["L020", "L038", "T04", "T10", "T01"]
    assert len(chosen) == 5
    payload = build_payload(longevity, [{"line_id": "L020"}], embeddings="not_computed")
    assert payload["status"] == "exploratory"
    assert payload["persistence_note"]["false_middle_seconds"] == 50.5
    assert payload["persistence_note"]["true_middle_minutes"] == 28
    reject_banned(payload)
    with pytest.raises(ValueError):
        reject_banned({"spread": 1})
    revisions = [
        {
            "timestamp": "t1",
            "sha1": "a",
            "content": "Pakistani authorities admitted that Karachi port sustained heavy damage. The sky was clear.",
        },
        {"timestamp": "t2", "sha1": "b", "content": "The sky was clear."},
        {
            "timestamp": "t3",
            "sha1": "c",
            "content": "Pakistani authorities admitted that Karachi port sustained heavy damage. The sky was clear.",
        },
    ]
    scanned = scan_claims(revisions, [{"line_id": "L020", "kind": "false", "patterns": [["karachi port", "heavy damage"]]}])
    assert scanned[0]["matched_revisions"] == 2
    assert len(scanned[0]["versions"]) == 1
    assert len(scanned[0]["same_string_returns"]) == 1


def test_shared_sources_are_not_a_translation():
    fields = translation_fields(jaccard=1.0, shared_domains=91, english_domains=91)
    assert fields["is_translation"] is False
    assert "reworded" in fields["note"]
    empty = translation_fields(first_save_citations=0)
    assert empty["is_translation"] is False
    assert "says nothing" in empty["note"]
    report = build_report([{"name": "war", "editions": [fields]}])
    assert report["user_verified"] is False
    text = json.dumps(report)
    assert "is_translation" in text
