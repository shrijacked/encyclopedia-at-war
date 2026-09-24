"""Editor pseudonymization, bot drop, revert flags. Mapping file is gitignored."""

from __future__ import annotations

import json
import re
from pathlib import Path

from src.config import DERIVED, REVERT_SUMMARY_RE

_REVERT_RE = re.compile(REVERT_SUMMARY_RE)
_MAP_PATH = DERIVED / "editor_map.json"


def is_bot(username: str | None, tags: list[str] | None = None) -> bool:
    if not username:
        return False
    tags = tags or []
    if any(t.lower() == "bot" for t in tags):
        return True
    return username.endswith("bot") or username.endswith("Bot") or "bot" in username.lower() and username.lower().endswith("bot")


def looks_like_bot_name(username: str | None) -> bool:
    if not username:
        return False
    return "bot" in username.lower()


def is_revert_summary(comment: str | None) -> bool:
    if not comment:
        return False
    return bool(_REVERT_RE.search(comment))


def summary_is_content_revert(comment: str | None) -> bool:
    """A content revert, after reading the summary.

    A page move or a protection is not one, unless the summary itself says revert.
    """
    if not comment or not comment.strip():
        return False
    if re.search(r"(?i)\bmoved page\b", comment) and not re.search(r"(?i)\brevert", comment):
        return False
    if re.search(r"(?i)\bProtected\b", comment) and not is_revert_summary(comment):
        return False
    if re.search(r"(?i)\b(restored revision|self[- ]revert)\b", comment):
        return True
    return is_revert_summary(comment)


class EditorMap:
    """Stable Editor_001… assignment. Never write raw names into derived tables."""

    def __init__(self, path: Path = _MAP_PATH):
        self.path = path
        self._fwd: dict[str, str] = {}
        self._n = 0
        if path.exists():
            raw = json.loads(path.read_text())
            self._fwd = raw.get("fwd", {})
            self._n = raw.get("n", 0)

    def get(self, username: str | None) -> str | None:
        if not username:
            return None
        if username not in self._fwd:
            self._n += 1
            self._fwd[username] = f"Editor_{self._n:03d}"
        return self._fwd[username]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({"fwd": self._fwd, "n": self._n}, indent=2))


def sha1_identity_reverts(revisions: list[dict]) -> list[dict]:
    """Detect identity reverts: current sha1 equals some earlier sha1, like mwreverts.

    Returns edges: {reverter, reverted, rev_id, parent_rev_id, timestamp}.
    `reverted` is the user of the first revision after the restored sha1
    that changed the hash (the edit being undone), when identifiable.
    """
    seen: dict[str, int] = {}
    edges = []
    for i, rev in enumerate(revisions):
        sha = rev.get("sha1")
        if not sha:
            continue
        if sha in seen:
            restored_idx = seen[sha]
            # the edit being reverted is the last different-sha revision
            reverted_user = None
            for j in range(i - 1, restored_idx, -1):
                if revisions[j].get("sha1") != sha:
                    reverted_user = revisions[j].get("user")
                    break
            edges.append(
                {
                    "reverter": rev.get("user"),
                    "reverted": reverted_user,
                    "rev_id": rev.get("revid"),
                    "timestamp": rev.get("timestamp"),
                    "method": "sha1_identity",
                }
            )
        else:
            seen[sha] = i
    return edges


def confirm_identity_revert(revisions: list[dict], edge: dict) -> bool:
    """True when this revision's sha1 already appeared earlier in the same list."""
    target = None
    for i, rev in enumerate(revisions):
        if rev.get("revid") == edge.get("rev_id"):
            target = i
            break
    if target is None:
        return False
    sha = revisions[target].get("sha1")
    if not sha:
        return False
    return any(revisions[j].get("sha1") == sha for j in range(target))


def audit_identity_reverts(revisions: list[dict], limit: int = 100) -> dict:
    """Check SHA1 reverts against the revision list. Not a human hand-label.

    The sample is the earliest `limit` identity reverts by timestamp.
    """
    edges = sorted(sha1_identity_reverts(revisions), key=lambda e: e.get("timestamp") or "")
    sample = edges[:limit]
    by_id = {rev.get("revid"): rev for rev in revisions}
    rows = []
    for edge in sample:
        rev = by_id.get(edge.get("rev_id")) or {}
        rows.append(
            {
                "rev_id": edge.get("rev_id"),
                "timestamp": edge.get("timestamp"),
                "sha1_confirmed": confirm_identity_revert(revisions, edge),
                "summary_says_revert": is_revert_summary(rev.get("comment")),
            }
        )
    summary_flags = sum(1 for rev in revisions if is_revert_summary(rev.get("comment")))
    summary_also_sha = 0
    sha_ids = {edge.get("rev_id") for edge in edges}
    for rev in revisions:
        if rev.get("revid") in sha_ids and is_revert_summary(rev.get("comment")):
            summary_also_sha += 1
    confirmed = sum(1 for row in rows if row["sha1_confirmed"])
    both = sum(1 for row in rows if row["sha1_confirmed"] and row["summary_says_revert"])
    return {
        "sample_size": len(rows),
        "sha1_confirmed": confirmed,
        "sample_also_summary": both,
        "identity_reverts_in_list": len(edges),
        "summary_flags_in_list": summary_flags,
        "summary_flags_that_are_identity": summary_also_sha,
        "rows": rows,
        "note": (
            "Machine check that each sampled identity revert restores an earlier sha1. "
            "Not a student hand-label. Edit summaries are not copied, so usernames in "
            "comments are not written out."
        ),
    }
