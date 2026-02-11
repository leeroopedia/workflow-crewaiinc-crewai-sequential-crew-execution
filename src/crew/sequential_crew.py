"""Sequential crew assembly and execution.

This module provides the SequentialCrew class that wires together agents,
tasks, and crew configuration to execute a CrewAI sequential workflow.
"""

import logging
from pathlib import Path
from typing import Any

from crewai import Agent, Crew, Process, Task
from pydantic import BaseModel

from src.agents.agent_factory import create_agents_from_config
from src.tasks.task_factory import create_tasks_from_config
from src.utils.config_loader import load_yaml_config

logger = logging.getLogger(__name__)

# Default config directory relative to project root
DEFAULT_CONFIG_DIR = Path(__file__).resolve().parent.parent.parent / "config"


class SequentialCrew:
    """Assembles and runs a sequential CrewAI workflow from YAML configs.

    This class loads agent and task definitions from YAML configuration
    files, creates the corresponding CrewAI objects, and provides a
    simple interface to kick off the sequential execution.

    Args:
        config_dir: Path to the directory containing agents.yaml,
            tasks.yaml, and crew.yaml configuration files.
        output_pydantic: Optional Pydantic model class for structured
            output on the final task.

    Example:
        >>> crew = SequentialCrew()
        >>> result = crew.run(inputs={"topic": "AI in healthcare"})
        >>> print(result.raw)
    """

    def __init__(
        self,
        config_dir: str | Path | None = None,
        output_pydantic: type[BaseModel] | None = None,
    ) -> None:
        self.config_dir = Path(config_dir) if config_dir else DEFAULT_CONFIG_DIR
        self.output_pydantic = output_pydantic

        # Load configurations
        self.agents_config = load_yaml_config(self.config_dir / "agents.yaml")
        self.tasks_config = load_yaml_config(self.config_dir / "tasks.yaml")
        self.crew_config = load_yaml_config(self.config_dir / "crew.yaml")

        # Extract settings
        crew_settings = self.crew_config.get("crew", {})
        llm_config = self.crew_config.get("llm", {})

        self.crew_name: str = crew_settings.get("name", "sequential-crew")
        self.verbose: bool = crew_settings.get("verbose", False)
        self.memory: bool = crew_settings.get("memory", False)
        self.cache: bool = crew_settings.get("cache", True)
        self.default_llm: str | None = llm_config.get("model")

        self._agents: dict[str, Agent] | None = None
        self._tasks: list[Task] | None = None
        self._crew: Crew | None = None

    @property
    def agents(self) -> dict[str, Agent]:
        """Lazily create and return the agent instances."""
        if self._agents is None:
            self._agents = create_agents_from_config(
                self.agents_config, default_llm=self.default_llm
            )
        return self._agents

    @property
    def tasks(self) -> list[Task]:
        """Lazily create and return the task instances."""
        if self._tasks is None:
            self._tasks = create_tasks_from_config(
                self.tasks_config,
                self.agents,
                output_pydantic=self.output_pydantic,
            )
        return self._tasks

    @property
    def crew(self) -> Crew:
        """Lazily assemble and return the Crew instance."""
        if self._crew is None:
            self._crew = Crew(
                agents=list(self.agents.values()),
                tasks=self.tasks,
                process=Process.sequential,
                verbose=self.verbose,
                memory=self.memory,
                cache=self.cache,
            )
            logger.info(
                "Assembled crew '%s' with %d agents and %d tasks (process=sequential)",
                self.crew_name,
                len(self.agents),
                len(self.tasks),
            )
        return self._crew

    def run(self, inputs: dict[str, Any] | None = None) -> Any:
        """Execute the sequential crew workflow.

        Args:
            inputs: Optional dictionary of input variables for template
                interpolation in agent/task descriptions (e.g., {"topic": "AI"}).

        Returns:
            CrewOutput containing the final result, per-task outputs,
            and token usage metrics.
        """
        logger.info("Starting crew '%s' with inputs: %s", self.crew_name, inputs)
        result = self.crew.kickoff(inputs=inputs)
        logger.info("Crew '%s' completed successfully", self.crew_name)
        return result
