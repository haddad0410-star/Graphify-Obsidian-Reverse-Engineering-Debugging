"""
Project structure validator — checks that all required deliverables exist
and that no secrets are present.
Run with: python3 src/validator.py
"""
import os
import sys
import json
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED_FILES = [
    "README.md",
    "requirements.txt",
    ".env.example",
    ".gitignore",
    "original_repo/snippets/foobar.py",
    "fixed_repo/snippets/foobar.py",
    "patches/fix.diff",
    "graphify/graph.json",
    "graphify/GRAPH_REPORT.md",
    "graphify/graph_summary.md",
    "graphify/graph.html",
    "obsidian_vault/index.md",
    "obsidian_vault/hot.md",
    "obsidian_vault/architecture.md",
    "obsidian_vault/oop_map.md",
    "obsidian_vault/bug_investigation.md",
    "obsidian_vault/root_cause.md",
    "obsidian_vault/fix_report.md",
    "obsidian_vault/graph_reading_notes.md",
    "obsidian_vault/token_efficiency.md",
    "diagrams/architecture_block_diagram.png",
    "diagrams/oop_class_diagram.png",
    "diagrams/graph_path_to_bug.png",
    "reports/requirements_checklist.md",
    "reports/repository_selection.md",
    "reports/bug_report.md",
    "reports/root_cause.md",
    "reports/fix_report.md",
    "reports/before_after.md",
    "reports/graph_analysis.md",
    "reports/token_efficiency.md",
    "reports/agent_run_log.md",
    "outputs/before_test_output.txt",
    "outputs/after_test_output.txt",
    "outputs/token_report.json",
    "src/graph_reader.py",
    "src/diagrams.py",
    "src/agent_workflow.py",
    "src/validator.py",
    "src/token_counter.py",
    "src/bug_analyzer.py",
    "src/patcher.py",
    "tests/test_reproduction.py",
    "tests/test_fix.py",
    "screenshots/README.md",
]

ABSENT_FILES = [
    ".env",
]

API_KEY_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{20,}", re.IGNORECASE),
    re.compile(r"sk-ant-[A-Za-z0-9\-]{20,}", re.IGNORECASE),
    re.compile(r"OPENAI_API_KEY\s*=\s*['\"]?sk-", re.IGNORECASE),
    re.compile(r"ANTHROPIC_API_KEY\s*=\s*['\"]?sk-ant-", re.IGNORECASE),
]

SOURCE_EXTENSIONS = {".py", ".md", ".json", ".txt", ".html", ".diff", ".env", ".example"}


def check_required_files():
    results = []
    for rel_path in REQUIRED_FILES:
        full_path = os.path.join(BASE, rel_path)
        exists = os.path.isfile(full_path)
        size = os.path.getsize(full_path) if exists else 0
        results.append({
            "check": f"EXISTS: {rel_path}",
            "passed": exists and size > 0,
            "detail": f"{size} bytes" if exists else "MISSING",
        })
    return results


def check_absent_files():
    results = []
    for rel_path in ABSENT_FILES:
        full_path = os.path.join(BASE, rel_path)
        absent = not os.path.isfile(full_path)
        results.append({
            "check": f"ABSENT: {rel_path}",
            "passed": absent,
            "detail": "correctly absent" if absent else "FILE FOUND — REMOVE IT",
        })
    return results


def check_no_api_keys():
    results = []
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in {
            ".git", "__pycache__", ".venv", "venv", ".pytest_cache",
            "original_repo", "fixed_repo",
        }]
        for fname in files:
            _, ext = os.path.splitext(fname)
            if ext.lower() not in SOURCE_EXTENSIONS and fname not in {".env.example"}:
                continue
            full_path = os.path.join(root, fname)
            rel_path = os.path.relpath(full_path, BASE)
            if rel_path == ".env.example":
                continue
            try:
                with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                for pattern in API_KEY_PATTERNS:
                    if pattern.search(content):
                        results.append({
                            "check": f"NO_API_KEY: {rel_path}",
                            "passed": False,
                            "detail": f"API key pattern found: {pattern.pattern[:30]}",
                        })
                        break
            except Exception:
                pass
    if not results:
        results.append({
            "check": "NO_API_KEYS (all scanned files)",
            "passed": True,
            "detail": "No API key patterns found",
        })
    return results


