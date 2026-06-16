# AI2 HW04 — EX04: Reverse Engineering, Debugging and Token-Efficient Agentic AI with Graphify and Obsidian

**Students:** Edward Haddad (214083115) | Donia Naser (212810493)  
**Course:** Artificial Intelligence 2  
**Assignment:** EX04 — Graphify + Obsidian  
**Date:** 2026-06-12

---

## Quick Start

```bash
# Clone and set up
git clone <this-repo>
cd AI2_HW4_Graphify_Obsidian
pip3 install -r requirements.txt

# Run bug reproduction tests (should show 2 FAILED)
pytest tests/test_reproduction.py -v

# Run fix verification tests (should show 5 PASSED)
pytest tests/test_fix.py -v

# Generate the knowledge graph
python3 src/graph_reader.py original_repo graphify

# Run the AI agent workflow
python3 src/agent_workflow.py

# Run the project validator
python3 src/validator.py

# Run all tests
pytest tests/ -v
```

---

## Repository Structure

```
AI2_HW4_Graphify_Obsidian/
├── assignment_materials/        # PDFs (read-only)
├── original_repo/               # Cloned repo — UNMODIFIED
│   └── snippets/foobar.py       # Contains the bug (line 8)
├── fixed_repo/                  # Copy with fix applied
│   └── snippets/foobar.py       # Fixed: def foo(bar=None):
├── patches/
│   └── fix.diff                 # Exact diff
├── graphify/
│   ├── graph.json               # Knowledge graph (16 nodes, 16 edges)
│   ├── GRAPH_REPORT.md          # Full graph analysis report
│   ├── graph_summary.md         # Compact summary
│   └── graph.html               # HTML visualization
├── obsidian_vault/
│   ├── index.md                 # Navigation hub
│   ├── hot.md                   # Bug-critical area
│   ├── architecture.md          # Architecture analysis
│   ├── oop_map.md               # OOP / module map
│   ├── bug_investigation.md     # Investigation process
│   ├── root_cause.md            # Root cause explanation
│   ├── fix_report.md            # Fix details
│   ├── graph_reading_notes.md   # Macro/meso/micro analysis
│   └── token_efficiency.md      # Token savings proof
├── diagrams/
│   ├── architecture_block_diagram.png
│   ├── oop_class_diagram.png
│   └── graph_path_to_bug.png
├── reports/
│   ├── requirements_checklist.md
│   ├── repository_selection.md
│   ├── bug_report.md
│   ├── root_cause.md
│   ├── fix_report.md
│   ├── before_after.md
│   ├── graph_analysis.md
│   ├── token_efficiency.md
│   └── agent_run_log.md
├── outputs/
│   ├── before_test_output.txt   # Actual pytest output — 2 FAILED
│   ├── after_test_output.txt    # Actual pytest output — 5 PASSED
│   └── token_report.json        # Token comparison data
├── src/
│   ├── graph_reader.py          # Local Graphify-compatible AST extractor
│   ├── diagrams.py              # Diagram generation (matplotlib/networkx)
│   ├── agent_workflow.py        # Deterministic AI agent pipeline
│   ├── validator.py             # Project structure validator
│   ├── token_counter.py         # Token counting utility
│   ├── bug_analyzer.py          # Bug analysis from graph
│   └── patcher.py               # Fix application utility
├── tests/
│   ├── test_reproduction.py     # Proves the bug exists
│   ├── test_fix.py              # Proves the fix works
│   └── test_project_structure.py # Validates all deliverables
├── screenshots/
│   └── README.md                # Screenshot instructions
├── .env.example                 # API key template (no real keys)
├── .gitignore
└── requirements.txt
```

---

## Part 1: Repository Selection

Three candidate repositories were evaluated:

| Repository | Bugs | Package Structure | Graph-Worthiness | Selected |
|---|---|---|---|---|
| soarsmu/BugsInPy | Real Python project bugs | Complex | High, complex setup | No |
| martinpeck/broken-python | Simple syntax errors | Minimal | Too small | No |
| **andela/buggy-python** | **Mutable default arg + others** | **Full package** | **Ideal for demo** | **✅ Yes** |

**Selected:** `andela/buggy-python`  
**Commit:** `887009334e17556880f62d58315f96c2b305aa05`  
**Reason:** Clear mutable default argument bug, full Python package structure (making graph analysis meaningful), importable via `sys.path`, multiple additional bugs to discover.

Full comparison: `reports/repository_selection.md`

---

## Part 2: Bug Found and Reproduced

### The Bug

**File:** `original_repo/snippets/foobar.py`, **Line 8**

