"""Data types shared by the style pack, student records and comments.

The shapes mirror the product plan (§2) so later milestones reuse the same
vocabulary instead of inventing parallel ones:

* ``StylePack`` — what a teacher's past comments sound like.
* ``StudentRecord`` / ``RecordRow`` — one row per observed behaviour, addressed
  by a stable ``row_id`` such as ``r12``.
* ``Comment`` / ``Sentence`` — a four-slot comment whose every sentence carries
  the rows it was written from.

Only ``StylePack`` is produced in v0.1.0; the rest exist so ``cite.py`` can
enforce the evidence invariant today and so m2–m4 have one place to build on.
"""

from __future__ import annotations

from dataclasses import dataclass, field

#: The four slots of a term-end comment, in the order teachers read them.
SLOTS = ("操行", "学习", "性格", "建议")


@dataclass(frozen=True, slots=True)
class Term:
    """A phrase lifted from past comments and how many samples it appears in.

    ``count`` is a document frequency: the number of comments that contain the
    phrase, not the raw number of occurrences. That is the number a teacher can
    compare against "40 comments to write".
    """

    text: str
    count: int
    kind: str = ""

    def as_dict(self) -> dict[str, object]:
        data: dict[str, object] = {"text": self.text, "count": self.count}
        if self.kind:
            data["kind"] = self.kind
        return data


@dataclass(frozen=True, slots=True)
class StyleFeatures:
    """The editable part of a style pack."""

    person: str
    openers: list[Term]
    closers: list[Term]
    connectors: list[Term]
    avg_sentence_len: float
    banned_terms: list[str]
    signature_phrases: list[Term]
    cliches: list[Term]

    def as_dict(self) -> dict[str, object]:
        return {
            "person": self.person,
            "openers": [t.as_dict() for t in self.openers],
            "closers": [t.as_dict() for t in self.closers],
            "connectors": [t.as_dict() for t in self.connectors],
            "avg_sentence_len": self.avg_sentence_len,
            "banned_terms": list(self.banned_terms),
            "signature_phrases": [t.as_dict() for t in self.signature_phrases],
            "cliches": [t.as_dict() for t in self.cliches],
        }


@dataclass(frozen=True, slots=True)
class StylePack:
    """A writing-style profile extracted from a teacher's own comments."""

    id: str
    source_count: int
    sources: list[str]
    features: StyleFeatures
    created_at: str
    #: Relative name of the human-editable card that ships next to the YAML.
    stylecard_path: str = "stylecard.md"

    def as_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "source_count": self.source_count,
            "sources": list(self.sources),
            "created_at": self.created_at,
            "stylecard_path": self.stylecard_path,
            "features": self.features.as_dict(),
        }


@dataclass(frozen=True, slots=True)
class RecordRow:
    """One observed behaviour, addressed by a stable id inside one student."""

    row_id: str
    text: str
    dimension: str
    source_file: str = ""
    source_line: int = 0
    date: str = ""


@dataclass(frozen=True, slots=True)
class StudentRecord:
    """A student plus every row a comment may cite for them."""

    student_id: str
    name: str
    class_name: str = ""
    rows: list[RecordRow] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class Sentence:
    """One sentence of a comment and the rows it was written from."""

    slot: str
    text: str
    evidence: list[str] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class Comment:
    """All sentences for one student."""

    student_id: str
    comments: list[Sentence] = field(default_factory=list)
