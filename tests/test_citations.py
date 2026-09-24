from src.citations import extract_urls, label_country, normalize_domain, snapshot_counts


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
    assert label_country("edition.cnn.com") == "INTL"
    assert label_country("nation.com.pk") == "PK"
    assert label_country("theprint.in") == "IN"
    assert label_country("web.archive.org") == "UNK"
    assert label_country("youtube.com") == "UNK"


def test_snapshot_counts_a_repeated_domain_once():
    text = "https://dawn.com/a https://dawn.com/b https://www.bbc.com/c"
    counts = snapshot_counts(text)
    assert counts["unique_domains"] == 2
    assert counts["pk_count"] == 1
    assert counts["intl_count"] == 1
    assert counts["in_count"] == 0


def test_normalize_strips_www_and_junk():
    assert normalize_domain("https://www.bbc.com/news/x].") == "bbc.com"
