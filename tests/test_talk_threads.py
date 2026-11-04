"""Talk threads: nested replies, unsigned comments, outdents, and the event window."""

from src.preprocess import EditorMap
from src.talk_threads import coparticipation_edges, parse_comments, pseudonymized_edges, reply_edges

WINDOW = ("2025-04-22T00:00:00Z", "2025-06-30T23:59:59Z")

PAGE = """
== Jets ==
The page should say two jets. [[User:Ada|Ada]] ([[User talk:Ada|talk]]) 01:00, 8 May 2025 (UTC)
:No. [[User:Bea|Bea]] ([[User talk:Bea|talk]]) 02:00, 8 May 2025 (UTC)
::See the source. [[User:Cy|Cy]] ([[User talk:Cy|talk]]) 03:00, 8 May 2025 (UTC)
:I forgot the signature. 03:30, 8 May 2025 (UTC)
{{outdent}}
Different point. [[User:Dee|Dee]] ([[User talk:Dee|talk]]) 04:00, 8 May 2025 (UTC)
:Template sign. {{unsigned|Eve|05:00, 8 May 2025 (UTC)}}

== Later ==
After the window. [[User:Late|Late]] ([[User talk:Late|talk]]) 01:00, 1 August 2025 (UTC)
"""


def test_nested_reply_unsigned_outdent_and_window():
    parsed = parse_comments(PAGE, *WINDOW)
    comments = parsed["comments"]
    names = [row["user"] for row in comments]
    assert names == ["Ada", "Bea", "Cy", "Dee", "Eve"]
    assert parsed["unsigned"] == 1
    assert "Late" not in names
    edges = reply_edges(comments)
    assert ("Bea", "Ada") in edges
    assert ("Cy", "Bea") in edges
    assert ("Eve", "Dee") in edges
    assert all(edge[0] != "Dee" for edge in edges)
    pairs = coparticipation_edges(comments)
    assert ("Ada", "Bea") in pairs
    assert ("Ada", "Dee") in pairs
    assert all("Late" not in pair for pair in pairs)


def test_saved_edges_use_editor_ids(tmp_path):
    parsed = parse_comments(PAGE, *WINDOW)
    mapped = pseudonymized_edges(reply_edges(parsed["comments"]), EditorMap(path=tmp_path / "map.json").get)
    assert mapped
    assert all(a.startswith("Editor_") and b.startswith("Editor_") for a, b in mapped)
    blob = " ".join(f"{a} {b}" for a, b in mapped)
    assert "Ada" not in blob and "Bea" not in blob
