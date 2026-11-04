"""Talk-page threads: who replied to whom.

A comment is signed when it ends with a user link or an {{unsigned}} template
and a UTC timestamp. The reply target is the nearest earlier comment in the
same thread with a smaller indent. An {{outdent}} with no leading colons is a
new top-level comment. Comments outside the event window are dropped.
Usernames stay in the returned rows. The caller pseudonymizes before writing.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone

_HEADING = re.compile(r"(?m)^(=+)([^=\n]+)=+\s*$")
_TIMESTAMP = re.compile(
    r"(\d{1,2}):(\d{2}),\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})\s*\(UTC\)"
)
_USER = re.compile(
    r"\[\[(?:User(?:[ _]talk)?|Special:Contributions)/?:?\s*([^\]|#]+)",
    re.I,
)
_UNSIGNED = re.compile(r"\{\{\s*unsigned(?:IP)?\s*\|\s*([^|}]+)", re.I)
_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
}


def _stamp(match: re.Match) -> str | None:
    month = _MONTHS.get(match.group(4).lower())
    if month is None:
        return None
    try:
        moment = datetime(
            int(match.group(5)), month, int(match.group(3)),
            int(match.group(1)), int(match.group(2)), tzinfo=timezone.utc,
        )
    except ValueError:
        return None
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _indent(fragment: str) -> int:
    for line in fragment.splitlines():
        if not line.strip():
            continue
        stripped = line.lstrip()
        lowered = stripped.lower()
        if lowered.startswith("{{outdent") or lowered.startswith("{{od"):
            return 0
        marks = 0
        for char in stripped:
            if char not in ":*#":
                break
            marks += 1
        return marks
    return 0


def _user(fragment: str) -> str | None:
    tail = fragment[-600:]
    unsigned = _UNSIGNED.search(tail)
    if unsigned:
        return unsigned.group(1).strip().replace("_", " ")
    found = _USER.findall(tail)
    if not found:
        return None
    return found[-1].strip().replace("_", " ")


def _threads(wikitext: str) -> list[tuple[str, str]]:
    marks = list(_HEADING.finditer(wikitext or ""))
    if not marks:
        return [("page", wikitext or "")]
    rows = []
    for index, mark in enumerate(marks):
        end = marks[index + 1].start() if index + 1 < len(marks) else len(wikitext)
        rows.append((mark.group(2).strip(), wikitext[mark.end():end]))
    return rows


def parse_comments(wikitext: str, start: str, end: str) -> dict:
    """Comments inside [start, end]. Unsigned comments are counted and dropped."""
    comments = []
    unsigned = 0
    for thread, body in _threads(wikitext):
        stamps = list(_TIMESTAMP.finditer(body))
        previous = 0
        for stamp in stamps:
            fragment = body[previous:stamp.end()]
            previous = stamp.end()
            moment = _stamp(stamp)
            user = _user(fragment)
            if moment is None:
                continue
            if not (start <= moment <= end):
                continue
            if not user:
                unsigned += 1
                continue
            comments.append(
                {
                    "thread": thread,
                    "user": user,
                    "timestamp": moment,
                    "indent": _indent(fragment),
                }
            )
    for index, comment in enumerate(comments):
        target = None
        for earlier in range(index - 1, -1, -1):
            other = comments[earlier]
            if other["thread"] != comment["thread"]:
                break
            if other["indent"] < comment["indent"]:
                target = earlier
                break
        comment["reply_to"] = target
    return {"comments": comments, "unsigned": unsigned}


def combine_pages(pages: list[list[dict]]) -> list[dict]:
    """Join per-page comment lists.

    `reply_to` is an index into its own page. Copying the pages together
    without remapping would point a reply at the wrong page. A comment with
    the same person and timestamp on a second page is a copy and is dropped.
    """
    seen = set()
    combined = []
    for comments in pages:
        local = []
        index_map = {}
        for index, comment in enumerate(comments):
            key = (comment.get("user"), comment.get("timestamp"))
            if key in seen:
                continue
            seen.add(key)
            index_map[index] = len(local)
            local.append(dict(comment))
        base = len(combined)
        for index, comment in enumerate(comments):
            if index not in index_map:
                continue
            row = local[index_map[index]]
            target = comment.get("reply_to")
            if target in index_map:
                row["reply_to"] = base + index_map[target]
            else:
                row["reply_to"] = None
            combined.append(row)
    return combined


def reply_edges(comments: list[dict]) -> list[tuple[str, str]]:
    """Directed: the author of a comment replied to the earlier comment's author."""
    edges = []
    for comment in comments:
        target = comment.get("reply_to")
        if target is None:
            continue
        other = comments[target]["user"]
        if other and other != comment["user"]:
            edges.append((comment["user"], other))
    return edges


def pseudonymized_edges(pairs: list[tuple[str, str]], editor_of) -> list[tuple[str, str]]:
    """Map raw usernames to Editor_ ids. Drop a pair the map cannot name."""
    out = []
    for left, right in pairs:
        a = editor_of(left)
        b = editor_of(right)
        if a and b and a != b and a.startswith("Editor_") and b.startswith("Editor_"):
            out.append((a, b))
    return out


def coparticipation_edges(comments: list[dict]) -> list[tuple[str, str]]:
    """Undirected pair of distinct editors who both wrote in the same thread."""
    by_thread: dict[str, list[str]] = {}
    for comment in comments:
        by_thread.setdefault(comment["thread"], [])
        if comment["user"] not in by_thread[comment["thread"]]:
            by_thread[comment["thread"]].append(comment["user"])
    edges = []
    for users in by_thread.values():
        for i, left in enumerate(users):
            for right in users[i + 1:]:
                edges.append((left, right))
    return edges
