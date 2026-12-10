[English](./README.en.md) | **简体中文**

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=26&duration=3600&pause=1200&color=8B7CF6&center=true&vCenter=true&width=900&height=120&lines=%E5%AD%A6%E6%9C%9F%E6%9C%AB%EF%BC%8C40%20%E4%BB%BD%E8%AF%84%E8%AF%AD%E3%80%82%E5%83%8F%E4%BD%A0%E5%86%99%E7%9A%84%EF%BC%8C%E6%AF%8F%E5%8F%A5%E9%83%BD%E6%8C%87%E5%9B%9E%E8%BF%99%E4%B8%AA%E5%AD%A6%E7%94%9F%E3%80%82&lines=%E8%AF%BB%E4%BD%A0%E8%BF%87%E5%8E%BB%E7%9A%84%E8%AF%84%E8%AF%AD%20%E2%86%92%20%E6%8A%BD%E5%87%BA%20style%20pack%20%E2%86%92%20%E9%80%90%E5%8F%A5%E7%BB%91%E5%AE%9A%E5%AD%A6%E7%94%9F%E8%A1%A8%E7%8E%B0" alt="TeachVox：学期末 40 份评语，像你写的，每句都指回这个学生" />
</p>

<p align="center">
  <a href="https://github.com/SuperMarioYL/teachvox/actions/workflows/ci.yml"><img src="https://github.com/SuperMarioYL/teachvox/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/license-MIT-2ea44f" alt="MIT" />
  <img src="https://img.shields.io/badge/milestone-m1%20style%20pack-8B7CF6" alt="m1" />
  <img src="https://img.shields.io/badge/CLI-typer-000000?logo=gnubash&logoColor=white" alt="typer CLI" />
</p>

# TeachVox

给中小学班主任的期末评语工具。它先读你**自己过去写的评语**，把你的开头、连接词、句长和禁语记成一份能改的 style pack；下一步再按每个学生本学期的表现逐条起草，导出前每一句都得指回你填的那一行表现——指不回去的句子不许进评语册。

**一句话：声音来自你的旧评语，不是学校模板；每句评语都要能查到学生做过什么。**

