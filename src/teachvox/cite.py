"""The single gate between a draft sentence and the exported comment book.

The invariant from the plan (§2) lives here and nowhere else:

* a sentence with no evidence is ``unbound``;
* every ``row_id`` in ``evidence`` must exist in that student's rows;
* a student that still has any unbound sentence is refused at export time.

m3 (``compose``) and m4 (``export``) both call this module instead of
re-implementing the check, so there is exactly one answer to "may this
sentence ship".
"""

from __future__ import annotations

from .models import Comment, Sentence, StudentRecord


class CommentNotExportable(Exception):
    """Raised when a comment must not reach the export step."""

    def __init__(self, student_id: str, reasons: list[str]) -> None:
        self.student_id = student_id
        self.reasons = reasons
        detail = "；".join(reasons) if reasons else "未知原因"
        super().__init__(f"学生 {student_id} 的评语不能导出：{detail}")


def unbound(comment: Comment) -> list[Sentence]:
    """Sentences with no evidence row at all."""

    return [sentence for sentence in comment.comments if not sentence.evidence]


def dangling(record: StudentRecord, comment: Comment) -> list[tuple[Sentence, list[str]]]:
    """Sentences citing a row id that does not belong to this student."""

    known = {row.row_id for row in record.rows}
    problems: list[tuple[Sentence, list[str]]] = []
    for sentence in comment.comments:
        missing = [row_id for row_id in sentence.evidence if row_id not in known]
        if missing:
            problems.append((sentence, missing))
    return problems


def violations(record: StudentRecord, comment: Comment) -> list[str]:
    """Human-readable reasons the comment cannot be exported; empty means it may."""

    reasons: list[str] = []
    for sentence in unbound(comment):
        reasons.append(f"[{sentence.slot}] 没有 evidence：{sentence.text}")
    for sentence, missing in dangling(record, comment):
        reasons.append(
            f"[{sentence.slot}] evidence 指向不存在的行 {', '.join(missing)}：{sentence.text}"
        )
    return reasons


def require_bound(record: StudentRecord, comment: Comment) -> None:
    """Raise :class:`CommentNotExportable` unless every sentence is grounded."""

    reasons = violations(record, comment)
    if reasons:
        raise CommentNotExportable(comment.student_id, reasons)
