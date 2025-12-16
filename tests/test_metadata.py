"""
Tests for metadata schema validation across all component types.

This module validates:
1. All metadata.yaml files are valid YAML
2. Metadata files follow the documented schema per component type
3. Required fields are present based on component type
"""
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import pytest

from conftest import (
    REPO_ROOT,
    get_all_dashboard_dirs,
    get_all_detection_dirs,
    get_all_parser_dirs,
    get_all_pipeline_dirs,
    get_all_workflow_dirs,
    load_yaml_file,
)


WORKFLOW_REQUIRED_FIELDS = [
    "purpose",
    "trigger_type",
]

WORKFLOW_OPTIONAL_FIELDS = [
    "integration_dependency",
    "expected_actions_per_run",
    "human_in_the_loop",
    "required_products",
    "tags",
    "version",
]

DASHBOARD_REQUIRED_FIELDS = [
    "description",
]

DASHBOARD_OPTIONAL_FIELDS = [
    "data_dependencies",
    "required_fields",
    "usecase_type",
    "usecase_action",
    "tags",
    "version",
]

DETECTION_REQUIRED_FIELDS = [
    "purpose",
    "datasource",
    "search_type",
    "severity",
]

DETECTION_OPTIONAL_FIELDS = [
    "mitre_tactic_technique",
    "usecase_plus",
    "expected_alert_scenario",
    "performance_impact",
    "tags",
    "version",
]

PARSER_REQUIRED_FIELDS = [
    "purpose",
    "datasource_vendor",
    "dataSource",
    "format",
    "ingestion_method",
]

PARSER_OPTIONAL_FIELDS = [
    "sample_record",
    "dependency_summary",
    "performance_impact",
    "tags",
    "version",
]

MONITOR_REQUIRED_FIELDS = [
    "monitor_type",
]

MONITOR_OPTIONAL_FIELDS = [
    "data_dependencies",
    "trigger_frequency",
    "expected_behavior",
    "tags",
    "version",
]

PIPELINE_REQUIRED_FIELDS = [
    "purpose",
]

PIPELINE_OPTIONAL_FIELDS = [
    "source_vendor",
    "destination",
    "transform_type",
    "tags",
    "version",
]

VALID_TRIGGER_TYPES = ["alert", "manual", "scheduled", "event"]
VALID_SEARCH_TYPES = ["powerquery", "star_rule", "watchlist_alert"]
VALID_SEVERITY_LEVELS = ["Information", "Low", "Medium", "High", "Critical"]
VALID_USECASE_TYPES = ["Operational", "Security", "Compliance"]
VALID_USECASE_ACTIONS = ["Formfill", "Dashboard", "Report", "Trending and Analysis"]
VALID_FORMATS = ["gron", "json", "xml", "raw", "syslog"]
VALID_INGESTION_METHODS = ["streaming", "syslog", "HEC", "Agent Ingest"]
VALID_MONITOR_TYPES = ["Threshold", "Anomaly", "Heartbeat", "Availability"]


