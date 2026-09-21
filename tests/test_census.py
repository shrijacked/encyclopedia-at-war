"""Link extraction for the fact-check page census."""

from src.census import (
    altnews_article_urls,
    boom_article_urls,
    dfrac_article_urls,
    in_event_window,
    published_date,
)


def test_altnews_drops_nav_and_keeps_articles():
    html = """
    <a href="https://www.altnews.in/about/">about</a>
    <a href="https://www.altnews.in/author/shinjinee/">author</a>
    <a href="https://www.altnews.in/more-unrelated-clips-go-viral-as-state-of-karachi-after-operation-sindoor/">item</a>
    """
    urls = altnews_article_urls(html)
    assert urls == [
        "https://www.altnews.in/more-unrelated-clips-go-viral-as-state-of-karachi-after-operation-sindoor/"
    ]


def test_boom_keeps_conflict_fact_checks_only():
    html = """
    <a href="/fact-check/politics">nav</a>
    <a href="/fact-check/viral-photo-operation-sindoor-iaf-rafale-squadron-leader-rohit-kataria-death-fact-check-28571">item</a>
    <a href="/fact-check/unrelated-celebrity-rumour-99999">other</a>
    """
    urls = boom_article_urls(html)
    assert urls == [
        "https://www.boomlive.in/fact-check/viral-photo-operation-sindoor-iaf-rafale-squadron-leader-rohit-kataria-death-fact-check-28571"
    ]


def test_dfrac_keeps_apr_through_jun_2025():
    html = """
    <a href="https://dfrac.org/en/2025/05/07/old-nasr-missile-test-falsely-shared-as-a-pakistan-strike-on-india/">a</a>
    <a href="https://dfrac.org/en/2026/04/24/fact-check-later/">b</a>
    <a href="https://dfrac.org/en/2025/07/02/after-window/">c</a>
    """
    urls = dfrac_article_urls(html)
    assert urls == [
        "https://dfrac.org/en/2025/05/07/old-nasr-missile-test-falsely-shared-as-a-pakistan-strike-on-india/"
    ]


def test_published_date_and_window():
    html = '<meta property="article:published_time" content="2025-05-12T10:00:00+00:00">'
    assert published_date(html) == "2025-05-12"
    assert in_event_window("2025-05-12") is True
    assert in_event_window("2025-07-01") is False
    assert in_event_window("") is None
