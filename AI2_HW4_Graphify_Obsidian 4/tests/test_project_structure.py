"""
Project structure tests — verifies all required deliverables exist and
that the project is in a valid state.
Run with: pytest tests/test_project_structure.py -v
"""
import os
import sys
import json
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, os.path.join(BASE, "src"))


class TestRequiredFilesExist:
    """All required deliverable files must be present and non-empty."""

    def _check(self, rel_path):
        full = os.path.join(BASE, rel_path)
        assert os.path.isfile(full), f"Required file missing: {rel_path}"
        assert os.path.getsize(full) > 0, f"Required file is empty: {rel_path}"

    def test_readme_exists(self):
        self._check("README.md")

    def test_requirements_txt_exists(self):
        self._check("requirements.txt")

    def test_env_example_exists(self):
        self._check(".env.example")

    def test_gitignore_exists(self):
        self._check(".gitignore")

    def test_original_repo_foobar_exists(self):
        self._check("original_repo/snippets/foobar.py")

    def test_fixed_repo_foobar_exists(self):
        self._check("fixed_repo/snippets/foobar.py")

    def test_patches_fix_diff_exists(self):
        self._check("patches/fix.diff")

    def test_graph_json_exists(self):
        self._check("graphify/graph.json")

    def test_graph_report_exists(self):
        self._check("graphify/GRAPH_REPORT.md")

    def test_graph_summary_exists(self):
        self._check("graphify/graph_summary.md")

    def test_graph_html_exists(self):
        self._check("graphify/graph.html")

    def test_obsidian_index_exists(self):
        self._check("obsidian_vault/index.md")

    def test_obsidian_hot_exists(self):
        self._check("obsidian_vault/hot.md")

    def test_obsidian_architecture_exists(self):
        self._check("obsidian_vault/architecture.md")

    def test_obsidian_oop_map_exists(self):
        self._check("obsidian_vault/oop_map.md")

    def test_obsidian_bug_investigation_exists(self):
        self._check("obsidian_vault/bug_investigation.md")

    def test_obsidian_root_cause_exists(self):
        self._check("obsidian_vault/root_cause.md")

    def test_obsidian_fix_report_exists(self):
        self._check("obsidian_vault/fix_report.md")

    def test_obsidian_graph_reading_notes_exists(self):
        self._check("obsidian_vault/graph_reading_notes.md")

    def test_obsidian_token_efficiency_exists(self):
        self._check("obsidian_vault/token_efficiency.md")

    def test_architecture_diagram_exists(self):
        self._check("diagrams/architecture_block_diagram.png")

    def test_oop_diagram_exists(self):
        self._check("diagrams/oop_class_diagram.png")

    def test_graph_path_diagram_exists(self):
        self._check("diagrams/graph_path_to_bug.png")

    def test_report_requirements_checklist_exists(self):
        self._check("reports/requirements_checklist.md")

    def test_report_repository_selection_exists(self):
        self._check("reports/repository_selection.md")

    def test_report_bug_report_exists(self):
        self._check("reports/bug_report.md")

    def test_report_root_cause_exists(self):
        self._check("reports/root_cause.md")

    def test_report_fix_report_exists(self):
        self._check("reports/fix_report.md")

    def test_report_before_after_exists(self):
        self._check("reports/before_after.md")

    def test_report_graph_analysis_exists(self):
        self._check("reports/graph_analysis.md")

    def test_report_token_efficiency_exists(self):
        self._check("reports/token_efficiency.md")

    def test_report_agent_run_log_exists(self):
        self._check("reports/agent_run_log.md")

    def test_before_test_output_exists(self):
        self._check("outputs/before_test_output.txt")

    def test_after_test_output_exists(self):
        self._check("outputs/after_test_output.txt")

    def test_token_report_json_exists(self):
        self._check("outputs/token_report.json")

    def test_src_graph_reader_exists(self):
        self._check("src/graph_reader.py")

    def test_src_diagrams_exists(self):
        self._check("src/diagrams.py")

    def test_src_agent_workflow_exists(self):
        self._check("src/agent_workflow.py")

    def test_src_validator_exists(self):
        self._check("src/validator.py")

    def test_src_token_counter_exists(self):
        self._check("src/token_counter.py")

    def test_src_bug_analyzer_exists(self):
        self._check("src/bug_analyzer.py")

    def test_src_patcher_exists(self):
        self._check("src/patcher.py")

    def test_tests_reproduction_exists(self):
        self._check("tests/test_reproduction.py")

    def test_tests_fix_exists(self):
        self._check("tests/test_fix.py")

    def test_screenshots_readme_exists(self):
        self._check("screenshots/README.md")


class TestSecurityChecks:
    """Security and secret hygiene checks."""

    API_KEY_PATTERNS = [
        re.compile(r"sk-[A-Za-z0-9]{20,}"),
        re.compile(r"sk-ant-[A-Za-z0-9\-]{20,}"),
    ]

    def test_no_env_file(self):
        env_path = os.path.join(BASE, ".env")
        assert not os.path.isfile(env_path), ".env file must NOT exist (use .env.example)"

    def test_no_api_keys_in_source(self):
        violations = []
        skip_dirs = {".git", "__pycache__", ".venv", "venv", ".pytest_cache",
                     "original_repo", "fixed_repo", "assignment_materials"}
        skip_files = {".env.example"}
        extensions = {".py", ".md", ".json", ".txt", ".html", ".diff"}

        for root, dirs, files in os.walk(BASE):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            for fname in files:
                if fname in skip_files:
                    continue
                _, ext = os.path.splitext(fname)
                if ext.lower() not in extensions:
                    continue
                full_path = os.path.join(root, fname)
                rel_path = os.path.relpath(full_path, BASE)
                try:
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    for pattern in self.API_KEY_PATTERNS:
                        if pattern.search(content):
                            violations.append(f"{rel_path}: API key pattern found")
                except Exception:
                    pass

        assert not violations, f"API keys found in source files:\n" + "\n".join(violations)

    def test_gitignore_excludes_env(self):
        gitignore_path = os.path.join(BASE, ".gitignore")
        assert os.path.isfile(gitignore_path)
        with open(gitignore_path) as f:
            content = f.read()
        assert ".env" in content, ".gitignore must include .env"


