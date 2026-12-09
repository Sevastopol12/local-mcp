import contextlib
import os
import tempfile
from pathlib import Path

from local_mcp.errors import StorageError


def write_text_atomic(path: Path, content: str) -> None:
    try:
        temporary = ""
        file_descriptor, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        try:
            stream = os.fdopen(file_descriptor, "w", encoding="utf-8", newline="")
        except BaseException:
            os.close(file_descriptor)
            raise
        with stream:
            stream.write(content)
        os.replace(temporary, path)
    except (OSError, UnicodeError) as exc:
        raise StorageError(
            "Could not write stored file",
            details={"operation": "write", "path": str(path)},
        ) from exc
    finally:
        if temporary:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(temporary)
