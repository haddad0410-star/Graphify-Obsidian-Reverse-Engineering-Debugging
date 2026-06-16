"""
Bug analyzer — reads graph.json and identifies suspicious nodes.
Reports mutable default arguments, parse errors, and high-degree hubs.
"""
import json
import os
import sys


def load_graph(graph_path: str) -> dict:
    with open(graph_path, "r") as f:
        return json.load(f)


def find_mutable_defaults(graph: dict) -> list:
    hits = []
    for node in graph.get("nodes", []):
        if node.get("metadata", {}).get("has_mutable_default"):
            hits.append({
                "id": node["id"],
                "label": node["label"],
                "type": node["type"],
                "file": node["metadata"].get("file"),
                "line": node["metadata"].get("line"),
                "severity": "HIGH",
                "description": "Mutable default argument — list/dict/set shared across all calls",
            })
    return hits


def find_parse_errors(graph: dict) -> list:
    errors = []
    for node in graph.get("nodes", []):
        err = node.get("metadata", {}).get("parse_error")
        if err:
            errors.append({
                "id": node["id"],
                "label": node["label"],
                "file": node["metadata"].get("file", node["label"]),
                "error": err,
                "severity": "ERROR",
            })
    return errors


def find_hubs(graph: dict, min_degree: int = 4) -> list:
    degree = {}
    for edge in graph.get("edges", []):
        for key in ("source", "target"):
            degree[edge[key]] = degree.get(edge[key], 0) + 1
    id_to_node = {n["id"]: n for n in graph.get("nodes", [])}
    hubs = []
    for node_id, deg in degree.items():
        if deg >= min_degree and node_id in id_to_node:
            node = id_to_node[node_id]
            hubs.append({
                "id": node_id,
                "label": node["label"],
                "type": node["type"],
                "degree": deg,
                "note": "High-degree hub — changes here ripple widely",
            })
    return sorted(hubs, key=lambda x: -x["degree"])


def analyze(graph_path: str) -> dict:
    graph = load_graph(graph_path)
    return {
        "graph_path": graph_path,
        "mutable_defaults": find_mutable_defaults(graph),
        "parse_errors": find_parse_errors(graph),
        "hubs": find_hubs(graph),
        "summary": {
            "total_nodes": len(graph.get("nodes", [])),
            "total_edges": len(graph.get("edges", [])),
            "mutable_default_count": len(find_mutable_defaults(graph)),
            "parse_error_count": len(find_parse_errors(graph)),
        },
    }


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "graphify/graph.json"
    result = analyze(path)
    print(json.dumps(result, indent=2))
