"""
diagrams.py — Generate architecture and OOP diagrams for the project.

Produces:
  diagrams/architecture_block_diagram.png
  diagrams/oop_class_diagram.png
  diagrams/graph_path_to_bug.png

Uses matplotlib and networkx only (no external diagramming tools).
"""

import json
import os
import sys
import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from pathlib import Path


BASE_DIR = Path(__file__).parent.parent
DIAGRAMS_DIR = BASE_DIR / "diagrams"
DIAGRAMS_DIR.mkdir(exist_ok=True)
GRAPH_JSON = BASE_DIR / "graphify" / "graph.json"


def diagram_architecture_block():
    """
    Architecture block diagram showing the module structure of andela/buggy-python.
    Shows files, their roles, and dependency flow.
    """
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_facecolor("#f8f9fa")
    fig.patch.set_facecolor("#f8f9fa")

    # Title
    ax.text(6, 7.6, "andela/buggy-python — Architecture Block Diagram",
            ha="center", va="center", fontsize=14, fontweight="bold", color="#2c3e50")

    # ── Block drawing helper ──────────────────────────────────────────────────
    def block(x, y, w, h, title, subtitle, color, text_color="#ffffff"):
        rect = mpatches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.1",
            facecolor=color, edgecolor="#2c3e50", linewidth=1.5
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h * 0.65, title,
                ha="center", va="center", fontsize=10, fontweight="bold", color=text_color)
        ax.text(x + w / 2, y + h * 0.3, subtitle,
                ha="center", va="center", fontsize=8, color=text_color, style="italic")

    # ── Arrow helper ─────────────────────────────────────────────────────────
    def arrow(x1, y1, x2, y2, label="", color="#555555"):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
        if label:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ax.text(mx + 0.1, my, label, fontsize=7, color=color)

    # ── ENTRY POINT ──────────────────────────────────────────────────────────
    block(4.5, 6.0, 3.0, 1.0, "main.py", "Entry point · imports · asserts", "#2980b9")

    # ── PACKAGE ──────────────────────────────────────────────────────────────
    # Outer package box
    package_rect = mpatches.FancyBboxPatch(
        (0.5, 1.5), 11, 4.0, boxstyle="round,pad=0.15",
        facecolor="#ecf0f1", edgecolor="#7f8c8d", linewidth=2, linestyle="--"
    )
    ax.add_patch(package_rect)
    ax.text(6, 5.3, "snippets/  (Python package)", ha="center", va="center",
            fontsize=10, fontweight="bold", color="#7f8c8d")

    # __init__.py
    block(1.0, 3.5, 2.2, 1.2, "__init__.py", "Re-exports · (imports\npartly commented out)", "#8e44ad")

    # foobar.py — BUG HERE
    block(4.0, 3.5, 2.2, 1.2, "foobar.py", "foo() — mutable\ndefault arg BUG ⚠", "#c0392b")

    # io.py — SYNTAX ERROR
    block(7.0, 3.5, 2.2, 1.2, "io.py", "read_file(), calculate_*()\nSyntaxError: !== ⚠", "#e67e22")

    # loop.py
    block(0.8, 2.0, 2.2, 1.2, "loop.py", "lambda_array()\nfor-loop bugs ⚠", "#e67e22")

    # loans.json
    block(3.8, 2.0, 2.2, 1.2, "loans.json", "Data file\n15 loan records", "#27ae60", "#ffffff")

    # ── ARROWS ───────────────────────────────────────────────────────────────
    # main.py → __init__.py
    arrow(5.0, 6.0, 2.1, 4.7, "from snippets import ...", "#2980b9")
    # __init__.py → foobar.py
    arrow(3.2, 4.1, 4.0, 4.1, "from .foobar import foo", "#8e44ad")
    # __init__.py → loop.py (commented out)
    arrow(2.0, 3.5, 1.9, 3.2, "# commented out", "#aaaaaa")
    # __init__.py → io.py (commented out)
    arrow(2.2, 4.0, 7.0, 4.0, "# commented out", "#aaaaaa")
    # io.py reads loans.json
    arrow(8.1, 3.5, 4.9, 3.2, "open(loans.json)", "#27ae60")

    # ── LEGEND ───────────────────────────────────────────────────────────────
    legend_items = [
        (mpatches.Patch(color="#2980b9"), "Entry point"),
        (mpatches.Patch(color="#8e44ad"), "Package init"),
        (mpatches.Patch(color="#c0392b"), "Bug target (primary)"),
        (mpatches.Patch(color="#e67e22"), "Secondary bugs"),
        (mpatches.Patch(color="#27ae60"), "Data / clean"),
    ]
    ax.legend(handles=[h for h, _ in legend_items],
              labels=[l for _, l in legend_items],
              loc="lower right", fontsize=8, framealpha=0.9)

    out = DIAGRAMS_DIR / "architecture_block_diagram.png"
    plt.tight_layout()
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[diagrams] Saved: {out}")


