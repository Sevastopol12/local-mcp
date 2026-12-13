import importlib
import pkgutil

from local_mcp.errors import ConfigurationError
from local_mcp.tools.agents.base import AgentBase

from .adapter import AgentRuntimeAdapter
from .handler import AgentTools

__all__ = ["AgentRuntimeAdapter", "AgentTools", "discover_agents", "inspect_agents"]


def _get_all_subclasses(cls: type) -> set[type]:
    from inspect import isabstract

    subclasses = set()
    for subclass in cls.__subclasses__():
        if not isabstract(subclass):
            subclasses.add(subclass)
        subclasses.update(_get_all_subclasses(subclass))
    return subclasses


def discover_agents() -> list[type[AgentBase]]:
    for _, module_name, _ in pkgutil.walk_packages(__path__, prefix=f"{__name__}."):
        try:
            importlib.import_module(module_name)
        except (ImportError, OSError) as exc:
            raise ConfigurationError(
                f"Could not import agent module {module_name}",
                details={"module": module_name},
            ) from exc

    return list(_get_all_subclasses(AgentBase))


def inspect_agents(agents: list[AgentBase]) -> dict[str, list[str]]:
    from inspect import getmembers, ismethod

    available_agents: dict[str, list[str]] = {}

    for agent in agents:
        agent_name = agent.__doc__ or type(agent).__name__
        available_agents.setdefault(agent_name, [])
        for name, method in getmembers(agent, predicate=ismethod):
            if name == "__init__":
                continue

            available_agents[agent_name].append(f"{name} - {method.__doc__}\n")

    return available_agents
