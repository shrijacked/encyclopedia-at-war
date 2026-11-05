"""Sentence lifetimes on a Wikipedia page.

A wording change ends a sentence. A change that sits only inside a reference
does not. A sentence that disappears and comes back is a new episode.
Reading a raw file yields one revision at a time, so the 471 MB English
history is never one parsed object.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import mwparserfromhell

# Latin stops need a following space, so "3.14" and "11:30" stay intact.
# Hindi danda and Urdu full stop end a sentence even when the next word is flush.
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+|(?<=[।۔])")


def plain_sentences(wikitext: str | None) -> list[str]:
    """Sentences with references and citation templates removed.

    None means the revision has no stored text. That is not an empty page.
    """
    if wikitext is None:
        return []
    wikitext = re.sub(r"^=+[^=\n]+=+\s*$", "", wikitext, flags=re.M)
    code = mwparserfromhell.parse(wikitext)
    for tag in list(code.filter_tags()):
        if str(tag.tag).strip().lower() == "ref":
            try:
                code.remove(tag)
            except ValueError:
                pass
    for tmpl in list(code.filter_templates()):
        name = str(tmpl.name).strip().lower()
        if name.startswith("cite") or name in {"efn", "sfn"}:
            try:
                code.remove(tmpl)
            except ValueError:
                pass
    text = code.strip_code(normalize=True, collapse=True)
    text = re.sub(r"\[\s*[^\]\s]{1,3}\s*\]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    out = []
    for part in _SENTENCE_END.split(text):
        norm = re.sub(r"\s+", " ", part).strip().lower()
        if norm and re.search(r"[.!?।۔]$", norm):
            out.append(norm)
    return out


def sentence_lifetimes(revisions: list[tuple[str, str | None]], page_starts_here: bool = False) -> list[dict]:
    """One episode per stretch where a sentence is continuously present.

    `revisions` is (timestamp, wikitext) in time order. A None wikitext is
    skipped: missing text is not a deletion. A sentence still present on the
    last revision is censored. `returned` is true when an earlier episode of
    the same sentence already closed. `page_starts_here` means the first
    stored text is the page being created, so those sentences were added then.
    """
    sets: list[tuple[str, set[str] | None]] = []
    for ts, text in revisions:
        if text is None:
            sets.append((ts, None))
        else:
            sets.append((ts, set(plain_sentences(text))))
    return lifetimes_from_sets(sets, page_starts_here=page_starts_here)


def lifetimes_from_sets(
    revisions: list[tuple[str, set[str] | None]], page_starts_here: bool = False
) -> list[dict]:
    """Same episodes as `sentence_lifetimes`, from sets already parsed."""
    open_eps: dict[str, dict] = {}
    finished: list[dict] = []
    seen_closed: set[str] = set()
    first_ts = None
    for ts, current in revisions:
        if current is None:
            continue
        if first_ts is None:
            first_ts = ts
        for sentence in list(open_eps):
            if sentence not in current:
                ep = open_eps.pop(sentence)
                ep["removed_at"] = ts
                ep["censored"] = False
                finished.append(ep)
                seen_closed.add(sentence)
        for sentence in current:
            if sentence in open_eps:
                continue
            open_eps[sentence] = {
                "sentence": sentence,
                "inserted_at": ts,
                "removed_at": None,
                "censored": True,
                "left_censored": ts == first_ts and not page_starts_here,
                "returned": sentence in seen_closed,
            }
    finished.extend(open_eps.values())
    return finished


def iter_revisions(path: Path):
    """Yield revision dicts from a stored page file, one at a time.

    The file is one JSON object. This walks the `revisions` array with
    `JSONDecoder.raw_decode` and does not build a dict of every revision.
    """
    decoder = json.JSONDecoder()
    with path.open(encoding="utf-8") as handle:
        buf = ""
        started = False
        while True:
            chunk = handle.read(1024 * 1024)
            if chunk:
                buf += chunk
            if not started:
                at = buf.find('"revisions"')
                if at < 0:
                    buf = buf[-32:]
                    if not chunk:
                        return
                    continue
                bracket = buf.find("[", at)
                if bracket < 0:
                    if not chunk:
                        return
                    continue
                buf = buf[bracket + 1 :]
                started = True
            while True:
                buf = buf.lstrip()
                if not buf:
                    break
                if buf[0] == "]":
                    return
                if buf[0] == ",":
                    buf = buf[1:]
                    continue
                try:
                    obj, end = decoder.raw_decode(buf)
                except json.JSONDecodeError:
                    break
                if isinstance(obj, dict):
                    yield obj
                buf = buf[end:]
            if not chunk:
                return
