from src.citations import extract_urls, label_country, normalize_domain


def test_extract_cite_and_bare_urls():
    text = (
        "See [https://www.reuters.com/world/foo Reuters] and "
        "{{cite web|url=https://dawn.com/news/1|title=x}}"
    )
    domains = extract_urls(text)
    assert "reuters.com" in domains
    assert "dawn.com" in domains


def test_country_labels_are_conservative():
    assert label_country("dawn.com") == "PK"
    assert label_country("thehindu.com") == "IN"
    assert label_country("bbc.com") == "INTL"
    assert label_country("totally-unknown.example") == "UNK"


def test_normalize_strips_www_and_junk():
    assert normalize_domain("https://www.bbc.com/news/x].") == "bbc.com"
