"""Which section of a Wikipedia page a character offset sits in.

Text before the first heading is the lead. A nested heading replaces the
parent for the text under it. The Urdu list is an unsigned draft.
"""

from __future__ import annotations

import re

_HEADING = re.compile(r"^(={2,6})([^=\n]+)\1\s*$", re.M)

# Exact Hindi headings read for this draft. Urdu is not in this table.
_HI_DRAFT = {
    "पृष्ठभूमि": "pahalgam",
    "कालक्रम": "strikes",
    "7 मई": "strikes",
    "8 मई": "strikes",
    "9 मई": "strikes",
    "10 मई": "strikes",
    "11 मई": "strikes",
    "हवाई झड़पें": "air_war",
    "संघर्ष विराम": "ceasefire",
    "सहमति": "ceasefire",
    "उल्लंघन के आरोप": "ceasefire",
    "प्रतिक्रियाएं": "leaders",
    "शामिल देश": "leaders",
    "अंतर्राष्ट्रीय सर्वोच्च निकाय": "ceasefire",
    "अंतराष्ट्रीय": "ceasefire",
    "हमला": "pahalgam",
    "हिंदू पर्यटक पर लक्षित हमला": "pahalgam",
    "हताहत": "pahalgam",
    "घायल व्यक्तियों की सूची": "pahalgam",
    "जाँच": "pahalgam",
    "घरेलू प्रतिक्रिया": "leaders",
    "भारत सरकार की प्रतिक्रिया": "leaders",
    "प्रतिक्रियाएँ": "leaders",
    "अंतर्राष्ट्रीय प्रतिक्रियाएँ": "ceasefire",
    "प्रतिक्रिया": "leaders",
}

# Exact Urdu headings on the war page and the Pahalgam page. Unsigned draft.
# Notes, references, and see-also are left untyped.
_UR_SKIP = {"حواشی", "حوالہ جات", "بیرونی روابط", "مزید دیکھیے"}
_UR_DRAFT = {
    "پس منظر": "pahalgam",
    "واقعات": "strikes",
    "7 مئی": "strikes",
    "8 مئی": "strikes",
    "9 مئی": "strikes",
    "10 مئی": "strikes",
    "11 مئی": "strikes",
    "12 مئی": "strikes",
    "خسائر": "strikes",
    "بھارت": "strikes",
    "پاکستان": "strikes",
    "فضائی جھڑپیں": "air_war",
    "تجزیہ": "air_war",
    "اثر": "strikes",
    "جنگ بندی": "ceasefire",
    "معاہدہ": "ceasefire",
    "مبینہ جوہری کشیدگی": "strikes",
    "خلاف ورزیوں کے الزامات": "ceasefire",
    "رد عمل": "leaders",
    "شریک فریق": "leaders",
    "مافوق القومی ادارے": "ceasefire",
    "بین الاقوامی": "ceasefire",
    "حملہ": "pahalgam",
    "جانی نقصانات": "pahalgam",
}

# First match wins. The lead is not in this list.
_HEADING_RULES = (
    ("air_war", ("aircraft", "aviation", "aerial", "air force", "drone")),
    ("ceasefire", ("ceasefire", "diplomacy", "peace process", "international reaction")),
    ("pahalgam", ("pahalgam", "attack", "background", "prelude")),
    ("leaders", ("statement", "reaction", "leader")),
    ("strikes", ("military", "operation", "strike", "timeline", "combat", "campaign", "belligerent")),
)


def heading_at(wikitext: str, offset: int) -> dict:
    """The heading in force at `offset`. The lead has level 0."""
    current = {"title": "Lead", "level": 0, "start": 0}
    if not wikitext:
        return current
    for match in _HEADING.finditer(wikitext):
        if match.start() > offset:
            break
        current = {
            "title": match.group(2).strip(),
            "level": len(match.group(1)),
            "start": match.start(),
        }
    return current


def event_type_for_heading(title: str, edition: str) -> dict:
    """English keywords, plus explicit Hindi and Urdu lists.

    Both lists are drafts. user_verified is false. An Urdu heading that is
    not in the list still needs a reader.
    """
    if edition == "ur":
        if title in _UR_SKIP:
            return {
                "event_type": None,
                "needs_reader": False,
                "note": "Notes, references, or see-also. Unsigned draft.",
            }
        if title in _UR_DRAFT:
            return {
                "event_type": _UR_DRAFT[title],
                "needs_reader": False,
                "note": "Urdu heading draft. user_verified is false.",
            }
        return {"event_type": None, "needs_reader": True, "note": "Urdu heading. Not in the draft."}
    if edition == "hi" and title in _HI_DRAFT:
        return {
            "event_type": _HI_DRAFT[title],
            "needs_reader": False,
            "note": "Hindi heading draft. user_verified is false.",
        }
    lowered = (title or "").lower().strip()
    if re.fullmatch(r"\d{1,2}\s+may", lowered) or lowered in {
        "agreement",
        "accusations of violations",
    }:
        event = "strikes" if "may" in lowered else "ceasefire"
        return {
            "event_type": event,
            "needs_reader": False,
            "note": "Dated fighting day, or the ceasefire agreement. user_verified is false.",
        }
    if not title or title == "Lead":
        return {
            "event_type": None,
            "needs_reader": False,
            "note": "The lead mixes several events, so it is not one type.",
        }
    for event_type, words in _HEADING_RULES:
        if any(word in lowered for word in words):
            return {
                "event_type": event_type,
                "needs_reader": False,
                "note": "Keyword draft. user_verified is false.",
            }
    return {"event_type": None, "needs_reader": False, "note": "No keyword matched. Left unassigned."}


def first_diff_offset(before: str, after: str) -> int:
    """Where two texts first disagree. Equal texts report the shared length."""
    limit = min(len(before), len(after))
    for index in range(limit):
        if before[index] != after[index]:
            return index
    return limit
