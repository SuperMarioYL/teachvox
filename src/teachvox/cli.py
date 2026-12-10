"""The ``teachvox`` command line.

v0.1.0 ships one milestone (m1: the style pack). ``records``, ``compose``,
``check`` and ``export`` are registered on purpose so ``--help`` tells the whole
story, but they refuse to run and exit non-zero — nothing here pretends to
work.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from . import __version__
from .stylepack import (
    STYLEPACK_NAME,
    Corpus,
    NotEnoughSamples,
    build_stylepack,
    format_pack,
    load_corpus,
    load_stylepack,
    read_banned_terms,
    write_stylepack,
)

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    rich_markup_mode=None,
    help=(
        "TeachVox：学你旧评语、每句都指回学生的期末评语工具。\n\n"
        "v0.1.0 只交付 m1（teachvox style init / show）；"
        "records / compose / check / export 属于 m2–m4，会明确报未实现。"
    ),
)
style_app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    rich_markup_mode=None,
    help="从你过去写的评语抽取写作风格。",
)
app.add_typer(style_app, name="style")

#: Milestone that owns each registered-but-unimplemented subcommand.
_STUB_MILESTONES = {
    "records": "m2_ingest_student_records",
    "compose": "m3_compose_bound_comments",
    "check": "m3_compose_bound_comments",
    "export": "m4_export_and_record_demo",
}

# Stubs must accept (and ignore) the arguments the real command will take, so
# `teachvox compose three2.csv --style style/` reaches the honest message
# instead of a confusing "no such option" from click.
_STUB_CONTEXT = {"ignore_unknown_options": True, "allow_extra_args": True}


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"teachvox {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        "-V",
        callback=_version_callback,
        is_eager=True,
        help="打印版本号并退出。",
    ),
) -> None:
    """Entry point; keeps ``--version`` available on every subcommand."""


@style_app.command("init")
def style_init(
    source: Path = typer.Option(
        ...,
        "--from",
        "-f",
        exists=True,
        readable=True,
        resolve_path=True,
        help="过去的评语：一个 .md/.txt/.docx 文件，或装着这些文件的目录。",
    ),
    out: Path = typer.Option(
        Path("style"),
        "--out",
        "-o",
        help="输出目录，写 stylepack.yaml 与 stylecard.md。",
    ),
    banned: Optional[Path] = typer.Option(
        None,
        "--banned",
        exists=True,
        dir_okay=False,
        readable=True,
        help="学校禁语清单，一行一条，# 开头为注释。不提供则禁语为空。",
    ),
) -> None:
    """读 10–20 条历史评语，产出 style/stylepack.yaml 与可手改的 style/stylecard.md。"""

    banned_terms = read_banned_terms(banned) if banned is not None else []
    corpus = load_corpus(source)
    for note in corpus.notes:
        typer.echo(f"注意：{note}", err=True)

    if not corpus.samples:
        _fail(
            f"在 {source} 里没抽到任何一条可用评语。\n"
            "请确认文件是 .md / .txt / .docx，每条评语是一段完整的话（以。！？结尾）。"
        )

    try:
        pack = build_stylepack(corpus, banned_terms)
    except NotEnoughSamples as exc:
        _fail(str(exc))
        typer.echo(f"  · 读取文件：{', '.join(corpus.sources) or '（无）'}", err=True)
        _echo_skips(corpus)
        typer.echo("  · 没有写出任何文件，避免留下一份空 pack。", err=True)

    _echo_skips(corpus)

    yaml_path, card_path = write_stylepack(pack, out)
    typer.echo(f"已写入 {yaml_path}")
    typer.echo(f"已写入 {card_path}")
    typer.echo("")
    typer.echo(format_pack(pack))
    typer.echo("")
    typer.echo(f"下一步：读一遍 {card_path}，把不像你的行删掉；`teachvox style show` 可随时回看。")


@style_app.command("show")
def style_show(
    style_dir: Path = typer.Option(
        Path("style"),
        "--style",
        "-s",
        help="包含 stylepack.yaml 的目录。",
    ),
) -> None:
    """打印已有 style pack 的抽取结果。"""

    path = style_dir / STYLEPACK_NAME
    if not path.is_file():
        _fail(
            f"找不到 {path}。\n"
            f"先运行：teachvox style init --from <评语目录或文件> --out {style_dir}"
        )

    try:
        pack = load_stylepack(path)
    except Exception as exc:  # noqa: BLE001 - any unreadable pack is a CLI error
        _fail(f"读不懂 {path}：{exc}")

    typer.echo(format_pack(pack))


@app.command("records", context_settings=_STUB_CONTEXT)
def records_command() -> None:
    """【未实现 · m2】读取学生表现表（CSV/XLSX），输出 records.jsonl。"""

    _not_implemented("records")


@app.command("compose", context_settings=_STUB_CONTEXT)
def compose_command() -> None:
    """【未实现 · m3】按 style pack 与每个学生的表现行生成评语。"""

    _not_implemented("compose")


@app.command("check", context_settings=_STUB_CONTEXT)
def check_command() -> None:
    """【未实现 · m3】列出没有 evidence 的句子。"""

    _not_implemented("check")


@app.command("export", context_settings=_STUB_CONTEXT)
def export_command() -> None:
    """【未实现 · m4】导出 xlsx 单列与 docx 逐生块。"""

    _not_implemented("export")


def _not_implemented(name: str) -> None:
    milestone = _STUB_MILESTONES[name]
    typer.echo(
        f"未实现：teachvox {name} 属于 {milestone}，"
        "v0.1.0 只交付 m1（teachvox style init / teachvox style show）。",
        err=True,
    )
    typer.echo(f"Not implemented in v0.1.0 ({milestone}).", err=True)
    typer.echo("命令以非零码退出，不会产出任何文件。", err=True)
    raise typer.Exit(2)


def _fail(message: str) -> None:
    typer.echo(f"错误：{message}", err=True)
    raise typer.Exit(1)


def _echo_skips(corpus: Corpus) -> None:
    skips = corpus.skips
    if not skips.total:
        return
    typer.echo(
        "跳过："
        f"过短片段 {skips.short} 段、"
        f"没有句末标点 {skips.no_sentence_end} 段、"
        f"重复 {skips.duplicate} 段。",
        err=True,
    )


if __name__ == "__main__":  # pragma: no cover
    app()
