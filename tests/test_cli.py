"""CLI smoke tests: m1 works, everything else refuses loudly."""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from teachvox import __version__
from teachvox.cli import app

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
COMMENTS = (
    "你是一个爱笑的孩子，每次走进教室都会主动和老师打招呼。老师希望你继续保持。",
    "你是一个细心的孩子，值日时总把讲台收拾干净。但是写作业时字迹有些潦草。",
    "你是一个热心肠的孩子，同学忘带文具时总是第一个递过去。老师相信你能做得更好。",
    "你是一个安静的孩子，读书时特别专注。如果课堂上能多举手，进步会更快。",
    "你是一个爱运动的孩子，跳绳成绩很好。虽然起跑慢半拍，但是坚持跑完了。",
)

runner = CliRunner()


def _text(result) -> str:
    """stdout + stderr, across click versions that do or do not split them."""

    parts = [result.output]
    try:
        parts.append(result.stderr)
    except (ValueError, AttributeError):
        pass
    return "".join(parts)


def test_help_lists_every_command() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    for command in ("records", "compose", "check", "export", "style"):
        assert command in result.output
    assert "m1" in result.output


def test_version() -> None:
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert __version__ in result.output


def test_style_init_on_the_fixtures(tmp_path: Path) -> None:
    style_dir = tmp_path / "style"
    result = runner.invoke(
        app, ["style", "init", "--from", str(FIXTURES), "--out", str(style_dir)]
    )

    assert result.exit_code == 0, _text(result)
    assert (style_dir / "stylepack.yaml").is_file()
    card = (style_dir / "stylecard.md").read_text(encoding="utf-8")
    assert "## 开头语" in card
    assert "18 条" in card
    assert "第二人称" in result.output


def test_style_show_reads_the_pack_back(tmp_path: Path) -> None:
    style_dir = tmp_path / "style"
    runner.invoke(app, ["style", "init", "--from", str(FIXTURES), "--out", str(style_dir)])

    result = runner.invoke(app, ["style", "show", "--style", str(style_dir)])

    assert result.exit_code == 0, _text(result)
    assert "你是一个" in result.output
    assert "第二人称" in result.output


def test_style_show_without_a_pack_fails_clearly(tmp_path: Path) -> None:
    result = runner.invoke(app, ["style", "show", "--style", str(tmp_path / "missing")])

    assert result.exit_code == 1
    assert "找不到" in _text(result)
    assert "style init" in _text(result)


def test_style_init_accepts_a_banned_terms_file(tmp_path: Path) -> None:
    banned = tmp_path / "banned.txt"
    banned.write_text("# 学校禁语\n无可救药\n", encoding="utf-8")
    style_dir = tmp_path / "style"

    result = runner.invoke(
        app,
        ["style", "init", "--from", str(FIXTURES), "--out", str(style_dir), "--banned", str(banned)],
    )

    assert result.exit_code == 0, _text(result)
    card = (style_dir / "stylecard.md").read_text(encoding="utf-8")
    assert "无可救药" in card
    assert "无可救药" in result.output


def test_style_init_refuses_a_thin_corpus(tmp_path: Path) -> None:
    corpus = tmp_path / "comments"
    corpus.mkdir()
    (corpus / "few.md").write_text("\n\n".join(COMMENTS[:3]) + "\n", encoding="utf-8")
    style_dir = tmp_path / "style"

    result = runner.invoke(app, ["style", "init", "--from", str(corpus), "--out", str(style_dir)])

    assert result.exit_code == 1
    text = _text(result)
    assert "至少需要 5 条" in text
    assert not (style_dir / "stylepack.yaml").exists(), "a refused run must not leave a pack"


def test_style_init_refuses_an_empty_directory(tmp_path: Path) -> None:
    corpus = tmp_path / "empty"
    corpus.mkdir()

    result = runner.invoke(app, ["style", "init", "--from", str(corpus), "--out", str(tmp_path / "style")])

    assert result.exit_code == 1
    assert "没抽到任何一条可用评语" in _text(result)


@pytest.mark.parametrize(
    ("command", "milestone"),
    [
        ("records", "m2_ingest_student_records"),
        ("compose", "m3_compose_bound_comments"),
        ("check", "m3_compose_bound_comments"),
        ("export", "m4_export_and_record_demo"),
    ],
)
def test_stub_commands_help_and_refuse(command: str, milestone: str) -> None:
    help_result = runner.invoke(app, [command, "--help"])
    assert help_result.exit_code == 0
    assert "未实现" in help_result.output

    # Extra arguments must still reach the honest message, not a click error.
    run_result = runner.invoke(app, [command, "some-input.csv", "--out", "out/"])
    assert run_result.exit_code != 0
    assert "未实现" in _text(run_result)
    assert milestone in _text(run_result)


def test_unimplemented_commands_write_nothing(tmp_path: Path) -> None:
    result = runner.invoke(
        app, ["export", str(FIXTURES / "student_records.csv"), "--out", str(tmp_path / "out")]
    )

    assert result.exit_code != 0
    assert not (tmp_path / "out").exists()
