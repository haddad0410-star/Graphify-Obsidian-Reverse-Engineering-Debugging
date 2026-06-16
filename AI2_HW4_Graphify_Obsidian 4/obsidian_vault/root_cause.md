# Root Cause Analysis

← [[index]] | [[hot]] | [[bug_investigation]]

---

## Bug: Mutable Default Argument

**File:** `snippets/foobar.py`  
**Line:** 8  
**Function:** `foo`

---

## The Mechanism

```python
def foo(bar=[]):        # ← THE PROBLEM IS HERE
    bar.append("baz")
    return bar
```

**Python's data model for default arguments:**

In Python, default argument values are evaluated **exactly once** — at function **definition time**, not at call time. The expression `[]` creates a single list object. That object is stored in `foo.__defaults__[0]` and reused for every call that doesn't pass an explicit `bar`.

Because Python lists are **mutable** (they can be modified in place), calling `bar.append("baz")` modifies the very same object that is stored as the default. The next call gets the now-modified default.

---

## Trace Through Execution

```python
# At definition time:
# foo.__defaults__ = ([],)   ← ONE list object created, stored permanently

foo()
# bar = foo.__defaults__[0]   → []
# bar.append("baz")           → bar is now ["baz"]
# return bar                  → returns ["baz"]  ← PASSES assertion

foo()
# bar = foo.__defaults__[0]   → ["baz"]  ← SAME OBJECT, already modified!
# bar.append("baz")           → bar is now ["baz", "baz"]
# return bar                  → returns ["baz", "baz"]  ← FAILS assertion
#                                         ^^^^^^^^^^^^^^
#                             AssertionError: ['baz', 'baz'] != ['baz']
```

---

## Why This Happens (Python Object Model)

Python passes objects, not values. The default argument is **one object**. All callers that don't pass an explicit argument get a **reference to the same object**. When that object is mutated, all future calls see the mutation.

**Verified in Python:**

```python
>>> foo.__defaults__
(['baz', 'baz'],)    # After two calls, default is permanently modified
```

---

## Graph Evidence

Node `foo` in `graphify/graph.json`:
```json
{
  "id": 6,
  "type": "function",
  "label": "foo",
  "metadata": {
    "file": "snippets/foobar.py",
    "line": 8,
    "args": ["bar"],
    "has_mutable_default": true
  }
}
```

The `has_mutable_default: true` flag was detected by AST analysis:
- The parser found `ast.List` as the default value for argument `bar`
- This is a EXTRACTED-confidence finding (direct structural inspection)

---

## Root Cause Summary

| Field | Value |
|---|---|
| Bug type | Mutable Default Argument |
| Python concept | Default argument evaluated once at definition, not per call |
| Trigger | Calling `foo()` more than once without explicit `bar` argument |
| Symptom | Return value grows on each call: `["baz"]`, `["baz","baz"]`, ... |
| Assertion failure | `main.py:22`: second `assert (foo() == ["baz"])` fails |
| Graph flag | `has_mutable_default=True` (EXTRACTED, confidence=1.0) |

---

## Links

← [[index]] | [[hot]] | [[fix_report]] | [[bug_investigation]]
