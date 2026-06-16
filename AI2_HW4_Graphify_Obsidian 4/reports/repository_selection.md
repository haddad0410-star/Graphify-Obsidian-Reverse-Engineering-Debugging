# Repository Selection Report

**Assignment:** AI2 HW04 — EX04  
**Students:** Edward Haddad (214083115), Donia Naser (212810493)  
**Date:** June 2026

---

## Comparison Table

All three repositories were inspected via GitHub API and file downloads before selection.

| Repository | Pros | Cons | Setup Difficulty | Codebase Size | Bug Clarity | Testability | Graphify Usefulness | Obsidian Usefulness | Token-Saving Proof Potential | Risk | Recommendation |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **soarsmu/BugsInPy** | Real bugs from professional projects; realistic investigation scenario; multiple bug classes | Requires virtual environment per bug; dependency installation often fails; complex framework to understand before using | HIGH — needs per-project venv, pip installs, sometimes C extensions | LARGE — hundreds of files per project | Medium — bugs are subtle and real | Medium — test suites exist but setup is fragile | HIGH — many files, rich graph | HIGH — complex structure to navigate | HIGH — many files to avoid reading | HIGH — environment issues waste time; assignment says "don't insist if it fails" | NOT CHOSEN (risk too high) |
| **martinpeck/broken-python** | Simple Python 2/3 syntax bugs; easy to understand; no dependencies | Only 2 directories, 1–5 files total; `polygons.py` has a `turtle` dependency (GUI); most bugs are syntax errors caught at parse time, not runtime; no package structure; almost no OOP | LOW | TINY — ~5 files total | HIGH for syntax bugs; LOW for semantic bugs | LOW — no test files; interactive CLI scripts | LOW — too few files for meaningful graph | LOW — too few files for meaningful vault | LOW — few files to compare | LOW | NOT CHOSEN (too small for reverse engineering) |
| **andela/buggy-python** | Clear package structure (`snippets/` with `__init__.py`); multiple files with different bug types; clean assertion-based test runner in `main.py`; no dependencies beyond Python 3; JSON data file; classic semantic bug (mutable default arg) good for teaching; whole project runs without venv | Small (5 Python files); no formal test framework pre-existing (we add pytest) | LOW — `python3 main.py` is the only requirement | SMALL-MEDIUM — 5 Python files + loans.json; enough for graph | HIGH — bugs are clear, specific, and reproducible | HIGH — we add pytest; assertions in main.py serve as built-in tests | MEDIUM — 5 nodes, import edges, function call edges, community structure | MEDIUM — package structure fits Obsidian vault navigation well | MEDIUM-HIGH — we compare reading all 5 files vs. graph-guided path | LOW | **CHOSEN ✅** |

---

## Selected Repository

### Repository Details

| Field | Value |
|---|---|
| **Name** | andela/buggy-python |
| **URL** | https://github.com/andela/buggy-python |
| **License** | Not specified in repo |
| **Language** | Python 3 |
| **Cloned commit** | (exact hash recorded after clone — see original_repo/) |
| **File count** | 5 Python files + 1 JSON + supporting files |
| **Dependencies** | Python 3 standard library only (`json` module) |

### File Structure of Selected Repository

```
buggy-python/
├── main.py                     # Entry point; imports from snippets; runs assertions
├── loans.json                  # Data file (15 loan records)
├── README.md                   # Describes bugs and instructions
├── .gitignore
├── .editorconfig
└── snippets/
    ├── __init__.py             # Package init; most imports COMMENTED OUT (bug!)
    ├── foobar.py               # Mutable default argument bug
    ├── io.py                   # Multiple bugs (wrong operators, wrong builtins)
    └── loop.py                 # Lambda closure + loop bugs
```

### Bug Selected

**Primary Bug: Mutable Default Argument in `snippets/foobar.py`**

```python
# BUGGY CODE
def foo(bar=[]):
    bar.append("baz")
    return bar
```

**Why this bug is ideal for the assignment:**

1. **It is a real, documented Python semantic pitfall** — Python evaluates default arguments once at function definition time. The `[]` is created once and shared across all calls.
2. **Clear before/after proof** — First call passes the assertion; second call fails.
3. **Reproducible without environment setup** — Just `python3 main.py` or `pytest`.
4. **Root cause is architectural** — Can explain via graph: `foo` has a state-sharing edge (implicit) between calls via mutable default.
5. **Fits token-efficiency narrative** — Graph-guided navigation leads us directly to `foobar.py` without reading `io.py` or `loop.py`.
6. **Good for OOP/architecture discussion** — Demonstrates Python's data model and object identity.

**Secondary bugs identified (not our primary focus, but documented):**

- `snippets/__init__.py`: imports commented out (means other functions unreachable from main)
- `snippets/loop.py`: `for i in 10` (TypeError), `{}` instead of `[]`, `lambdamethods` (NameError), lambda closure bug
- `snippets/io.py`: `data("loans")` instead of `data["loans"]`, `!==` instead of `!=` (SyntaxError), `sun()` (NameError), `length()` (NameError), `loan.amount` / `loan.status` (AttributeError, should be `["amount"]` / `["status"]`)

### Why This Repository Fits the Assignment

| Criterion | Satisfied? | Explanation |
|---|---|---|
| Small enough to understand | ✅ | 5 Python files; readable in 10 minutes |
| Large enough for reverse engineering | ✅ | Package with `__init__.py` creates real import edges; 5 distinct modules |
| Has a clear bug | ✅ | Mutable default arg in `foobar.py` fails deterministically |
| Failing-before / passing-after proof | ✅ | `pytest` before fix fails; after fix passes |
| Easy to run tests | ✅ | `python3 main.py` or `pytest tests/` — no setup needed |
| Easy to create architecture and OOP diagrams | ✅ | Clear module dependency structure |
| Easy to build meaningful Graphify graph | ✅ | Import edges, function call edges, module community |
| Easy to show token savings | ✅ | Naive: read all 5 files (270+ lines); graph-guided: read only `foobar.py` (10 lines) |
| Low environment/dependency risk | ✅ | Pure Python 3, no pip installs |

### Expected Risk

**LOW.** The only risk is that `main.py` imports functions that are not exported from `__init__.py` (causing `ImportError`). This is handled by our test design: we import directly from `snippets.foobar` in our pytest tests, bypassing the broken `__init__.py`.

---

*Inspected via GitHub API on 2026-06-12. All file contents verified before selection.*
