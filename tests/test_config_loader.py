"""Tests for the YAML configuration loader."""

import tempfile
from pathlib import Path

import pytest

from src.utils.config_loader import interpolate_config, load_yaml_config


def test_load_yaml_config_valid():
    """Test loading a valid YAML file."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        f.write("key: value\nnested:\n  inner: data\n")
        f.flush()
        config = load_yaml_config(f.name)

    assert config["key"] == "value"
    assert config["nested"]["inner"] == "data"


def test_load_yaml_config_missing_file():
    """Test that missing file raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_yaml_config("/nonexistent/path.yaml")


def test_load_yaml_config_empty_file():
    """Test that an empty file returns empty dict."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        f.write("")
        f.flush()
        config = load_yaml_config(f.name)

    assert config == {}


def test_interpolate_config():
    """Test variable interpolation in config values."""
    config = {
        "role": "Research {topic}",
        "goal": "Analyze {topic} trends",
        "nested": {"description": "Study {topic} deeply"},
    }
    result = interpolate_config(config, {"topic": "AI"})

    assert result["role"] == "Research AI"
    assert result["goal"] == "Analyze AI trends"
    assert result["nested"]["description"] == "Study AI deeply"


def test_interpolate_config_no_variables():
    """Test interpolation with no matching variables."""
    config = {"role": "Researcher", "goal": "Find data"}
    result = interpolate_config(config, {"topic": "AI"})

    assert result["role"] == "Researcher"
    assert result["goal"] == "Find data"
