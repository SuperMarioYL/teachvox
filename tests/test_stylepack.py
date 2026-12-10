"""m1: what the style pack extracts, and what it refuses to extract."""

from __future__ import annotations

from pathlib import Path

import pytest
from docx import Document

from teachvox.models import StylePack
from teachvox.stylepack import (
    MIN_SAMPLES,
    NotEnoughSamples,
    build_stylepack,
    cliche_threshold,
    load_corpus,
    load_stylepack,
    read_banned_terms,
    render_stylecard,
    write_stylepack,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"

COMMENTS = (
    "你是一个爱笑的孩子，每次走进教室都会主动和老师打招呼。老师希望你继续保持。",
    "你是一个细心的孩子，值日时总把讲台收拾干净。但是写作业时字迹有些潦草。",
    "你是一个热心肠的孩子，同学忘带文具时总是第一个递过去。老师相信你能做得更好。",
    "你是一个安静的孩子，读书时特别专注。如果课堂上能多举手，进步会更快。",
    "你是一个爱运动的孩子，跳绳成绩很好。虽然起跑慢半拍，但是坚持跑完了。",
    "你是一个会关心人的孩子，同桌生病那天帮他记了作业。希望你继续加油。",
)


def _write_comments(directory: Path, comments=COMMENTS, name: str = "comments.md") -> Path:
    path = directory / name
    path.write_text("\n\n".join(comments) + "\n", encoding="utf-8")
    return path


def _build(tmp_path: Path, comments=COMMENTS) -> StylePack:
    corpus = load_corpus(_write_comments(tmp_path, comments))
    return build_stylepack(corpus)


def test_extracts_openers_connectors_and_sentence_length(tmp_path: Path) -> None:
    pack = _build(tmp_path)

    assert pack.source_count == len(COMMENTS)
    assert pack.features.person == "第二人称"
    assert pack.features.avg_sentence_len > 0
    # Every comment opens the same way, so it must be the top opener.
    assert pack.features.openers[0].text == "你是一个"
    assert pack.features.openers[0].count == len(COMMENTS)
    assert {term.text for term in pack.features.connectors} >= {"但是", "如果", "虽然"}


def test_repeated_opener_is_reported_as_a_cliche(tmp_path: Path) -> None:
    pack = _build(tmp_path)

    assert cliche_threshold(len(COMMENTS)) == 2
    kinds = {(term.kind, term.text) for term in pack.features.cliches}
    assert ("开头语", "你是一个") in kinds


def test_docx_table_cells_are_read(tmp_path: Path) -> None:
    """Real teacher files keep comments in tables; paragraphs alone would miss them."""

    document = Document()
    document.add_heading("期末评语登记表", level=1)
    document.add_paragraph("你是一个安静的孩子，晨读时总是第一个打开书本。")
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "姓名"
    table.cell(0, 1).text = "评语"
    table.cell(1, 0).text = "张三"
    table.cell(1, 1).text = "你在数学课上更专注了，作业也按时交，这是老师写在表格里的一句话。"
    path = tmp_path / "records.docx"
    document.save(str(path))

    corpus = load_corpus(path)
    texts = corpus.texts

    assert any("写在表格里" in text for text in texts), "table cell text was not captured"
    assert any("晨读时总是第一个打开书本" in text for text in texts), "paragraph text was lost"
    # The heading is a label, not a comment.
    assert not any("期末评语登记表" in text for text in texts)


def test_docx_with_only_a_table_still_produces_samples(tmp_path: Path) -> None:
    """schema smoke from the plan: body has almost no paragraphs."""

    document = Document()
    document.add_heading("三(2)班", level=1)
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "李四"
    table.cell(0, 1).text = "你是一个爱读书的孩子，午休时总捧着书，这个学期读完了六本。"
    path = tmp_path / "table.docx"
    document.save(str(path))

    corpus = load_corpus(path)

    assert len(corpus.samples) == 1
    assert "读完了六本" in corpus.samples[0].text


def test_fewer_than_five_samples_is_an_error(tmp_path: Path) -> None:
    corpus = load_corpus(_write_comments(tmp_path, COMMENTS[: MIN_SAMPLES - 1]))

    with pytest.raises(NotEnoughSamples) as excinfo:
        build_stylepack(corpus)

    assert excinfo.value.found == MIN_SAMPLES - 1
    assert excinfo.value.minimum == MIN_SAMPLES
    assert f"至少需要 {MIN_SAMPLES} 条" in str(excinfo.value)


def test_short_and_unpunctuated_fragments_are_counted_not_padded(tmp_path: Path) -> None:
    path = tmp_path / "messy.md"
    path.write_text(
        "\n\n".join(
            [
                *COMMENTS[:MIN_SAMPLES],
                "张三",  # a name cell
                "这个学期你的数学进步很明显",  # no sentence-ending mark
                COMMENTS[0],  # exact duplicate
            ]
        ),
        encoding="utf-8",
    )

    corpus = load_corpus(path)

    assert len(corpus.samples) == MIN_SAMPLES
    assert corpus.skips.short == 1
    assert corpus.skips.no_sentence_end == 1
    assert corpus.skips.duplicate == 1


def test_pack_roundtrips_through_yaml(tmp_path: Path) -> None:
    pack = _build(tmp_path)
    out = tmp_path / "style"

    yaml_path, card_path = write_stylepack(pack, out)
    loaded = load_stylepack(yaml_path)

    assert loaded.id == pack.id
    assert loaded.source_count == pack.source_count
    assert loaded.features.person == pack.features.person
    assert loaded.features.openers[0].text == pack.features.openers[0].text
    assert card_path.is_file()


def test_pack_id_is_stable_for_the_same_corpus(tmp_path: Path) -> None:
    first = _build(tmp_path)
    second = _build(tmp_path)

    assert first.id == second.id


def test_banned_terms_are_read_and_carried_into_the_pack(tmp_path: Path) -> None:
    banned_file = tmp_path / "banned.txt"
    banned_file.write_text("# 学校禁语\n笨\n无可救药\n", encoding="utf-8")

    terms = read_banned_terms(banned_file)
    assert terms == ["笨", "无可救药"]

    corpus = load_corpus(_write_comments(tmp_path))
    pack = build_stylepack(corpus, terms)

    assert pack.features.banned_terms == ["笨", "无可救药"]
    assert "无可救药" in render_stylecard(pack)


def test_stylecard_has_every_section_the_teacher_must_edit(tmp_path: Path) -> None:
    card = render_stylecard(_build(tmp_path))

    for section in ("## 开头语", "## 连接词", "## 句长", "## 收尾语", "## 忌用套话", "## 禁语"):
        assert section in card


def test_fixture_directory_mixes_markdown_and_docx_tables() -> None:
    corpus = load_corpus(FIXTURES)

    assert len(corpus.samples) == 18
    assert corpus.sources == ["synthetic_comments.docx", "synthetic_comments.md"]
    assert any("午休时总能看到你捧着书" in text for text in corpus.texts)

    pack = build_stylepack(corpus)
    assert pack.features.person == "第二人称"
    assert pack.features.openers[0].text == "你是一个"
