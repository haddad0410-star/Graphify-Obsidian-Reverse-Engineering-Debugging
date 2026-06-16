# Bug Investigation Log

← [[index]] | [[hot]]

---

## Investigation Process

### Step 1 — Start at the Graph (Macro Level)

Opened `graphify/graph.json`. Identified:
- Hub: `main.py` (degree=7)
- Community: `snippets/` (4 files)
- Suspicious flag: node `foo` has `has_mutable_default=True`
- Parse error: `snippets/io.py` (SyntaxError on line 18)

**Decision:** Follow the `imports_foo` edge from main.py to snippets, then to foobar.py.

### Step 2 — Navigate to Hot Zone (Meso Level)

Opened `graphify/GRAPH_REPORT.md`. Confirmed:
- `snippets/io.py` cannot parse → skip
- `snippets/loop.py` has no suspicious flags → lower priority
- `foobar.py` has `foo` with `has_mutable_default=True` → HIGH PRIORITY

**Files avoided:** `io.py` (920 chars, broken), `loop.py` (382 chars, bugs but not our focus)

### Step 3 — Read the Specific Node (Micro Level)

Opened `original_repo/snippets/foobar.py` (10 lines, ~150 chars).

```python
def foo(bar=[]):
    bar.append("baz")
    return bar
```

**Observation:** `bar=[]` is a mutable default argument. This is a classic Python pitfall.

### Step 4 — Verify with Test

Ran `pytest tests/test_reproduction.py`:

```
PASSED: test_foo_first_call_returns_single_baz
FAILED: test_foo_second_call_still_returns_single_baz
        AssertionError: Expected ['baz'] but got ['baz', 'baz']
FAILED: test_foo_called_multiple_times_always_returns_single_baz
        AssertionError: Call #2: Expected ['baz'] but got ['baz', 'baz']
```

Bug confirmed with real test output (see `outputs/before_test_output.txt`).

### Step 5 — Document Root Cause

See [[root_cause]].

### Step 6 — Apply Fix

See [[fix_report]].

---

## Evidence Chain

| Step | Evidence Type | Source | Finding |
|---|---|---|---|
| 1 | EXTRACTED (graph) | `graphify/graph.json` | `has_mutable_default=True` on `foo` |
| 2 | EXTRACTED (graph) | `graphify/GRAPH_REPORT.md` | SyntaxError in `io.py`, suspicious `foo` |
| 3 | Direct code reading | `snippets/foobar.py:8` | `def foo(bar=[]):` confirmed |
| 4 | Test execution | `pytest` output | `['baz', 'baz'] != ['baz']` on second call |
| 5 | Assertion in main.py | `main.py:22` | Second assertion fails |

---

## Other Bugs Found (Not Fixed in This Assignment)

| Bug | File | Line | Type |
|---|---|---|---|
| `__init__.py` imports commented out | `snippets/__init__.py` | 1–7 | Missing exports |
| `data("loans")` instead of `data["loans"]` | `snippets/io.py` | 11 | TypeError |
| `!==` instead of `!=` | `snippets/io.py` | 14 | SyntaxError |
| `sun()` instead of `sum()` | `snippets/io.py` | 15 | NameError |
| `length()` instead of `len()` | `snippets/io.py` | 23 | NameError |
| `loan.amount` instead of `loan["amount"]` | `snippets/io.py` | multiple | AttributeError |
| `for i in 10` instead of `for i in range(10)` | `snippets/loop.py` | 10 | TypeError |
| `{}` instead of `[]` | `snippets/loop.py` | 8 | Wrong container |
| `lambdamethods` NameError | `snippets/loop.py` | 11 | NameError |

These bugs are documented here but not fixed. Our assignment focuses on one well-documented bug.

---

## Links

← [[index]] | [[hot]] | [[root_cause]] | [[fix_report]]
