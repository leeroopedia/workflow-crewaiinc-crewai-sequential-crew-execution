#!/usr/bin/env python3
"""
Structured output example: Use a Pydantic model for typed crew output.

This demonstrates how to get structured, validated output from the crew
by attaching a Pydantic model to the final task.

Usage:
    python examples/structured_output.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from src.crew.sequential_crew import SequentialCrew

load_dotenv()


class ResearchReport(BaseModel):
    """Structured output model for the research report."""

    title: str = Field(description="Title of the report")
    executive_summary: str = Field(description="2-3 sentence executive summary")
    key_findings: list[str] = Field(description="List of key findings")
    conclusion: str = Field(description="Concluding paragraph")


def main() -> None:
    # Create crew with a Pydantic output model applied to the final task
    crew = SequentialCrew(output_pydantic=ResearchReport)

    result = crew.run(inputs={"topic": "Quantum computing applications in finance"})

    # Access the structured Pydantic output
    if result.pydantic:
        report: ResearchReport = result.pydantic
        print(f"Title: {report.title}")
        print(f"\nSummary: {report.executive_summary}")
        print("\nKey Findings:")
        for finding in report.key_findings:
            print(f"  - {finding}")
        print(f"\nConclusion: {report.conclusion}")
    else:
        # Fallback to raw output
        print(result.raw)


if __name__ == "__main__":
    main()
