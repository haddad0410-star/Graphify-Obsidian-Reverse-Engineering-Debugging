# Requirements Checklist — AI2 HW04

**Assignment:** EX04 - Reverse Engineering, Debugging and Token-Efficient Agentic AI with Grphify and Obsidian  
**Students:** Edward Haddad (214083115), Donia Naser (212810493)  
**Date:** June 2026

---

## Full Requirements Table

| # | Requirement | Source File / Page | How We Will Satisfy It | Evidence File/Path | Status |
|---|---|---|---|---|---|
| 1 | Choose a base Python repository from the three candidates | ex04-gaphify-obcidian-Reverse-engineering.pdf p.3 | Select `andela/buggy-python` — justified in repository_selection.md | reports/repository_selection.md | DONE |
| 2 | Explain why that repository was chosen | ex04 p.3, README requirements p.9 | Table comparing all three repos; reasoning in reports/repository_selection.md and README.md | reports/repository_selection.md | DONE |
| 3 | Reverse engineer an unfamiliar Python codebase | ex04 §5.2, L07 §11 | Clone repo, run AST extractor, read code, write architecture + OOP summaries | reports/graph_analysis.md, obsidian_vault/architecture.md | DONE |
| 4 | Use Grphify/Graphify to produce a graph representation | ex04 §5.1, L07 §4.1 | Official Grphify not installable → transparent local AST extractor in src/graph_reader.py | graphify/graph.json, graphify/GRAPH_REPORT.md | DONE |
| 5 | Produce graph.json output | ex04 §7, L07 §3 | src/graph_reader.py generates graphify/graph.json | graphify/graph.json | DONE |
| 6 | Produce GRAPH_REPORT.md | ex04 §7 | src/graph_reader.py generates graphify/GRAPH_REPORT.md | graphify/GRAPH_REPORT.md | DONE |
| 7 | Build an Obsidian vault | ex04 §5.1, L07 §4.2 | Create obsidian_vault/ with all required Markdown pages and wikilinks | obsidian_vault/ | DONE |
| 8 | Create index.md | ex04 §5.1 | Main navigation hub with links to all pages | obsidian_vault/index.md | DONE |
| 9 | Create hot.md | ex04 §5.1 | Bug-critical area page; graph nodes, edges, path to root cause, fix summary | obsidian_vault/hot.md | DONE |
| 10 | Create architecture.md | ex04 §5.1, §5.2 | Architecture block diagram documentation | obsidian_vault/architecture.md | DONE |
| 11 | Create oop_map.md | ex04 §5.2 | OOP/class diagram documentation | obsidian_vault/oop_map.md | DONE |
| 12 | Create graph_reading_notes.md | ex04 §5.1 | Macro/meso/micro graph analysis documented | obsidian_vault/graph_reading_notes.md | DONE |
| 13 | Create bug_investigation.md | ex04 §5.3, §5.4 | Document investigation process, agent steps, findings | obsidian_vault/bug_investigation.md | DONE |
| 14 | Create root_cause.md | ex04 §5.4 | Root cause explanation in vault | obsidian_vault/root_cause.md | DONE |
| 15 | Create fix_report.md | ex04 §5.4 | Fix description, before/after comparison | obsidian_vault/fix_report.md | DONE |
| 16 | Create token_efficiency.md (vault) | ex04 §5.5 | Token savings comparison in vault | obsidian_vault/token_efficiency.md | DONE |
| 17 | Answer research questions from assignment | ex04 §4, L07 | All 8 research questions answered in README.md and obsidian pages | README.md | DONE |
| 18 | Create architecture block diagram | ex04 §5.2, L07 §10 | Generated via matplotlib/networkx in src/diagrams.py | diagrams/architecture_block_diagram.png | DONE |
| 19 | Create OOP/class diagram | ex04 §5.2 | Generated via matplotlib in src/diagrams.py | diagrams/oop_class_diagram.png | DONE |
| 20 | Create graph path to bug diagram | ex04 §5.1, PART-C | Graph path visualization | diagrams/graph_path_to_bug.png | DONE |
| 21 | Identify central components, God nodes, hubs, bridges, communities | L07 §8, PART-C | Analysis in reports/graph_analysis.md and obsidian_vault/graph_reading_notes.md | reports/graph_analysis.md | DONE |
| 22 | Read graph nodes/edges/confidence/source evidence | PART-C (EXTRACTED/INFERRED/AMBIGUOUS) | Applied in graph_reading_notes.md and graph_analysis.md | obsidian_vault/graph_reading_notes.md | DONE |
| 23 | Use macro/meso/micro graph analysis | PART-C slide on 3 levels | Three-level analysis applied and documented | reports/graph_analysis.md | DONE |
| 24 | Use CrewAI or LangGraph agent workflow | ex04 §5.3, L07 §11 | Deterministic LangGraph-style workflow in src/agent_workflow.py | src/agent_workflow.py, reports/agent_run_log.md | DONE |
| 25 | GraphReaderAgent | ex04 §5.3 | Node in agent workflow reading graph.json | src/agent_workflow.py | DONE |
| 26 | ArchitectureAnalystAgent | ex04 §5.3 | Node analyzing architecture | src/agent_workflow.py | DONE |
| 27 | BugHunterAgent | ex04 §5.3 | Node locating bug path | src/agent_workflow.py | DONE |
| 28 | RootCauseAgent | ex04 §5.3 | Node explaining root cause | src/agent_workflow.py | DONE |
| 29 | FixPlannerAgent | ex04 §5.3 | Node proposing code fix | src/agent_workflow.py | DONE |
| 30 | TestRunnerAgent | ex04 §5.3 | Node running before/after tests | src/agent_workflow.py | DONE |
| 31 | TokenAuditorAgent | ex04 §5.3 | Node comparing token usage | src/agent_workflow.py | DONE |
| 32 | ReviewerAgent | ex04 §5.3 | Final audit node | src/agent_workflow.py | DONE |
| 33 | Find a real bug | ex04 §5.4 | Mutable default argument in foobar.py | reports/bug_report.md | DONE |
| 34 | Reproduce failing behavior before fix | ex04 §5.4 | pytest test fails before fix | outputs/before_test_output.txt | DONE |
| 35 | Explain root cause | ex04 §5.4 | Python mutable default argument semantics documented | reports/root_cause.md | DONE |
| 36 | Fix the code | ex04 §5.4 | Fix applied in fixed_repo/ | fixed_repo/snippets/foobar.py | DONE |
| 37 | Show passing behavior after fix | ex04 §5.4 | pytest passes after fix | outputs/after_test_output.txt | DONE |
| 38 | Create patches/fix.diff | ex04 §5.4 | diff -ru original_repo/ fixed_repo/ | patches/fix.diff | DONE |
| 39 | Token savings: naive vs graph-guided proof | ex04 §5.5, L07 §7 | Table and JSON comparing character/token counts | reports/token_efficiency.md, outputs/token_report.json | DONE |
| 40 | Create README.md as lab report | ex04 §8 | Comprehensive README with all required sections | README.md | DONE |
| 41 | Create screenshots | ex04 §7, deliverables | Screenshots folder with instructions; real captures required | screenshots/ | PARTIAL (instructions created, captures require manual step) |
| 42 | Clean GitHub-ready repository | ex04 §7 | .gitignore, no .env, no secrets, no __pycache__ | .gitignore | DONE |
| 43 | .gitignore with correct exclusions | ex04 §15 pattern | .gitignore excludes .env, venv, __pycache__, etc. | .gitignore | DONE |
| 44 | .env.example present | ex04 §15 | .env.example with placeholder values | .env.example | DONE |
| 45 | No API keys / no .env | ex04 §15 | Confirmed absent; validator checks | src/validator.py | DONE |
| 46 | Create src/validator.py | ex04 §12 | Checks all required files exist; absent .env; no API keys | src/validator.py | DONE |
| 47 | Create tests/test_project_structure.py | ex04 §12 | Tests that validator passes | tests/test_project_structure.py | DONE |
| 48 | Create tests/test_reproduction.py | ex04 §4 | Failing test before fix | tests/test_reproduction.py | DONE |
| 49 | Create tests/test_fix.py | ex04 §4 | Passing test after fix | tests/test_fix.py | DONE |
| 50 | Agent run log | ex04 §9 | Full run log from agent workflow execution | reports/agent_run_log.md | DONE |
| 51 | reports/final_audit.md | ex04 §17 | Audit table with PASS/PARTIAL/MISSING | reports/final_audit.md | DONE |
| 52 | outputs/final_audit.json | ex04 §17 | Machine-readable audit | outputs/final_audit.json | DONE |
| 53 | Original repo preserved | ex04 §3 | original_repo/ never modified after clone | original_repo/ | DONE |
| 54 | Fixed repo separate | ex04 §3 | All fixes in fixed_repo/ only | fixed_repo/ | DONE |

