from __future__ import annotations

import inspect
from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from local_mcp.tools.handlers import TaskTools

ATTRIBUTE = "tool_description"


def describe_tool[F: Callable[..., object]](text: str) -> Callable[[F], F]:
    def mark(function: F) -> F:
        setattr(function, ATTRIBUTE, text)
        return function

    return mark


def discover_tools(instance: TaskTools) -> dict[str, tuple[Callable, str]]:
    discovered: dict[str, tuple[Callable, str]] = {}
    for name, method in inspect.getmembers(instance, predicate=inspect.ismethod):
        description = getattr(method, ATTRIBUTE, None)

        if description is not None:
            discovered[name] = (method, description)
    return discovered
