import inspect
from collections.abc import Callable

from local_mcp.tools.handlers import TaskTools

ATTRIBUTE = "tool_description"


def describe_tool[F: Callable[..., object]](text: str) -> Callable[[F], F]:
    def mark(function: F) -> F:
        setattr(function, ATTRIBUTE, text)
        return function

    return mark


def discover_tools(tools: TaskTools) -> dict[str, tuple[Callable, str]]:
    tools: dict[str, tuple[Callable, str]] = {}
    for name, method in inspect.getmembers(tools, predicate=inspect.ismethod):
        description = getattr(method, ATTRIBUTE, None)

        if description is not None:
            tools[name] = (method, description)
    return tools
