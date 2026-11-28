from typing import Annotated

from pydantic import Field

from local_mcp.stores import ContextStore, MarkdownStore
from local_mcp.tools.config_tools import describe_tool


class TaskTools:
    def __init__(
        self, tasks: MarkdownStore, reports: MarkdownStore, context: ContextStore
    ):
        self.tasks = tasks
        self.reports = reports
        self.context = context

    @describe_tool(
        "Create an executable Markdown task specification. Returns its task and report paths and generated id."
    )
    async def create_task(
        self,
        name: Annotated[str, Field(description="Task name")],
        task_spec: str,
    ):
        from asyncio import to_thread

        identifier, path = await to_thread(self.tasks.create, name, task_spec)
        return {
            "id": identifier,
            "name": name,
            "task_spec": task_spec,
            "task_path": str(path),
            "report_path": str(self.reports.directory / f"task_{name}-{identifier}.md"),
        }

    @describe_tool("Read a task specification by its four-character id.")
    async def retrieve_task(self, task_id: str):
        from asyncio import to_thread

        return await to_thread(self.tasks.read, task_id)

    @describe_tool("Overwrite a task specification by its id.")
    async def update_task(self, task_id: str, task_spec: str):
        from asyncio import to_thread

        await to_thread(self.tasks.update, task_id, task_spec)
        return {"updated": task_id}

    @describe_tool("Delete a task specification by its id.")
    async def discard_task(self, task_id: str):
        from asyncio import to_thread

        await to_thread(self.tasks.delete, task_id)
        return {"discarded": task_id}

    @describe_tool(
        "Read one context Markdown file by name or all context files when omitted."
    )
    async def retrieve_context(self, name: str | None = None):
        from asyncio import to_thread

        return await to_thread(self.context.read, name)

    @describe_tool("Offload context")
    async def offload_context(self):
        pass

    @describe_tool(
        "List task specifications with their first five lines for quick scanning."
    )
    async def list_tasks(self):
        from asyncio import to_thread

        return await to_thread(self.tasks.list_tasks)

    @describe_tool("Retrieve the report written for a task id.")
    async def retrieve_reports(self, task_id: str):
        from asyncio import to_thread

        return await to_thread(self.reports.read, task_id)
