from asyncio import create_subprocess_exec
from asyncio.subprocess import PIPE
from pathlib import Path

from local_mcp.tools.config_tools import describe_tool


class GitTools:
    def __init__(self, cwd: Path, exclude_patterns: tuple[str, ...] | None = None):
        self._cwd = cwd
        self._exclude_patterns = exclude_patterns or ()

    @describe_tool("Retrieve repo diffs")
    async def retrieve_repo_diff(self, args: list[str] | None = None):
        cmd = ["git", "diff"]

        if args:
            cmd.extend(
                [
                    "--",
                    *[
                        arg
                        for arg in args
                        if (Path(arg).is_dir() or Path(arg).is_file())
                    ],
                ]
            )
        else:
            cmd.extend(["."])

        cmd.extend(f":!{pattern}" for pattern in self._exclude_patterns)

        process = await create_subprocess_exec(
            *cmd, stdin=PIPE, stdout=PIPE, stderr=PIPE, cwd=self._cwd
        )
        stdout, stderr = await process.communicate()

        result = {
            "return_code": process.returncode,
            "content": stdout.decode().strip(),
        }

        if stderr:
            result["error_message"] = stderr.decode().strip()

        return result
