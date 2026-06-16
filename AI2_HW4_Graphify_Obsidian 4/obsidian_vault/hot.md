# HOT — Bug-Critical Area

> **Focus:** `snippets/foobar.py` — Mutable Default Argument Bug  
> **Confidence:** EXTRACTED (1.0) — Flagged directly by AST analysis

---

## Suspected Files

| File | Risk Level | Reason |
|---|---|---|
| `snippets/foobar.py` | 🔴 PRIMARY BUG | `foo(bar=[])` — mutable default list |
| `snippets/io.py` | 🔴 BROKEN | SyntaxError: `!==` on line 18 — cannot parse |
| `snippets/loop.py` | 🟠 BROKEN | `for i in 10` (TypeError), NameError, closure bug |
| `snippets/__init__.py` | 🟡 BROKEN | Most imports commented out → `main.py` ImportError |

---

## Suspected Functions

| Function | File | Line | Issue |
|---|---|---|---|
| `foo` | `snippets/foobar.py` | 8 | **Mutable default argument `bar=[]`** |
| `lambda_array` | `snippets/loop.py` | 7 | `for i in 10` TypeError; wrong container; NameError |
| `calculate_unpaid_loans` | `snippets/io.py` | 10 | SyntaxError prevents loading |

**Primary investigation target: `foo` in `foobar.py`**

---

## Graph Nodes Involved

```
Node 0:  main.py          [file]         degree=7  ← HUB
Node 4:  snippets/foobar.py [file]       degree=2
Node 5:  snippets.foobar  [module]       degree=1
Node 6:  foo              [function]     degree=2  ← BUG NODE
Node 14: snippets         [module]       degree=6  ← BRIDGE
```

---

## Graph Edges Involved

```
Edge: main.py →[EXTRACTED, imports_foo, conf=1.0]→ snippets
Edge: snippets/foobar.py →[EXTRACTED, defines_function, conf=1.0]→ foo
Edge: foo →[INFERRED, calls, conf=0.7]→ append
```

**Edge type explanation:**
- `EXTRACTED` — confirmed directly from Python AST parse
- `INFERRED` — the call to `append` is inferred (known method of list)

---

## Path to Root Cause

```
main.py
  └─[imports_foo, EXTRACTED]─► snippets.__init__
                                    └─[from .foobar import foo, EXTRACTED]─► foobar.py
                                                                                  └─[defines_function, EXTRACTED]─► foo()
                                                                                                                         └─ bar=[]  ← MUTABLE DEFAULT
```

**Why graph-guided navigation was faster:** The graph flagged node `foo` with `has_mutable_default=True` before we read any code. We navigated directly to `foobar.py` without reading `io.py` (920 chars, SyntaxError) or `loop.py` (382 chars, multiple bugs).

---

## The Bug

**Buggy code (`original_repo/snippets/foobar.py`, line 8):**

```python
def foo(bar=[]):
    bar.append("baz")
    return bar
```

**Failing behavior:**
```
>>> foo()
['baz']      # first call — passes assertion
>>> foo()
['baz', 'baz']   # second call — FAILS assertion: ['baz', 'baz'] != ['baz']
```

**Test evidence:** `pytest tests/test_reproduction.py`
- `test_foo_first_call_returns_single_baz` → PASSED
- `test_foo_second_call_still_returns_single_baz` → **FAILED**
- `test_foo_called_multiple_times_always_returns_single_baz` → **FAILED**

See `outputs/before_test_output.txt` for full output.

---

## Fix Summary

```python
# FIXED code (fixed_repo/snippets/foobar.py)
def foo(bar=None):
    if bar is None:
        bar = []
    bar.append("baz")
    return bar
```

**After fix:** All 5 tests pass. See `outputs/after_test_output.txt`.

**Diff:** `patches/fix.diff`

---

## What Changed in Understanding

Before investigation:
- Only knew: "main.py imports from snippets"

After graph analysis:
- Knew: `foo` is at `foobar.py:8` with mutable default
- Knew: `io.py` and `loop.py` were broken (parse error and NameErrors)
- Knew: `__init__.py` only exports `foo` — other functions unreachable

The graph reduced investigation from reading ~3,000+ characters of broken code to reading ~300 characters of the specific bug location.

---

## Links

← [[index]] | [[root_cause]] | [[fix_report]] | [[bug_investigation]] | [[token_efficiency]]