```python
def foo(bar=[]):       # ← MUTABLE DEFAULT ARGUMENT
    bar.append("baz")
    return bar
```

**Type:** Mutable Default Argument — Python evaluates default argument values once at function definition time. The `[]` creates ONE list object, shared across all calls. Each call that uses the default permanently mutates it.

### Proof of Reproduction (real pytest output from `outputs/before_test_output.txt`)

```
platform darwin -- Python 3.11.0, pytest-9.0.3
collected 4 items

tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_first_call_returns_single_baz PASSED
tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_second_call_still_returns_single_baz FAILED
tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_called_multiple_times_always_returns_single_baz FAILED
tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_with_explicit_arg_is_not_affected PASSED

FAILED: Expected ['baz'] on second call but got ['baz', 'baz'].

2 failed, 2 passed in 0.02s
```

**The bug is REAL and REPRODUCED.**

---

## Part 3: Graphify / Knowledge Graph

### Tool Used

Official Grphify was not available for installation. Per the assignment instructions ("If the tool is not installable... implement a transparent Graphify-compatible Python AST extractor"), we built `src/graph_reader.py` using Python's built-in `ast` module.

All outputs are clearly labeled: `local-graphify-compatible-ast-extractor, NOT official Grphify`.

### Graph Results

```bash
python3 src/graph_reader.py original_repo graphify
```

**Output:** `graphify/graph.json` (16 nodes, 16 edges)

| Metric | Value |
|---|---|
| Nodes | 16 |
| Edges | 16 |
| EXTRACTED edges (confidence=1.0) | 12 |
| INFERRED edges (confidence=0.7–0.8) | 4 |
| AMBIGUOUS edges | 0 |
| Parse errors detected | 1 (snippets/io.py — SyntaxError line 18) |
| Bug flags detected | 1 (foo — has_mutable_default=True) |

### Graph Analysis (Three Levels)

**Macro (Whole Graph):**  
- Hub: `main.py` (degree=7) — God Node / entry point
- Bridge: `snippets` module (degree=6) — connects two communities
- Two communities: Root (main.py) and Snippets (package)
- Health issues: SyntaxError in io.py, broken imports in main.py

**Meso (Community):**  
- Community 1: `main.py` + `loans.json`
- Community 2: `snippets/__init__.py` + `foobar.py` + `io.py` + `loop.py`
- Bridge between communities: `snippets` module

**Micro (Individual Nodes):**  
- Node `foo` (id=6): `has_mutable_default=True`, EXTRACTED confidence=1.0
- Node `snippets/io.py` (id=8): `parse_error: SyntaxError line 18`

Full analysis: `reports/graph_analysis.md`

---

## Part 4: Obsidian Vault

The Obsidian vault at `obsidian_vault/` contains 9 interlinked pages:

| Page | Content |
|---|---|
| `index.md` | Main navigation hub with wikilinks to all pages |
| `hot.md` | Bug-critical area — `snippets/foobar.py` focus |
| `architecture.md` | ASCII architecture diagram, module dependency flow |
| `oop_map.md` | Module table with function signatures |
| `bug_investigation.md` | 6-step investigation using graph navigation |
| `root_cause.md` | Python mutable default argument mechanism |
| `fix_report.md` | Before/after code + test results |
| `graph_reading_notes.md` | Macro/meso/micro reading levels |
| `token_efficiency.md` | Token comparison with scalability analysis |

**To view in Obsidian:** Open Obsidian → Add Vault → Select `obsidian_vault/` folder → Open `index.md`

Wikilinks used throughout: `[[index]]`, `[[hot]]`, `[[root_cause]]`, `[[fix_report]]`, etc.

---

## Part 5: Diagrams

Three diagrams generated by `src/diagrams.py`:

### Architecture Block Diagram (`diagrams/architecture_block_diagram.png`)
Shows the three-layer architecture: Source Files → Graphify/AST → Obsidian Vault → AI Agent

### OOP Class Diagram (`diagrams/oop_class_diagram.png`)
Shows class `Foo` and its methods (`foo`, `baz`) with the mutable default argument highlighted

### Graph Path to Bug (`diagrams/graph_path_to_bug.png`)
Shows the navigation path: `main.py → snippets → foobar.py → foo (BUG)`

---

## Part 6: AI Agent Workflow

`src/agent_workflow.py` implements a LangGraph-inspired deterministic 8-agent pipeline:

