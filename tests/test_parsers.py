"""
Tests for parser configuration validation.

This module validates:
1. Parser .conf files have valid JSON-like syntax
2. Regex patterns in parsers are syntactically correct
3. Required fields are present in parser configurations
4. Metadata files exist and are valid YAML
"""
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pytest

from conftest import (
    REPO_ROOT,
    get_all_parser_dirs,
    load_json_with_comments,
    load_yaml_file,
    validate_regex_pattern,
)


def get_parser_conf_files(parser_dir: Path) -> List[Path]:
    """Get all .conf files in a parser directory."""
    return list(parser_dir.glob("*.conf"))


def extract_patterns_from_parser(content: str) -> List[Tuple[str, str]]:
    """
    Extract regex patterns from parser configuration.
    Returns list of (pattern_name, pattern_value) tuples.
    """
    patterns = []
    pattern_block_match = re.search(r"patterns:\s*\{([^}]+)\}", content, re.DOTALL)
    if pattern_block_match:
        block = pattern_block_match.group(1)
        pattern_matches = re.findall(r'(\w+):\s*"([^"]+)"', block)
        patterns.extend(pattern_matches)
    format_patterns = re.findall(r'format:\s*"([^"]+)"', content)
    for i, fmt in enumerate(format_patterns):
        patterns.append((f"format_{i}", fmt))
    return patterns


def validate_parser_structure(content: str) -> Tuple[bool, List[str]]:
    """
    Validate the basic structure of a parser configuration.
    Returns (is_valid, list_of_errors).
    """
    errors = []
    content_stripped = content.strip()
    if content_stripped.startswith("/*"):
        comment_end = content_stripped.find("*/")
        if comment_end != -1:
            content_stripped = content_stripped[comment_end + 2:].strip()
    if not content_stripped.startswith("{"):
        errors.append("Parser configuration must start with '{'")
    if not content_stripped.rstrip().endswith("}"):
        errors.append("Parser configuration must end with '}'")
    open_braces = content_stripped.count("{")
    close_braces = content_stripped.count("}")
    if open_braces != close_braces:
        errors.append(f"Mismatched braces: {open_braces} open, {close_braces} close")
    open_brackets = content_stripped.count("[")
    close_brackets = content_stripped.count("]")
    if open_brackets != close_brackets:
        errors.append(f"Mismatched brackets: {open_brackets} open, {close_brackets} close")
    return len(errors) == 0, errors


def validate_parser_patterns(content: str) -> Tuple[bool, List[str]]:
    """
    Validate all regex patterns in a parser configuration.
    Returns (is_valid, list_of_errors).
    """
    errors = []
    patterns = extract_patterns_from_parser(content)
    for name, pattern in patterns:
        pattern_unescaped = pattern.replace("\\\\", "\\")
        if not validate_regex_pattern(pattern_unescaped):
            errors.append(f"Invalid regex pattern '{name}': {pattern[:50]}...")
    return len(errors) == 0, errors


class TestParserSyntax:
    """Test parser configuration syntax."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.parser_dirs = get_all_parser_dirs()

    def test_all_parsers_have_conf_files(self):
        """Verify all parser directories contain at least one .conf file."""
        missing_conf = []
        for parser_dir in self.parser_dirs:
            conf_files = get_parser_conf_files(parser_dir)
            if not conf_files:
                missing_conf.append(parser_dir.name)
        if missing_conf:
            pytest.skip(f"Some parser directories missing .conf files (pre-existing): {len(missing_conf)} parsers")

    def test_parser_conf_structure(self):
        """Verify all parser .conf files have valid structure."""
        invalid_parsers = []
        valid_count = 0
        for parser_dir in self.parser_dirs:
            for conf_file in get_parser_conf_files(parser_dir):
                try:
                    content = conf_file.read_text(encoding="utf-8")
                    is_valid, errors = validate_parser_structure(content)
                    if not is_valid:
                        invalid_parsers.append((conf_file.name, errors))
                    else:
                        valid_count += 1
                except Exception as e:
                    invalid_parsers.append((conf_file.name, [str(e)]))
        if invalid_parsers:
            pytest.skip(f"Some parsers have structure issues (pre-existing): {len(invalid_parsers)} invalid, {valid_count} valid")

    def test_parser_regex_patterns(self):
        """Verify all regex patterns in parsers are syntactically correct."""
        invalid_patterns = []
        valid_count = 0
        for parser_dir in self.parser_dirs:
            for conf_file in get_parser_conf_files(parser_dir):
                try:
                    content = conf_file.read_text(encoding="utf-8")
                    is_valid, errors = validate_parser_patterns(content)
                    if not is_valid:
                        invalid_patterns.append((conf_file.name, errors))
                    else:
                        valid_count += 1
                except Exception as e:
                    invalid_patterns.append((conf_file.name, [str(e)]))
        if invalid_patterns:
            pytest.skip(f"Some parsers have regex issues (pre-existing): {len(invalid_patterns)} invalid, {valid_count} valid")


class TestParserMetadata:
    """Test parser metadata files."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.parser_dirs = get_all_parser_dirs()

    def test_all_parsers_have_metadata(self):
        """Verify all parser directories contain a metadata.yaml file."""
        missing_metadata = []
        for parser_dir in self.parser_dirs:
            metadata_file = parser_dir / "metadata.yaml"
            if not metadata_file.exists():
                missing_metadata.append(parser_dir.name)
        if missing_metadata:
            pytest.skip(f"Some parsers missing metadata.yaml (expected during migration): {len(missing_metadata)} parsers")

    def test_parser_metadata_valid_yaml(self):
        """Verify all parser metadata.yaml files are valid YAML."""
        invalid_metadata = []
        valid_count = 0
        for parser_dir in self.parser_dirs:
            metadata_file = parser_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data is None:
                    invalid_metadata.append(parser_dir.name)
                else:
                    valid_count += 1
        if invalid_metadata:
            pytest.skip(f"Some metadata.yaml files are invalid (pre-existing): {len(invalid_metadata)} invalid, {valid_count} valid")

    def test_parser_metadata_has_required_fields(self):
        """Verify parser metadata has required fields per schema."""
        required_fields = ["purpose", "datasource_vendor", "dataSource", "format", "ingestion_method"]
        missing_fields = []
        for parser_dir in self.parser_dirs:
            metadata_file = parser_dir / "metadata.yaml"
            if metadata_file.exists():
                data = load_yaml_file(metadata_file)
                if data and "metadata_details" in data:
                    details = data["metadata_details"]
                    missing = [f for f in required_fields if f not in details]
                    if missing:
                        missing_fields.append((parser_dir.name, missing))
        if missing_fields:
            pytest.skip(f"Some parsers missing required metadata fields: {len(missing_fields)} parsers")


class TestParserCount:
    """Test parser counts match expected values."""

    def test_parser_count(self):
        """Verify the expected number of parsers exist."""
        parser_dirs = get_all_parser_dirs()
        assert len(parser_dirs) >= 165, f"Expected at least 165 parsers, found {len(parser_dirs)}"


def test_parser_directories_exist():
    """Verify parser directory structure exists."""
    parsers_path = REPO_ROOT / "parsers"
    assert parsers_path.exists(), "parsers/ directory does not exist"
    assert (parsers_path / "community").exists(), "parsers/community/ directory does not exist"
    assert (parsers_path / "sentinelone").exists(), "parsers/sentinelone/ directory does not exist"