def diagram_oop_class():
    """
    OOP / class diagram.
    andela/buggy-python has no formal class hierarchy, but we diagram
    the module-level entities and their relationships (function, data, caller).
    """
    fig, ax = plt.subplots(1, 1, figsize=(14, 9))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_facecolor("#fdfefe")
    fig.patch.set_facecolor("#fdfefe")

    ax.text(7, 8.6, "andela/buggy-python — Module & Function Map (OOP / Dependency View)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#2c3e50")

    def uml_box(x, y, w, h, class_name, stereotype, attributes, methods, color="#3498db"):
        # Border
        rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                                        facecolor="white", edgecolor=color, linewidth=2)
        ax.add_patch(rect)
        # Header
        header = mpatches.FancyBboxPatch((x, y + h - 0.6), w, 0.6,
                                          boxstyle="round,pad=0.0",
                                          facecolor=color, edgecolor=color, linewidth=2)
        ax.add_patch(header)
        ax.text(x + w / 2, y + h - 0.3, class_name,
                ha="center", va="center", fontsize=9, fontweight="bold", color="white")
        if stereotype:
            ax.text(x + w / 2, y + h - 0.52, f"«{stereotype}»",
                    ha="center", va="center", fontsize=7, color="#ddddff")

        # Divider
        ax.plot([x, x + w], [y + h - 0.6, y + h - 0.6], color=color, lw=1)

        # Attributes
        line_h = (h - 0.6) / max(len(attributes) + len(methods) + 1, 1)
        cur_y = y + h - 0.9
        for attr in attributes:
            ax.text(x + 0.15, cur_y, attr, fontsize=7.5, va="center", color="#2c3e50")
            cur_y -= 0.32

        if attributes and methods:
            ax.plot([x, x + w], [cur_y + 0.05, cur_y + 0.05], color="#cccccc", lw=0.8)
            cur_y -= 0.1

        for meth in methods:
            ax.text(x + 0.15, cur_y, meth, fontsize=7.5, va="center", color="#1a5276",
                    fontfamily="monospace")
            cur_y -= 0.32

    def arrow_uml(x1, y1, x2, y2, style="->", label="", color="#555555"):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle=style, color=color, lw=1.4,
                                    connectionstyle="arc3,rad=0.05"))
        if label:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ax.text(mx + 0.05, my + 0.08, label, fontsize=7, color=color)

    # ── Module boxes ─────────────────────────────────────────────────────────
    uml_box(5.5, 6.0, 3.0, 2.4, "main", "module",
            ["path: main.py", "role: entry point"],
            [
                "+ imports(snippets.*)",
                "+ asserts(foo() == ['baz'])",
                "+ asserts(lambda_array())",
                "+ asserts(read_file())",
            ],
            color="#2980b9")

    uml_box(0.3, 3.2, 3.0, 2.5, "snippets.__init__", "package_init",
            ["path: snippets/__init__.py"],
            [
                "# from .loop import lambda_array",
                "# from .io import ...",
                "+ from .foobar import foo",
            ],
            color="#8e44ad")

    uml_box(4.5, 3.2, 3.0, 2.2, "snippets.foobar", "module",
            ["path: snippets/foobar.py"],
            [
                "⚠ foo(bar=[]) → BUG",
                "  bar: list = []  ← mutable default",
                "  bar.append('baz')",
                "  return bar",
            ],
            color="#c0392b")

    uml_box(8.5, 3.2, 3.2, 2.2, "snippets.io", "module",
            ["path: snippets/io.py", "⚠ SyntaxError: !=="],
            [
                "# read_file()",
                "# calculate_unpaid_loans(data)",
                "# calculate_paid_loans(data)",
                "# average_paid_loans(data)",
            ],
            color="#e67e22")

    uml_box(0.3, 0.5, 3.0, 2.2, "snippets.loop", "module",
            ["path: snippets/loop.py"],
            [
                "⚠ lambda_array()",
                "  for i in 10:  ← TypeError",
                "  lambdamethods.push(...)  ← NameError",
                "  lambda x: x+i  ← closure bug",
            ],
            color="#e67e22")

    uml_box(4.5, 0.5, 3.0, 2.2, "loans.json", "data",
            ["format: JSON", "records: 15 loans"],
            [
                '+ get("loans") → list[dict]',
                '+ loan["amount"]: float',
                '+ loan["status"]: str',
            ],
            color="#27ae60")

    # ── Arrows ────────────────────────────────────────────────────────────────
    # main → snippets.__init__  (import)
    arrow_uml(5.5, 7.2, 3.3, 5.7, "->", "imports", "#2980b9")
    # __init__ → foobar (re-export)
    arrow_uml(3.3, 4.5, 4.5, 4.5, "->", "from .foobar import", "#8e44ad")
    # __init__ → loop (commented)
    arrow_uml(1.8, 3.2, 1.8, 2.7, "->", "# commented", "#cccccc")
    # __init__ → io (commented)
    arrow_uml(3.3, 3.8, 8.5, 3.8, "->", "# commented", "#cccccc")
    # io → loans.json
    arrow_uml(10.1, 3.2, 6.0, 2.7, "->", "open(loans.json)", "#27ae60")

    # ── Bug annotation ────────────────────────────────────────────────────────
    ax.annotate("PRIMARY BUG TARGET",
                xy=(6.0, 3.2), xytext=(7.2, 1.8),
                fontsize=8, color="#c0392b", fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.5))

    out = DIAGRAMS_DIR / "oop_class_diagram.png"
    plt.tight_layout()
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[diagrams] Saved: {out}")


