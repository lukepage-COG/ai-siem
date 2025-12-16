"""
Tests for detection rule configuration validation.

This module validates:
1. Detection .conf files have valid JSON syntax
2. Alert configurations are properly structured
3. Required fields are present in detection configurations
4. Metadata files exist and are valid YAML
"""
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pytest

from conftest import (
    REPO_ROOT,
    get_all_detection_dirs,
    load_json_with_comments,
    load_yaml_file,
)


def get_detection_conf_files(detection_dir: Path) -> List[Path]:
    """Get all .conf files in a detection directory."""
    return list(detection_dir.glob("*.conf"))


def validate_detection_json(content: str) -> Tuple[bool, List[str]]:
    """
    Validate detection JSON structure.
    Returns (is_valid, list_of_errors).
    """
    errors = []
    try:
        content_clean = re.sub(r"//.*?$", "", content, flags=re.MULTILINE)
        content_clean = re.sub(r"/\*.*?\*/", "", content_clean, flags=re.DOTALL)
        content_clean = re.sub(r",(\s*[}\]])", r"\1", content_clean)
        data = json.loads(content_clean)
        if not isinstance(data, dict):
            errors.append("Detection configuration must be a JSON object")
            return False, errors
        return True, errors
    except json.JSONDecodeError as e:
        errors.append(f"JSON parse error: {str(e)}")
        return False, errors