class TestGraphJsonValidity:
    """graph.json must be valid and contain expected structure."""

    def _load_graph(self):
        path = os.path.join(BASE, "graphify", "graph.json")
        with open(path) as f:
            return json.load(f)

    def test_graph_has_nodes(self):
        graph = self._load_graph()
        assert "nodes" in graph
        assert len(graph["nodes"]) >= 10, f"Expected >= 10 nodes, got {len(graph['nodes'])}"

    def test_graph_has_edges(self):
        graph = self._load_graph()
        assert "edges" in graph
        assert len(graph["edges"]) >= 10, f"Expected >= 10 edges, got {len(graph['edges'])}"

    def test_graph_flags_mutable_default(self):
        graph = self._load_graph()
        mutable = [n for n in graph["nodes"] if n.get("metadata", {}).get("has_mutable_default")]
        assert len(mutable) >= 1, "Expected at least one node with has_mutable_default=True"
        labels = [n["label"] for n in mutable]
        assert "foo" in labels, f"Expected 'foo' to be flagged, got {labels}"

    def test_graph_has_extracted_edges(self):
        graph = self._load_graph()
        extracted = [e for e in graph["edges"] if e.get("edge_type") == "EXTRACTED"]
        assert len(extracted) >= 5, f"Expected >= 5 EXTRACTED edges, got {len(extracted)}"

    def test_graph_edge_confidence_values(self):
        graph = self._load_graph()
        for edge in graph["edges"]:
            conf = edge.get("confidence", 1.0)
            assert 0.0 <= conf <= 1.0, f"Confidence out of range: {conf} in edge {edge}"


class TestFixCorrectness:
    """The fix in fixed_repo must be correct."""

    def _load_fixed(self):
        path = os.path.join(BASE, "fixed_repo", "snippets", "foobar.py")
        with open(path) as f:
            return f.read()

    def test_fixed_removes_mutable_default(self):
        content = self._load_fixed()
        assert "def foo(bar=[]):" not in content, "Mutable default still present in fixed_repo"

    def test_fixed_uses_none_default(self):
        content = self._load_fixed()
        assert "def foo(bar=None):" in content, "None default not found in fixed_repo"

    def test_fixed_has_none_guard(self):
        content = self._load_fixed()
        assert "if bar is None:" in content, "None guard not found in fixed_repo"

    def test_original_still_has_bug(self):
        path = os.path.join(BASE, "original_repo", "snippets", "foobar.py")
        with open(path) as f:
            content = f.read()
        assert "def foo(bar=[]):" in content, "original_repo should still have the bug (unchanged)"


class TestTestOutputs:
    """Test output files must show before-fail and after-pass evidence."""

    def test_before_output_shows_failures(self):
        path = os.path.join(BASE, "outputs", "before_test_output.txt")
        with open(path) as f:
            content = f.read()
        assert "FAILED" in content, "before_test_output.txt should contain FAILED"
        assert "passed" in content, "before_test_output.txt should contain some passed too"

    def test_after_output_shows_all_passed(self):
        path = os.path.join(BASE, "outputs", "after_test_output.txt")
        with open(path) as f:
            content = f.read()
        assert "passed" in content, "after_test_output.txt should contain passed"
        assert "failed" not in content.lower().split("passed")[-1][:10], \
            "after_test_output.txt should not have failures"

    def test_token_report_json_valid(self):
        path = os.path.join(BASE, "outputs", "token_report.json")
        with open(path) as f:
            data = json.load(f)
        assert "naive_source_reading" in data
        assert "guided_source_only" in data
        naive_tokens = data["naive_source_reading"]["estimated_tokens"]
        guided_tokens = data["guided_source_only"]["estimated_tokens"]
        assert naive_tokens > guided_tokens, \
            f"Guided ({guided_tokens}) should be fewer tokens than naive ({naive_tokens})"


class TestObsidianVault:
    """Obsidian vault must have wikilinks for navigation."""

    def test_index_has_wikilinks(self):
        path = os.path.join(BASE, "obsidian_vault", "index.md")
        with open(path) as f:
            content = f.read()
        assert "[[" in content and "]]" in content, "index.md must contain wikilinks [[page]]"

    def test_hot_page_references_foobar(self):
        path = os.path.join(BASE, "obsidian_vault", "hot.md")
        with open(path) as f:
            content = f.read()
        assert "foobar" in content.lower(), "hot.md must reference foobar"

    def test_root_cause_page_explains_mechanism(self):
        path = os.path.join(BASE, "obsidian_vault", "root_cause.md")
        with open(path) as f:
            content = f.read()
        assert "mutable" in content.lower() or "default" in content.lower(), \
            "root_cause.md must mention mutable or default"
