# CrewAI Sequential Crew Execution

> Define AI agents with specialized roles, assign them ordered tasks, and execute a sequential crew workflow that produces structured output.

## Overview

### What is this?

This workflow demonstrates how to build a team of AI agents using [CrewAI](https://github.com/crewAIInc/crewAI) and run them through tasks in a defined sequence. Each agent has a specific role (e.g., researcher, writer) and tasks flow one after another, with each task building on the output of the previous one.

### Why use this?

Multi-step AI tasks often require different "perspectives" or skill sets. Instead of writing one monolithic prompt, you split the work across specialized agents that each focus on what they do best. This produces higher-quality results and makes the pipeline easier to debug, modify, and extend.

### When to use this?

Use this workflow when you need:

- **Chain-of-thought processing** where each step builds on previous results
- **Specialized agent roles** (e.g., a researcher gathers data, then a writer produces a report)
- **Structured output** from multi-agent collaboration via Pydantic models
- A **repeatable, configurable pipeline** driven by YAML configuration files

**Example use cases:**
- Research and report generation (analyst + writer)
- Content creation pipelines (planner + drafter + editor)
- Data analysis workflows (collector + analyst + summarizer)
- Project planning (planner + risk analyst + brief writer)

---

## Quick Start

### Prerequisites

- Python 3.10+
- An OpenAI API key (or another LLM provider supported by [LiteLLM](https://docs.litellm.ai/))

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-crewaiinc-crewai-sequential-crew-execution.git
cd workflow-crewaiinc-crewai-sequential-crew-execution
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Basic Usage

```bash
# Run with the default researcher + writer crew
python scripts/run_crew.py --topic "Artificial Intelligence in Healthcare"

# Enable verbose logging to see agent reasoning
python scripts/run_crew.py --topic "Renewable Energy Trends" --verbose

# Save output to a JSON file
python scripts/run_crew.py --topic "AI" --output output/result.json
```

---

## Project Structure

```
workflow-crewaiinc-crewai-sequential-crew-execution/
├── README.md
├── requirements.txt
├── .env.example              # Template for API keys
├── .gitignore
├── config/
│   ├── agents.yaml           # Agent role/goal/backstory definitions
│   ├── tasks.yaml            # Task descriptions and execution order
│   └── crew.yaml             # Crew-level settings (process, memory, LLM)
├── src/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   └── agent_factory.py  # Creates Agent instances from YAML config
│   ├── tasks/
│   │   ├── __init__.py
│   │   └── task_factory.py   # Creates Task instances from YAML config
│   ├── crew/
│   │   ├── __init__.py
│   │   └── sequential_crew.py  # Crew assembly and execution
│   └── utils/
│       ├── __init__.py
│       ├── config_loader.py  # YAML loading and variable interpolation
│       └── output_handler.py # Output formatting and file saving
├── scripts/
│   └── run_crew.py           # CLI entry point
├── examples/
│   ├── basic_usage.py        # Minimal usage example
│   ├── structured_output.py  # Pydantic model output
│   └── custom_agents.py      # Programmatic agent definition
└── tests/
    ├── __init__.py
    ├── test_config_loader.py
    └── test_output_handler.py
```

**Why this structure?** The workflow separates configuration (YAML) from logic (Python), with each concern in its own module: agents, tasks, crew assembly, and utilities. This mirrors CrewAI's own architecture (agents.yaml / tasks.yaml / crew.py) while adding a clean programmatic layer on top. The `examples/` directory shows alternative usage patterns beyond the YAML-driven default.

---

## Configuration

All configuration lives in the `config/` directory as YAML files. Template variables use `{variable}` syntax and are interpolated at runtime from the `inputs` dictionary passed to `crew.kickoff()`.

### agents.yaml

Define each agent with a role, goal, and backstory:

```yaml
researcher:
  role: "Senior Research Analyst"
  goal: "Conduct thorough research on {topic}"
  backstory: "You are a seasoned analyst..."
  verbose: true
  allow_delegation: false
```

### tasks.yaml

Define tasks in execution order. Each task references an agent by name:

```yaml
research_task:
  description: "Research {topic}. Identify key trends..."
  expected_output: "A detailed research brief..."
  agent: researcher
```

### crew.yaml

Configure crew-level settings and default LLM:

```yaml
crew:
  name: "research-writing-crew"
  process: "sequential"
  verbose: true
  memory: false
  cache: true

llm:
  model: "gpt-4o-mini"
```

### Key Parameters

| Parameter | File | Description | Default |
|-----------|------|-------------|---------|
| `role` | agents.yaml | Agent's role description | (required) |
| `goal` | agents.yaml | Agent's objective | (required) |
| `backstory` | agents.yaml | Context shaping agent behavior | (required) |
| `llm` | agents.yaml | Per-agent LLM override | crew default |
| `verbose` | agents.yaml / crew.yaml | Enable detailed logging | `false` |
| `allow_delegation` | agents.yaml | Allow passing work to other agents | `false` |
| `description` | tasks.yaml | What the task should accomplish | (required) |
| `expected_output` | tasks.yaml | Format/content specification | (required) |
| `agent` | tasks.yaml | Agent name to assign this task | (required) |
| `context` | tasks.yaml | List of task names whose output feeds this task | `null` |
| `process` | crew.yaml | Execution mode (`sequential`) | `sequential` |
| `memory` | crew.yaml | Enable cross-task memory | `false` |
| `cache` | crew.yaml | Cache tool/LLM results | `true` |

---

## Detailed Usage

### Step-by-Step Guide

The workflow follows these steps:

1. **Agent Configuration** - Agents are defined in `config/agents.yaml` with roles, goals, and backstories that shape their LLM behavior.

2. **Task Definition** - Tasks in `config/tasks.yaml` specify what each agent should accomplish. Tasks execute in the order they appear in the file.

3. **Crew Assembly** - The `SequentialCrew` class loads configs, creates Agent and Task objects, and assembles them into a `Crew` with `Process.sequential`.

4. **Execution** - `crew.kickoff(inputs={"topic": "..."})` starts the pipeline. Variables like `{topic}` are interpolated into all agent/task text fields.

5. **Output Processing** - The returned `CrewOutput` contains:
   - `.raw` - Final text output
   - `.pydantic` - Structured Pydantic model (if configured)
   - `.json_dict` - JSON dictionary output (if configured)
   - `.tasks_output` - Per-task `TaskOutput` list
   - `.token_usage` - Token consumption metrics

### Structured Output with Pydantic

To get typed, validated output, pass a Pydantic model:

```python
from pydantic import BaseModel, Field
from src.crew.sequential_crew import SequentialCrew

class Report(BaseModel):
    title: str = Field(description="Report title")
    summary: str = Field(description="Executive summary")
    findings: list[str] = Field(description="Key findings")

crew = SequentialCrew(output_pydantic=Report)
result = crew.run(inputs={"topic": "AI trends"})
report = result.pydantic  # Typed Report instance
```

### Programmatic Agent Definition

For dynamic setups, create agents directly in Python instead of YAML:

```python
from crewai import Agent, Crew, Process, Task

agent = Agent(role="Analyst", goal="Analyze {topic}", backstory="...")
task = Task(description="Analyze {topic}", expected_output="...", agent=agent)
crew = Crew(agents=[agent], tasks=[task], process=Process.sequential)
result = crew.kickoff(inputs={"topic": "market trends"})
```

See `examples/custom_agents.py` for a full three-agent example.

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key for LLM calls | Yes (for default config) |
| `OPENAI_MODEL_NAME` | Override default model | No |

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

This project uses standard Python conventions:
- Type hints on all function signatures
- Docstrings with Args/Returns/Raises sections
- `logging` module for structured output

---

## References

- [CrewAI Repository](https://github.com/crewAIInc/crewAI)
- [CrewAI Documentation](https://docs.crewai.com)
- [Crews Concept Guide](https://docs.crewai.com/concepts/crews)
- [Sequential Process Docs](https://docs.crewai.com/concepts/processes#sequential-process)

---

## License

MIT
