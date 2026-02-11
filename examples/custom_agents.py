#!/usr/bin/env python3
"""
Custom agents example: Define agents programmatically instead of via YAML.

This demonstrates how to create agents and tasks directly in Python code
for cases where you need dynamic configuration or tool integration.

Usage:
    python examples/custom_agents.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from crewai import Agent, Crew, Process, Task
from dotenv import load_dotenv

load_dotenv()


def main() -> None:
    # Define agents programmatically
    planner = Agent(
        role="Project Planner",
        goal="Create a detailed project plan for {topic}",
        backstory=(
            "You are a senior project manager with expertise in breaking "
            "down complex initiatives into actionable steps."
        ),
        verbose=True,
        allow_delegation=False,
    )

    analyst = Agent(
        role="Risk Analyst",
        goal="Identify risks and mitigation strategies for {topic}",
        backstory=(
            "You specialize in risk assessment and have a track record of "
            "identifying potential issues before they become problems."
        ),
        verbose=True,
        allow_delegation=False,
    )

    writer = Agent(
        role="Technical Writer",
        goal="Compile findings into a comprehensive project brief on {topic}",
        backstory=(
            "You are a skilled technical writer who creates clear, "
            "actionable documentation for technical teams."
        ),
        verbose=True,
        allow_delegation=False,
    )

    # Define tasks in execution order
    planning_task = Task(
        description=(
            "Create a project plan for {topic}. Include: objectives, "
            "milestones, resource requirements, and timeline."
        ),
        expected_output=(
            "A structured project plan with objectives, 3-5 milestones, "
            "resource list, and a phased timeline."
        ),
        agent=planner,
    )

    risk_task = Task(
        description=(
            "Based on the project plan, identify potential risks for {topic}. "
            "For each risk, provide: likelihood, impact, and mitigation strategy."
        ),
        expected_output=(
            "A risk assessment with at least 3 identified risks, each with "
            "likelihood/impact rating and mitigation steps."
        ),
        agent=analyst,
        context=[planning_task],  # This task receives the planner's output
    )

    brief_task = Task(
        description=(
            "Compile the project plan and risk assessment into a concise "
            "project brief for {topic}. Target audience is executive leadership."
        ),
        expected_output=(
            "A polished 1-page project brief covering plan summary, key "
            "risks, and recommended next steps."
        ),
        agent=writer,
        context=[planning_task, risk_task],
    )

    # Assemble the sequential crew
    crew = Crew(
        agents=[planner, analyst, writer],
        tasks=[planning_task, risk_task, brief_task],
        process=Process.sequential,
        verbose=True,
    )

    # Execute
    result = crew.kickoff(inputs={"topic": "Migrating to a microservices architecture"})

    print("\n=== Project Brief ===")
    print(result.raw)


if __name__ == "__main__":
    main()
