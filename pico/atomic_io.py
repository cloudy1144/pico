"""原子写文件。

先写同目录下的临时文件，再 replace 到目标路径。
这样进程在写到一半时崩溃，目标文件要么是旧内容，要么是新内容，
不会留下半截 JSON，下次 resume 也就不会因为文件损坏而读不出来。
"""

import os
import tempfile
from pathlib import Path


def write_text_atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        delete=False,
        dir=str(path.parent),
        prefix=path.name + ".",
        suffix=".tmp",
    ) as handle:
        handle.write(text)
        temp_name = handle.name
    try:
        os.replace(temp_name, path)
    except OSError:
        Path(temp_name).unlink(missing_ok=True)
        raise
    return path
