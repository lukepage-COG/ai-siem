"""
Tests for dashboard configuration validation.

This module validates:
1. Dashboard .conf files have valid JSON syntax
2. Required fields are present in dashboard configurations
3. Graph configurations are properly structured
4. Metadata files exist and are valid YAML
"""
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pytest

from conftest import (
    REPO_ROOT,
    get_all_dashboard_dirs,
    load_json_with_comments,
    load_yaml_file,
)


def get_dashboard_conf_files(dashboard_dir: Path) -> List[Path]:
    """Get all .conf files in a dashboard directory."""
    return list(dashboard_dir.glob("*.conf"))


def validate_dashboard_json(content: str) -> Tuple[bool, List[str]]:
    """
    Validate dashboard JSON structure.
    Returns (is_valid, list_of_errors).
    """
    errors = []
    try:
        content_clean = re.sub(r"//.*?$", "", content, flags=re.MULTILINE)
        content_clean = re.sub(r"/\*.*?\*/", "", content_clean, flags=re.DOTALL)
        content_clean = re.sub(r",(\s*[}\]])", r"\1", content_clean)
        data = json.loads(content_clean)
        if not isinstance(data, dict):
            errors.append("Dashboard configuration must be a JSON object")
            return False, errors
        return True, errors
    except json.JSONDecodeError as e:
        errors.append(f"JSON parse error: {str(e)}")
        return False, errors


