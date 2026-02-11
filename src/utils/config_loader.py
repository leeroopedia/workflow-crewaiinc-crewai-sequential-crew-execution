"""Configuration loader for YAML-based agent, task, and crew configs."""

import logging
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)


def load_yaml_config(config_path: str | Path) -> dict[str, Any]:
    """Load and parse a YAML configuration file.

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        Parsed configuration as a dictionary.

    Raises:
        FileNotFoundError: If the config file does not exist.
        yaml.YAMLError: If the YAML is malformed.
    """
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    logger.debug("Loading configuration from %s", path)
    with open(path) as f:
        config = yaml.safe_load(f)

    if config is None:
        return {}

    return config


def interpolate_config(
    config: dict[str, Any], variables: dict[str, Any]
) -> dict[str, Any]:
    """Recursively interpolate {variable} placeholders in config values.

    Args:
        config: Configuration dictionary with potential {variable} placeholders.
        variables: Dictionary of variable names to values for interpolation.

    Returns:
        New configuration dictionary with placeholders replaced.
    """
    result = {}
    for key, value in config.items():
        if isinstance(value, str):
            for var_name, var_value in variables.items():
                value = value.replace(f"{{{var_name}}}", str(var_value))
            result[key] = value
        elif isinstance(value, dict):
            result[key] = interpolate_config(value, variables)
        elif isinstance(value, list):
            result[key] = [
                interpolate_config(item, variables)
                if isinstance(item, dict)
                else item.replace(f"{{{var_name}}}", str(var_value))
                if isinstance(item, str)
                else item
                for item in value
                for var_name, var_value in (variables.items() if isinstance(item, str) else [("", "")])
            ]
        else:
            result[key] = value
    return result
