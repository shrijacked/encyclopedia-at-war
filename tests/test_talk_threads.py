"""Talk threads: nested replies, unsigned comments, outdents, and the event window."""

from src.preprocess import EditorMap
from src.talk_threads import combine_pages, coparticipation_edges, parse_comments, pseudonymized_edges, reply_edges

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
    assert ("Bea", "Ada") in reply_edges(parse_comments(
        "== Vote ==\nQuestion. [[User:Ada|Ada]] ([[User talk:Ada|talk]]) 01:00, 8 May 2025 (UTC)\n"
        "* Support. [[User:Bea|Bea]] ([[User talk:Bea|talk]]) 02:00, 8 May 2025 (UTC)\n",
        *WINDOW,
    )["comments"])
    assert all(edge[0] != "Dee" for edge in edges)
    pairs = coparticipation_edges(comments)
    assert ("Ada", "Bea") in pairs
    assert ("Ada", "Dee") in pairs
    assert all("Late" not in pair for pair in pairs)


def test_pages_do_not_point_replies_at_each_other():
    page_one = [
        {"user": "Ada", "timestamp": "t1", "thread": "A", "indent": 0, "reply_to": None},
        {"user": "Bea", "timestamp": "t2", "thread": "A", "indent": 1, "reply_to": 0},
    ]
    page_two = [
        {"user": "Ada", "timestamp": "t1", "thread": "A", "indent": 0, "reply_to": None},
        {"user": "Cy", "timestamp": "t3", "thread": "B", "indent": 0, "reply_to": None},
        {"user": "Dee", "timestamp": "t4", "thread": "B", "indent": 1, "reply_to": 1},
    ]
    edges = reply_edges(combine_pages([page_one, page_two]))
    assert ("Bea", "Ada") in edges
    assert ("Dee", "Cy") in edges
    assert ("Dee", "Ada") not in edges
    assert sum(1 for edge in edges if "Ada" in edge and edge[0] == "Bea") == 1


def test_saved_edges_use_editor_ids(tmp_path):
    parsed = parse_comments(PAGE, *WINDOW)
    mapped = pseudonymized_edges(reply_edges(parsed["comments"]), EditorMap(path=tmp_path / "map.json").get)
    assert mapped
    assert all(a.startswith("Editor_") and b.startswith("Editor_") for a, b in mapped)
    blob = " ".join(f"{a} {b}" for a, b in mapped)
    assert "Ada" not in blob and "Bea" not in blob
