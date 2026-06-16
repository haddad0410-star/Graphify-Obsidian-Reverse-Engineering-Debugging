# Screenshots Directory

**Assignment:** AI2 HW04 — EX04  
**Students:** Edward Haddad (214083115), Donia Naser (212810493)

---

## Purpose

This directory holds screenshots documenting execution of tools, test runs, and the Obsidian vault interface.

## Screenshots Required

The following screenshots should be captured manually and placed in this directory:

### 1. `test_before.png` — Bug Reproduction
**Command:**
```bash
cd /Users/edwardhaddad/Downloads/AI2_HW4_Graphify_Obsidian
pytest tests/test_reproduction.py -v
```
**Expected content:** Terminal showing 2 FAILED, 2 PASSED  
**Pre-run evidence:** `outputs/before_test_output.txt` (captured automatically)

### 2. `test_after.png` — Fix Verified
**Command:**
```bash
pytest tests/test_fix.py -v
```
**Expected content:** Terminal showing 5 PASSED  
**Pre-run evidence:** `outputs/after_test_output.txt` (captured automatically)

### 3. `graph_reader_run.png` — Graph Extraction
**Command:**
```bash
python3 src/graph_reader.py original_repo graphify
```
**Expected content:** Terminal showing "16 nodes, 16 edges" output  
**Evidence:** `graphify/graph.json`, `graphify/GRAPH_REPORT.md` (already exist)

### 4. `agent_workflow_run.png` — Agent Pipeline
**Command:**
```bash
python3 src/agent_workflow.py
```
**Expected content:** Terminal showing WORKFLOW COMPLETE — 13/13 checks passed  
**Evidence:** `reports/agent_run_log.md` (already exists)

### 5. `obsidian_vault.png` — Obsidian Vault
**How to take:**
1. Open Obsidian
2. Add vault from folder: `obsidian_vault/`
3. Open `index.md`
4. Screenshot showing wikilinks and navigation

### 6. `architecture_diagram.png` — Already exists
Already generated at `diagrams/architecture_block_diagram.png` (122KB)  
No screenshot needed — PNG is the deliverable.

### 7. `oop_diagram.png` — Already exists  
Already generated at `diagrams/oop_class_diagram.png` (179KB)  
No screenshot needed — PNG is the deliverable.

### 8. `graph_path_diagram.png` — Already exists  
Already generated at `diagrams/graph_path_to_bug.png` (191KB)  
No screenshot needed — PNG is the deliverable.

### 9. `validator_run.png` — Validator Pass
**Command:**
```bash
python3 src/validator.py
```
**Expected content:** All checks PASSED (green)

### 10. `all_tests_pass.png` — Full Test Suite
**Command:**
```bash
pytest tests/ -v
```
**Expected content:** All tests passing (at minimum test_fix.py tests)

---

## Screenshot Instructions

```bash
# On macOS — Command+Shift+4 for region screenshot
# Or use Terminal recording:
script -q /dev/null -c "pytest tests/test_reproduction.py -v" | tee /tmp/output.txt

# For iTerm2: Shell → Export Selected Text as Image
```

---

## Important

**Do NOT fabricate screenshots.** Take them by running the actual commands.  
All machine-readable evidence (`.txt`, `.json`, `.md` output files) has already been captured automatically.  
Screenshots supplement the text evidence for visual graders.
