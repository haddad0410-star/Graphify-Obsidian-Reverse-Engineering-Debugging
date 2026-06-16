# Fix Report

← [[index]] | [[root_cause]] | [[hot]]

---

## Summary

| Field | Value |
|---|---|
| Fixed file | `fixed_repo/snippets/foobar.py` |
| Original file | `original_repo/snippets/foobar.py` (unchanged) |
| Diff | `patches/fix.diff` |
| Before tests | `outputs/before_test_output.txt` — 2 FAILED |
| After tests | `outputs/after_test_output.txt` — 5 PASSED |

---

## The Fix

### Before (original_repo/snippets/foobar.py)

```python
def foo(bar=[]):
    bar.append("baz")
    return bar
```

### After (fixed_repo/snippets/foobar.py)

```python
def foo(bar=None):
    if bar is None:
        bar = []
    bar.append("baz")
    return bar
```

### Diff (patches/fix.diff)

```diff
--- original_repo/snippets/foobar.py
+++ fixed_repo/snippets/foobar.py
@@ -5,6 +5,8 @@
 """
 
 
-def foo(bar=[]):
+def foo(bar=None):
+    if bar is None:
+        bar = []
     bar.append("baz")
     return bar
```

---

## Why This Fix Works

1. `None` is **immutable** and safe as a default argument — it is never modified
2. The guard `if bar is None: bar = []` creates a **fresh new list** on each call that uses the default
3. Explicit calls like `foo(bar=["existing"])` still work correctly — the `None` check is skipped

---

## Test Results

### Before Fix — 2 tests FAIL

```
FAILED: test_foo_second_call_still_returns_single_baz
  AssertionError: Expected ['baz'] on second call but got ['baz', 'baz']

FAILED: test_foo_called_multiple_times_always_returns_single_baz
  AssertionError: Call #2: Expected ['baz'] but got ['baz', 'baz']
```

### After Fix — 5 tests PASS

```
PASSED: test_foo_first_call_returns_single_baz
PASSED: test_foo_second_call_still_returns_single_baz
PASSED: test_foo_called_multiple_times_always_returns_single_baz
PASSED: test_foo_with_explicit_arg_still_works
PASSED: test_foo_calls_are_independent
```

---

## Architectural Impact

| Aspect | Before | After |
|---|---|---|
| `foo()` return value (call 1) | `["baz"]` ✅ | `["baz"]` ✅ |
| `foo()` return value (call 2) | `["baz", "baz"]` ❌ | `["baz"]` ✅ |
| Shared state between calls | YES — same list object | NO — fresh list each call |
| `foo.__defaults__` | `([...accumulated...],)` | `(None,)` |

---

## What Changed in Obsidian Vault Understanding

**Before fix:**
- `hot.md` flagged `foobar.py` as the primary bug target
- Test output showed 2 failures

**After fix:**
- Same files, same structure
- Tests now pass
- The architectural understanding improved: we now understand Python's default argument evaluation model

---

## Links

← [[index]] | [[root_cause]] | [[hot]] | [[token_efficiency]]
