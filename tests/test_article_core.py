from src.article_core import fulltext_core


def test_core_is_the_mutual_links_plus_the_seed():
    titles = fulltext_core(
        "2025 India–Pakistan conflict",
        ["Dassault Rafale", "India", "2025 Pahalgam attack"],
        ["Dassault Rafale", "Globalization", "2025 Pahalgam attack"],
    )
    assert titles == [
        "2025 India–Pakistan conflict",
        "2025 Pahalgam attack",
        "Dassault Rafale",
    ]
