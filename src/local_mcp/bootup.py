from pathlib import Path

from local_mcp.errors import AgentConfigurationError, ConfigurationError, StorageError
from local_mcp.stores import write_text_atomic
from local_mcp.tools.agents import discover_agents, inspect_agents
from local_mcp.tools.agents.adapter import AgentRuntimeAdapter
from local_mcp.tools.agents.base import AgentBase
from local_mcp.tools.agents.settings import AgentSettings


def register_agents(context_path: Path, agents_info_path: Path) -> AgentRuntimeAdapter:
    agents: dict[str, AgentBase] = {}
    for agent_class in discover_agents():
        name = agent_class.__doc__
        if not name:
            continue
        try:
            agents[name] = agent_class(AgentSettings.from_env(name))
        except AgentConfigurationError:
            continue

    try:
        context_path.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ConfigurationError(
            "Could not create context directory",
            details={
                "path": str(context_path.resolve()),
                "operation": "create_context_directory",
            },
        ) from exc

    info = inspect_agents(list(agents.values()))
    content = "\n".join(
        f"{name}:\n" + "".join(methods) for name, methods in info.items()
    )
    try:
        agents_info_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ConfigurationError(
            "Could not create agent information directory",
            details={
                "path": str(agents_info_path.resolve()),
                "operation": "create_agent_info_dir",
            },
        ) from exc
    try:
        write_text_atomic(agents_info_path, content)
    except (OSError, StorageError) as exc:
        raise ConfigurationError(
            "Could not write agent information",
            details={
                "path": str(agents_info_path.resolve()),
                "operation": "write_agent_info",
            },
        ) from exc

    return AgentRuntimeAdapter(agents)