def diagram_graph_path_to_bug():
    """
    Graph path to the bug — shows the navigation path from entry point to bug location.
    Uses the actual graph.json data.
    """
    with open(GRAPH_JSON) as f:
        graph_data = json.load(f)

    nodes = {n["id"]: n for n in graph_data["nodes"]}
    edges = graph_data["edges"]

    # Build networkx graph for layout
    G = nx.DiGraph()
    for n in graph_data["nodes"]:
        G.add_node(n["id"], label=n["label"], ntype=n["type"])
    for e in edges:
        G.add_edge(e["source"], e["target"], etype=e["edge_type"], elabel=e["label"])

    # Highlight the bug path: main.py → snippets → foobar.py → foo()
    bug_path_nodes = {0, 4, 5, 6, 14}  # main.py, foobar.py, snippets.foobar, foo, snippets

    fig, ax = plt.subplots(1, 1, figsize=(14, 9))
    ax.set_facecolor("#1a1a2e")
    fig.patch.set_facecolor("#1a1a2e")
    ax.axis("off")

    ax.text(0.5, 0.97, "Graph Path to Bug — andela/buggy-python",
            ha="center", va="top", fontsize=13, fontweight="bold",
            color="#e8e8e8", transform=ax.transAxes)
    ax.text(0.5, 0.93, "Graph-guided navigation: main.py → snippets → foobar.py → foo() [BUG]",
            ha="center", va="top", fontsize=9, color="#aaaaaa", transform=ax.transAxes)

    # Layout
    try:
        pos = nx.spring_layout(G, seed=42, k=2.5)
    except Exception:
        pos = nx.circular_layout(G)

    # Transform positions to axes coordinates
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)

    def norm(p):
        x = 0.1 + 0.8 * (p[0] - xmin) / max(xmax - xmin, 0.01)
        y = 0.1 + 0.75 * (p[1] - ymin) / max(ymax - ymin, 0.01)
        return x, y

    # Draw edges
    for e in edges:
        src_pos = norm(pos[e["source"]])
        dst_pos = norm(pos[e["target"]])
        is_bug_path = e["source"] in bug_path_nodes and e["target"] in bug_path_nodes
        color = "#ff6b6b" if is_bug_path else "#404070"
        lw = 2.5 if is_bug_path else 0.8
        ax.annotate("",
                    xy=(dst_pos[0], dst_pos[1] + 0.08),
                    xytext=(src_pos[0], src_pos[1] + 0.08),
                    arrowprops=dict(arrowstyle="->", color=color, lw=lw),
                    xycoords="axes fraction", textcoords="axes fraction")

    # Draw nodes
    for nid, n in nodes.items():
        p = norm(pos[nid])
        is_bug = nid == 6  # foo() — the bug function
        is_path = nid in bug_path_nodes

        if is_bug:
            color = "#ff4444"
            size = 0.055
        elif is_path:
            color = "#f39c12"
            size = 0.045
        elif n["type"] == "file":
            color = "#3498db"
            size = 0.04
        elif n["type"] == "function":
            color = "#2ecc71"
            size = 0.035
        elif n["type"] == "module":
            color = "#9b59b6"
            size = 0.03
        else:
            color = "#555577"
            size = 0.025

        circle = plt.Circle((p[0], p[1] + 0.08), size, color=color,
                             transform=ax.transAxes, zorder=5, alpha=0.9)
        ax.add_patch(circle)

        label = n["label"]
        if len(label) > 18:
            label = label[:15] + "…"
        ax.text(p[0], p[1] + 0.08 - size - 0.025, label,
                ha="center", va="top", fontsize=7, color="#e8e8e8",
                transform=ax.transAxes, zorder=6)

    # Legend
    legend_patches = [
        mpatches.Patch(color="#ff4444", label="Bug location (foo)"),
        mpatches.Patch(color="#f39c12", label="Bug path nodes"),
        mpatches.Patch(color="#3498db", label="File node"),
        mpatches.Patch(color="#2ecc71", label="Function node"),
        mpatches.Patch(color="#9b59b6", label="Module node"),
        mpatches.Patch(color="#ff6b6b", label="Bug path edge (EXTRACTED/INFERRED)"),
    ]
    ax.legend(handles=legend_patches, loc="lower right",
              facecolor="#2a2a4a", labelcolor="white", fontsize=8, framealpha=0.9)

    out = DIAGRAMS_DIR / "graph_path_to_bug.png"
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[diagrams] Saved: {out}")


if __name__ == "__main__":
    print("[diagrams] Generating all diagrams...")
    diagram_architecture_block()
    diagram_oop_class()
    diagram_graph_path_to_bug()
    print("[diagrams] Done.")
