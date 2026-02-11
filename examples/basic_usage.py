#!/usr/bin/env python3
"""
Basic usage example: Run a sequential crew with the default configuration.

This demonstrates the simplest way to use the sequential crew workflow.
Before running, ensure your OPENAI_API_KEY is set in a .env file or
exported as an environment variable.

Usage:
    python examples/basic_usage.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

from src.crew.sequential_crew import SequentialCrew

load_dotenv()


def main() -> None:
    # Create a sequential crew with the default YAML configuration
    crew = SequentialCrew()

    # Run with a topic input that gets interpolated into agent/task descriptions
    result = crew.run(inputs={"topic": "The impact of AI on software development"})

    # Access the raw text output
    print("=== Final Report ===")
    print(result.raw)

    # Access individual task outputs
    print("\n=== Task Outputs ===")
    for i, task_output in enumerate(result.tasks_output, 1):
        print(f"\nTask {i} ({task_output.agent}):")
        print(f"  {task_output.summary}")

    # Check token usage
    print("\n=== Token Usage ===")
    print(f"  Total tokens: {result.token_usage.total_tokens}")


if __name__ == "__main__":
    main()
