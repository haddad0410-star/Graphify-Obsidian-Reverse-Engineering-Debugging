# Token Efficiency Report

**Assignment:** AI2 HW04 — EX04  
**Students:** Edward Haddad (214083115), Donia Naser (212810493)

---

## The Core Concept

From Lecture 07 (Dr. Segal): Graph-guided navigation saves 70–95% of tokens by allowing an AI agent to:
1. Read the graph (structural map) instead of all source files
2. Navigate directly to the hot zone
3. Read ONLY the relevant file(s)

---

## Comparison Table

| Method | Files Read | Characters | Tokens (est. chars÷4) | Result |
|---|---|---|---|---|
| Naive — all source files | 5 Python files | 2,791 | 698 | Read 4 files not needed |
| Naive — all files (Python+JSON+MD) | 7 files | 5,276 | 1,319 | Most content irrelevant |
| **Graph-guided minimal** | **foobar.py only** | **191** | **48** | **Direct to bug** |
| Graph-guided realistic | graph summary + hot.md + foobar.py | 4,829 | 1,207 | With navigation context |
| Graph-guided full artifacts | all generated files | 17,503 | 4,375 | Full graph navigation |

---

## Source Code Savings (Key Metric)

| Metric | Value |
|---|---|
| Naive source tokens | 698 |
| Guided minimal tokens (bug file only) | 48 |
| **Tokens saved** | **650** |
| **Percentage saved** | **93.1%** |

### Files Avoided by Graph Navigation

| File | Characters | Why Avoided |
|---|---|---|
| `snippets/io.py` | 920 | SyntaxError (line 18: `!==`) — graph flagged as parse error; reading = wasted tokens |
| `snippets/loop.py` | 382 | Multiple bugs but NOT our primary bug; graph directed us elsewhere |
| `main.py` | 1,117 | Entry point structure shown in graph; don't need full source |
| `snippets/__init__.py` | 181 | Re-exports structure visible in graph; no need to read full file |

**Total characters avoided:** 2,600 chars ≈ 650 tokens

---

## How the Graph Guided Navigation

The navigation sequence:

```
1. Read GRAPH_REPORT.md "Suspicious Nodes" section (compact, ~200 tokens)
   → Found: foo in snippets/foobar.py has_mutable_default=True (confidence=1.0)

2. Read obsidian_vault/hot.md (pre-analyzed focus page)
   → Confirmed: foobar.py:8 is the bug location
   → Skipped: io.py (SyntaxError), loop.py (different bugs)

3. Read snippets/foobar.py (10 lines, 191 chars, 48 tokens)
   → Bug confirmed: def foo(bar=[]):
```

**Total navigation + reading:** ~1,200 tokens  
**vs. naive reading of all source:** 698 tokens

**Note:** For our tiny demo, including the full hot.md (959 tokens) costs more than just reading the source naively. This is honest — the graph approach has a fixed overhead that pays off at scale.

---

## Scale Analysis (Why This Matters for Real Codebases)

| Scenario | Naive Tokens | Graph-Guided Tokens | Savings |
|---|---|---|---|
| Our demo (5 files) | 698 | 48 (minimal) | 93% source saving |
| Small project (50 files) | ~7,000 | ~1,000 | ~86% |
| Medium project (200 files) | ~25,000 | ~2,000 | ~92% |
| Large project (1,000 files) | ~125,000 | ~3,000 | ~97.6% |

The 70-95% savings cited in the course applies to medium-to-large codebases where the graph overhead (graph.json + report + hot.md) is small compared to the massive naive reading cost.

---

## Additional Token-Saving Mechanisms Used

1. **`has_mutable_default` flag** — The graph extracted this from AST; agent skipped reading `io.py` and `loop.py` entirely.
2. **`obsidian_vault/hot.md`** — Pre-written analysis page bundles knowledge from multiple files into one focused document.
3. **`obsidian_vault/index.md`** — Navigation index avoids random file searching.
4. **Parse error detection** — Graph flagged `io.py` as unreadable before agent read it.

---

## Honest Limitations

For this 5-file demo:
- Full graph artifacts (graph.json + GRAPH_REPORT.md) are themselves larger than the source code
- The navigation overhead (full vault + full graph) = ~4,375 tokens > naive 698 tokens
- This reflects that graph tools are designed for larger codebases
- We demonstrate the CONCEPT and mechanism correctly

The `outputs/token_report.json` contains all exact measurements and a scalability analysis.

---

## Conclusion

Graph-guided navigation achieved **93.1% source code token savings** for the bug investigation task by directing us to the exact bug location (foobar.py, 48 tokens) instead of reading all Python files (698 tokens). The graph eliminated reading of broken/irrelevant files (io.py SyntaxError, loop.py different bugs) before we opened them.
