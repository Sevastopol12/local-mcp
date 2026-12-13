from typing import Any

from local_mcp.errors import AgentNotRegisteredError

from .base import AgentBase


class AgentRuntimeAdapter:
    def __init__(self, runtimes: dict[str, AgentBase]):
        self._runtimes = runtimes

    def find_agent(self, agent: str) -> AgentBase | None:
        return self._runtimes.get(agent, None)

    async def route_request(
        self, agent: str, method: str, **kwargs: Any
    ) -> Any:
        if (agent_runtime := self.find_agent(agent)) is None:
            raise AgentNotRegisteredError(
                f"CLI agent: {agent} not registered. Find available agents via retrieve_context, agents_info."
            )

        return await agent_runtime.find_and_execute(method=method, **kwargs)