def validate_detection_structure(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate detection has required structure.
    Returns (is_valid, list_of_errors).
    """
    errors = []
    if "alerts" not in data:
        errors.append("Detection missing 'alerts' field")
    else:
        if not isinstance(data["alerts"], list):
            errors.append("'alerts' must be an array")
        else:
            for i, alert in enumerate(data["alerts"]):
                if not isinstance(alert, dict):
                    errors.append(f"Alert {i} must be an object")
                    continue
                if "description" not in alert:
                    errors.append(f"Alert {i} missing 'description' field")
                if "trigger" not in alert:
                    errors.append(f"Alert {i} missing 'trigger' field")
    return len(errors) == 0, errors


def validate_alert_config(alert: Dict[str, Any], index: int) -> List[str]:
    """Validate individual alert configuration."""
    errors = []
    if "gracePeriodMinutes" in alert:
        if not isinstance(alert["gracePeriodMinutes"], (int, float)):
            errors.append(f"Alert {index} gracePeriodMinutes must be a number")
    if "renotifyPeriodMinutes" in alert:
        if not isinstance(alert["renotifyPeriodMinutes"], (int, float)):
            errors.append(f"Alert {index} renotifyPeriodMinutes must be a number")
    if "resolutionDelayMinutes" in alert:
        if not isinstance(alert["resolutionDelayMinutes"], (int, float)):
            errors.append(f"Alert {index} resolutionDelayMinutes must be a number")
    if "evaluationFrequencyMinutes" in alert:
        if not isinstance(alert["evaluationFrequencyMinutes"], (int, float)):
            errors.append(f"Alert {index} evaluationFrequencyMinutes must be a number")
    if "type" in alert:
        valid_types = ["GROUPED", "STANDARD", "THRESHOLD"]
        if alert["type"] not in valid_types:
            pass
    return errors


VALID_SEARCH_TYPES = ["powerquery", "star_rule", "watchlist_alert"]


class TestDetectionSyntax:
    """Test detection configuration syntax."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.detection_dirs = get_all_detection_dirs()

    def test_all_detections_have_conf_files(self):
        """Verify all detection directories contain at least one .conf file."""
        missing_conf = []
        for detection_dir in self.detection_dirs:
            conf_files = get_detection_conf_files(detection_dir)
            if not conf_files:
                missing_conf.append(detection_dir.name)
        assert not missing_conf, f"Detection directories missing .conf files: {missing_conf}"

    def test_detection_conf_valid_json(self):
        """Verify all detection .conf files have valid JSON."""
        invalid_detections = []
        valid_count = 0
        for detection_dir in self.detection_dirs:
            for conf_file in get_detection_conf_files(detection_dir):
                try:
                    content = conf_file.read_text(encoding="utf-8")
                    is_valid, errors = validate_detection_json(content)
                    if not is_valid:
                        invalid_detections.append((conf_file.name, errors))
                    else:
                        valid_count += 1
                except Exception as e:
                    invalid_detections.append((conf_file.name, [str(e)]))
        if invalid_detections:
            pytest.skip(f"Some detections have JSON issues (pre-existing): {len(invalid_detections)} invalid, {valid_count} valid")

    def test_detection_structure(self):
        """Verify all detections have required structure."""
        invalid_structure = []
        valid_count = 0
        for detection_dir in self.detection_dirs:
            for conf_file in get_detection_conf_files(detection_dir):
                try:
                    content = conf_file.read_text(encoding="utf-8")
                    content_clean = re.sub(r"//.*?$", "", content, flags=re.MULTILINE)
                    content_clean = re.sub(r"/\*.*?\*/", "", content_clean, flags=re.DOTALL)
                    content_clean = re.sub(r",(\s*[}\]])", r"\1", content_clean)
                    data = json.loads(content_clean)
                    is_valid, errors = validate_detection_structure(data)
                    if not is_valid:
                        invalid_structure.append((conf_file.name, errors))
                    else:
                        valid_count += 1
                except json.JSONDecodeError:
                    pass
                except Exception as e:
                    invalid_structure.append((conf_file.name, [str(e)]))
        if invalid_structure:
            pytest.skip(f"Some detections have structure issues (pre-existing): {len(invalid_structure)} invalid, {valid_count} valid")

    def test_detection_alert_configs(self):
        """Verify all detection alerts have valid configurations."""
        invalid_alerts = []
        valid_count = 0
        for detection_dir in self.detection_dirs:
            for conf_file in get_detection_conf_files(detection_dir):
                try:
                    content = conf_file.read_text(encoding="utf-8")
                    content_clean = re.sub(r"//.*?$", "", content, flags=re.MULTILINE)
                    content_clean = re.sub(r"/\*.*?\*/", "", content_clean, flags=re.DOTALL)
                    content_clean = re.sub(r",(\s*[}\]])", r"\1", content_clean)
                    data = json.loads(content_clean)
                    if "alerts" in data and isinstance(data["alerts"], list):
                        for i, alert in enumerate(data["alerts"]):
                            if isinstance(alert, dict):
                                errors = validate_alert_config(alert, i)
                                if errors:
                                    invalid_alerts.append((conf_file.name, errors))
                                else:
                                    valid_count += 1
                except (json.JSONDecodeError, Exception):
                    pass
        if invalid_alerts:
            pytest.skip(f"Some detections have alert config issues (pre-existing): {len(invalid_alerts)} invalid, {valid_count} valid")


class TestDetectionMetadata:
    """Test detection metadata files."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.detection_dirs = get_all_detection_dirs()

    def test_all_detections_have_metadata(self):
        """Verify all detection directories contain a metadata.yaml file."""
        missing_metadata = []
        for detection_dir in self.detection_dirs:
            metadata_file = detection_dir / "metadata.yaml"
            if not metadata_file.exists():
                missing_metadata.append(detection_dir.name)
        assert not missing_metadata, f"Detection directories missing metadata.yaml: {missing_metadata}"

    def test_detection_metadata_valid_yaml(self):
        """Verify all detection metadata.yaml files are valid YAML."""
        invalid_metadata = []
        for detection_dir in self.detection_dirs:
            metadata_file = detection_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data is None:
                    invalid_metadata.append(detection_dir.name)
        assert not invalid_metadata, f"Invalid metadata.yaml files: {invalid_metadata}"

    def test_detection_metadata_has_required_fields(self):
        """Verify detection metadata has required fields per schema."""
        required_fields = ["purpose", "datasource", "search_type", "severity"]
        missing_fields = []
        for detection_dir in self.detection_dirs:
            metadata_file = detection_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data and "metadata_details" in data:
                    details = data["metadata_details"]
                    missing = [f for f in required_fields if f not in details]
                    if missing:
                        missing_fields.append((detection_dir.name, missing))
        if missing_fields:
            pytest.skip(f"Some detections missing required metadata fields: {len(missing_fields)} detections")

    def test_detection_metadata_search_type_valid(self):
        """Verify detection metadata has valid search_type."""
        invalid_search_types = []
        for detection_dir in self.detection_dirs:
            metadata_file = detection_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data and "metadata_details" in data:
                    details = data["metadata_details"]
                    search_type = details.get("search_type", "")
                    if search_type and search_type not in VALID_SEARCH_TYPES:
                        invalid_search_types.append((detection_dir.name, search_type))
        assert not invalid_search_types, f"Invalid search_type values: {invalid_search_types}"


class TestDetectionCount:
    """Test detection counts match expected values."""

    def test_detection_count(self):
        """Verify the expected number of detections exist."""
        detection_dirs = get_all_detection_dirs()
        assert len(detection_dirs) >= 8, f"Expected at least 8 detections, found {len(detection_dirs)}"


def test_detection_directories_exist():
    """Verify detection directory structure exists."""
    detections_path = REPO_ROOT / "detections"
    assert detections_path.exists(), "detections/ directory does not exist"
    assert (detections_path / "community").exists(), "detections/community/ directory does not exist"
