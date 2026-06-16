# OOP Map — Module & Function Dependency

← [[index]] | [[architecture]]

> Diagram file: `diagrams/oop_class_diagram.png`

---

## Note on OOP Structure

`andela/buggy-python` has **no formal class hierarchy**. It uses module-level functions only. However, we document it as a function/module dependency map — which is the Python-idiomatic equivalent of an OOP class diagram.

---

## Module Table

| Module | Type | Functions | Bugs |
|---|---|---|---|
| `main` | Entry module | N/A (script) | ImportError at line 3 |
| `snippets.__init__` | Package init | re-exports only | Imports commented out |
| `snippets.foobar` | Utility module | `foo(bar)` | Mutable default arg |
| `snippets.io` | I/O module | `read_file`, `calculate_unpaid_loans`, `calculate_paid_loans`, `average_paid_loans` | SyntaxError `!==` |
| `snippets.loop` | Util module | `lambda_array` | `for i in 10`, NameError, closure bug |

---

## Function Signatures

### `snippets.foobar.foo` (PRIMARY BUG)

```python
def foo(bar=[]):          # ← BUGGY: mutable default
    bar.append("baz")
    return bar
```

Expected signature:
```python
def foo(bar=None):        # ← FIXED: None sentinel
    if bar is None: bar = []
    bar.append("baz")
    return bar
```

### `snippets.io.read_file` (BROKEN — SyntaxError)

```python
def read_file():
    with open('loans.json', 'r') as json_file:
        data = load(json_file)
        return data
```

### `snippets.loop.lambda_array` (BROKEN — multiple bugs)

```python
def lambda_array():
    lambda_methods = {}        # ← BUG 1: should be []
    for i in 10:               # ← BUG 2: should be range(10)
        lambdamethods.push(lambda x: x + i)  # ← BUG 3: NameError + wrong method
    return lambda_methods
```

---

## Import/Export Map

```
main.py
  imports from snippets:
    ├── lambda_array     ← NOT exported (commented out in __init__)
    ├── read_file        ← NOT exported
    ├── calculate_unpaid_loans  ← NOT exported
    ├── calculate_paid_loans    ← NOT exported
    ├── average_paid_loans      ← NOT exported
    └── foo              ← EXPORTED (from .foobar import foo)

snippets/__init__.py
  exports:
    └── foo (from .foobar)
  commented out:
    ├── lambda_array (from .loop)
    └── read_file, calculate_* (from .io)
```

---

## Dependency Graph (text form)

```
main.py ──[import]──► snippets ──[re-export]──► snippets.foobar ──► foo()
                                              ──[COMMENTED]──► snippets.loop
                                              ──[COMMENTED]──► snippets.io
                                                                    └──► loans.json
```

---

## OOP Design Assessment

| Pattern | Present? | Notes |
|---|---|---|
| Classes | ❌ | No classes defined |
| Inheritance | ❌ | None |
| Encapsulation | Partial | Functions are in separate modules |
| Single Responsibility | Partial | Each module has one concern (IO, loop, etc.) |
| God Module | Partial | `main.py` is doing too much (imports, asserts, runs) |
| Broken Abstractions | ✅ | `__init__.py` bridge is broken |

---

## Links

← [[index]] | [[architecture]] | [[graph_reading_notes]]
