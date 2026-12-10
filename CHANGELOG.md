# Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-11

First public draft. Only the style-pack milestone is implemented; the remaining
pipeline is visible in the CLI but refuses to run.

### Added

- `teachvox style init --from <file-or-dir> --out style/` — reads 10–20 past
  comments from `.md`, `.txt` and `.docx` (paragraphs **and** table cells) and
  writes `style/stylepack.yaml` plus a hand-editable `style/stylecard.md`.
- Extracted features: opening phrases, connectors, average sentence length,
  closing phrases, repeated phrases, cliché candidates and user-supplied banned
  terms. Fewer than 5 usable comments is a hard error, never an empty pack.
- `teachvox style show` — prints an existing pack, with a clear error when the
  pack is missing.
- The `cite.py` gate: a sentence without evidence is `unbound`,
  evidence ids must belong to that student's rows, and a blocked comment raises
  `CommentNotExportable` with the reasons.
- Synthetic fixtures (`fixtures/make_fixtures.py`) and a pytest suite covering
  Markdown/text/docx-table extraction, the too-few-samples error and the CLI.
- `records`, `compose`, `check` and `export` subcommands are registered stubs:
  they print that they are not implemented in v0.1.0 and exit non-zero.

### Not implemented yet

- m2 `records template` / `records check` (CSV/XLSX → `records.jsonl`).
- m3 `compose` / `check` (bound comments, unbound report).
- m4 `export` (xlsx single column + docx per-student blocks).
