"""
Pytest configuration and shared fixtures for AI-SIEM component testing.
"""
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import pytest
import yaml

REPO_ROOT = Path(__file__).parent.parent


@pytest.fixture
def repo_root() -> Path:
    """Return the repository root path."""
    return REPO_ROOT


@pytest.fixture
def parsers_dir(repo_root: Path) -> Path:
    """Return the parsers directory path."""
    return repo_root / "parsers"


@pytest.fixture
def dashboards_dir(repo_root: Path) -> Path:
    """Return the dashboards directory path."""
    return repo_root / "dashboards"


@pytest.fixture
def detections_dir(repo_root: Path) -> Path:
    """Return the detections directory path."""
    return repo_root / "detections"


@pytest.fixture
def workflows_dir(repo_root: Path) -> Path:
    """Return the workflows directory path."""
    return repo_root / "workflows"


@pytest.fixture
def pipelines_dir(repo_root: Path) -> Path:
    """Return the pipelines directory path."""
    return repo_root / "pipelines"


@pytest.fixture
def monitors_dir(repo_root: Path) -> Path:
    """Return the monitors directory path."""
    return repo_root / "monitors"


@pytest.fixture
def fixtures_dir(repo_root: Path) -> Path:
    """Return the test fixtures directory path."""
    return repo_root / "tests" / "fixtures"


def get_all_parser_dirs() -> List[Path]:
    """Get all parser directories."""
    parsers_path = REPO_ROOT / "parsers"
    parser_dirs = []
    for category in ["community", "sentinelone"]:
        category_path = parsers_path / category
        if category_path.exists():
            for parser_dir in category_path.iterdir():
                if parser_dir.is_dir():
                    parser_dirs.append(parser_dir)
    return parser_dirs


def get_all_dashboard_dirs() -> List[Path]:
    """Get all dashboard directories."""
    dashboards_path = REPO_ROOT / "dashboards"
    dashboard_dirs = []
    for category in ["community"]:
        category_path = dashboards_path / category
        if category_path.exists():
            for dashboard_dir in category_path.iterdir():
                if dashboard_dir.is_dir():
                    dashboard_dirs.append(dashboard_dir)
    return dashboard_dirs


def get_all_detection_dirs() -> List[Path]:
    """Get all detection directories."""
    detections_path = REPO_ROOT / "detections"
    detection_dirs = []
    for category in ["community"]:
        category_path = detections_path / category
        if category_path.exists():
            for detection_dir in category_path.iterdir():
                if detection_dir.is_dir():
                    detection_dirs.append(detection_dir)
    return detection_dirs


def get_all_workflow_dirs() -> List[Path]:
    """Get all workflow directories."""
    workflows_path = REPO_ROOT / "workflows"
    workflow_dirs = []
    for category in ["community"]:
        category_path = workflows_path / category
        if category_path.exists():
            for workflow_dir in category_path.iterdir():
                if workflow_dir.is_dir():
                    workflow_dirs.append(workflow_dir)
    return workflow_dirs


def get_all_pipeline_dirs() -> List[Path]:
    """Get all pipeline directories."""
    pipelines_path = REPO_ROOT / "pipelines"
    pipeline_dirs = []
    for category in ["community"]:
        category_path = pipelines_path / category
        if category_path.exists():
            for pipeline_dir in category_path.iterdir():
                if pipeline_dir.is_dir():
                    pipeline_dirs.append(pipeline_dir)
    return pipeline_dirs


def load_json_with_comments(file_path: Path) -> Optional[Dict[str, Any]]:
    """
    Load a JSON file that may contain JavaScript-style comments.
    Returns None if parsing fails.
    """
    try:
        content = file_path.read_text(encoding="utf-8")
        content = re.sub(r"//.*?$", "", content, flags=re.MULTILINE)
        content = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
        content = re.sub(r",(\s*[}\]])", r"\1", content)
        return json.loads(content)
    except (json.JSONDecodeError, Exception):
        return None


def load_yaml_file(file_path: Path) -> Optional[Dict[str, Any]]:
    """Load a YAML file. Returns None if parsing fails."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except (yaml.YAMLError, Exception):
        return None


def validate_regex_pattern(pattern: str) -> bool:
    """Validate that a regex pattern is syntactically correct."""
    try:
        re.compile(pattern)
        return True
    except re.error:
        return False
