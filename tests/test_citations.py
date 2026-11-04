from src.citations import extract_urls, label_country, normalize_domain, snapshot_counts


def test_extract_cite_template_and_ignores_a_bare_url():
    text = (
        "See [https://www.reuters.com/world/foo Reuters] and "
        "{{cite web|url=https://dawn.com/news/1|title=x}}"
    )
    domains = extract_urls(text)
    assert "reuters.com" not in domains
    assert "dawn.com" in domains


def test_country_labels_are_conservative():
    assert label_country("dawn.com") == "PK"
    assert label_country("thehindu.com") == "IN"
    assert label_country("bbc.com") == "INTL"
    assert label_country("totally-unknown.example") == "UNK"
    assert label_country("edition.cnn.com") == "INTL"
    assert label_country("nation.com.pk") == "PK"
    assert label_country("theprint.in") == "IN"
    assert label_country("web.archive.org") == "NON_OUTLET"
    assert label_country("youtube.com") == "NON_OUTLET"
    assert label_country("example.co.in") == "IN"
    assert label_country("mfa.gov.af") == "NON_OUTLET"
    assert label_country("pib.gov.in") == "IN"


def test_snapshot_counts_a_repeated_domain_once():
    text = "<ref>https://dawn.com/a</ref> <ref>https://dawn.com/b</ref> {{cite web|url=https://www.bbc.com/c}}"
    counts = snapshot_counts(text)
    assert counts["unique_domains"] == 2
    assert counts["pk_count"] == 1
    assert counts["intl_count"] == 1
    assert counts["in_count"] == 0


def test_normalize_strips_www_and_junk():
    assert normalize_domain("https://www.bbc.com/news/x].") == "bbc.com"


def test_suffix_match_stops_at_a_dot():
    assert label_country("pratidintime.com") != "INTL"
    assert label_country("craft.com") == "UNK"
    assert label_country("microsoft.com") == "UNK"
    assert label_country("edition.cnn.com") == "INTL"
    assert label_country("newindianexpress.com") == "IN"
    assert label_country("english.aaj.tv") == "PK"


def test_archive_url_keeps_the_original_and_bare_urls_do_not_count():
    archived = '<ref>https://web.archive.org/web/20250509120000/https://www.bbc.com/news/x</ref>'
    bare = "See [https://www.reuters.com/world/foo Reuters] {{cite web|url=https://dawn.com/news/1|title=x}}"
    assert extract_urls(archived) == ["bbc.com"]
    assert "reuters.com" not in extract_urls(bare)
    assert "dawn.com" in extract_urls(bare)
