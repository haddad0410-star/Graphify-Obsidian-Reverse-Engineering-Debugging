# Architecture — andela/buggy-python

← [[index]]

---

## Architecture Block Diagram

> Diagram file: `diagrams/architecture_block_diagram.png`

The system has a simple flat architecture with one entry point and one package:

```
┌─────────────────────────────────────────────────────────┐
│  main.py  (Entry Point)                                 │
│  ─ imports from snippets: lambda_array, read_file,      │
│    calculate_unpaid_loans, calculate_paid_loans,        │
│    average_paid_loans, foo                              │
│  ─ runs assertions on results                           │
└──────────────────────┬──────────────────────────────────┘
                       │ from snippets import (...)
                       ▼
┌─────────────────────────────────────────────────────────┐
│  snippets/  (Python Package)                            │
│  ┌────────────────────────────────────────────────────┐ │
│  │  __init__.py                                       │ │
│  │  # from .loop import lambda_array  ← COMMENTED    │ │
│  │  # from .io import (...)           ← COMMENTED    │ │
│  │  from .foobar import foo           ← ACTIVE       │ │
│  └──┬──────────────────────────────────────────────── ┘ │
│     │                                                   │
│  ┌──▼──────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │  foobar.py  │  │    io.py     │  │   loop.py     │  │
│  │  foo()      │  │  read_file() │  │lambda_array() │  │
│  │  ⚠ BUG     │  │  ⚠ SYNTAX   │  │  ⚠ TYPERRR   │  │
│  └─────────────┘  └──────┬───────┘  └───────────────┘  │
└──────────────────────────┼─────────────────────────────┘
                           │ open()
                           ▼
                    loans.json  (15 loan records)
```

---

## Module Dependency Flow

| Module | Depends On | Type |
|---|---|---|
| `main.py` | `snippets` | EXTRACTED import |
| `snippets/__init__.py` | `snippets.foobar` | EXTRACTED re-export |
| `snippets/__init__.py` | `snippets.loop` | COMMENTED OUT |
| `snippets/__init__.py` | `snippets.io` | COMMENTED OUT |
| `snippets/io.py` | `loans.json` | EXTRACTED (open) |
| `snippets/io.py` | `json` stdlib | EXTRACTED |

---

## Architectural Concerns Identified

1. **Broken package init** — `__init__.py` exports only `foo`; main.py tries to import 6 names → `ImportError` at runtime.

2. **SyntaxError in io.py** — The `!==` operator (JavaScript) on line 18 makes this file completely unrunnable in Python. No AST can be built from it.

3. **Multiple errors in loop.py** — `for i in 10` (should be `range(10)`), wrong container type (`{}` vs `[]`), `lambdamethods` NameError, and a classic Python closure bug in the lambda.

4. **No formal test framework** — The repo uses assertion statements in `main.py` as tests. We added `pytest` tests as part of the assignment.

5. **Single Point of Failure** — All functionality flows through `main.py` → `snippets`. There is no defensive fallback.

---

## Key Architectural Patterns

### Hub Pattern
`main.py` is the only entry point and imports from all parts of the system. Degree=7 in the graph.

### Package/Community Pattern
`snippets/` forms a community: 4 files with dense internal edges (import/define) and one external edge to main.

### Bridge
`snippets/__init__.py` acts as the bridge between `main.py` and the individual modules. Its current broken state prevents the whole system from functioning.

---

## Before/After Architecture Understanding

**Before graph analysis:** Only knew there was a `snippets/` package.

**After graph analysis:**
- Identified `main.py` as the hub (degree=7)
- Identified `snippets/` as a community
- Found 3 broken files before reading them (parse error + graph flags)
- Located the primary bug via `has_mutable_default` flag
- Avoided reading 1,302 characters of irreparably broken code

---

## Links

← [[index]] | [[oop_map]] | [[graph_reading_notes]] | [[hot]]