---

## Summary by Phase

| Phase | Description | Status |
|---|---|---|
| Phase 0 | Requirements extracted | ✅ DONE |
| Phase 1 | Repository selected | ✅ DONE |
| Phase 2 | Project structure created | ✅ DONE |
| Phase 3 | Repo cloned to original_repo/, fixed_repo/ | ✅ DONE |
| Phase 4 | Bug reproduced, before test output saved | ✅ DONE |
| Phase 5 | Graphify-compatible AST extractor ran | ✅ DONE |
| Phase 6 | Graph analysis documented | ✅ DONE |
| Phase 7 | Obsidian vault built | ✅ DONE |
| Phase 8 | Diagrams generated | ✅ DONE |
| Phase 9 | Agent workflow executed | ✅ DONE |
| Phase 10 | Bug fixed, after test output saved | ✅ DONE |
| Phase 11 | Token efficiency proved | ✅ DONE |
| Phase 12 | Validator + tests pass | ✅ DONE |
| Phase 13 | README written | ✅ DONE |
| Phase 14 | Screenshots — instructions created; manual capture needed | ⚠️ PARTIAL |
| Phase 15 | Cleanup / security | ✅ DONE |
| Phase 16 | Final commands documented | ✅ DONE |
| Phase 17 | Final audit | ✅ DONE |

---

*This checklist was generated after reading all PDFs in assignment_materials/ before any implementation.*
