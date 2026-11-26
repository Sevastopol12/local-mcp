from local_mcp.tools.config_tools import describe_tool


class TaskTools:
    def __init__(self):
        pass

    @describe_tool("Create task")
    async def create_task(self):
        pass

    @describe_tool("Retrieve task")
    async def retrieve_task(self):
        pass

    @describe_tool("Update task")
    async def update_task(self):
        pass

    @describe_tool("Discard task")
    async def discard_task(self):
        pass

    @describe_tool("Retrieve context")
    async def retrieve_context(self):
        pass

    @describe_tool("Offload context")
    async def offload_context(self):
        pass
