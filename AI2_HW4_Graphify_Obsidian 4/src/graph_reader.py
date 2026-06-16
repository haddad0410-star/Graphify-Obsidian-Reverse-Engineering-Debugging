"""
graph_reader.py — Local Graphify-Compatible Python AST Extractor

IMPORTANT DISCLAIMER:
This is NOT the official Grphify/Graphify tool.
The official Grphify CLI was not available for installation in this environment.
This is a transparent, custom implementation that produces Graphify-compatible
graph.json output by using Python's built-in `ast` module.

What it does:
- Scans Python files in a given directory
- Extracts: files, modules, classes, functions, imports, calls, inheritance
- Labels edges as EXTRACTED (from AST parse), INFERRED (from heuristics), or AMBIGUOUS
- Produces graphify/graph.json and graphify/GRAPH_REPORT.md

Usage:
    python3 src/graph_reader.py [repo_path] [output_dir]
"""

import ast
import json
import os
import sys
from pathlib import Path
from collections import defaultdict


EDGE_EXTRACTED = "EXTRACTED"
EDGE_INFERRED = "INFERRED"
EDGE_AMBIGUOUS = "AMBIGUOUS"


def scan_python_files(root: str) -> list[str]:
    """Return all .py files under root, excluding __pycache__ and .git."""
    result = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ("__pycache__", ".git", ".venv", "venv")]
        for fname in filenames:
            if fname.endswith(".py"):
                result.append(os.path.join(dirpath, fname))
    return sorted(result)


