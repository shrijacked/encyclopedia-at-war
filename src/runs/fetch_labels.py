"""Country signs for every editor who has a revert tie.

A sign is public editing on another language Wikipedia, at least 5 edits.
It is not a nationality. Editing Urdu does not mean the person is Pakistani.
The output has Editor_ ids only. Usernames stay in the gitignored editor map.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import DERIVED
from src.mediawiki import api_query
from src.preprocess import EditorMap
from src.runs.camp_test_v2 import INDIC, MIN_EDITS, PK_WIKIS

EDGES = DERIVED / "rq1_v2" / "rq1_v2_revert_edges.csv"
OUT = DERIVED / "rq1_v2" / "editor_labels.json"


def sign_from_merged(merged: list[dict]) -> dict:
    counts = {row.get("wiki"): row.get("editcount") or 0 for row in merged}
    india = sorted(wiki for wiki in INDIC if counts.get(wiki, 0) >= MIN_EDITS)
    pakistan = sorted(wiki for wiki in PK_WIKIS if counts.get(wiki, 0) >= MIN_EDITS)
    if india and not pakistan:
        label, rule = "india", "indian_language_wiki"
    elif pakistan and not india:
        label, rule = "pakistan", "pakistani_language_wiki"
    elif india and pakistan:
        label, rule = "unknown", "both_language_groups"
    else:
        label, rule = "unknown", "no_language_signal"
    return {"label": label, "rule": rule, "india_wikis": india, "pakistan_wikis": pakistan}


def revert_ids() -> list[str]:
    found = set()
    paths = [EDGES, DERIVED / "rq1_v2" / "talk_reply_edges.csv"]
    for path in paths:
        if not path.exists():
            continue
        with path.open() as handle:
            for row in csv.DictReader(handle):
                if row["source"] != row["target"]:
                    found.add(row["source"])
                    found.add(row["target"])
    return sorted(found)


def main() -> None:
    editor_map = EditorMap()
    name_of = {editor: name for name, editor in editor_map._fwd.items()}
    ids = revert_ids()
    rows = []
    missing_name = 0
    for index, editor in enumerate(ids, start=1):
        name = name_of.get(editor)
        if not name:
            missing_name += 1
            rows.append({"editor": editor, "label": "unknown", "rule": "no_saved_name", "looked_up": False})
            continue
        payload = api_query(
            "en",
            {"action": "query", "meta": "globaluserinfo", "guiuser": name, "guiprop": "merged"},
        )
        info = (payload.get("query") or {}).get("globaluserinfo") or {}
        if info.get("missing") is not None or not info.get("merged"):
            rows.append({
                "editor": editor, "label": "unknown", "rule": "no_global_account",
                "home_label": "unknown", "looked_up": True,
            })
        else:
            sign = sign_from_merged(info.get("merged") or [])
            home = (info.get("home") or "").lower()
            if home.startswith("hi"):
                home_label = "india"
            elif home.startswith("ur"):
                home_label = "pakistan"
            else:
                home_label = "unknown"
            sign["editor"] = editor
            sign["home_label"] = home_label
            sign["looked_up"] = True
            sign.pop("india_wikis", None)
            sign.pop("pakistan_wikis", None)
            rows.append(sign)
        if index % 25 == 0:
            print(f"  {index}/{len(ids)}", flush=True)
    labeled = [row for row in rows if row["label"] in ("india", "pakistan")]
    payload = {
        "what_this_is": (
            "Public language-edition sign for editors with a revert tie. "
            "At least 5 edits. Not a nationality. Urdu edits do not mean Pakistani. "
            "user_verified is false."
        ),
        "min_edits": MIN_EDITS,
        "revert_tied_editors": len(ids),
        "looked_up": sum(1 for row in rows if row.get("looked_up")),
        "missing_name": missing_name,
        "label_counts": {
            "india": sum(1 for row in labeled if row["label"] == "india"),
            "pakistan": sum(1 for row in labeled if row["label"] == "pakistan"),
        },
        "user_verified": False,
        "editors": rows,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(
        "labels",
        payload["label_counts"],
        "looked_up",
        payload["looked_up"],
        "of",
        payload["revert_tied_editors"],
    )


if __name__ == "__main__":
    main()