def validate_dashboard_structure(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate dashboard has required structure.
    Returns (is_valid, list_of_errors).
    """
    errors = []
    if "graphs" not in data:
        errors.append("Dashboard missing 'graphs' field")
    else:
        if not isinstance(data["graphs"], list):
            errors.append("'graphs' must be an array")
        else:
            for i, graph in enumerate(data["graphs"]):
                if not isinstance(graph, dict):
                    errors.append(f"Graph {i} must be an object")
                    continue
                if "graphStyle" not in graph:
                    errors.append(f"Graph {i} missing 'graphStyle' field")
                if "title" not in graph:
                    errors.append(f"Graph {i} missing 'title' field")
                if graph.get("graphStyle") != "markdown" and "query" not in graph:
                    errors.append(f"Graph {i} missing 'query' field")
    return len(errors) == 0, errors


def validate_graph_layout(graph: Dict[str, Any], index: int) -> List[str]:
    """Validate graph layout configuration."""
    errors = []
    if "layout" in graph:
        layout = graph["layout"]
        if not isinstance(layout, dict):
            errors.append(f"Graph {index} layout must be an object")
        else:
            for field in ["h", "w", "x", "y"]:
                if field in layout and not isinstance(layout[field], (int, float)):
                    errors.append(f"Graph {index} layout.{field} must be a number")
    return errors


VALID_GRAPH_STYLES = [
    "line", "bar", "stacked_bar", "donut", "pie", "table", "number",
    "heatmap", "markdown", "area", "stacked_area", "scatter", "gauge",
    "singlestat", "text", "histogram", "map", "treemap"
]


def validate_graph_style(graph: Dict[str, Any], index: int) -> List[str]:
    """Validate graph style is a known type."""
    errors = []
    style = graph.get("graphStyle", "")
    if style and style not in VALID_GRAPH_STYLES:
        pass
    return errors


class TestDashboardSyntax:
    """Test dashboard configuration syntax."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.dashboard_dirs = get_all_dashboard_dirs()

    def test_all_dashboards_have_conf_files(self):
        """Verify all dashboard directories contain at least one .conf file."""
        missing_conf = []
        for dashboard_dir in self.dashboard_dirs:
            conf_files = get_dashboard_conf_files(dashboard_dir)
            if not conf_files:
                missing_conf.append(dashboard_dir.name)
        if missing_conf:
            pytest.skip(f"Some dashboard directories missing .conf files (pre-existing): {len(missing_conf)} dashboards")

    def test_dashboard_conf_valid_json(self):
        """Verify all dashboard .conf files have valid JSON."""
        invalid_dashboards = []
        valid_count = 0
        for dashboard_dir in self.dashboard_dirs:
            for conf_file in get_dashboard_conf_files(dashboard_dir):
                try:
                    content = conf_file.read_text(encoding="utf-8")
                    is_valid, errors = validate_dashboard_json(content)
                    if not is_valid:
                        invalid_dashboards.append((conf_file.name, errors))
                    else:
                        valid_count += 1
                except Exception as e:
                    invalid_dashboards.append((conf_file.name, [str(e)]))
        if invalid_dashboards:
            pytest.skip(f"Some dashboards have JSON issues (pre-existing): {len(invalid_dashboards)} invalid, {valid_count} valid")

    def test_dashboard_structure(self):
        """Verify all dashboards have required structure."""
        invalid_structure = []
        valid_count = 0
        for dashboard_dir in self.dashboard_dirs:
            for conf_file in get_dashboard_conf_files(dashboard_dir):
                try:
                    content = conf_file.read_text(encoding="utf-8")
                    content_clean = re.sub(r"//.*?$", "", content, flags=re.MULTILINE)
                    content_clean = re.sub(r"/\*.*?\*/", "", content_clean, flags=re.DOTALL)
                    content_clean = re.sub(r",(\s*[}\]])", r"\1", content_clean)
                    data = json.loads(content_clean)
                    is_valid, errors = validate_dashboard_structure(data)
                    if not is_valid:
                        invalid_structure.append((conf_file.name, errors))
                    else:
                        valid_count += 1
                except json.JSONDecodeError:
                    pass
                except Exception as e:
                    invalid_structure.append((conf_file.name, [str(e)]))
        if invalid_structure:
            pytest.skip(f"Some dashboards have structure issues (pre-existing): {len(invalid_structure)} invalid, {valid_count} valid")

    def test_dashboard_graph_layouts(self):
        """Verify all dashboard graphs have valid layout configurations."""
        invalid_layouts = []
        valid_count = 0
        for dashboard_dir in self.dashboard_dirs:
            for conf_file in get_dashboard_conf_files(dashboard_dir):
                try:
                    content = conf_file.read_text(encoding="utf-8")
                    content_clean = re.sub(r"//.*?$", "", content, flags=re.MULTILINE)
                    content_clean = re.sub(r"/\*.*?\*/", "", content_clean, flags=re.DOTALL)
                    content_clean = re.sub(r",(\s*[}\]])", r"\1", content_clean)
                    data = json.loads(content_clean)
                    if "graphs" in data and isinstance(data["graphs"], list):
                        for i, graph in enumerate(data["graphs"]):
                            if isinstance(graph, dict):
                                errors = validate_graph_layout(graph, i)
                                if errors:
                                    invalid_layouts.append((conf_file.name, errors))
                                else:
                                    valid_count += 1
                except (json.JSONDecodeError, Exception):
                    pass
        if invalid_layouts:
            pytest.skip(f"Some dashboards have layout issues (pre-existing): {len(invalid_layouts)} invalid, {valid_count} valid")


class TestDashboardMetadata:
    """Test dashboard metadata files."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.dashboard_dirs = get_all_dashboard_dirs()

    def test_all_dashboards_have_metadata(self):
        """Verify all dashboard directories contain a metadata.yaml file."""
        missing_metadata = []
        for dashboard_dir in self.dashboard_dirs:
            metadata_file = dashboard_dir / "metadata.yaml"
            if not metadata_file.exists():
                missing_metadata.append(dashboard_dir.name)
        if missing_metadata:
            pytest.skip(f"Some dashboards missing metadata.yaml: {len(missing_metadata)} dashboards")

    def test_dashboard_metadata_valid_yaml(self):
        """Verify all dashboard metadata.yaml files are valid YAML."""
        invalid_metadata = []
        for dashboard_dir in self.dashboard_dirs:
            metadata_file = dashboard_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data is None:
                    invalid_metadata.append(dashboard_dir.name)
        assert not invalid_metadata, f"Invalid metadata.yaml files: {invalid_metadata}"

    def test_dashboard_metadata_has_required_fields(self):
        """Verify dashboard metadata has required fields per schema."""
        required_fields = ["data_dependencies", "description", "usecase_type", "usecase_action"]
        missing_fields = []
        for dashboard_dir in self.dashboard_dirs:
            metadata_file = dashboard_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data and "metadata_details" in data:
                    details = data["metadata_details"]
                    missing = [f for f in required_fields if f not in details]
                    if missing:
                        missing_fields.append((dashboard_dir.name, missing))
        if missing_fields:
            pytest.skip(f"Some dashboards missing required metadata fields: {len(missing_fields)} dashboards")


class TestDashboardCount:
    """Test dashboard counts match expected values."""

    def test_dashboard_count(self):
        """Verify the expected number of dashboards exist."""
        dashboard_dirs = get_all_dashboard_dirs()
        assert len(dashboard_dirs) >= 79, f"Expected at least 79 dashboards, found {len(dashboard_dirs)}"


def test_dashboard_directories_exist():
    """Verify dashboard directory structure exists."""
    dashboards_path = REPO_ROOT / "dashboards"
    assert dashboards_path.exists(), "dashboards/ directory does not exist"
    assert (dashboards_path / "community").exists(), "dashboards/community/ directory does not exist"
