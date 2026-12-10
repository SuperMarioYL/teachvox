"""Student records — m2_ingest_student_records, not implemented in v0.1.0.

m2 will read a filled CSV/XLSX into ``records.jsonl``, one row per behaviour
with a stable ``row_id`` such as ``r12``, and report bad rows one by one
(missing name, missing text, duplicate id) instead of padding them silently.

What exists here today is the column contract only, because the synthetic
fixture and the future reader must agree on exactly one header.
"""

from __future__ import annotations

from pathlib import Path
from typing import NoReturn

#: The header ``records template`` will print in m2. Fixtures use it too.
RECORD_COLUMNS = ("student_id", "name", "class", "date", "dimension", "text")

#: Allowed values for the ``dimension`` column.
DIMENSIONS = ("表现", "作业", "活动")


def load_records(path: Path) -> NoReturn:
    """Read a records file. Blocked until m2."""

    raise NotImplementedError(
        "students.load_records 属于 m2_ingest_student_records，v0.1.0 未实现。"
    )
