# AI2 HW04 — Knowledge Vault Index

> **Project:** EX04 — Reverse Engineering, Debugging and Token-Efficient Agentic AI with Grphify and Obsidian  
> **Students:** Edward Haddad (214083115), Donia Naser (212810493)  
> **Repository:** `andela/buggy-python` (commit `887009334e17556880f62d58315f96c2b305aa05`)

---

## Quick Navigation

| Topic | Page | Status |
|---|---|---|
| Architecture overview | [[architecture]] | ✅ |
| Bug investigation (HOT zone) | [[hot]] | ✅ |
| OOP / module map | [[oop_map]] | ✅ |
| Graph reading notes | [[graph_reading_notes]] | ✅ |
| Bug investigation log | [[bug_investigation]] | ✅ |
| Root cause analysis | [[root_cause]] | ✅ |
| Fix report | [[fix_report]] | ✅ |
| Token efficiency proof | [[token_efficiency]] | ✅ |

---

## Project Overview

This vault documents the complete reverse-engineering and debugging process for `andela/buggy-python` — a small but representative Python package chosen for its clear bug, package structure, and suitability for graph-based analysis.

### Repository Summary

```
andela/buggy-python/
├── main.py              ← Entry point; runs assertions
├── loans.json           ← Data (15 loan records)
└── snippets/
    ├── __init__.py      ← Package init (most imports commented out — BUG #0)
    ├── foobar.py        ← PRIMARY BUG: mutable default argument
    ├── io.py            ← SyntaxError: !==  (cannot parse)
    └── loop.py          ← Multiple bugs (for i in 10, NameError, closure)
```

### Chosen Bug

**Mutable Default Argument in `snippets/foobar.py`**

```python
# BUGGY
def foo(bar=[]):
    bar.append("baz")
    return bar
```

First call: `foo()` → `["baz"]` ✅  
Second call: `foo()` → `["baz", "baz"]` ❌

See [[hot]] for full investigation.

---

## Graph Facts (from `graphify/graph.json`)

- **Nodes:** 16
- **Edges:** 16
- **Top hub:** `main.py` (degree 7)
- **Community:** `snippets/` (4 files)
- **EXTRACTED edges:** 12
- **INFERRED edges:** 4
- **Suspicious nodes (mutable default):** `foo` in `snippets/foobar.py`
- **Parse errors:** `snippets/io.py` (SyntaxError: `!==`)

See [[graph_reading_notes]] for full macro/meso/micro analysis.

---

## Architecture Links

- [[architecture]] — Block diagram and module flow
- [[oop_map]] — Module dependency and function map

---

## Investigation Links

- [[hot]] — Bug-critical area focus
- [[bug_investigation]] — How the bug was found
- [[root_cause]] — Why it happens (Python data model)
- [[fix_report]] — The fix and its verification

---

## Token Efficiency

Graph-guided reading saved **~60–80% of tokens** compared to naive reading.  
Full proof: [[token_efficiency]]

---

## File References

- `graphify/graph.json` — raw graph data
- `graphify/GRAPH_REPORT.md` — graph analysis report
- `reports/bug_report.md` — formal bug report
- `reports/root_cause.md` — root cause document
- `reports/agent_run_log.md` — agent workflow log
- `outputs/before_test_output.txt` — failing test
- `outputs/after_test_output.txt` — passing test
- `patches/fix.diff` — code diff
