"""Output handling utilities for CrewOutput processing."""

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def format_crew_output(crew_output: Any) -> dict[str, Any]:
    """Format a CrewOutput into a readable summary dictionary.

    Args:
        crew_output: The CrewOutput object returned by crew.kickoff().

    Returns:
        Dictionary with formatted output including raw text, structured data,
        per-task outputs, and token usage.
    """
    summary: dict[str, Any] = {
        "raw": crew_output.raw,
        "tasks": [],
    }

    # Extract structured output if available
    if crew_output.pydantic is not None:
        summary["structured_output"] = crew_output.pydantic.model_dump()
    elif crew_output.json_dict is not None:
        summary["structured_output"] = crew_output.json_dict

    # Extract per-task outputs
    for task_output in crew_output.tasks_output:
        task_info = {
            "description": task_output.summary or task_output.description,
            "agent": task_output.agent,
            "raw": task_output.raw,
        }
        if task_output.pydantic is not None:
            task_info["structured"] = task_output.pydantic.model_dump()
        elif task_output.json_dict is not None:
            task_info["structured"] = task_output.json_dict
        summary["tasks"].append(task_info)

    # Extract token usage
    if hasattr(crew_output, "token_usage"):
        usage = crew_output.token_usage
        summary["token_usage"] = {
            "total_tokens": getattr(usage, "total_tokens", 0),
            "prompt_tokens": getattr(usage, "prompt_tokens", 0),
            "completion_tokens": getattr(usage, "completion_tokens", 0),
            "successful_requests": getattr(usage, "successful_requests", 0),
        }

    return summary


def save_output_to_file(
    output: dict[str, Any], file_path: str | Path
) -> None:
    """Save formatted output to a JSON file.

    Args:
        output: Formatted output dictionary from format_crew_output().
        file_path: Destination file path.
    """
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w") as f:
        json.dump(output, f, indent=2, default=str)

    logger.info("Output saved to %s", path)
