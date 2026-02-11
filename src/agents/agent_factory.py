"""Factory for creating CrewAI Agent instances from YAML configuration."""

import logging
from typing import Any

from crewai import Agent

logger = logging.getLogger(__name__)


def create_agents_from_config(
    agents_config: dict[str, dict[str, Any]],
    default_llm: str | None = None,
) -> dict[str, Agent]:
    """Create Agent instances from a configuration dictionary.

    The configuration dictionary maps agent names to their parameters.
    Each agent config should contain at minimum: role, goal, backstory.

    Args:
        agents_config: Dictionary mapping agent names to config dicts.
            Each config supports: role, goal, backstory, llm, verbose,
            allow_delegation, max_iter, tools.
        default_llm: Default LLM model string to use when not specified
            per-agent (e.g., "gpt-4o-mini").

    Returns:
        Dictionary mapping agent names to configured Agent instances.

    Example:
        >>> config = {
        ...     "researcher": {
        ...         "role": "Senior Researcher",
        ...         "goal": "Find accurate information",
        ...         "backstory": "Expert analyst...",
        ...     }
        ... }
        >>> agents = create_agents_from_config(config, default_llm="gpt-4o-mini")
        >>> agents["researcher"].role
        'Senior Researcher'
    """
    agents: dict[str, Agent] = {}

    for name, config in agents_config.items():
        logger.info("Creating agent: %s (role: %s)", name, config.get("role", "unknown"))

        agent = Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=config.get("llm", default_llm),
            verbose=config.get("verbose", False),
            allow_delegation=config.get("allow_delegation", False),
            max_iter=config.get("max_iter", 15),
            tools=config.get("tools", []),
        )
        agents[name] = agent

    logger.info("Created %d agent(s): %s", len(agents), list(agents.keys()))
    return agents