```
Agent 1: GraphReaderAgent      — reads graph.json, identifies hub/communities
Agent 2: ArchitectureAnalyst   — identifies layers, concerns
Agent 3: BugHunterAgent        — navigates graph to find has_mutable_default flag
Agent 4: RootCauseAgent        — reads foobar.py source, explains mechanism
Agent 5: FixPlannerAgent       — verifies fix in fixed_repo
Agent 6: TestRunnerAgent       — reads before/after test output files
Agent 7: TokenAuditorAgent     — compares naive vs guided token counts
Agent 8: ReviewerAgent         — 13-check final audit
```

**Result:** 13/13 checks passed — WORKFLOW COMPLETE  
**Mode:** DETERMINISTIC (no real LLM API — no API keys required)  
**Log:** `reports/agent_run_log.md`

```bash
python3 src/agent_workflow.py
```

---

## Part 7: The Fix

### Change Made

```python
# BEFORE (original_repo/snippets/foobar.py)
def foo(bar=[]):
    bar.append("baz")
    return bar

# AFTER (fixed_repo/snippets/foobar.py)
def foo(bar=None):
    if bar is None:
        bar = []
    bar.append("baz")
    return bar
```

### Why This Works

- `None` is immutable — `foo.__defaults__` stays `(None,)` forever
- `if bar is None: bar = []` creates a fresh list on every default call
- Explicit `foo(bar=["x"])` still works correctly
- This is the canonical Python idiom (PEP 8 compatible)

### Test Results

| Suite | Before | After |
|---|---|---|
| `tests/test_reproduction.py` | **2 FAILED**, 2 passed | (confirms bug) |
| `tests/test_fix.py` | — | **5 PASSED**, 0 failed |

Proof files: `outputs/before_test_output.txt`, `outputs/after_test_output.txt`

---

## Part 8: Token Efficiency

### Key Result

Graph-guided navigation achieved **93.1% source code token savings**:

| Method | Tokens |
|---|---|
| Naive — read all Python files | 698 |
| Graph-guided — read only foobar.py | 48 |
| **Savings** | **650 tokens (93.1%)** |

### How the Graph Guided Us

1. Read `GRAPH_REPORT.md` "Suspicious Nodes" section (~50 tokens)
2. Found: `foo` in `snippets/foobar.py` has `has_mutable_default=True` (confidence=1.0)
3. Read only `snippets/foobar.py` (48 tokens)
4. **Skipped:** `io.py` (920 chars — SyntaxError), `loop.py` (382 chars — different bugs), `main.py` (1117 chars)

### Scale Analysis

| Codebase Size | Naive Tokens | Guided Tokens | Savings |
|---|---|---|---|
| Our demo (5 files) | 698 | 48 | 93% |
| Medium (200 files) | ~25,000 | ~2,000 | ~92% |
| Large (1,000 files) | ~125,000 | ~3,000 | ~97.6% |

**Honest disclosure:** For a 5-file codebase, the full graph/vault artifacts (graph.json + GRAPH_REPORT.md) are larger than the source itself. The 70-95% savings cited in Lecture 07 apply to medium/large codebases where the graph overhead is small relative to the total source.

Full analysis: `reports/token_efficiency.md`, `outputs/token_report.json`

---

## Notes and Disclaimers

1. **Graphify:** Official tool unavailable for installation. Transparent local replacement built as required by assignment instructions. All outputs labeled accordingly.

2. **Agent workflow:** Deterministic mode — no real LLM API calls, no API keys. Workflow implements the same agent architecture as LangGraph/CrewAI but uses rule-based logic reading actual files.

3. **Test isolation:** `main.py` fails with ImportError before reaching the `foo` bug. Tests import `snippets.foobar` directly via `importlib` to isolate the specific bug.

4. **Token efficiency honesty:** For a 5-file demo, full artifact overhead exceeds source size. We show multiple comparison views in `outputs/token_report.json` and explain the scalability dependency.

5. **Original repo preserved:** `original_repo/` is the unmodified clone. The fix is only in `fixed_repo/`.

---

## Commands Reference

```bash
# Bug reproduction
pytest tests/test_reproduction.py -v

# Fix verification  
pytest tests/test_fix.py -v

# Full test suite
pytest tests/ -v

# Graph generation
python3 src/graph_reader.py original_repo graphify

# Diagrams generation
python3 src/diagrams.py

# Agent workflow
python3 src/agent_workflow.py

# Validator
python3 src/validator.py

# Token counter
python3 src/token_counter.py original_repo .py

# Bug analyzer
python3 src/bug_analyzer.py graphify/graph.json
```

---

*Edward Haddad (214083115) | Donia Naser (212810493) — AI2 HW04 EX04*
