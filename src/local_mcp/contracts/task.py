from pydantic import BaseModel


class Task(BaseModel):
    project: str
    git_worktree: str
    task_spec: str
