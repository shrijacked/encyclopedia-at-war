from pathlib import Path


def test_the_h2d_amendment_is_dated():
    text = Path("docs/design/RQ-DATA-MAP.md").read_text()
    assert "Amendment, 5 November 2026" in text
    start = text.index("**H2d")
    window = text[start : start + 2500]
    assert "Amendment, 5 November 2026" in window
