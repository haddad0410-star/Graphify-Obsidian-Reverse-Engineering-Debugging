# Bug Report

**Assignment:** AI2 HW04 — EX04  
**Students:** Edward Haddad (214083115), Donia Naser (212810493)  
**Date:** 2026-06-12

---

## Bug Identity

| Field | Value |
|---|---|
| Repository | andela/buggy-python (commit 887009334e17556880f62d58315f96c2b305aa05) |
| File | `snippets/foobar.py` |
| Line | 8 |
| Function | `foo` |
| Bug Type | Mutable Default Argument |
| Severity | HIGH (logic error — silent accumulation) |

---

## Reproduction Steps

```bash
cd /Users/edwardhaddad/Downloads/AI2_HW4_Graphify_Obsidian
pytest tests/test_reproduction.py -v
```

### Actual Output (from `outputs/before_test_output.txt`)

```
platform darwin -- Python 3.11.0, pytest-9.0.3
collected 4 items

tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_first_call_returns_single_baz PASSED [ 25%]
tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_second_call_still_returns_single_baz FAILED [ 50%]
tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_called_multiple_times_always_returns_single_baz FAILED [ 75%]
tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_with_explicit_arg_is_not_affected PASSED [100%]

FAILED: Expected ['baz'] on second call but got ['baz', 'baz'].
FAILED: Call #2: Expected ['baz'] but got ['baz', 'baz'].

2 failed, 2 passed in 0.02s
```

**Bug is REAL and REPRODUCED.**

---

## Buggy Code

```python
# original_repo/snippets/foobar.py, line 8
def foo(bar=[]):         # ← MUTABLE DEFAULT ARGUMENT
    bar.append("baz")
    return bar
```

---

## Behavior

| Call | Expected | Actual (buggy) | Pass? |
|---|---|---|---|
| `foo()` (1st) | `['baz']` | `['baz']` | ✅ |
| `foo()` (2nd) | `['baz']` | `['baz', 'baz']` | ❌ |
| `foo()` (3rd) | `['baz']` | `['baz', 'baz', 'baz']` | ❌ |
| `foo(['x'])` | `['x', 'baz']` | `['x', 'baz']` | ✅ |

---

## Root Cause (Summary)

Python evaluates default argument values **once at definition time**. The expression `[]` creates a single list object stored in `foo.__defaults__[0]`. Every call that uses the default gets a reference to this same object. Since `list.append()` mutates in place, each call permanently grows the default list.

Full root cause analysis: `reports/root_cause.md`

---

## Additional Bugs Discovered (Not Fixed)

| File | Line | Bug | Severity |
|---|---|---|---|
| `snippets/io.py` | 18 | `!==` SyntaxError (not valid Python) | ERROR |
| `snippets/loop.py` | ~5 | `for i in 10:` (int not iterable) | ERROR |
| `snippets/loop.py` | ~10 | `{}` used as empty list literal | MEDIUM |
| `snippets/loop.py` | ~15 | `NameError: lambdamethods` | ERROR |
| `main.py` | 1 | ImportError (only `foo` exported, 6 imported) | ERROR |

These were detected by the graph reader but are out of scope for this assignment.

---

## Evidence Files

| Evidence | Path | Description |
|---|---|---|
| Bug test | `tests/test_reproduction.py` | 4 tests, 2 FAIL on buggy code |
| Before output | `outputs/before_test_output.txt` | Actual pytest output showing 2 FAILED |
| Graph flag | `graphify/graph.json` node id=6 | `has_mutable_default: true` (AST-extracted) |
| Graph report | `graphify/GRAPH_REPORT.md` | "Suspicious Nodes" section |
| Obsidian | `obsidian_vault/hot.md` | Bug-critical area analysis |
