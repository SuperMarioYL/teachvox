"""Turn a teacher's own past comments into an editable style pack.

This is milestone m1. It deliberately stops at features a teacher can read and
argue with — opening phrases, connectors, sentence length, repeated phrases,
cliché candidates and banned terms. Nothing is fine-tuned and no model is
called: the plan asks for a style *card*, not a model artefact.

Known behaviour worth remembering when reading the numbers:

* ``.docx`` text lives in paragraphs *and* table cells. Real teacher files keep
  comments inside a 登记表, so both are read. Heading paragraphs are labels, not
  comments, and are skipped.
* A fragment without a sentence-ending mark (a name, a date, a table header) is
  counted as skipped, never silently padded into the corpus.
* ``count`` on every term is a document frequency, i.e. "in how many comments".
"""

from __future__ import annotations

import hashlib
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Sequence

import yaml

from .models import StyleFeatures, StylePack, Term

#: Below this many usable comments the pack would be a guess, so we refuse.
MIN_SAMPLES = 5
#: Shorter fragments are names, dates or table labels, not comments.
MIN_SAMPLE_CHARS = 12

STYLEPACK_NAME = "stylepack.yaml"
STYLECARD_NAME = "stylecard.md"

SUPPORTED_SUFFIXES = (".md", ".txt", ".docx")

#: Connectors common in Chinese report-card prose. Kept short on purpose:
#: this is a lookup for "which linking words does this teacher actually use",
#: not a general-purpose grammar.
CONNECTORS = (
    "但是",
    "不过",
    "可是",
    "然而",
    "同时",
    "而且",
    "并且",
    "另外",
    "因此",
    "所以",
    "于是",
    "如果",
    "虽然",
    "尽管",
    "不仅",
    "而是",
    "只要",
    "哪怕",
)

_OPENER_CHARS = 4
_CLOSER_CHARS = 20
_OPENER_LIMIT = 5
_CLOSER_LIMIT = 5
_CONNECTOR_LIMIT = 8
_SIGNATURE_LIMIT = 5
_CLICHE_LIMIT = 5

#: Length window for "your own habit" phrases and for cliché candidates.
_SIGNATURE_MIN_CHARS, _SIGNATURE_MAX_CHARS = 3, 10
_CLICHE_MIN_CHARS, _CLICHE_MAX_CHARS = 4, 16

_SENTENCE_SPLIT = re.compile(r"[。！？!?；;…\n]+")
_CLAUSE_SPLIT = re.compile(r"[，,、：:。！？!?；;…\n]+")
_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+.*$", re.MULTILINE)
_HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_LIST_MARKER = re.compile(r"^\s*(?:[-*+•]|\d{1,2}[.、)])\s+")
#: "王小明：" / "张老师:" at the very start of a cell is a label, not prose.
#: Restricted to 2–3 characters so a real opener such as "这个学期：" survives.
_LABEL_PREFIX = re.compile(r"^[“\"「『]?\s*[\u4e00-\u9fa5]{2,3}\s*[：:]\s*")
_SENTENCE_END = "。！？!?…"


class NotEnoughSamples(Exception):
    """Raised when the corpus cannot support a style pack."""

    def __init__(self, found: int, minimum: int = MIN_SAMPLES) -> None:
        self.found = found
        self.minimum = minimum
        super().__init__(
            f"只抽取到 {found} 条可用的历史评语，至少需要 {minimum} 条。"
            f"请补充 10–20 条你过去写的评语（.md / .txt / .docx）后重试。"
        )


@dataclass(frozen=True, slots=True)
class Sample:
    """One past comment, cleaned and ready to analyse."""

    text: str
    source: str


@dataclass(slots=True)
class Skips:
    """What was dropped while reading, so it is never mistaken for empty input."""

    short: int = 0
    no_sentence_end: int = 0
    duplicate: int = 0

    @property
    def total(self) -> int:
        return self.short + self.no_sentence_end + self.duplicate


@dataclass(slots=True)
class Corpus:
    """Usable comments plus an honest account of what was skipped."""

    samples: list[Sample] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    skips: Skips = field(default_factory=Skips)
    notes: list[str] = field(default_factory=list)

    @property
    def texts(self) -> list[str]:
        return [s.text for s in self.samples]


# --------------------------------------------------------------------------- #
# Reading
# --------------------------------------------------------------------------- #


