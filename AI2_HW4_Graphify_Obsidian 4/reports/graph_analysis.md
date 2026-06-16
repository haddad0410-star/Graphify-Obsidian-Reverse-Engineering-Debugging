# Graph Analysis Report

**Assignment:** AI2 HW04 — EX04  
**Students:** Edward Haddad (214083115), Donia Naser (212810493)  
**Tool:** Local Graphify-compatible AST extractor (`src/graph_reader.py`)  
**Graph data:** `graphify/graph.json`, `graphify/GRAPH_REPORT.md`

---

## Graph Overview

| Metric | Value |
|---|---|
| Total nodes | 16 |
| Total edges | 16 |
| EXTRACTED edges | 12 (confidence = 1.0) |
| INFERRED edges | 4 (confidence = 0.7–0.8) |
| AMBIGUOUS edges | 0 |
| Parse errors | 1 (snippets/io.py — SyntaxError line 18) |
| Suspicious nodes | 1 (foo — has_mutable_default) |

---

## Macro Level Analysis (Whole Graph)

The macro level answers: **What is the overall shape and health of this codebase?**

**Structure:** Two communities connected by the `snippets` bridge module:
1. **Root community** — `main.py` as the entry point / god node
2. **Snippets community** — `snippets/__init__.py`, `foobar.py`, `io.py`, `loop.py`

**Dominant hub:** `main.py` with degree=7 (edges to 7 other nodes)  
**Bridge:** `snippets` module (degree=6) — connects communities

**Health issues at macro level:**
- `io.py` has a SyntaxError (line 18: `!==` is not valid Python)
- `main.py` imports 6 names (`foo`, `bar`, `baz`, `qux`, `quux`, `quuz`) but only `foo` is exported

**God Node:** `main.py` — over-connected entry point that imports from all modules. Any change to the `snippets/` package is seen immediately by `main.py`.

---

## Meso Level Analysis (Communities)

The meso level answers: **Which subsystems exist, and how do they relate?**

### Community 1: Root Layer
- `main.py` — entry point; imports `foo` from `snippets`
- `loans.json` — data file loaded by main

**Role:** Integration layer — drives the whole program

### Community 2: Snippets Package
- `snippets/__init__.py` — package boundary; exports only `foo`
- `snippets/foobar.py` — contains the `foo` function (our bug target)
- `snippets/io.py` — I/O functions (SyntaxError, cannot parse)
- `snippets/loop.py` — loop utilities (multiple bugs)

**Role:** Implementation layer — all reusable logic

### Cross-Community Bridge
The `snippets` module node is the bridge: it appears in both communities and holds all inter-community edges. Any change to what `snippets/__init__.py` exports immediately affects `main.py`.

---

## Micro Level Analysis (Individual Nodes)

The micro level answers: **What do specific nodes tell us about specific risks?**

### Node: `foo` (id=6)
```
type:     function
file:     snippets/foobar.py
line:     8
metadata: has_mutable_default = true
edges:    DEFINED_IN (foobar.py → foo, EXTRACTED, confidence=1.0)
          EXPORTED_BY (foo → snippets/__init__.py, INFERRED, confidence=0.7)
```

**Reading:** The `EXTRACTED` flag `has_mutable_default=True` is a direct AST finding — Python `ast.List` was found as the default value of argument `bar`. Confidence 1.0 means we observed this in the syntax tree, not inferred from behavior.

### Node: `main.py` (id=0)
```
type:   file
degree: 7 (highest in graph)
edges:  IMPORTS → snippets/__init__.py
        IMPORTS → snippets/foobar.py (direct)
        IMPORTS → ... (multiple broken imports)
```

**Reading:** High degree makes this a hub. The `INFERRED` import edges (confidence=0.8) reflect that `main.py` tries to import 6 names but only `foo` resolves — the others produce ImportError at runtime.

### Node: `snippets/io.py` (id=8)
```
type:       file
parse_error: "invalid syntax (io.py, line 18)"
```

**Reading:** Cannot be analyzed further — AST parsing fails. This signals a syntax-level corruption. The `!==` operator (JavaScript-style) is not valid Python.

---

## Edge Type Analysis

| Type | Count | Meaning |
|---|---|---|
| EXTRACTED | 12 | Directly observed in AST — imports, function defs, class defs |
| INFERRED | 4 | Heuristic inference — likely relationships based on naming/structure |
| AMBIGUOUS | 0 | No ambiguous edges found |

All critical edges (the bug-finding edges) are EXTRACTED with confidence=1.0 — maximum reliability.

---

## Graph Navigation Path to Bug

```
main.py (hub, degree=7)
    ↓ IMPORTS (EXTRACTED)
snippets (module, bridge, degree=6)
    ↓ CONTAINS (EXTRACTED)
snippets/foobar.py (file)
    ↓ DEFINES (EXTRACTED)
foo (function, has_mutable_default=True)  ← BUG HERE
```

**Steps:** 4 nodes traversed, 3 edges followed  
**Tokens for navigation:** ~50 tokens (just reading node metadata)  
**vs. naive reading all source:** 698 tokens  
**Source savings:** 93.1%

---

## Comparison to Official Grphify

| Aspect | Official Grphify | Our Implementation |
|---|---|---|
| AST extraction | ✅ | ✅ |
| Node types (file/module/class/function) | ✅ | ✅ |
| Edge types (EXTRACTED/INFERRED/AMBIGUOUS) | ✅ | ✅ |
| graph.json format | ✅ | ✅ (compatible) |
| Confidence scores | ✅ | ✅ |
| Mutable default detection | unknown | ✅ |
| Parse error detection | unknown | ✅ |
| Installable as CLI | ✅ | N/A — script only |

**Note:** Official Grphify was not installable in this environment. `src/graph_reader.py` is a transparent local replacement built using Python `ast`. All outputs are labeled with disclaimer.
