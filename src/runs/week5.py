"""Week 5: English arena revert and co-edit networks, 22 Apr–30 Jun 2025.

Writes derived tables and labeled figures. Does not download. Does not start Week 6.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import ARENA_TITLES, FIG_WEEK5, PHASES, RAW, WEEK5_DIR
from src.networks import arena_bundles, build_coedit_network, build_en_revert_network, week5_report
from src.preprocess import EditorMap


def render_note(report: dict) -> str:
    """Every headline number names the JSON path it came from."""
    lines = [
        "# Week 5 network note",
        "",
        "English arena only: 2025 India–Pakistan conflict and 2025 Pahalgam attack.",
        "Window: 22 Apr–30 Jun 2025. Rafale, Indus Waters Treaty, and PL-15 are excluded.",
        "Nodes are Editor_ ids. Usernames containing “bot” are dropped.",
        "A co-edit edge means two editors both edited the same article in that window.",
        "On one article that graph is a clique. That is the definition, not a finding about camps.",
        "A revert edge is an identity revert (the page hash returned to an earlier hash).",
        "",
    ]

    def add(label: str, value, pointer: str) -> None:
        lines.append(f"- {label}: {value} (`week5_networks.json` → `{pointer}`)")

    add("Revert nodes", report["revert"]["nodes"], "revert.nodes")
    add("Revert edges", report["revert"]["edges"], "revert.edges")
    add("Revert components, including isolates", report["revert"]["components"], "revert.components")
    add("Largest revert component", report["revert"]["largest_component"], "revert.largest_component")
    add("Co-edit nodes", report["coedit"]["nodes"], "coedit.nodes")
    add("Co-edit edges", report["coedit"]["edges"], "coedit.edges")
    add("Co-edit components", report["coedit"]["components"], "coedit.components")
    for name, _start, end in PHASES:
        phase = report["phases"][name]
        add(
            f"{name} active revert nodes ({phase['start']} to {end})",
            phase["revert"]["nodes"],
            f"phases.{name}.revert.nodes",
        )
        add(
            f"{name} cumulative revert nodes through {end}",
            report["growth"][name]["revert"]["nodes"],
            f"growth.{name}.revert.nodes",
        )
        add(
            f"{name} cumulative co-edit nodes through {end}",
            report["growth"][name]["coedit"]["nodes"],
            f"growth.{name}.coedit.nodes",
        )
    lines.append("")
    lines.append("Not an RQ1 finding. No camp labels.")
    lines.append("")
    return "\n".join(lines)


def _pyplot():
    import matplotlib

    matplotlib.use("Agg", force=False)
    import matplotlib.pyplot as plt

    return plt


def _hist_figure(hist: dict, path: Path, title: str, xlabel: str) -> None:
    plt = _pyplot()

    degrees = []
    for key, count in hist.items():
        degrees.extend([int(key)] * int(count))
    fig, ax = plt.subplots(figsize=(7, 4.2))
    if degrees:
        ax.hist(degrees, bins=min(20, max(degrees) + 1), color="#1B3A5F", edgecolor="white")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Editors")
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def _growth_figure(report: dict, path: Path) -> None:
    plt = _pyplot()

    labels = ["Through 6 May", "Through 10 May", "Through 30 Jun"]
    names = [name for name, _, _ in PHASES]
    rev_nodes = [report["growth"][n]["revert"]["nodes"] for n in names]
    co_nodes = [report["growth"][n]["coedit"]["nodes"] for n in names]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    x = range(len(labels))
    ax.plot(x, rev_nodes, marker="o", color="#1B3A5F", label="Revert-network editors")
    ax.plot(x, co_nodes, marker="o", color="#9B2D3B", label="Co-edit-network editors")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylabel("Editors (cumulative)")
    ax.set_title("English arena network growth, 22 Apr–30 Jun 2025")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def _components_figure(report: dict, path: Path) -> None:
    plt = _pyplot()

    labels = ["Buildup", "War", "After ceasefire"]
    names = [name for name, _, _ in PHASES]
    largest = [report["phases"][n]["revert"]["largest_component"] for n in names]
    components = [report["phases"][n]["revert"]["components"] for n in names]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    x = range(len(labels))
    width = 0.36
    ax.bar([i - width / 2 for i in x], components, width, color="#1B3A5F", label="Weak components, including isolates")
    ax.bar([i + width / 2 for i in x], largest, width, color="#9B2D3B", label="Largest component")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylabel("Editors or components")
    ax.set_title("Revert-network components in each phase (not cumulative)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def write_week5(report: dict, derived: Path, figures: Path) -> dict:
    derived.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    payload = {k: v for k, v in report.items() if k != "graphs"}
    (derived / "week5_networks.json").write_text(json.dumps(payload, indent=2))
    note_path = derived / "week5_note.md"
    note_path.write_text(render_note(payload))
    _hist_figure(
        payload["revert"]["degree_histogram"],
        figures / "week5_revert_degree.png",
        "Who reverted whom, English arena, 22 Apr–30 Jun 2025",
        "Revert ties (in plus out)",
    )
    _hist_figure(
        payload["coedit"]["degree_histogram"],
        figures / "week5_coedit_degree.png",
        "Who edited the same article, English arena, 22 Apr–30 Jun 2025",
        "Other editors on the same article",
    )
    _growth_figure(payload, figures / "week5_growth.png")
    _components_figure(payload, figures / "week5_components.png")
    return {
        "json": str(derived / "week5_networks.json"),
        "note": str(note_path),
        "figures": [
            str(figures / name)
            for name in (
                "week5_revert_degree.png",
                "week5_coedit_degree.png",
                "week5_growth.png",
                "week5_components.png",
            )
        ],
    }


def _load_arena():
    bundles = []
    for title in ARENA_TITLES:
        path = RAW / f"en__{title}.json"
        bundle = json.loads(path.read_text())
        for rev in bundle.get("revisions") or []:
            rev.pop("content", None)
        bundles.append(bundle)
    return bundles


def main() -> None:
    bundles = _load_arena()
    emap = EditorMap()
    arena = arena_bundles(bundles)
    report = week5_report(bundles, emap)
    build_en_revert_network(arena, emap, edge_csv=WEEK5_DIR / "week5_revert_edges.csv")
    build_coedit_network(arena, emap, edge_csv=WEEK5_DIR / "week5_coedit_edges.csv")
    emap.save()
    report.pop("graphs", None)
    written = write_week5(report, WEEK5_DIR, FIG_WEEK5)
    print(
        f"revert_nodes={report['revert']['nodes']} revert_edges={report['revert']['edges']} "
        f"coedit_nodes={report['coedit']['nodes']} coedit_edges={report['coedit']['edges']}",
        flush=True,
    )
    print(written["json"], flush=True)


if __name__ == "__main__":
    main()
