"""The evidence gate: no evidence, no export."""

from __future__ import annotations

import pytest

from teachvox.cite import (
    CommentNotExportable,
    dangling,
    require_bound,
    unbound,
    violations,
)
from teachvox.models import Comment, RecordRow, Sentence, StudentRecord


@pytest.fixture()
def record() -> StudentRecord:
    return StudentRecord(
        student_id="s01",
        name="陈雨桐",
        class_name="三(2)班",
        rows=[
            RecordRow(row_id="r1", text="午休时整理图书角。", dimension="表现"),
            RecordRow(row_id="r2", text="作文里写了三个比喻。", dimension="作业"),
        ],
    )


def _comment(*sentences: Sentence) -> Comment:
    return Comment(student_id="s01", comments=list(sentences))


def test_sentence_without_evidence_is_unbound(record: StudentRecord) -> None:
    comment = _comment(
        Sentence(slot="操行", text="你是班里的热心肠。"),
        Sentence(slot="学习", text="作文里写了三个比喻。", evidence=["r2"]),
    )

    assert [s.slot for s in unbound(comment)] == ["操行"]
    assert len(violations(record, comment)) == 1
    assert "没有 evidence" in violations(record, comment)[0]


def test_evidence_must_point_at_this_students_rows(record: StudentRecord) -> None:
    comment = _comment(Sentence(slot="学习", text="数学进步明显。", evidence=["r9"]))

    problems = dangling(record, comment)

    assert problems and problems[0][1] == ["r9"]
    assert "r9" in violations(record, comment)[0]


def test_fully_bound_comment_passes_the_gate(record: StudentRecord) -> None:
    comment = _comment(
        Sentence(slot="操行", text="午休时你整理图书角。", evidence=["r1"]),
        Sentence(slot="学习", text="作文里你写了三个比喻。", evidence=["r2"]),
    )

    assert violations(record, comment) == []
    require_bound(record, comment)  # must not raise


def test_export_is_refused_with_reasons(record: StudentRecord) -> None:
    comment = _comment(Sentence(slot="建议", text="希望你继续努力。"))

    with pytest.raises(CommentNotExportable) as excinfo:
        require_bound(record, comment)

    assert excinfo.value.student_id == "s01"
    assert "没有 evidence" in str(excinfo.value)
    assert "希望你继续努力" in excinfo.value.reasons[0]