def extract_file_graph(filepath: str, root: str) -> dict:
    """Parse a single Python file and extract graph data."""
    rel_path = os.path.relpath(filepath, root)
    result = {
        "file": rel_path,
        "module": rel_path.replace(os.sep, ".").removesuffix(".py"),
        "classes": [],
        "functions": [],
        "imports": [],
        "calls": [],
        "parse_error": None,
    }

    try:
        source = Path(filepath).read_text(encoding="utf-8")
        tree = ast.parse(source, filename=filepath)
    except SyntaxError as e:
        result["parse_error"] = str(e)
        return result

    # Extract imports
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                result["imports"].append({
                    "type": "import",
                    "name": alias.name,
                    "alias": alias.asname,
                    "line": node.lineno,
                })
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for alias in node.names:
                result["imports"].append({
                    "type": "from_import",
                    "module": module,
                    "name": alias.name,
                    "alias": alias.asname,
                    "line": node.lineno,
                })

    # Extract classes
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            bases = []
            for base in node.bases:
                if isinstance(base, ast.Name):
                    bases.append(base.id)
                elif isinstance(base, ast.Attribute):
                    bases.append(f"{base.value.id}.{base.attr}" if isinstance(base.value, ast.Name) else str(base.attr))
            result["classes"].append({
                "name": node.name,
                "bases": bases,
                "line": node.lineno,
                "methods": [
                    n.name for n in ast.walk(node) if isinstance(n, ast.FunctionDef)
                ],
            })

    # Extract top-level and module-level functions
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            # Get function calls inside
            func_calls = []
            for child in ast.walk(node):
                if isinstance(child, ast.Call):
                    if isinstance(child.func, ast.Name):
                        func_calls.append(child.func.id)
                    elif isinstance(child.func, ast.Attribute):
                        func_calls.append(child.func.attr)
            result["functions"].append({
                "name": node.name,
                "line": node.lineno,
                "args": [a.arg for a in node.args.args],
                "calls": list(set(func_calls)),
                "has_mutable_default": _check_mutable_default(node),
            })

    # Extract module-level calls (outside functions/classes)
    for node in ast.iter_child_nodes(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            if isinstance(call.func, ast.Name):
                result["calls"].append({"name": call.func.id, "line": node.lineno})
            elif isinstance(call.func, ast.Attribute):
                result["calls"].append({"name": call.func.attr, "line": node.lineno})

    return result


def _check_mutable_default(node: ast.FunctionDef) -> bool:
    """Check if a function has a mutable default argument (list or dict)."""
    for default in node.args.defaults:
        if isinstance(default, (ast.List, ast.Dict, ast.Set)):
            return True
    return False


def build_graph(repo_path: str) -> dict:
    """Build the full graph from all Python files in repo_path."""
    files = scan_python_files(repo_path)
    nodes = []
    edges = []
    node_id_map = {}  # node_key -> node_id
    next_id = [0]

    def get_or_create_node(key: str, node_type: str, label: str, meta: dict = None) -> int:
        if key not in node_id_map:
            nid = next_id[0]
            next_id[0] += 1
            node_id_map[key] = nid
            nodes.append({
                "id": nid,
                "key": key,
                "type": node_type,
                "label": label,
                "metadata": meta or {},
            })
        return node_id_map[key]

    def add_edge(src: int, dst: int, edge_type: str, label: str, confidence: float, source_file: str, line: int = None):
        edges.append({
            "source": src,
            "target": dst,
            "edge_type": edge_type,
            "label": label,
            "confidence": confidence,
            "source_file": source_file,
            "line": line,
        })

    # Process each file
    file_data_map = {}
    for fpath in files:
        data = extract_file_graph(fpath, repo_path)
        file_data_map[data["file"]] = data
        rel = data["file"]
        mod = data["module"]

        # Create file node
        file_nid = get_or_create_node(
            f"file:{rel}", "file", rel,
            {"module": mod, "parse_error": data["parse_error"]}
        )

        # Create module node
        mod_nid = get_or_create_node(f"module:{mod}", "module", mod)
        add_edge(file_nid, mod_nid, EDGE_EXTRACTED, "defines_module", 1.0, rel)

        # Create class nodes
        for cls in data["classes"]:
            cls_key = f"class:{mod}.{cls['name']}"
            cls_nid = get_or_create_node(
                cls_key, "class", cls["name"],
                {"file": rel, "line": cls["line"], "methods": cls["methods"]}
            )
            add_edge(file_nid, cls_nid, EDGE_EXTRACTED, "defines_class", 1.0, rel, cls["line"])

            # Inheritance edges
            for base in cls["bases"]:
                base_key = f"class:{base}"
                base_nid = get_or_create_node(base_key, "class", base, {})
                add_edge(cls_nid, base_nid, EDGE_EXTRACTED, "inherits_from", 0.9, rel, cls["line"])

        # Create function nodes
        for fn in data["functions"]:
            fn_key = f"func:{mod}.{fn['name']}"
            fn_nid = get_or_create_node(
                fn_key, "function", fn["name"],
                {
                    "file": rel,
                    "line": fn["line"],
                    "args": fn["args"],
                    "has_mutable_default": fn["has_mutable_default"],
                }
            )
            add_edge(file_nid, fn_nid, EDGE_EXTRACTED, "defines_function", 1.0, rel, fn["line"])

            # Function call edges (inferred — we know the name but not the target module)
            for callee in fn["calls"]:
                callee_key = f"func_ref:{callee}"
                callee_nid = get_or_create_node(callee_key, "function_ref", callee, {})
                add_edge(fn_nid, callee_nid, EDGE_INFERRED, "calls", 0.7, rel, fn["line"])

    # Build import edges (EXTRACTED for same-package, INFERRED for external)
    for rel, data in file_data_map.items():
        mod = data["module"]
        file_nid = node_id_map.get(f"file:{rel}")
        if file_nid is None:
            continue

        for imp in data["imports"]:
            if imp["type"] == "from_import":
                target_mod = imp["module"]
                imported_name = imp["name"]

                # Check if it's a relative/local import
                if target_mod.startswith(".") or any(
                    f"module:{target_mod.lstrip('.')}" in node_id_map or
                    f"module:{target_mod}" in node_id_map
                    for _ in [1]
                ):
                    confidence = 1.0
                    edge_type = EDGE_EXTRACTED
                else:
                    confidence = 0.6
                    edge_type = EDGE_INFERRED

                target_key = f"module:{target_mod.lstrip('.')}" if target_mod else "module:unknown"
                target_nid = get_or_create_node(target_key, "module", target_mod or "unknown", {})
                add_edge(
                    file_nid, target_nid, edge_type, f"imports_{imported_name}",
                    confidence, rel, imp.get("line")
                )

                # Also add edge to the specific function/class if known
                fn_key = f"func:{target_mod.lstrip('.')}.{imported_name}"
                if fn_key in node_id_map:
                    fn_nid = node_id_map[fn_key]
                    add_edge(
                        file_nid, fn_nid, EDGE_EXTRACTED, "imports_function",
                        1.0, rel, imp.get("line")
                    )
            elif imp["type"] == "import":
                target_nid = get_or_create_node(
                    f"module:{imp['name']}", "module", imp["name"], {}
                )
                add_edge(
                    file_nid, target_nid, EDGE_INFERRED, "imports",
                    0.8, rel, imp.get("line")
                )

    return {
        "meta": {
            "tool": "local-graphify-compatible-ast-extractor",
            "tool_version": "1.0.0",
            "note": "Official Grphify was not available. This is a transparent local replacement using Python ast module.",
            "repo_path": repo_path,
            "python_files_scanned": len(files),
            "node_count": len(nodes),
            "edge_count": len(edges),
        },
        "nodes": nodes,
        "edges": edges,
    }


def generate_report(graph: dict, output_path: str):
    """Generate a GRAPH_REPORT.md from the graph data."""
    meta = graph["meta"]
    nodes = graph["nodes"]
    edges = graph["edges"]

    # Compute degree (in + out) per node
    degree = defaultdict(int)
    in_degree = defaultdict(int)
    out_degree = defaultdict(int)
    for e in edges:
        out_degree[e["source"]] += 1
        in_degree[e["target"]] += 1
        degree[e["source"]] += 1
        degree[e["target"]] += 1

    # Identify top nodes by degree
    top_nodes = sorted(degree.items(), key=lambda x: x[1], reverse=True)[:10]
    node_by_id = {n["id"]: n for n in nodes}

    # Count edge types
    edge_type_counts = defaultdict(int)
    for e in edges:
        edge_type_counts[e["edge_type"]] += 1

    # Count node types
    node_type_counts = defaultdict(int)
    for n in nodes:
        node_type_counts[n["type"]] += 1

    # Find nodes with mutable defaults (suspicious/bug-related)
    bug_nodes = [
        n for n in nodes
        if n.get("metadata", {}).get("has_mutable_default")
    ]

    # Find parse errors
    parse_errors = [
        n for n in nodes
        if n["type"] == "file" and n.get("metadata", {}).get("parse_error")
    ]

    lines = [
        "# GRAPH_REPORT.md",
        "",
        "> **IMPORTANT:** This report was generated by a **local Graphify-compatible AST extractor**,",
        "> NOT by the official Grphify/Graphify tool. The official tool was not available in this environment.",
        "> Results are based on Python `ast` module parsing only.",
        "",
        "---",
        "",
        "## Graph Summary",
        "",
        f"| Field | Value |",
        f"|---|---|",
        f"| Tool | {meta['tool']} |",
        f"| Python files scanned | {meta['python_files_scanned']} |",
        f"| Total nodes | {meta['node_count']} |",
        f"| Total edges | {meta['edge_count']} |",
        f"| Repo analyzed | `{meta['repo_path']}` |",
        "",
        "## Node Type Distribution",
        "",
        "| Node Type | Count |",
        "|---|---|",
    ]
    for ntype, count in sorted(node_type_counts.items()):
        lines.append(f"| {ntype} | {count} |")

    lines += [
        "",
        "## Edge Type Distribution",
        "",
        "| Edge Type | Count | Meaning |",
        "|---|---|---|",
        f"| EXTRACTED | {edge_type_counts.get('EXTRACTED', 0)} | Directly from AST — high confidence |",
        f"| INFERRED | {edge_type_counts.get('INFERRED', 0)} | Inferred from imports/naming — medium confidence |",
        f"| AMBIGUOUS | {edge_type_counts.get('AMBIGUOUS', 0)} | Uncertain — requires human review |",
        "",
        "## Top Nodes by Degree (Potential Hubs / God Nodes)",
        "",
        "| Rank | Node Label | Type | Degree | In | Out |",
        "|---|---|---|---|---|---|",
    ]
    for rank, (nid, deg) in enumerate(top_nodes, 1):
        n = node_by_id.get(nid, {})
        lines.append(
            f"| {rank} | `{n.get('label', '?')}` | {n.get('type', '?')} "
            f"| {deg} | {in_degree[nid]} | {out_degree[nid]} |"
        )

    lines += [
        "",
        "## Files with Parse Errors",
        "",
    ]
    if parse_errors:
        for n in parse_errors:
            lines.append(f"- `{n['label']}`: {n['metadata']['parse_error']}")
    else:
        lines.append("None — all files parsed successfully.")

    lines += [
        "",
        "## Suspicious Nodes — Functions with Mutable Default Arguments",
        "",
        "> These nodes are flagged as potential bug sources.",
        "",
    ]
    if bug_nodes:
        for n in bug_nodes:
            lines.append(f"- **`{n['label']}`** in `{n['metadata'].get('file', '?')}` "
                         f"(line {n['metadata'].get('line', '?')})")
    else:
        lines.append("None detected.")

    lines += [
        "",
        "## All Nodes",
        "",
        "| ID | Label | Type | Source File | Line |",
        "|---|---|---|---|---|",
    ]
    for n in nodes:
        meta_info = n.get("metadata", {})
        src = meta_info.get("file", "")
        line = meta_info.get("line", "")
        lines.append(f"| {n['id']} | `{n['label']}` | {n['type']} | {src} | {line} |")

    lines += [
        "",
        "## All Edges",
        "",
        "| Source | Target | Edge Type | Label | Confidence | Source File | Line |",
        "|---|---|---|---|---|---|---|",
    ]
    for e in edges:
        src_n = node_by_id.get(e["source"], {})
        dst_n = node_by_id.get(e["target"], {})
        lines.append(
            f"| `{src_n.get('label', '?')}` | `{dst_n.get('label', '?')}` "
            f"| {e['edge_type']} | {e['label']} | {e['confidence']} "
            f"| {e.get('source_file', '')} | {e.get('line', '')} |"
        )

    Path(output_path).write_text("\n".join(lines), encoding="utf-8")


def main():
    repo_path = sys.argv[1] if len(sys.argv) > 1 else "original_repo"
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "graphify"

    repo_path = os.path.abspath(repo_path)
    output_dir = os.path.abspath(output_dir)
    os.makedirs(output_dir, exist_ok=True)

    print(f"[graph_reader] Scanning: {repo_path}")
    graph = build_graph(repo_path)

    # Save graph.json
    graph_json_path = os.path.join(output_dir, "graph.json")
    with open(graph_json_path, "w", encoding="utf-8") as f:
        json.dump(graph, f, indent=2)

    # Save GRAPH_REPORT.md
    report_path = os.path.join(output_dir, "GRAPH_REPORT.md")
    generate_report(graph, report_path)

    print(f"[graph_reader] Nodes: {graph['meta']['node_count']}")
    print(f"[graph_reader] Edges: {graph['meta']['edge_count']}")
    print(f"[graph_reader] Output: {graph_json_path}")
    print(f"[graph_reader] Report: {report_path}")
    print("[graph_reader] NOTE: This is a local Graphify-compatible extractor.")
    print("[graph_reader]       Official Grphify was not available.")


if __name__ == "__main__":
    main()
