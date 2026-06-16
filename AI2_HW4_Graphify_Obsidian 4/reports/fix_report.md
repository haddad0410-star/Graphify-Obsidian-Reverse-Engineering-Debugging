# Fix Report

**Assignment:** AI2 HW04 — EX04  
**Students:** Edward Haddad (214083115), Donia Naser (212810493)

---

## Summary

| Field | Value |
|---|---|
| Bug | Mutable default argument in `foo(bar=[])` |
| Fixed file | `fixed_repo/snippets/foobar.py` |
| Original | `original_repo/snippets/foobar.py` (UNCHANGED) |
| Diff | `patches/fix.diff` |
| Before tests | 2 FAILED, 2 PASSED (`outputs/before_test_output.txt`) |
| After tests | 5 PASSED (`outputs/after_test_output.txt`) |

---

## Code Change

### Before (`original_repo/snippets/foobar.py` lines 8–10)

```python
def foo(bar=[]):
    bar.append("baz")
    return bar
```

### After (`fixed_repo/snippets/foobar.py` lines 8–13)

```python
def foo(bar=None):
    if bar is None:
        bar = []
    bar.append("baz")
    return bar
```

### Diff (`patches/fix.diff`)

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

## Why This Fix Is Correct

1. **`None` is immutable** — Python cannot mutate it between calls; `foo.__defaults__` stays `(None,)` forever
2. **`if bar is None: bar = []`** creates a brand-new list on every call that uses the default; no sharing between calls
3. **Explicit argument still works** — `foo(bar=["x"])` bypasses the `None` guard; `bar` is `["x"]` from the caller
4. **Standard Python idiom** — the `bar=None; if bar is None: bar = []` pattern is the canonical fix in PEP 8 style guides

---

## Before Test Results (actual output from `outputs/before_test_output.txt`)

```
tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_first_call_returns_single_baz PASSED
tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_second_call_still_returns_single_baz FAILED
tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_called_multiple_times_always_returns_single_baz FAILED
tests/test_reproduction.py::TestMutableDefaultArgBug::test_foo_with_explicit_arg_is_not_affected PASSED

FAILED: Expected ['baz'] on second call but got ['baz', 'baz'].

2 failed, 2 passed in 0.02s
```

## After Test Results (actual output from `outputs/after_test_output.txt`)

```
tests/test_fix.py::TestMutableDefaultArgFix::test_foo_first_call_returns_single_baz PASSED
tests/test_fix.py::TestMutableDefaultArgFix::test_foo_second_call_still_returns_single_baz PASSED
tests/test_fix.py::TestMutableDefaultArgFix::test_foo_called_multiple_times_always_returns_single_baz PASSED
tests/test_fix.py::TestMutableDefaultArgFix::test_foo_with_explicit_arg_still_works PASSED
tests/test_fix.py::TestMutableDefaultArgFix::test_foo_calls_are_independent PASSED

5 passed in 0.01s
```

---

## Graph-Guided Fix Process

The fix was guided by the knowledge graph:

1. `graphify/GRAPH_REPORT.md` flagged `foo` as suspicious (`has_mutable_default=True`)
2. Navigated directly to `snippets/foobar.py` via graph path: `main.py → snippets → foobar.py → foo`
3. Read only foobar.py (191 chars, 48 tokens) — all other files skipped
4. Applied the `None` guard pattern
5. Ran tests to verify: 2 FAILED → 5 PASSED

See `reports/token_efficiency.md` for token savings analysis.

---

## Preserved Behavior

| Scenario | Before | After |
|---|---|---|
| `foo()` first call | `["baz"]` ✅ | `["baz"]` ✅ |
| `foo()` second call | `["baz", "baz"]` ❌ | `["baz"]` ✅ |
| `foo(["x"])` | `["x", "baz"]` ✅ | `["x", "baz"]` ✅ |
| `foo()` N calls independent | ❌ | ✅ |
