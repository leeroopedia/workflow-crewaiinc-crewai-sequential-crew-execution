"""Tests for the output handler utilities."""

import json
import tempfile
from pathlib import Path
from unittest.mock import MagicMock

from src.utils.output_handler import format_crew_output, save_output_to_file


def _make_mock_crew_output(raw: str = "Test output") -> MagicMock:
    """Create a mock CrewOutput for testing."""
    mock = MagicMock()
    mock.raw = raw
    mock.pydantic = None
    mock.json_dict = None
    mock.tasks_output = []

    usage = MagicMock()
    usage.total_tokens = 100
    usage.prompt_tokens = 60
    usage.completion_tokens = 40
    usage.successful_requests = 2
    mock.token_usage = usage

    return mock


def test_format_crew_output_basic():
    """Test basic formatting of crew output."""
    mock = _make_mock_crew_output("Hello world")
    result = format_crew_output(mock)

    assert result["raw"] == "Hello world"
    assert result["tasks"] == []
    assert result["token_usage"]["total_tokens"] == 100


def test_format_crew_output_with_tasks():
    """Test formatting with task outputs."""
    mock = _make_mock_crew_output()

    task_output = MagicMock()
    task_output.summary = "Research task..."
    task_output.description = "Do research"
    task_output.agent = "researcher"
    task_output.raw = "Research findings"
    task_output.pydantic = None
    task_output.json_dict = None
    mock.tasks_output = [task_output]

    result = format_crew_output(mock)
    assert len(result["tasks"]) == 1
    assert result["tasks"][0]["agent"] == "researcher"


def test_save_output_to_file():
    """Test saving output to a JSON file."""
    output = {"raw": "test", "tasks": []}

    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "output" / "result.json"
        save_output_to_file(output, filepath)

        assert filepath.exists()
        with open(filepath) as f:
            loaded = json.load(f)
        assert loaded["raw"] == "test"
