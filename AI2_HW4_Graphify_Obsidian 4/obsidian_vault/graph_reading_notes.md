# Graph Reading Notes — andela/buggy-python

← [[index]] | [[hot]]

> Graph data source: `graphify/graph.json` (local AST extractor, NOT official Grphify)

---

## Three Reading Levels

### 🌐 Macro Reading — Whole Graph Overview

**Number of nodes:** 16  
**Number of edges:** 16  
**Files scanned:** 5  

At the macro level, we first ask: "Who is connected to whom and where are the densest clusters?"

**Top hubs (by degree):**

| Rank | Node | Type | Degree | In | Out |
|---|---|---|---|---|---|
| 1 | `main.py` | file | 7 | 0 | 7 |
| 2 | `snippets` | module | 6 | 6 | 0 |
| 3 | `snippets/__init__.py` | file | 2 | 0 | 2 |
| 4 | `snippets/foobar.py` | file | 2 | 0 | 2 |
| 5 | `foo` | function | 2 | 1 | 1 |

**Key macro observation:** `main.py` has out-degree 7 but in-degree 0. This is the ENTRY POINT with no callers. `snippets` (module) has in-degree 6 — it is the BRIDGE between main and all submodules.

**Communities detected:**

| Community | Files |
|---|---|
| `root` | `main.py` |
| `snippets` | `__init__.py`, `foobar.py`, `io.py`, `loop.py` |

Two communities: the entry point and the package. The `snippets` module node is the bridge between them.

**Macro conclusion:** Small, flat codebase. Two-layer architecture. Entry point → package bridge → four modules.

---

### 🔍 Meso Reading — Community Deep Dive

**Community:** `snippets/`

This community has 4 files. They share a namespace (`snippets.*`) and are connected via `__init__.py`. Let's read the community:

**Internal edges within `snippets/` community:**

| Edge | Type | Label | Confidence |
|---|---|---|---|
| `snippets/__init__.py` → `snippets.foobar` | EXTRACTED | `defines_module` | 1.0 |
| `snippets/foobar.py` → `foo` | EXTRACTED | `defines_function` | 1.0 |
| `snippets/foobar.py` → `snippets.foobar` | EXTRACTED | `defines_module` | 1.0 |
| `snippets/io.py` → `snippets.io` | EXTRACTED | `defines_module` | 1.0 |
| `snippets/loop.py` → `lambda_array` | EXTRACTED | `defines_function` | 1.0 |

**Key meso observation:** `io.py` has no function nodes extracted — it had a SyntaxError. The extractor created a file node but no function nodes. This is a structural gap visible at the meso level.

**Meso conclusion:** The `snippets/` community is a package meant to provide 5–6 functions. Currently only `foo` is reachable. The broken `__init__.py` makes this community only partially functional.

---

### 🔬 Micro Reading — Node, Edge, Confidence

**Micro target: Node `foo` (ID=6)**

```
Node:
  id:    6
  type:  function
  label: foo
  source_file: snippets/foobar.py
  line:  8
  has_mutable_default: True   ← SUSPICIOUS FLAG
```

**Edges touching `foo`:**

| From | To | Edge Type | Label | Confidence |
|---|---|---|---|---|
| `snippets/foobar.py` | `foo` | EXTRACTED | `defines_function` | 1.0 |
| `foo` | `append` | INFERRED | `calls` | 0.7 |

**Micro interpretation:**
- The EXTRACTED edge `foobar.py → foo` is a hard fact (AST parsed it). Confidence=1.0.
- The INFERRED edge `foo → append` means "foo calls something named `append`" — we know this from code analysis but the target is a method reference, so confidence=0.7.
- The `has_mutable_default=True` flag was EXTRACTED from the AST: we can see `def foo(bar=[])` has a `List` node as its default argument.

**Source verification:** Opened `snippets/foobar.py` line 8 → confirmed `def foo(bar=[]):`.

---

## Edge Type Analysis

| Type | Count | What It Means |
|---|---|---|
| EXTRACTED | 12 | Directly from Python AST — high confidence, no interpretation needed |
| INFERRED | 4 | From import/naming heuristics — medium confidence, human verification recommended |
| AMBIGUOUS | 0 | None found — this codebase is straightforward enough |

**Key INFERRED edges (require human verification):**

1. `main.py →[imports_lambda_array, INFERRED]→ snippets` — confidence=0.6 (import commented out)
2. `foo →[calls, INFERRED]→ append` — confidence=0.7 (method call, target is a built-in)

---

## God Nodes, Hubs, Bridges

### Hub
`main.py` (degree=7): A hub in the sense that all information flows through it. However, it's the entry point — not a bottleneck in the runtime sense.

### Bridge
`snippets` module node (degree=6, in=6): Acts as the bridge between `main.py` and all submodules. If this bridge breaks (which it does — `__init__.py` is broken), the whole system fails.

### God Node Risk
`snippets/__init__.py` is a potential God Node — it controls what the entire package exposes. Currently it only exports one function. This makes it an inverted God Node: a single point of failure by omission.

### Isolated Area
`snippets/io.py` is effectively isolated due to SyntaxError. It appears in the graph (file node exists) but has no function nodes and its edges are INFERRED only.

---

## Bug Path Through the Graph

```
main.py (hub, degree=7)
  └─[EXTRACTED, imports_foo, conf=1.0]─► snippets (bridge, degree=6)
                                             └─[EXTRACTED, re-export]─► snippets/foobar.py
                                                                             └─[EXTRACTED, defines_function]─► foo
                                                                                                                   ↑
                                                                                      SUSPICIOUS: has_mutable_default=True
```

**Why graph-guided navigation helped:** Without the graph, we would read all 5 files naively. With the graph, we navigated the path `main.py → snippets → foobar.py → foo` in 3 steps and found the flagged node immediately.

---

## Token Efficiency Impact

See [[token_efficiency]] for full proof.

Quick summary: Graph-guided navigation needed only ~5 files (~guided path). Naive reading required all files. The `has_mutable_default` flag alone saved reading `io.py` (920 chars with SyntaxError) and `loop.py` (382 chars with multiple bugs).

---

## Links

← [[index]] | [[hot]] | [[architecture]] | [[token_efficiency]]