> **v0.1.0 只交付第一块（m1）：把历史评语读成 style pack。**
> `records` / `compose` / `check` / `export` 已经出现在 CLI 里，但它们会明确告诉你"未实现"并以非零码退出（见[命令一览](#命令一览)）。
> 这个版本不调用任何模型、不发任何网络请求、不需要 API key。

<p align="center">
  <img src="./assets/demo.gif" alt="teachvox style init 在 18 条评语上运行，抽出开头语、连接词、句长与忌用套话" width="900" />
</p>

<p align="center">
  <sub><a href="./assets/demo.cast">assets/demo.cast</a> · <a href="./docs/demo-results.json">docs/demo-results.json</a>（真实输出与退出码）· <a href="./assets/demo.tape">assets/demo.tape</a>（可重录）</sub>
</p>

**目录**：[为什么](#为什么) · [这个版本能做什么](#这个版本能做什么) · [安装](#安装) · [十分钟上手](#十分钟上手) · [产物](#产物长什么样) · [真实运行记录](#真实运行记录) · [架构](#架构) · [命令一览](#命令一览) · [付费](#付费) · [路线图](#路线图) · [限制](#限制)

## 为什么

学期末，一个班主任要写 40–50 份评语，外加家长会上的口头反馈。学校发模板、给禁语清单，家长逐字读。老师只有两条路：

1. **逐份手写。** 最像你，但写完一整个班的夜晚没人替你补。
2. **把名字丢给通用 AI 或模板站。** 快，但产出千篇一律：开头都是"你是一个聪明懂事的孩子"，而且贴不住这个学生这学期到底做了什么——因为模型不持有你的历史评语，也不持有你班里的记录。

一条评语的价值取决于两件事：**声音**（像不像本人）和**证据**（每句话能不能指回一条平时表现）。TeachVox 分别对应这两件事：

- style pack 只从你的旧评语里抽，不给你一套"学校默认语气"；抽出的是四项你能读懂、能删改的东西：开头语、连接词、句长、忌用套话，再加你自己的禁语清单。
- 每条评语在导出前都要过 `cite.py` 这道闸门：句子没有 `evidence` 就是 `unbound`，`evidence` 里的 `r12` 必须是你为该生填过的行，否则导出拒绝该生并列出待补清单。

这不是新协议、也不是新模型。它是把"风格画像 + 学生档案 + 逐句引用"三件已有的事，按评语文体的要求拧成一个工件。护城河在 taste（越用越像本人）和 workflow（档案 → 逐条 → 锁定 → 导出），不在协议层。

## 这个版本能做什么

| | 状态 | 说明 |
|---|---|---|
| `teachvox style init` | **已实现** | 读 `.md` / `.txt` / `.docx`（含表格单元格）里 10–20 条历史评语，写 `stylepack.yaml` + `stylecard.md`；少于 5 条直接报错退出 |
| `teachvox style show` | **已实现** | 打印已抽取的风格画像；缺 pack 时给出明确报错 |
| `cite.py` 证据闸门 | **已实现** | 空 evidence 即 `unbound`；evidence 必须属于该生；有 unbound 句即拒绝导出 |
| `teachvox records` | 未实现（m2） | CSV/XLSX → `records.jsonl`，逐行报错坏行 |
| `teachvox compose` | 未实现（m3） | 逐生起草四段式评语，每句带 evidence |
| `teachvox check` | 未实现（m3） | 汇总 unbound 句 |
| `teachvox export` | 未实现（m4） | `评语册.xlsx` 单列 + `评语册.docx` 逐生块 |

未实现的命令不是空壳：它们注册在 CLI 里、`--help` 可看、执行时打印"属于哪个 milestone"并以**退出码 2**结束，不会产出任何文件。本版本**不会**声称能生成评语。

## 安装

需要 Python 3.12 或更新版本。

```bash
# 推荐：uv
uv tool install git+https://github.com/SuperMarioYL/teachvox

# 或者 pipx / pip
pipx install git+https://github.com/SuperMarioYL/teachvox
pip install git+https://github.com/SuperMarioYL/teachvox
```

从源码开发：

```bash
git clone https://github.com/SuperMarioYL/teachvox
cd teachvox
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m pytest -q
```

装完 `teachvox --help` 能看到 `style` 和四个未实现的命令——这就是 v0.1.0 的全部界面。

## 十分钟上手

仓库里带了 18 条**合成**评语（不含任何真实学生信息）：12 条写在 Markdown 里，6 条写在 `.docx` 的表格单元格里——真实教师评语表就是这么存的。

```bash
git clone https://github.com/SuperMarioYL/teachvox
cd teachvox
pip install -e .

# 1. 把 18 条旧评语读成 style pack（约 1 秒）
teachvox style init --from fixtures/ --out style/

# 2. 随时回看抽取结果
teachvox style show --style style/
```

真实输出（`docs/demo-results.json` 里逐条记录了命令、stdout、stderr 与退出码）：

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

拿到自己的语料时，把过去 10–20 条评语存成 `.md`、`.txt` 或 `.docx` 丢进一个目录就行：

```bash
teachvox style init --from 我的评语/ --out style/
teachvox style init --from 我的评语/ --out style/ --banned 学校禁语.txt
```

学校禁语只能由你自己提供（一行一条，`#` 开头是注释）。v0.1 不内置禁语库，也不抓任何模板站。

### 少给几条会怎样

少于 5 条可用评语时，`style init` 直接失败，**不写文件**：

```console
$ teachvox style init --from /tmp/thin --out /tmp/thin-style
错误：只抽取到 3 条可用的历史评语，至少需要 5 条。请补充 10–20 条你过去写的评语（.md / .txt / .docx）后重试。
$ echo $?
1
```

被跳过的东西也会说清楚：姓名/班级这类过短单元格、没有句末标点的片段、完全重复的评语，都会计数打印，不会被悄悄当成语料。

## 产物长什么样

`style/stylecard.md` 是给人读、给人改的：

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

`style/stylepack.yaml` 是给程序读的同一份事实：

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

`count` 一律是**文档频率**：这个词出现在多少条评语里，和你手上"还有 40 份要写"是同一个单位。

## 真实运行记录

- 录屏：`assets/demo.gif`（vhs 渲染，命令与输出真实执行）与 `assets/demo.cast`（asciinema，`asciinema play assets/demo.cast` 回放）。
- 全量记录：`docs/demo-results.json` —— 每条命令的 stdout、stderr、退出码，以及这次运行产出的 `stylepack.yaml` / `stylecard.md` 原文。
- 重录：`pip install -e . && vhs assets/demo.tape`。

`assets/demo.gif` 覆盖 m1 主路径和一个拒绝场景（调用尚未实现的 `compose`）；`assets/demo.cast` 另外包含缺 pack 时的报错。两者都不含尚未实现的 `compose` → `export` 环节。

## 架构

单个 Python 进程，无服务、无数据库。运行期产物都在你指定的目录里（默认 `style/`），没有账号、没有云端。

```mermaid
flowchart LR
  subgraph cli["teachvox CLI"]
    styleCmd["style init / show<br/>m1 已实现"]
    recordsCmd["records<br/>m2"]
    composeCmd["compose<br/>m3"]
    checkCmd["check<br/>m3"]
    exportCmd["export<br/>m4"]
  end
  corpus["过去的评语<br/>.md / .txt / .docx"] --> styleCmd
  styleCmd --> pack["style/stylepack.yaml<br/>style/stylecard.md"]
  rows["学生表现表<br/>CSV / XLSX"] --> recordsCmd
  recordsCmd --> recjson["records.jsonl<br/>row_id r1, r2 ..."]
  pack --> composeCmd
  recjson --> composeCmd
  composeCmd --> comments["comments.jsonl<br/>每句带 evidence"]
  comments --> checkCmd
  comments --> gate["cite.py 闸门<br/>空 evidence 即拒"]
  gate --> exportCmd
  exportCmd --> xlsx["评语册.xlsx<br/>单列粘贴"]
  exportCmd --> docxFile["评语册.docx<br/>逐生块"]
```

模块划分（对应文件都在 `src/teachvox/`）：

| 文件 | 职责 | 状态 |
|---|---|---|
| `stylepack.py` | 读语料 → 抽特征 → 写 yaml + card | m1 |
| `cite.py` | 唯一证据闸门：`unbound` / 悬空 row_id / 拒绝导出 | 已实现并测试 |
| `students.py` | `records.jsonl` 与表头契约 | m2 |
| `compose.py` + `llm.py` | 逐生起草，OpenAI-compatible 端点 | m3 |
| `export.py` | xlsx / docx 导出 | m4 |

`cite.py` 现在就实现了，因为它是整条链路的不变式：m3 生成时过这道闸门，m4 导出时再过一次。v0.1 先把它连同测试交出来，避免以后在两个地方各写一遍判断。

## 命令一览

| 命令 | 作用 | 退出码 |
|---|---|---|
| `teachvox style init --from <文件或目录> --out style/` | 抽取 style pack | 0 / 语料不足或无可读文件时 1 |
| `teachvox style show --style style/` | 打印已有 pack | 0 / 缺 pack 时 1 |
| `teachvox records ...` | 读学生表现表（m2） | 2（未实现） |
| `teachvox compose ...` | 逐生起草（m3） | 2（未实现） |
| `teachvox check ...` | 汇总 unbound 句（m3） | 2（未实现） |
| `teachvox export ...` | 导出 xlsx / docx（m4） | 2（未实现） |
| `teachvox --version` | 版本号 | 0 |

## 配置

v0.1.0 **没有任何配置项**：不读配置文件、不读环境变量、不发网络请求。语料路径和输出目录都在命令行上。

m3 会加上模型端点（用户自备 OpenAI-compatible `base_url`，密钥只从环境变量读——DeepSeek、通义、本地 vLLM 都行）。设计上不内置密钥、不代理请求，学生的表现数据只在你自己的机器上进出。

## 付费

CLI 本身开源（MIT），v0.1.0 不开收费墙。收费在**服务**层，不是功能锁：

**¥99 / 年「期末季陪跑」**

- 校本模板与禁语包：你的学校模板、教研组禁语清单，人工整理成 style pack 的种子。
- 本学期一次代跑：你把语料和表现表发过来，我们跑完 style pack → 起草 → 导出，回传 `评语册.xlsx` 与 `评语册.docx`。
- 下学期模板更新：换了模板或禁语，重新整理一次。

第一年人工交付，不包装成 SaaS；托管版在路线图里，价格不变。个体班主任直接微信 1v1 沟通与收款，不走学校采购——采购要的是"全校统一"，和"像这位老师"天生冲突。

## 路线图

- **m2 · records** — `records template` 出可填表头；`records check` 吃 CSV/XLSX，输出 `records.jsonl`，每行一个稳定 `row_id`，坏行逐行报错。
- **m3 · compose** — 逐生四段式（操行 / 学习 / 性格 / 建议），每句挂 `[r7][r12]`；`check` 汇总 unbound；`lock` 冻结已满意的学生。
- **m4 · export** — `评语册.xlsx` 单列直接粘进校表，`评语册.docx` 逐生块、按班分页。
- **托管版** — 不想自己配模型端点的老师，用同一个 style pack 与导出格式。
- **模板 / 禁语库订阅** — 按学段、地区整理的种子包（收费层）。
- **多教师** — 教研组共享 style pack（v0.1 明确不做）。

## 限制

- 只做到 m1：**本版本不会给你写评语**。它只把"你以前怎么说话"变成可读、可改的结构。
- 抽取是规则式的（切句、词表、文档频率），不是模型判断。开头语固定取"第一句前 4 个字"，理解这个规则再看数字。
- 语料要 5 条以上才有意义；少于 5 条直接失败，不会给你一份空 pack。
- `.docx` 读正文段落**和**表格单元格，但会跳过 Heading/Title 样式的段落（那是表头，不是评语）。
- 只认 `.md` / `.txt` / `.docx`；`.txt` 先按 UTF-8 读，失败再按 GB18030（Windows 记事本存的文件）。
- 不做 OCR、不读扫描件、不抓模板站、不碰小程序。
- 没有账号、没有云同步、没有多教师共享。

## 开发

```bash
python -m pytest -q                 # 28 个测试：抽取、docx 表格、语料不足、CLI、cite 闸门
python fixtures/make_fixtures.py    # 重新生成合成语料（确定性，无网络）
vhs assets/demo.tape                # 重录 assets/demo.gif
```

测试里有一份会用 `python-docx` 现场生成一个小 docx，断言表格单元格里的评语被读出来——不是只读 `doc.paragraphs` 就算过。

---

MIT © 2026 SuperMarioYL
