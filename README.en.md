**English** | [简体中文](./README.md)

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=26&duration=3600&pause=1200&color=8B7CF6&center=true&vCenter=true&width=900&height=120&lines=%E5%AD%A6%E6%9C%9F%E6%9C%AB%EF%BC%8C40%20%E4%BB%BD%E8%AF%84%E8%AF%AD%E3%80%82%E5%83%8F%E4%BD%A0%E5%86%99%E7%9A%84%EF%BC%8C%E6%AF%8F%E5%8F%A5%E9%83%BD%E6%8C%87%E5%9B%9E%E8%BF%99%E4%B8%AA%E5%AD%A6%E7%94%9F%E3%80%82&lines=%E8%AF%BB%E4%BD%A0%E8%BF%87%E5%8E%BB%E7%9A%84%E8%AF%84%E8%AF%AD%20%E2%86%92%20%E6%8A%BD%E5%87%BA%20style%20pack%20%E2%86%92%20%E9%80%90%E5%8F%A5%E7%BB%91%E5%AE%9A%E5%AD%A6%E7%94%9F%E8%A1%A8%E7%8E%B0" alt="TeachVox: forty term-end comments, in your voice, each one citing the student" />
</p>

<p align="center">
  <a href="https://github.com/SuperMarioYL/teachvox/actions/workflows/ci.yml"><img src="https://github.com/SuperMarioYL/teachvox/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/license-MIT-2ea44f" alt="MIT" />
  <img src="https://img.shields.io/badge/milestone-m1%20style%20pack-8B7CF6" alt="m1" />
  <img src="https://img.shields.io/badge/CLI-typer-000000?logo=gnubash&logoColor=white" alt="typer CLI" />
</p>

# TeachVox

A term-end comment tool for primary and secondary school homeroom teachers. It first reads comments **you wrote yourself**, turns your openings, connectors, sentence length and banned words into an editable style pack; the next step drafts one comment per student from that student's term records, and no sentence reaches the export unless it points back to a row you filled in.

**In one sentence: the voice comes from your own past comments, not a school template, and every sentence has to show what this student actually did.**