def collect_inputs(source: Path) -> tuple[list[Path], list[str]]:
    """Resolve a file or directory argument into comment files plus notes."""

    if source.is_file():
        if source.suffix.lower() not in SUPPORTED_SUFFIXES:
            return [], [f"不支持的文件类型：{source.name}（只读 .md / .txt / .docx）"]
        return [source], []

    files: list[Path] = []
    notes: list[str] = []
    ignored: list[str] = []
    for path in sorted(source.rglob("*")):
        if not path.is_file():
            continue
        # Hidden directories such as .git or .venv are never a teacher's corpus.
        if any(part.startswith(".") for part in path.relative_to(source).parts):
            continue
        if path.suffix.lower() in SUPPORTED_SUFFIXES:
            files.append(path)
        else:
            ignored.append(path.name)
    if ignored:
        names = "、".join(sorted(ignored)[:5])
        more = f" 等 {len(ignored)} 个" if len(ignored) > 5 else ""
        notes.append(f"跳过不支持的文件：{names}{more}")
    return files, notes


def load_corpus(source: Path) -> Corpus:
    """Read every comment under ``source`` and report what could not be used."""

    files, notes = collect_inputs(source)
    corpus = Corpus(notes=notes)
    if not files:
        corpus.notes.append(f"在 {source} 里没有找到 .md / .txt / .docx 文件。")
        return corpus

    seen: set[str] = set()
    for path in files:
        label = _label_for(path, source)
        try:
            blocks = _read_blocks(path)
        except Exception as exc:  # noqa: BLE001 - surfaced to the user as a note
            corpus.notes.append(f"无法读取 {label}：{exc}")
            continue
        before = len(corpus.samples)
        for block in blocks:
            text = _clean_block(block)
            if not text:
                continue
            if len(text) < MIN_SAMPLE_CHARS:
                corpus.skips.short += 1
                continue
            if not any(mark in text for mark in _SENTENCE_END):
                corpus.skips.no_sentence_end += 1
                continue
            if text in seen:
                corpus.skips.duplicate += 1
                continue
            seen.add(text)
            corpus.samples.append(Sample(text=text, source=label))
        if len(corpus.samples) == before:
            corpus.notes.append(f"{label} 里没有抽到可用评语（{len(blocks)} 段被跳过）。")
        else:
            corpus.sources.append(label)

    return corpus


def _label_for(path: Path, source: Path) -> str:
    if source.is_dir():
        try:
            return path.relative_to(source).as_posix()
        except ValueError:
            return path.name
    return path.name


def _read_blocks(path: Path) -> list[str]:
    if path.suffix.lower() == ".docx":
        return _docx_blocks(path)
    return _split_blocks(_read_text(path))


