from typing import Any

from local_mcp.errors import AgentInputError
from local_mcp.stores import MarkdownStore
from local_mcp.tools.config_tools import describe_tool

from .adapter import AgentRuntimeAdapter


class AgentTools:
    def __init__(self, adapter: AgentRuntimeAdapter, tasks_store: MarkdownStore):
        self._tasks_store = tasks_store
        self._adapter = adapter

    @describe_tool("Assign an agent to perform a task")
    async def assign_agent(
        self,
        agent: str,
        prompt: str | None = None,
        task_id: str | None = None,
        model_id: str | None = None,
        reasoning_effort: str | None = None,
    ) -> Any:
        from asyncio import to_thread

        if not prompt and not task_id:
            raise AgentInputError(
                "An assignment must have atleast a prompt, or a task_id, or both."
            )

        task_content = (
            await to_thread(self._tasks_store.read, task_id)
            if task_id is not None
            else None
        )

        parts = [part for part in (task_content, prompt) if part]

        return await self._adapter.route_request(
            agent,
            "create_session",
            prompt="\n\n".join(parts),
            **({"model_id": model_id} if model_id else {}),
            **({"reasoning_effort": reasoning_effort} if reasoning_effort else {}),
        )

    @describe_tool("Get agent's available models")
    async def available_models(self, agent: str) -> Any:
        return await self._adapter.route_request(agent=agent, method="available_models")
