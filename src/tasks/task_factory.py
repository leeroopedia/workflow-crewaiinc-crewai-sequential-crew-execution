"""Factory for creating CrewAI Task instances from YAML configuration."""

import logging
from typing import Any

from crewai import Agent, Task
from pydantic import BaseModel

logger = logging.getLogger(__name__)


def create_tasks_from_config(
    tasks_config: dict[str, dict[str, Any]],
    agents: dict[str, Agent],
    output_pydantic: type[BaseModel] | None = None,
) -> list[Task]:
    """Create Task instances from a configuration dictionary.

    Tasks are returned in the order they appear in the config, which
    determines sequential execution order. Each task references an agent
    by name from the agents dictionary.

    Args:
        tasks_config: Ordered dictionary mapping task names to config dicts.
            Each config supports: description, expected_output, agent,
            output_pydantic, output_json, output_file, context.
        agents: Dictionary mapping agent names to Agent instances (from
            create_agents_from_config).
        output_pydantic: Optional Pydantic model class to apply to the
            final task for structured output.

    Returns:
        Ordered list of Task instances ready for crew assembly.

    Raises:
        KeyError: If a task references an agent name not in the agents dict.

    Example:
        >>> tasks_config = {
        ...     "research_task": {
        ...         "description": "Research {topic}",
        ...         "expected_output": "Research brief",
        ...         "agent": "researcher",
        ...     }
        ... }
        >>> tasks = create_tasks_from_config(tasks_config, agents)
    """
    tasks: list[Task] = []
    task_names = list(tasks_config.keys())

    for i, (name, config) in enumerate(tasks_config.items()):
        agent_name = config.get("agent")
        if agent_name and agent_name not in agents:
            raise KeyError(
                f"Task '{name}' references agent '{agent_name}' which is not "
                f"defined. Available agents: {list(agents.keys())}"
            )

        agent = agents.get(agent_name) if agent_name else None

        # Resolve context references (other tasks whose output feeds this task)
        context_tasks = None
        context_refs = config.get("context")
        if context_refs:
            context_tasks = []
            for ref in context_refs:
                if ref not in {t_name: t for t_name, t in zip(task_names[:i], tasks)}:
                    logger.warning(
                        "Context reference '%s' in task '%s' not found in "
                        "preceding tasks",
                        ref,
                        name,
                    )
                else:
                    ref_index = task_names.index(ref)
                    context_tasks.append(tasks[ref_index])

        # Apply structured output model to the last task if provided
        task_output_pydantic = None
        if output_pydantic and i == len(tasks_config) - 1:
            task_output_pydantic = output_pydantic

        task = Task(
            description=config["description"],
            expected_output=config["expected_output"],
            agent=agent,
            output_pydantic=task_output_pydantic or config.get("output_pydantic"),
            output_json=config.get("output_json"),
            output_file=config.get("output_file"),
            context=context_tasks,
        )
        tasks.append(task)
        logger.info(
            "Created task: %s (agent: %s, order: %d/%d)",
            name,
            agent_name or "unassigned",
            i + 1,
            len(tasks_config),
        )

    return tasks