def _read_text(path: Path) -> str:
    raw = path.read_bytes()
    for encoding in ("utf-8-sig", "gb18030"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def _docx_blocks(path: Path) -> list[str]:
    from docx import Document

    document = Document(str(path))
    blocks: list[str] = []
    for paragraph in document.paragraphs:
        # A Heading/Title paragraph names the table or the class; it is never a
        # comment, and reading it as one would poison the opener statistics.
        if paragraph.style is not None and paragraph.style.name.startswith(("Heading", "Title")):
            continue
        if paragraph.text.strip():
            blocks.append(paragraph.text)
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    blocks.append(cell.text)
    return blocks


def _split_blocks(text: str) -> list[str]:
    """Split a document into candidate comments.

    Markdown headings act as separators. Blank lines separate comments; if a
    block turns out to be several complete comments on consecutive lines (a
    common way teachers keep a list), each line stands alone.
    """

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _HTML_COMMENT.sub("\n\n", text)
    text = _HEADING.sub("\n\n", text)
    blocks: list[str] = []
    for chunk in re.split(r"\n\s*\n", text):
        lines = [line.strip() for line in chunk.splitlines() if line.strip()]
        if not lines:
            continue
        if len(lines) > 1 and all(_looks_complete(line) for line in lines):
            blocks.extend(lines)
        else:
            # Wrapped prose: rejoin without spaces, Chinese comments do not
            # separate lines with a space and adding one would break clauses.
            blocks.append("".join(lines))
    return blocks


def _looks_complete(line: str) -> bool:
    return len(line) >= MIN_SAMPLE_CHARS and line[-1] in _SENTENCE_END


def _clean_block(block: str) -> str:
    text = block.strip().strip("“”\"'「」")
    text = _LIST_MARKER.sub("", text, count=1)
    text = _LABEL_PREFIX.sub("", text, count=1)
    return text.strip()


def read_banned_terms(path: Path) -> list[str]:
    """Read a one-term-per-line banned list; ``#`` and ``//`` start a comment."""

    terms: list[str] = []
    for line in _read_text(path).splitlines():
        term = line.strip()
        if not term or term.startswith(("#", "//")):
            continue
        if term not in terms:
            terms.append(term)
    return terms


# --------------------------------------------------------------------------- #
# Analysis
# --------------------------------------------------------------------------- #


def cliche_threshold(sample_count: int) -> int:
    """Document frequency at which a phrase counts as a template.

    One definition, used both when extracting and when explaining the rule on
    the card, so the card can never disagree with the data.
    """

    return max(2, math.ceil(0.3 * sample_count))


def build_stylepack(corpus: Corpus, banned_terms: Sequence[str] = ()) -> StylePack:
    """Extract a :class:`StylePack` from ``corpus``.

    Raises :class:`NotEnoughSamples` instead of returning a thin pack.
    """

    if len(corpus.samples) < MIN_SAMPLES:
        raise NotEnoughSamples(len(corpus.samples))

    texts = corpus.texts
    features = _extract_features(texts, list(banned_terms))
    digest = hashlib.sha256("\n".join(sorted(texts)).encode("utf-8")).hexdigest()[:8]
    return StylePack(
        id=f"sp_{digest}",
        source_count=len(texts),
        sources=sorted(corpus.sources),
        features=features,
        created_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    )


def _extract_features(texts: Sequence[str], banned_terms: list[str]) -> StyleFeatures:
    sample_count = len(texts)

    openers = _document_frequency([_opener(t) for t in texts], kind="开头语")
    closers = _document_frequency([_closer(t) for t in texts], kind="收尾语")
    connectors = _document_frequency(
        [connector for t in texts for connector in sorted(_connectors_in(t))], kind="连接词"
    )
    habits = _document_frequency(
        _clause_vocabulary(texts, _SIGNATURE_MIN_CHARS, _SIGNATURE_MAX_CHARS)
    )
    cliches = _cliches(openers, closers, _clause_df(texts), sample_count)

    sentences = [s for t in texts for s in _sentences(t)]
    average = round(sum(len(s) for s in sentences) / len(sentences), 1) if sentences else 0.0

    # A phrase already reported as an opener, closer or cliché is not "your
    # own habit" on top of that; keep the four sections from repeating itself.
    taken = {t.text for t in openers} | {t.text for t in closers} | {t.text for t in cliches}
    signature = [
        term for term in habits if term.text not in taken and term.count >= 2
    ][:_SIGNATURE_LIMIT]

    return StyleFeatures(
        person=_person(texts),
        openers=_select(openers, _OPENER_LIMIT),
        closers=_select(closers, _CLOSER_LIMIT),
        connectors=connectors[:_CONNECTOR_LIMIT],
        avg_sentence_len=average,
        banned_terms=banned_terms,
        signature_phrases=signature,
        cliches=cliches[:_CLICHE_LIMIT],
    )


def _sentences(text: str) -> list[str]:
    return [part.strip() for part in _SENTENCE_SPLIT.split(text) if part.strip()]


def _clauses(text: str) -> list[str]:
    return [part.strip() for part in _CLAUSE_SPLIT.split(text) if part.strip()]


def _opener(text: str) -> str:
    sentences = _sentences(text)
    if not sentences:
        return ""
    clauses = _clauses(sentences[0])
    if not clauses:
        return ""
    return clauses[0][:_OPENER_CHARS]


def _closer(text: str) -> str:
    sentences = _sentences(text)
    if not sentences:
        return ""
    clauses = _clauses(sentences[-1])
    if not clauses:
        return ""
    last = clauses[-1]
    return last[-_CLOSER_CHARS:] if len(last) > 2 else ""


def _connectors_in(text: str) -> list[str]:
    return [connector for connector in CONNECTORS if connector in text]


def _document_frequency(values: Iterable[str], *, kind: str = "") -> list[Term]:
    counter = Counter(value for value in values if value)
    ordered = sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    return [Term(text=text, count=count, kind=kind) for text, count in ordered]


def _clause_vocabulary(texts: Sequence[str], minimum: int, maximum: int) -> list[str]:
    """Every clause once per sample, within a length window."""

    values: list[str] = []
    for text in texts:
        seen = {clause for clause in _clauses(text) if minimum <= len(clause) <= maximum}
        values.extend(sorted(seen))
    return values


def _clause_df(texts: Sequence[str]) -> list[Term]:
    return _document_frequency(
        _clause_vocabulary(texts, _CLICHE_MIN_CHARS, _CLICHE_MAX_CHARS), kind="句子片段"
    )


def _cliches(
    openers: list[Term], closers: list[Term], clauses: list[Term], sample_count: int
) -> list[Term]:
    """Phrases repeated often enough that 40 comments would read as one."""

    threshold = cliche_threshold(sample_count)
    repeated = [
        term
        for term in (*openers, *closers, *clauses)
        if term.count >= threshold and term.text not in CONNECTORS
    ]
    return sorted(repeated, key=lambda term: (-term.count, term.kind, term.text))


def _select(terms: list[Term], limit: int) -> list[Term]:
    """Prefer phrases that repeat; fall back to the top few one-offs."""

    repeated = [term for term in terms if term.count >= 2]
    if repeated:
        return repeated[:limit]
    return terms[: min(3, limit)]


def _person(texts: Sequence[str]) -> str:
    second = sum(text.count("你") for text in texts)
    third = sum(text.count(word) for text in texts for word in ("他", "她", "该生", "该同学"))
    if second == 0 and third == 0:
        return "未判定"
    if second == third:
        return "混合"
    return "第二人称" if second > third else "第三人称"


# --------------------------------------------------------------------------- #
# Writing
# --------------------------------------------------------------------------- #


def write_stylepack(pack: StylePack, out_dir: Path) -> tuple[Path, Path]:
    """Write ``stylepack.yaml`` and ``stylecard.md`` into ``out_dir``."""

    out_dir.mkdir(parents=True, exist_ok=True)
    yaml_path = out_dir / STYLEPACK_NAME
    card_path = out_dir / STYLECARD_NAME
    yaml_path.write_text(
        yaml.safe_dump(pack.as_dict(), allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    card_path.write_text(render_stylecard(pack), encoding="utf-8")
    return yaml_path, card_path


def load_stylepack(path: Path) -> StylePack:
    """Read a pack written by :func:`write_stylepack`."""

    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} 不是有效的 stylepack（顶层应为映射）。")
    features = data.get("features") or {}
    return StylePack(
        id=str(data.get("id", "")),
        source_count=int(data.get("source_count", 0)),
        sources=[str(s) for s in data.get("sources") or []],
        created_at=str(data.get("created_at", "")),
        stylecard_path=str(data.get("stylecard_path", STYLECARD_NAME)),
        features=StyleFeatures(
            person=str(features.get("person", "未判定")),
            openers=_terms_from(features.get("openers")),
            closers=_terms_from(features.get("closers")),
            connectors=_terms_from(features.get("connectors")),
            avg_sentence_len=float(features.get("avg_sentence_len", 0) or 0),
            banned_terms=[str(t) for t in features.get("banned_terms") or []],
            signature_phrases=_terms_from(features.get("signature_phrases")),
            cliches=_terms_from(features.get("cliches")),
        ),
    )


def _terms_from(raw: object) -> list[Term]:
    terms: list[Term] = []
    for item in raw or []:  # type: ignore[union-attr]
        if isinstance(item, str):
            terms.append(Term(text=item, count=1))
        elif isinstance(item, dict):
            terms.append(
                Term(
                    text=str(item.get("text", "")),
                    count=int(item.get("count", 1)),
                    kind=str(item.get("kind", "")),
                )
            )
    return terms


def render_stylecard(pack: StylePack) -> str:
    """Render the human-editable card. Every rule stated here is the real rule."""

    f = pack.features
    n = pack.source_count
    threshold = cliche_threshold(n)
    share = round(threshold / n * 100)

    lines: list[str] = [
        "# TeachVox Style Card",
        "",
        f"> 由 `teachvox style init` 从 **{n} 条**历史评语抽取"
        f"（{len(pack.sources)} 个文件，{pack.created_at}，id `{pack.id}`）。",
        "> 这份卡片给人读、给人改；`teachvox style show` 读的是同目录的 `stylepack.yaml`。",
        "> 机器用的是 yaml，改这张卡片不会改变特征——要改特征请改 yaml，或重新跑 `style init`。",
        "",
        "样本来源：" + "、".join(f"`{source}`" for source in pack.sources),
        "",
        "## 开头语",
        "",
        f"规则：取每条评语第一句的前 {_OPENER_CHARS} 个字，按出现在多少条评语里统计。",
        "40 份一起交时，开头重复是最容易被一眼看出来的地方。",
        "",
    ]
    lines += _bullets(f.openers, n, empty="（没有重复出现的开头语）")

    lines += [
        "",
        "## 连接词",
        "",
        "规则：你实际用过的转折、递进、假设类连接词，按出现在多少条评语里统计。",
        "",
    ]
    lines += _bullets(f.connectors, n, empty="（没有抽到常见连接词）")

    lines += [
        "",
        "## 句长",
        "",
        f"平均每句 **{f.avg_sentence_len} 字**（按句号、问号、叹号、分号切句）。",
        "m3 生成时会按这个长度收句：太长像总结，太短像点名。",
        "",
        "## 收尾语",
        "",
        "规则：每条评语最后一句的最后一个分句。",
        "",
    ]
    lines += _bullets(f.closers, n, empty="（没有重复出现的收尾语）")

    lines += [
        "",
        "## 你的口头禅",
        "",
        "规则：在 2 条以上评语里原样重复出现过的短句（4–10 字），已排除开头语、收尾语和套话。",
        "这些词是让你的评语像你的东西，m3 会优先保留。",
        "",
    ]
    lines += _bullets(f.signature_phrases, n, empty="（没有发现重复两次以上的固定说法）")

    lines += [
        "",
        "## 忌用套话",
        "",
        f"规则：出现在 ≥{threshold}/{n} 条样本（{share}%）里的开头、收尾或整句片段。",
        "这条不替你决定，只把重复最多的地方指出来：留还是换，你说了算。",
        "",
    ]
    if f.cliches:
        for term in f.cliches:
            lines.append(f"- {term.kind}「{term.text}」· {term.count}/{n} 条")
    else:
        lines.append(f"- （没有句式在 {share}% 以上的样本里重复）")

    lines += [
        "",
        "## 禁语",
        "",
        "规则：v0.1 不内置禁语库。学校禁语只能由你自己提供，一行一条，`#` 开头为注释：",
        "",
        "```bash",
        "teachvox style init --from 我的评语/ --out style/ --banned 禁语.txt",
        "```",
        "",
    ]
    if f.banned_terms:
        lines += [f"- {term}" for term in f.banned_terms]
    else:
        lines.append("- （未提供禁语清单）")

    lines += [
        "",
        "## 接下来",
        "",
        "- 读一遍，把不像你的行删掉或改写，再把 `style/` 留在项目里。",
        "- v0.1.0 只做到这一步：`records` / `compose` / `check` / `export` 属于 m2–m4，尚未实现。",
        "",
    ]
    return "\n".join(lines)


def _bullets(terms: Sequence[Term], total: int, *, empty: str) -> list[str]:
    if not terms:
        return [f"- {empty}"]
    return [f"- {term.text} · {term.count}/{total} 条" for term in terms]


# --------------------------------------------------------------------------- #
# Console rendering
# --------------------------------------------------------------------------- #


def display_width(text: str) -> int:
    """Terminal columns, counting CJK glyphs as two."""

    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)


def pad(text: str, width: int) -> str:
    return text + " " * max(0, width - display_width(text))


def format_pack(pack: StylePack) -> str:
    """The text ``teachvox style show`` and ``style init`` print."""

    f = pack.features
    n = pack.source_count
    out: list[str] = [
        f"style pack {pack.id} · {n} 条样本 / {len(pack.sources)} 个文件 · {pack.created_at}",
        f"{pad('人称', 10)}{f.person}",
        f"{pad('平均句长', 10)}{f.avg_sentence_len} 字",
    ]
    out += _format_terms("开头语（出现在多少条评语里）", f.openers, n)
    out += _format_terms("连接词", f.connectors, n)
    out += _format_terms("收尾语", f.closers, n)
    out += _format_terms("你的口头禅", f.signature_phrases, n)
    out += _format_terms("忌用套话（重复率最高）", f.cliches, n, show_kind=True)

    out.append("")
    out.append("禁语（你提供的清单）")
    if f.banned_terms:
        out += [f"  {term}" for term in f.banned_terms]
    else:
        out.append("  （未提供；用 --banned <文件> 加入，一行一条）")
    return "\n".join(out)


def _format_terms(
    title: str, terms: Sequence[Term], total: int, *, show_kind: bool = False
) -> list[str]:
    lines = ["", title]
    if not terms:
        lines.append("  （无）")
        return lines
    labels = [f"{term.kind}「{term.text}」" if show_kind else term.text for term in terms]
    width = max(display_width(label) for label in labels) + 2
    for label, term in zip(labels, terms):
        lines.append(f"  {pad(label, width)}{term.count}/{total} 条")
    return lines
