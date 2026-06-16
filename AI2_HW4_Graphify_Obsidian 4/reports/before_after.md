# Before / After Comparison

**Assignment:** AI2 HW04 — EX04  
**Students:** Edward Haddad (214083115), Donia Naser (212810493)

---

## Test Results Comparison

| Test | Before (buggy) | After (fixed) |
|---|---|---|
| `test_foo_first_call_returns_single_baz` | ✅ PASSED | ✅ PASSED |
| `test_foo_second_call_still_returns_single_baz` | ❌ FAILED | ✅ PASSED |
| `test_foo_called_multiple_times_always_returns_single_baz` | ❌ FAILED | ✅ PASSED |
| `test_foo_with_explicit_arg_is_not_affected` | ✅ PASSED | ✅ PASSED |
| `test_foo_calls_are_independent` | (not in reproduction suite) | ✅ PASSED |
| **Total** | **2 failed, 2 passed** | **5 passed, 0 failed** |

---

## Code Comparison

### Before (original_repo/snippets/foobar.py)

```python
"""
Defines the foo function with a mutable default argument bug.
"""


def foo(bar=[]):
    bar.append("baz")
    return bar
```

### After (fixed_repo/snippets/foobar.py)

```python
"""
Defines the foo function with a mutable default argument bug.
"""


def foo(bar=None):
    if bar is None:
        bar = []
    bar.append("baz")
    return bar
```

---

## Behavior Comparison

### Before Fix

```python
>>> foo()
['baz']                  # Call 1: correct
>>> foo()
['baz', 'baz']           # Call 2: WRONG — accumulated from previous call
>>> foo()
['baz', 'baz', 'baz']   # Call 3: WRONG — keeps growing
>>> foo.__defaults__
(['baz', 'baz', 'baz'],) # The default itself is modified!
```

### After Fix

```python
>>> foo()
['baz']                  # Call 1: correct
>>> foo()
['baz']                  # Call 2: correct — fresh list
>>> foo()
['baz']                  # Call 3: correct — always fresh
>>> foo.__defaults__
(None,)                  # Safe immutable default, never changes
```

---

## File Comparison

| File | Status | Location |
|---|---|---|
| `snippets/foobar.py` (buggy) | UNCHANGED — preserved as-is | `original_repo/` |
| `snippets/foobar.py` (fixed) | FIXED — 3 lines changed | `fixed_repo/` |
| Test reproducing bug | 4 tests | `tests/test_reproduction.py` |
| Test verifying fix | 5 tests | `tests/test_fix.py` |
| Diff | 5-line patch | `patches/fix.diff` |

---

## Evidence Files

| File | Content |
|---|---|
| `outputs/before_test_output.txt` | Actual pytest output — 2 FAILED |
| `outputs/after_test_output.txt` | Actual pytest output — 5 PASSED |
| `patches/fix.diff` | Exact diff between original and fixed |
