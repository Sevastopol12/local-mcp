# local-mcp

A local MCP server exposing task, report, context, git, and agent tools over stdio.

## Install

```bash
uv sync
```

## Configuration

Create a `.env` file in the repository root with these keys. `WORKSPACE_DIR` is required. Relative paths for the other workspace keys are resolved against it.

| Key | Value |
| --- | --- |
| `WORKSPACE_DIR` | Workspace root. Unset or empty fails startup with `ConfigurationError`; an unusable or unwritable path also fails startup. |
| `CONTEXT_DIR` | Context document directory. Relative paths are resolved against `WORKSPACE_DIR` and the directory is created at startup. Unset, empty, or unusable fails startup with `ConfigurationError`. |
| `TASKS_DIR` | Task document directory. Relative paths are resolved against `WORKSPACE_DIR` and the directory is created at startup. Unset, empty, or unusable fails startup with `ConfigurationError`. |
| `REPORTS_DIR` | Report document directory. Relative paths are resolved against `WORKSPACE_DIR` and the directory is created at startup. Unset, empty, or unusable fails startup with `ConfigurationError`. |
| `AGENTS_INFO` | Markdown file that receives the registered agents overview. Relative paths are resolved against `WORKSPACE_DIR`; its parent directory is created at startup. Unset, empty, or an unwritable target fails startup with `ConfigurationError`. |
| `EXCLUDE_PATTERNS` | JSON list of git diff pathspec exclusions, for example `[]` or `["*.md", "*.lock"]`. Unset, empty, invalid JSON, or any value that is not a JSON list of strings fails startup with `ConfigurationError`. |
| `OPENCODE_CLI` | JSON list with the command used to invoke the OpenCode CLI, for example `["opencode"]`. |
| `OPENCODE_CMD` | JSON list with the command used to wrap the CLI in a sandbox, for example `["sbx", "exec"]`. |
| `OPENCODE_SBX` | JSON list with the arguments selecting the sandbox, for example `["initial-workflow"]`. |

The three `OPENCODE_*` keys configure the OpenCode agent. A non-empty value that does not start with `[` is used as a single-item list. If any key is unset or empty, or a value starting with `[` is not a valid JSON list of strings, startup logs a warning and skips that agent; the server still starts. Agent keys use the `<NAME>_CLI`, `<NAME>_CMD`, and `<NAME>_SBX` form, where `<NAME>` is the agent name uppercased.

## Run

```bash
uv run local-mcp
```

The server starts with the stdio transport.