> **v0.1.0 ships the first block only (m1): turning past comments into a style pack.**
> `records` / `compose` / `check` / `export` are visible in the CLI, but they say "not implemented" and exit non-zero (see [Commands](#commands)).
> This version calls no model, makes no network request and needs no API key.

<p align="center">
  <img src="./assets/demo.gif" alt="teachvox style init running on 18 comments and extracting openers, connectors, sentence length and clichés" width="900" />
</p>

<p align="center">
  <sub><a href="./assets/demo.cast">assets/demo.cast</a> · <a href="./docs/demo-results.json">docs/demo-results.json</a> (real output and exit codes) · <a href="./assets/demo.tape">assets/demo.tape</a> (re-record)</sub>
</p>

**Contents:** [Why](#why) · [What this version does](#what-this-version-does) · [Install](#install) · [Ten-minute start](#ten-minute-start) · [Output](#what-the-output-looks-like) · [Recorded run](#recorded-run) · [Architecture](#architecture) · [Commands](#commands) · [Pricing](#pricing) · [Roadmap](#roadmap) · [Limitations](#limitations)

## Why

At the end of a term a homeroom teacher writes 40–50 comments plus the same feedback for parent meetings. The school hands out a template and a list of banned phrases; parents read every word. Teachers have two options:

1. **Write them by hand.** Most like you, but nobody gives you the nights back.
2. **Paste the names into a general-purpose AI or a template site.** Fast, but the output is interchangeable: every comment opens with "you are a smart, sensible child", and none of it sticks to what this student actually did — the model holds neither your past comments nor your class records.

A comment is worth something on two axes: **voice** (does it sound like you) and **evidence** (can each sentence point at an observed behaviour). TeachVox takes them one at a time:

- The style pack is extracted from your old comments only; it never hands you a "school default tone". What it extracts are four things you can read and delete: opening phrases, connectors, sentence length, cliché candidates — plus your own banned-word list.
- Before export every comment passes the `cite.py` gate: a sentence with no `evidence` is `unbound`, every `r12` in `evidence` must be a row you filled in for that student, and otherwise export refuses that student and lists what is missing.

This is not a new protocol or a new model. It combines three existing things — a style profile, a student record, a per-sentence citation — into one artefact shaped for the genre of term-end comments. The moat is taste (it converges on you the more you use it) and workflow (record → draft → lock → export), not the protocol layer.

## What this version does

| | Status | Notes |
|---|---|---|
| `teachvox style init` | **Implemented** | Reads 10–20 past comments from `.md` / `.txt` / `.docx` (including table cells), writes `stylepack.yaml` + `stylecard.md`; fewer than 5 usable comments is a hard error |
| `teachvox style show` | **Implemented** | Prints an existing style profile; a missing pack is a clear error |
| the `cite.py` evidence gate | **Implemented** | No evidence means `unbound`; evidence must belong to that student; any unbound sentence blocks export |
| `teachvox records` | Not implemented (m2) | CSV/XLSX → `records.jsonl`, bad rows reported one by one |
| `teachvox compose` | Not implemented (m3) | Drafts the four slots per student, each sentence carrying evidence |
| `teachvox check` | Not implemented (m3) | Collects unbound sentences |
| `teachvox export` | Not implemented (m4) | `评语册.xlsx` single column + `评语册.docx` per-student blocks |

The unimplemented commands are not hollow shells: they are registered, `--help` works, and running one prints which milestone owns it and exits with **code 2** without writing any file. This version does **not** claim to write comments.

## Install

Python 3.12 or newer.

```bash
# recommended: uv
uv tool install git+https://github.com/SuperMarioYL/teachvox

# or pipx / pip
pipx install git+https://github.com/SuperMarioYL/teachvox
pip install git+https://github.com/SuperMarioYL/teachvox
```

From source:

```bash
git clone https://github.com/SuperMarioYL/teachvox
cd teachvox
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m pytest -q
```

After installing, `teachvox --help` shows `style` plus the four unimplemented commands — that is the whole of the v0.1.0 interface.

## Ten-minute start

The repository ships 18 **synthetic** comments (no real student data): 12 in Markdown, 6 inside a `.docx` table — which is exactly how a real teacher's comment register is stored.

```bash
git clone https://github.com/SuperMarioYL/teachvox
cd teachvox
pip install -e .

# 1. turn 18 past comments into a style pack (about a second)
teachvox style init --from fixtures/ --out style/

# 2. look at the result whenever you like
teachvox style show --style style/
```

Real output (`docs/demo-results.json` records each command's stdout, stderr and exit code):

```console
$ teachvox style init --from fixtures/ --out style/
注意：跳过不支持的文件：make_fixtures.py、student_records.csv
跳过：过短片段 15 段、没有句末标点 0 段、重复 0 段。
已写入 style/stylepack.yaml
已写入 style/stylecard.md

style pack sp_1a52274e · 18 条样本 / 2 个文件 · 2026-12-10T21:08:56+00:00
人称      第二人称
平均句长  23.3 字

开头语（出现在多少条评语里）
  你是一个  10/18 条
  老师发现  4/18 条
  这个学期  4/18 条

连接词
  但是  10/18 条
  同时  5/18 条
  如果  5/18 条
  虽然  5/18 条

收尾语
  老师相信你  2/18 条

你的口头禅
  老师希望你继续加油  2/18 条

忌用套话（重复率最高）
  开头语「你是一个」  10/18 条

禁语（你提供的清单）
  （未提供；用 --banned <文件> 加入，一行一条）
```

With your own corpus, save 10–20 past comments as `.md`, `.txt` or `.docx` in one folder:

```bash
teachvox style init --from 我的评语/ --out style/
teachvox style init --from 我的评语/ --out style/ --banned 学校禁语.txt
```

The CLI output is Chinese, because the tool is for Chinese report cards: the labels are the ones a 班主任 expects to read. Your banned words are yours to supply (one per line, `#` starts a comment) — v0.1.0 ships no banned-word library and scrapes no template site.

### What happens when you give it too little

With fewer than 5 usable comments, `style init` fails and **writes nothing**:

```console
$ teachvox style init --from /tmp/thin --out /tmp/thin-style
错误：只抽取到 3 条可用的历史评语，至少需要 5 条。请补充 10–20 条你过去写的评语（.md / .txt / .docx）后重试。
$ echo $?
1
```

Skipped material is reported too: cells that are too short (names, class labels), fragments without a sentence-ending mark, exact duplicates. Each is counted and printed, never silently treated as an empty corpus.

## What the output looks like

`style/stylecard.md` is written for a human:

```markdown
## 开头语

规则：取每条评语第一句的前 4 个字，按出现在多少条评语里统计。
40 份一起交时，开头重复是最容易被一眼看出来的地方。

- 你是一个 · 10/18 条
- 老师发现 · 4/18 条
- 这个学期 · 4/18 条

## 忌用套话

规则：出现在 ≥6/18 条样本（33%）里的开头、收尾或整句片段。
这条不替你决定，只把重复最多的地方指出来：留还是换，你说了算。

- 开头语「你是一个」· 10/18 条
```

`style/stylepack.yaml` is the same facts for programs:

```yaml
id: sp_1a52274e
source_count: 18
sources:
- synthetic_comments.docx
- synthetic_comments.md
created_at: '2026-12-10T21:08:56+00:00'
stylecard_path: stylecard.md
features:
  person: 第二人称
  openers:
  - text: 你是一个
    count: 10
    kind: 开头语
  closers:
  - text: 老师相信你
    count: 2
    kind: 收尾语
  connectors:
  - text: 但是
    count: 10
    kind: 连接词
  avg_sentence_len: 23.3
  banned_terms: []
  signature_phrases:
  - text: 老师希望你继续加油
    count: 2
  cliches:
  - text: 你是一个
    count: 10
    kind: 开头语
```

`count` is always a **document frequency**: in how many comments the phrase appears — the same unit as "40 left to write".

## Recorded run

- Screen recording: `assets/demo.gif` (rendered by vhs, commands and output really executed) and `assets/demo.cast` (asciinema; replay with `asciinema play assets/demo.cast`).
- Full record: `docs/demo-results.json` — stdout, stderr, exit code for every command, plus the exact `stylepack.yaml` / `stylecard.md` produced by that run.
- Re-record: `pip install -e . && vhs assets/demo.tape`.

`assets/demo.gif` covers the m1 happy path and one refusal (calling the unimplemented `compose`); `assets/demo.cast` also shows the missing-pack error. Neither covers `compose` → `export`, because those are not implemented.

## Architecture

One Python process, no service, no database. Runtime artefacts live in the directory you name (default `style/`); there is no account and no cloud.

```mermaid
flowchart LR
  subgraph cli["teachvox CLI"]
    styleCmd["style init / show<br/>m1 implemented"]
    recordsCmd["records<br/>m2"]
    composeCmd["compose<br/>m3"]
    checkCmd["check<br/>m3"]
    exportCmd["export<br/>m4"]
  end
  corpus["past comments<br/>.md / .txt / .docx"] --> styleCmd
  styleCmd --> pack["style/stylepack.yaml<br/>style/stylecard.md"]
  rows["student records<br/>CSV / XLSX"] --> recordsCmd
  recordsCmd --> recjson["records.jsonl<br/>row_id r1, r2 ..."]
  pack --> composeCmd
  recjson --> composeCmd
  composeCmd --> comments["comments.jsonl<br/>evidence on every sentence"]
  comments --> checkCmd
  comments --> gate["cite.py gate<br/>empty evidence is refused"]
  gate --> exportCmd
  exportCmd --> xlsx["评语册.xlsx<br/>one column to paste"]
  exportCmd --> docxFile["评语册.docx<br/>one block per student"]
```

Module map (all under `src/teachvox/`):

| File | Responsibility | Status |
|---|---|---|
| `stylepack.py` | corpus → features → yaml + card | m1 |
| `cite.py` | the single evidence gate: `unbound` / dangling row ids / refuse export | implemented and tested |
| `students.py` | `records.jsonl` and its column contract | m2 |
| `compose.py` + `llm.py` | per-student drafting against an OpenAI-compatible endpoint | m3 |
| `export.py` | xlsx / docx export | m4 |

`cite.py` exists today because it is the invariant of the whole chain: m3 passes through it when drafting, m4 passes through it again at export. Shipping it now — with tests — is cheaper than writing the same check twice later.

## Commands

| Command | Purpose | Exit code |
|---|---|---|
| `teachvox style init --from <file-or-dir> --out style/` | extract a style pack | 0 / 1 when the corpus is too thin or unreadable |
| `teachvox style show --style style/` | print an existing pack | 0 / 1 when the pack is missing |
| `teachvox records ...` | read student records (m2) | 2 (not implemented) |
| `teachvox compose ...` | draft comments (m3) | 2 (not implemented) |
| `teachvox check ...` | list unbound sentences (m3) | 2 (not implemented) |
| `teachvox export ...` | export xlsx / docx (m4) | 2 (not implemented) |
| `teachvox --version` | version | 0 |

## Configuration

v0.1.0 has **no configuration at all**: no config file, no environment variables, no network request. Corpus and output paths are command-line arguments.

m3 adds the model endpoint (your own OpenAI-compatible `base_url`, key read from an environment variable only — DeepSeek, Qwen, a local vLLM). The design keeps no built-in key and no proxy: student records stay on your machine.

## Pricing

The CLI itself is open source (MIT) and v0.1.0 puts nothing behind a paywall. What is paid is **service**, not a feature lock:

**¥99 / year — "end-of-term co-pilot"**

- Your school's template and banned-word list, turned by hand into the seed of a style pack.
- One supervised run per term: you send your past comments and the records table, we run style pack → draft → export and return `评语册.xlsx` and `评语册.docx`.
- Template update next term: new template or banned list, re-prepared once.

The first year is delivered by hand, not disguised as SaaS; a hosted tier is on the roadmap at the same price. Individual teachers deal with us 1-on-1 over WeChat. School procurement is a different buyer — it wants one unified voice for the whole school, which is the opposite of "sounds like this teacher".

## Roadmap

- **m2 · records** — `records template` prints a fillable header; `records check` reads CSV/XLSX into `records.jsonl` with a stable `row_id` per row and reports bad rows line by line.
- **m3 · compose** — four slots per student (conduct / learning / character / advice), each sentence carrying `[r7][r12]`; `check` collects unbound sentences; `lock` freezes the students you are happy with.
- **m4 · export** — `评语册.xlsx` as one column to paste into the school sheet, `评语册.docx` as per-student blocks, paginated by class.
- **Hosted tier** — for teachers who do not want to configure a model endpoint; same style pack and same export formats.
- **Template / banned-word subscriptions** — curated seed packs by stage and region (paid tier).
- **Multi-teacher** — shared style packs for a teaching group (explicitly out of scope for v0.1).

## Limitations

- m1 only: **this version does not write comments for you.** It turns "how you used to sound" into a structure you can read and edit.
- Extraction is rule-based (sentence split, lexicon, document frequency), not a model's judgement. Openers are literally "the first four characters of the first sentence" — read the rule before trusting the number.
- Five usable comments is the floor; below that it fails rather than handing you an empty pack.
- `.docx` reading covers body paragraphs **and** table cells, while skipping Heading/Title paragraphs (those are labels, not comments).
- Input is `.md` / `.txt` / `.docx`; `.txt` is read as UTF-8 first, then GB18030 (what Windows Notepad saves).
- No OCR, no scanned pages, no template scraping, no mini-program integrations.
- No account, no cloud sync, no multi-teacher sharing.

## Development

```bash
python -m pytest -q                 # 28 tests: extraction, docx tables, thin corpus, CLI, cite gate
python fixtures/make_fixtures.py    # regenerate the synthetic corpus (deterministic, no network)
vhs assets/demo.tape                # re-record assets/demo.gif
```

One test builds a small docx with `python-docx` on the spot and asserts that the comment inside a table cell is recovered — reading `doc.paragraphs` alone does not pass it.

---

MIT © 2026 SuperMarioYL
