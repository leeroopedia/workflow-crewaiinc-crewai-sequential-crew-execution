#!/usr/bin/env python3
"""
Run a sequential CrewAI crew workflow.

Loads agent and task definitions from YAML configuration files, assembles
a sequential crew, and executes it with the provided inputs.

Usage:
    python scripts/run_crew.py --topic "Artificial Intelligence in Healthcare"
    python scripts/run_crew.py --topic "Renewable Energy Trends" --verbose
    python scripts/run_crew.py --topic "AI" --config-dir config/ --output output/result.json
    python scripts/run_crew.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

from src.crew.sequential_crew import SequentialCrew
from src.utils.output_handler import format_crew_output, save_output_to_file

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--topic",
        type=str,
        required=True,
        help="The topic to research and write about (interpolated into agent/task configs).",
    )
    parser.add_argument(
        "--config-dir",
        type=str,
        default=None,
        help="Path to config directory containing agents.yaml, tasks.yaml, crew.yaml. "
        "Defaults to the config/ directory in the project root.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Path to save the output as a JSON file (e.g., output/result.json).",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging for crew execution.",
    )

    args = parser.parse_args()

    # Load environment variables (.env file for API keys)
    load_dotenv()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Build and run crew
    logger.info("Initializing sequential crew...")
    crew = SequentialCrew(config_dir=args.config_dir)

    if args.verbose:
        crew.verbose = True

    inputs = {"topic": args.topic}
    logger.info("Kicking off crew with topic: %s", args.topic)

    result = crew.run(inputs=inputs)

    # Process output
    formatted = format_crew_output(result)

    print("\n" + "=" * 60)
    print("CREW OUTPUT")
    print("=" * 60)
    print(result.raw)
    print("=" * 60)

    if formatted.get("token_usage"):
        usage = formatted["token_usage"]
        print(f"\nToken Usage: {usage.get('total_tokens', 'N/A')} total "
              f"({usage.get('prompt_tokens', 'N/A')} prompt, "
              f"{usage.get('completion_tokens', 'N/A')} completion)")

    print(f"Tasks completed: {len(formatted.get('tasks', []))}")

    # Save to file if requested
    if args.output:
        save_output_to_file(formatted, args.output)
        print(f"\nFull output saved to: {args.output}")

    logger.info("Done.")


if __name__ == "__main__":
    main()