def check_fix_correctness():
    fixed_path = os.path.join(BASE, "fixed_repo", "snippets", "foobar.py")
    results = []
    if not os.path.isfile(fixed_path):
        return [{"check": "FIX_CORRECTNESS", "passed": False, "detail": "fixed_repo/snippets/foobar.py missing"}]
    with open(fixed_path) as f:
        content = f.read()
    results.append({
        "check": "FIX: no mutable default (bar=[])",
        "passed": "def foo(bar=[]):" not in content,
        "detail": "mutable default removed" if "def foo(bar=[]):" not in content else "MUTABLE DEFAULT STILL PRESENT",
    })
    results.append({
        "check": "FIX: uses None default",
        "passed": "def foo(bar=None):" in content,
        "detail": "None default found" if "def foo(bar=None):" in content else "None default missing",
    })
    results.append({
        "check": "FIX: has None guard",
        "passed": "if bar is None:" in content,
        "detail": "None guard found" if "if bar is None:" in content else "None guard missing",
    })
    return results


def check_graph_json():
    graph_path = os.path.join(BASE, "graphify", "graph.json")
    if not os.path.isfile(graph_path):
        return [{"check": "GRAPH_JSON", "passed": False, "detail": "graph.json missing"}]
    with open(graph_path) as f:
        graph = json.load(f)
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    mutable_nodes = [n for n in nodes if n.get("metadata", {}).get("has_mutable_default")]
    return [
        {"check": "GRAPH: nodes >= 10", "passed": len(nodes) >= 10, "detail": f"{len(nodes)} nodes"},
        {"check": "GRAPH: edges >= 10", "passed": len(edges) >= 10, "detail": f"{len(edges)} edges"},
        {"check": "GRAPH: mutable_default flagged", "passed": len(mutable_nodes) > 0,
         "detail": f"{len(mutable_nodes)} nodes with has_mutable_default=True"},
    ]


def check_test_outputs():
    results = []
    before_path = os.path.join(BASE, "outputs", "before_test_output.txt")
    after_path = os.path.join(BASE, "outputs", "after_test_output.txt")

    if os.path.isfile(before_path):
        with open(before_path) as f:
            content = f.read()
        results.append({
            "check": "BEFORE_TESTS: shows FAILED",
            "passed": "FAILED" in content,
            "detail": "FAILED found in output" if "FAILED" in content else "No FAILED keyword",
        })
    else:
        results.append({"check": "BEFORE_TESTS", "passed": False, "detail": "before_test_output.txt missing"})

    if os.path.isfile(after_path):
        with open(after_path) as f:
            content = f.read()
        results.append({
            "check": "AFTER_TESTS: shows passed",
            "passed": "passed" in content and "failed" not in content.lower().split("passed")[0][-50:],
            "detail": "all passed" if "5 passed" in content else content[-100:].strip(),
        })
    else:
        results.append({"check": "AFTER_TESTS", "passed": False, "detail": "after_test_output.txt missing"})

    return results


def run_all_checks():
    all_results = []
    all_results.extend(check_required_files())
    all_results.extend(check_absent_files())
    all_results.extend(check_no_api_keys())
    all_results.extend(check_fix_correctness())
    all_results.extend(check_graph_json())
    all_results.extend(check_test_outputs())
    return all_results


def print_results(results):
    passed = 0
    failed = 0
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RESET = "\033[0m"

    print(f"\n{'='*70}")
    print("  PROJECT VALIDATOR — AI2 HW04 EX04")
    print(f"{'='*70}\n")

    for r in results:
        icon = f"{GREEN}✅{RESET}" if r["passed"] else f"{RED}❌{RESET}"
        status = f"{GREEN}PASS{RESET}" if r["passed"] else f"{RED}FAIL{RESET}"
        detail = r.get("detail", "")
        print(f"  {icon} [{status}] {r['check']}")
        if not r["passed"] or detail not in ("", "correctly absent"):
            print(f"       {YELLOW}{detail}{RESET}")
        if r["passed"]:
            passed += 1
        else:
            failed += 1

    total = passed + failed
    print(f"\n{'='*70}")
    color = GREEN if failed == 0 else RED
    print(f"  {color}Results: {passed}/{total} checks passed{RESET}")
    if failed == 0:
        print(f"  {GREEN}ALL CHECKS PASSED ✅{RESET}")
    else:
        print(f"  {RED}{failed} check(s) FAILED — see above{RESET}")
    print(f"{'='*70}\n")

    return failed == 0


if __name__ == "__main__":
    results = run_all_checks()
    success = print_results(results)
    sys.exit(0 if success else 1)
