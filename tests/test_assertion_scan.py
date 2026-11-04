from src.match import assertion_code
from src.runs.assertion_scan import STATEMENTS, clip_window


def test_clip_window_does_not_read_the_next_revision():
    data = (
        '"timestamp": "2025-05-10T14:18:00Z", "comment": "add", "content": '
        '"[[Shehbaz Sharif]] was prime minister."}, '
        '{"revid": 2, "timestamp": "2025-05-10T14:22:22Z", "comment": "no one was defeated", '
        '"content": "other"}'
    )
    at = data.find("Shehbaz")
    window = clip_window(data, at, before=500, after=700)
    assert "Shehbaz" in window
    assert "defeated" not in window


def test_hindi_and_urdu_patterns_catch_their_own_wording():
    row = next(item for item in STATEMENTS if item["line_id"] == "L020")
    hindi = "भारतीय नौसेना ने कराची बंदर को भारी क्षति पहुंचाई।"
    urdu = "بھارتی بحریہ نے کراچی بندرگاہ کو شدید نقصان پہنچایا۔"
    assert assertion_code(hindi, row["patterns_hi"]) == "asserted"
    assert assertion_code(urdu, row["patterns_ur"]) == "asserted"
    assert assertion_code(hindi, row["patterns"]) == ""
    attributed = "पाकिस्तान के अनुसार कराची बंदर को भारी क्षति हुई।"
    assert assertion_code(attributed, row["patterns_hi"]) == "attributed"