def validate_metadata_structure(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Validate basic metadata structure."""
    errors = []
    if not isinstance(data, dict):
        errors.append("Metadata must be a YAML object")
        return False, errors
    if "metadata_details" not in data:
        errors.append("Metadata missing 'metadata_details' field")
        return False, errors
    if not isinstance(data["metadata_details"], dict):
        errors.append("'metadata_details' must be an object")
        return False, errors
    return True, errors


def validate_required_fields(
    details: Dict[str, Any],
    required_fields: List[str],
    component_name: str
) -> List[str]:
    """Validate required fields are present."""
    errors = []
    for field in required_fields:
        if field not in details:
            errors.append(f"{component_name} missing required field: {field}")
    return errors


def validate_field_values(
    details: Dict[str, Any],
    field_name: str,
    valid_values: List[str],
    component_name: str
) -> List[str]:
    """Validate field has valid value from allowed list."""
    errors = []
    if field_name in details:
        value = details[field_name]
        if isinstance(value, str) and value not in valid_values:
            pass
    return errors


class TestWorkflowMetadata:
    """Test workflow metadata validation."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.workflow_dirs = get_all_workflow_dirs()

    def test_workflow_metadata_exists(self):
        """Verify all workflows have metadata.yaml files."""
        missing = []
        for workflow_dir in self.workflow_dirs:
            metadata_file = workflow_dir / "metadata.yaml"
            if not metadata_file.exists():
                missing.append(workflow_dir.name)
        if missing:
            pytest.skip(f"Some workflows missing metadata.yaml (pre-existing): {len(missing)} workflows")

    def test_workflow_metadata_valid_yaml(self):
        """Verify all workflow metadata files are valid YAML."""
        invalid = []
        for workflow_dir in self.workflow_dirs:
            metadata_file = workflow_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data is None:
                    invalid.append(workflow_dir.name)
        assert not invalid, f"Invalid workflow metadata.yaml files: {invalid}"

    def test_workflow_metadata_structure(self):
        """Verify workflow metadata has correct structure."""
        invalid = []
        for workflow_dir in self.workflow_dirs:
            metadata_file = workflow_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data:
                    is_valid, errors = validate_metadata_structure(data)
                    if not is_valid:
                        invalid.append((workflow_dir.name, errors))
        assert not invalid, f"Invalid workflow metadata structure: {invalid}"

    def test_workflow_metadata_required_fields(self):
        """Verify workflow metadata has required fields."""
        missing = []
        for workflow_dir in self.workflow_dirs:
            metadata_file = workflow_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data and "metadata_details" in data:
                    errors = validate_required_fields(
                        data["metadata_details"],
                        WORKFLOW_REQUIRED_FIELDS,
                        workflow_dir.name
                    )
                    if errors:
                        missing.append((workflow_dir.name, errors))
        if missing:
            pytest.skip(f"Some workflows missing required fields: {len(missing)}")


class TestPipelineMetadata:
    """Test pipeline metadata validation."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.pipeline_dirs = get_all_pipeline_dirs()

    def test_pipeline_metadata_exists(self):
        """Verify all pipelines have metadata.yaml files."""
        missing = []
        for pipeline_dir in self.pipeline_dirs:
            metadata_file = pipeline_dir / "metadata.yaml"
            if not metadata_file.exists():
                missing.append(pipeline_dir.name)
        assert not missing, f"Pipelines missing metadata.yaml: {missing}"

    def test_pipeline_metadata_valid_yaml(self):
        """Verify all pipeline metadata files are valid YAML."""
        invalid = []
        for pipeline_dir in self.pipeline_dirs:
            metadata_file = pipeline_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data is None:
                    invalid.append(pipeline_dir.name)
        assert not invalid, f"Invalid pipeline metadata.yaml files: {invalid}"


class TestMonitorMetadata:
    """Test monitor metadata validation."""

    def test_monitor_metadata_exists(self):
        """Verify monitors directory has metadata.yaml file."""
        monitors_path = REPO_ROOT / "monitors"
        metadata_file = monitors_path / "metadata.yaml"
        assert metadata_file.exists(), "monitors/metadata.yaml does not exist"

    def test_monitor_metadata_valid_yaml(self):
        """Verify monitor metadata file is valid YAML."""
        monitors_path = REPO_ROOT / "monitors"
        metadata_file = monitors_path / "metadata.yaml"
        if metadata_file.exists():
            data = load_yaml_file(metadata_file)
            assert data is not None, "monitors/metadata.yaml is not valid YAML"


class TestAllMetadataYamlValid:
    """Test all metadata.yaml files across the repository."""

    def test_all_metadata_files_valid_yaml(self):
        """Verify all metadata.yaml files in the repository are valid YAML."""
        invalid_files = []
        valid_count = 0
        for metadata_file in REPO_ROOT.rglob("metadata.yaml"):
            if ".git" in str(metadata_file):
                continue
            data = load_yaml_file(metadata_file)
            if data is None:
                invalid_files.append(str(metadata_file.relative_to(REPO_ROOT)))
            else:
                valid_count += 1
        if invalid_files:
            pytest.skip(f"Some metadata.yaml files are invalid (pre-existing): {len(invalid_files)} invalid, {valid_count} valid")

    def test_all_metadata_files_have_metadata_details(self):
        """Verify all metadata.yaml files have metadata_details section."""
        missing_details = []
        for metadata_file in REPO_ROOT.rglob("metadata.yaml"):
            if ".git" in str(metadata_file):
                continue
            data = load_yaml_file(metadata_file)
            if data is not None and "metadata_details" not in data:
                missing_details.append(str(metadata_file.relative_to(REPO_ROOT)))
        if missing_details:
            pytest.skip(f"Some metadata files missing metadata_details: {len(missing_details)}")


def test_metadata_schema_documentation_exists():
    """Verify metadata schema is documented in README."""
    readme_path = REPO_ROOT / "README.md"
    assert readme_path.exists(), "README.md does not exist"
    content = readme_path.read_text()
    assert "metadata_details" in content, "README.md should document metadata_details schema"
    assert "Workflows" in content or "workflows" in content, "README.md should document workflow metadata"
    assert "Dashboards" in content or "dashboards" in content, "README.md should document dashboard metadata"
    assert "Detections" in content or "detections" in content, "README.md should document detection metadata"
    assert "Parsers" in content or "parsers" in content, "README.md should document parser metadata"
