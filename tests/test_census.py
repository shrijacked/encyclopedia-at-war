"""Link extraction for the fact-check page census."""

from src.census import (
    soch_article_urls,
    altnews_article_urls,
    article_opening,
    body_claim_lines,
    boom_article_urls,
    boom_claim_review,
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


def test_soch_keeps_articles_and_drops_navigation():
    html = """
    <a href="https://www.sochfactcheck.com/about-us/">about</a>
    <a href="https://www.sochfactcheck.com/category/conflict/">cat</a>
    <a href="https://www.sochfactcheck.com/page/2/?s=operation+sindoor">next</a>
    <a href="https://www.sochfactcheck.com/fake-video-of-dg-isprs-speech-on-operation-sindoor-going-viral/">item</a>
    """
    assert soch_article_urls(html) == [
        "https://www.sochfactcheck.com/fake-video-of-dg-isprs-speech-on-operation-sindoor-going-viral/"
    ]


def test_soch_title_codes_the_three_known_mistakes():
    from src.runs.code_soch import code_title

    gaza = code_title("Gaza airstrikes passed off as Indian attack on Pakistan’s Bahawalpur")
    jet = code_title("Pakistan did not shoot down Indian jet in Bahawalpur after Pahalgam attack")
    pulwama = code_title("No, Pakistan did not admit to taking part in the Pulwama terror attack")
    assert gaza["falsity_scope"] == "artifact"
    assert gaza["in_survival_set"] is False
    assert jet["valence"] == "pro_pakistan"
    assert pulwama["valence"] == "pro_india"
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


def test_boom_claim_review_copies_the_labeled_claim():
    html = """
    <div itemtype="https://schema.org/ClaimReview" class="claim-review-block">
      <div class="claim-value"><span itemprop="reviewBody" class="value">Visuals show IAF officer Shivangi Singh captured by Pakistan</span></div>
      <div class="claim-value"><span class="heading">Claimed By : </span><span class="value">Social media posts</span></div>
      <div class="claim-value"><span class="heading">Fact Check : </span><span class="value">False</span></div>
    </div></article>
    """
    got = boom_claim_review(html)
    assert got["claim_text"] == "Visuals show IAF officer Shivangi Singh captured by Pakistan"
    assert got["claimed_by"] == "Social media posts"
    assert got["verdict"] == "False"


def test_article_opening_stops_before_related_stories():
    html = """
    <div class="article-body">
      <p>On the morning of May 7, the death of Qari Mohammad Iqbal became the focal point of news segments across media channels.</p>
      <p>Short.</p>
      <div class="related-articles"><p>Bengal bypolls: Suvendu Adhikari tells minorities to pass October 6 test to stay with government today.</p></div>
    </div>
    """
    paras = article_opening(html, limit=2)
    assert len(paras) == 1
    assert paras[0].startswith("On the morning of May 7")


def test_body_claim_lines_prefers_the_claim_review():
    html = """
    <div class="article-body"><h2>Not the claim</h2><p>A long enough opening paragraph that should not be used when a claim review exists here.</p></div>
    <div itemtype="https://schema.org/ClaimReview"><span itemprop="reviewBody" class="value">Visuals show a false event</span></div></article>
    """
    assert body_claim_lines(html) == ["Visuals show a false event"]


def test_body_claim_lines_keeps_each_claimed_paragraph_on_a_roundup():
    html = """
    <div class="article-body">
      <p>On May 9, several mainstream Indian news channels dramatically reported that the Indian Navy had destroyed Karachi port and aired it as breaking news.</p>
      <p>Zee News, News18 and others all claimed that Islamabad was under siege during the same night of fighting.</p>
      <div class="related-articles"><p>A later page claimed that an unrelated politician said something entirely different in another year.</p></div>
    </div>
    """
    lines = body_claim_lines(html)
    assert len(lines) == 2
    assert lines[0].startswith("On May 9")
    assert "Islamabad" in lines[1]


def test_published_date_and_window():
    html = '<meta property="article:published_time" content="2025-05-12T10:00:00+00:00">'
    assert published_date(html) == "2025-05-12"
    assert in_event_window("2025-05-12") is True
    assert in_event_window("2025-07-01") is False
    assert in_event_window("") is None
