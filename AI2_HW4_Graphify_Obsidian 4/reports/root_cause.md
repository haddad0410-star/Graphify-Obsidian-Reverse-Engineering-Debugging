# Root Cause Analysis

**Assignment:** AI2 HW04 — EX04  
**Students:** Edward Haddad (214083115), Donia Naser (212810493)

---

## Bug: Mutable Default Argument in `foo`

**File:** `original_repo/snippets/foobar.py`  
**Line:** 8  
**Function signature:** `def foo(bar=[]):`

---

## Python's Default Argument Evaluation Model

Python evaluates default argument expressions **exactly once — at function definition time**, not on each call. The compiled function object stores the default values in `foo.__defaults__` (a tuple). That tuple is created when the `def` statement executes and never changes.

For immutable defaults (like `None`, `0`, `"string"`, `True`), this is safe — you can't mutate them in place.

For mutable defaults (like `[]`, `{}`, `set()`), this creates a **shared mutable object**: all calls that omit the argument share the exact same object.

---

## Step-by-Step Execution Trace

```python
# --- MODULE LOAD TIME ---
# Python compiles the def statement:
# foo.__defaults__ = ([],)
#                     ^--- ONE list created, ID e.g. 0x7f8a
#                          stored permanently in foo.__defaults__[0]

# --- CALL 1: foo() ---
# bar = foo.__defaults__[0]   => bar points to [] (ID 0x7f8a)
# bar.append("baz")           => modifies in place → ["baz"]
# return bar                  => returns ["baz"]  ✅ PASSES

# After call 1:
# foo.__defaults__ == (["baz"],)   ← default is NOW ["baz"]!

# --- CALL 2: foo() ---
# bar = foo.__defaults__[0]   => bar points to ["baz"] (SAME ID 0x7f8a)
# bar.append("baz")           => modifies in place → ["baz", "baz"]
# return bar                  => returns ["baz", "baz"]  ❌ FAILS
```

**The default list grows permanently with every call.**

---

## Why Python Works This Way

This is a deliberate design choice, not a bug in Python. It supports patterns like:

```python
def memoize(key, cache={}):     # cache persists across calls — intentional!
    if key not in cache:
        cache[key] = compute(key)
    return cache[key]
```

For function accumulation (like `foo`), the intent was clearly to return a fresh list each time, making this a **misuse** of Python's default argument mechanism.

---

## Graph Evidence (AST Analysis)

Our `src/graph_reader.py` detected this bug statically via the Python `ast` module:

```python
# In _check_mutable_default (src/graph_reader.py):
for default in node.args.defaults:
    if isinstance(default, (ast.List, ast.Dict, ast.Set, ast.Call)):
        return True   # flag has_mutable_default = True
```

`graphify/graph.json` node id=6:
```json
{
  "id": 6,
  "type": "function",
  "label": "foo",
  "metadata": {
    "file": "snippets/foobar.py",
    "line": 8,
    "has_mutable_default": true
  }
}
```

Edge type: **EXTRACTED** (confidence = 1.0) — direct AST inspection, no inference.

---

## Impact

- **Severity:** HIGH — silent logic error; first call passes, subsequent calls fail
- **Visibility:** Low — the bug only manifests when `foo()` is called more than once without an explicit `bar` argument
- **Test result before fix:** 2 FAILED, 2 PASSED (see `outputs/before_test_output.txt`)
- **Test result after fix:** 5 PASSED (see `outputs/after_test_output.txt`)

---

## The Fix

Replace `bar=[]` with `bar=None` and add a guard:

```python
def foo(bar=None):
    if bar is None:
        bar = []        # creates a fresh list on each call that uses default
    bar.append("baz")
    return bar
```

`None` is immutable → safe as default. The guard creates a brand-new `[]` on every call that doesn't pass `bar`. Each call is now independent.

See `reports/fix_report.md` for full fix analysis.
