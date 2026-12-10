#!/usr/bin/env python3
"""Generate TeachVox site figures from web/palette.json.

Every themed SVG carries the palette id in its root `data-palette` attribute, so
the renderer's prebuild rejects stale exports. Colours come only from the
generated palette; no brand hex is hardcoded here.

Usage:
    python3 -I web/scripts/generate_assets.py \
        --palette web/palette.json --out web/assets
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Noto Sans SC',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


class Theme:
    def __init__(self, palette: dict, name: str) -> None:
        self.id = palette["id"]
        self.name = name
        c = palette[name]
        self.bg = c["bg"]
        self.panel = c["panel"]
        self.code = c["code"]
        self.ink = c["ink"]
        self.muted = c["muted"]
        self.line = c["line"]
        self.primary = c["primary"]
        self.secondary = c["secondary"]
        self.highlight = c["highlight"]

    def css(self, animated: bool) -> str:
        rules = [
            f"text{{font-family:{SANS}}}",
            ".mono{font-family:%s}" % MONO,
            ".t{fill:%s}" % self.ink,
            ".m{fill:%s}" % self.muted,
            ".p{fill:%s}" % self.panel,
            ".s{stroke:%s}" % self.line,
            ".a{fill:%s}" % self.primary,
            ".sa{stroke:%s}" % self.primary,
            ".sec{fill:%s}" % self.secondary,
            ".hl{fill:%s}" % self.highlight,
            ".panel{fill:%s;stroke:%s;stroke-width:1}" % (self.panel, self.line),
            ".ghost{fill:none;stroke:%s;stroke-width:1.2;stroke-dasharray:6 6}"
            % self.line,
            ".wire{fill:none;stroke:%s;stroke-width:1.2}" % self.line,
            ".active{fill:none;stroke:url(#brand);stroke-width:1.8}",
        ]
        if animated:
            rules.append(
                ".flow{fill:none;stroke:%s;stroke-width:2;stroke-dasharray:10 22;"
                "animation:flow 6s linear infinite;opacity:.85}" % self.secondary
            )
            rules.append(".pulse{animation:pulse 4.5s ease-in-out infinite}")
            rules.append(".drift{animation:drift 8s ease-in-out infinite}")
        rules.append(
            "@keyframes flow{to{stroke-dashoffset:-256}}"
            "@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}"
            "@keyframes drift{0%,100%{transform:translate(0,0)}"
            "50%{transform:translate(-6px,4px)}}"
        )
        rules.append(
            "@media (prefers-reduced-motion: reduce){*{animation:none!important}"
            ".flow{display:none}}"
        )
        return "".join(rules)

    def defs(self, w: int, h: int) -> str:
        return (
            "<defs>"
            f'<linearGradient id="brand" gradientUnits="userSpaceOnUse" '
            f'x1="0" y1="0" x2="{w}" y2="{h}">'
            f'<stop stop-color="{self.primary}"/>'
            f'<stop offset=".55" stop-color="{self.secondary}"/>'
            f'<stop offset="1" stop-color="{self.highlight}"/>'
            "</linearGradient>"
            f'<radialGradient id="halo"><stop stop-color="{self.primary}" stop-opacity=".30"/>'
            f'<stop offset="1" stop-color="{self.primary}" stop-opacity="0"/></radialGradient>'
            f'<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">'
            f'<path d="M32 0H0V32" fill="none" stroke="{self.line}" '
            'stroke-width=".7" opacity=".55"/></pattern>'
            f'<marker id="arw" viewBox="0 0 10 10" refX="8" refY="5" '
            'markerWidth="6" markerHeight="6" orient="auto">'
            f'<path d="m1 1 7 4-7 4" fill="none" stroke="{self.line}" stroke-width="1.4"/></marker>'
            f'<marker id="arwa" viewBox="0 0 10 10" refX="8" refY="5" '
            'markerWidth="6" markerHeight="6" orient="auto">'
            f'<path d="m1 1 7 4-7 4" fill="none" stroke="{self.primary}" stroke-width="1.6"/></marker>'
            "</defs>"
        )


def esc(value: str) -> str:
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def text(
    th: Theme,
    x: float,
    y: float,
    value: str,
    size: int = 14,
    fill: str = "ink",
    weight: str | None = None,
    anchor: str = "start",
    mono: bool = False,
    spacing: float | None = None,
    cls: str = "",
) -> str:
    colours = {
        "ink": th.ink,
        "muted": th.muted,
        "primary": th.primary,
        "secondary": th.secondary,
        "highlight": th.highlight,
    }
    attrs = [
        f'x="{x}"',
        f'y="{y}"',
        f'font-size="{size}"',
        f'fill="{colours[fill]}"',
    ]
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor != "start":
        attrs.append(f'text-anchor="{anchor}"')
    if mono:
        attrs.append("font-family='%s'" % MONO)
    if spacing is not None:
        attrs.append(f'letter-spacing="{spacing}"')
    if cls:
        attrs.append(f'class="{cls}"')
    return f'<text {" ".join(attrs)}>{esc(value)}</text>'


def card(
    th: Theme,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    dashed: bool = False,
    rx: int = 10,
) -> str:
    if dashed:
        return (
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{th.panel}" stroke="{th.line}" stroke-width="1.2" '
            'stroke-dasharray="6 6"/>'
        )
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="{th.panel}" stroke="{th.line}" stroke-width="1"/>'
    )


def arrow(
    th: Theme,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    accent: bool = True,
    dashed: bool = False,
    animate: bool = True,
) -> str:
    marker = "arwa" if accent else "arw"
    stroke = "url(#brand)" if accent else th.line
    dash = ' stroke-dasharray="5 5"' if dashed else ""
    path = (
        f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{stroke}" '
        f'stroke-width="1.8" marker-end="url(#{marker})"{dash}/>'
    )
    if animate and accent and not dashed:
        path += (
            f'<path d="M{x1} {y1}L{x2} {y2}" class="flow" aria-hidden="true"/>'
        )
    return path


def svg(
    th: Theme,
    w: int,
    h: int,
    title: str,
    desc: str,
    body: str,
    *,
    animated: bool,
    bleed: bool = False,
) -> str:
    background = (
        ""
        if bleed
        else f'<rect width="{w}" height="{h}" rx="16" fill="{th.bg}"/>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" data-palette="{th.id}" role="img" '
        'aria-labelledby="fig-title fig-desc">'
        f'<title id="fig-title">{esc(title)}</title>'
        f'<desc id="fig-desc">{esc(desc)}</desc>'
        f"{th.defs(w, h)}<style>{th.css(animated)}</style>"
        f"{background}{body}</svg>"
    )


def figure_chrome(th: Theme, w: int, h: int, haze_cx: float, haze_cy: float) -> str:
    return (
        f'<rect width="{w}" height="{h}" rx="16" fill="url(#grid)" opacity=".5"/>'
        f'<ellipse cx="{haze_cx}" cy="{haze_cy}" rx="{w * 0.55}" ry="{h * 0.62}" '
        'fill="url(#halo)"/>'
    )


# ---------------------------------------------------------------- scene still
def scene(th: Theme) -> str:
    w, h = 1200, 720
    cx, cy = 600, 352
    satellites = [
        (600, 120, "openers"),
        (835, 240, "connectors"),
        (835, 465, "sentence length"),
        (600, 585, "closers"),
        (365, 465, "signature phrases"),
        (365, 240, "clichés"),
    ]
    body = [
        f'<ellipse cx="{cx}" cy="{cy}" rx="430" ry="310" fill="url(#halo)"/>'
    ]
    # faint concentric rings
    for r in (170, 250, 330):
        body.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" '
            f'stroke="{th.line}" stroke-width="1" opacity=".42"/>'
        )
    # atmospheric particles, deterministic so the file stays stable
    for i in range(22):
        angle = i * 2.399963
        radius = 120 + (i * 37) % 300
        px = cx + radius * 0.94 * math.cos(angle)
        py = cy + radius * 0.72 * math.sin(angle)
        body.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{1.4 if i % 3 else 2.2}" '
            f'fill="{th.highlight if i % 4 else th.secondary}" opacity=".55"/>'
        )
    for sx, sy, _ in satellites:
        body.append(
            f'<path d="M{cx} {cy}Q{(cx + sx) / 2 + 26} {(cy + sy) / 2 - 26} {sx} {sy}" '
            'class="active" opacity=".65"/>'
        )
        body.append(
            f'<circle cx="{(cx + sx) / 2 + 26}" cy="{(cy + sy) / 2 - 26}" r="3" '
            f'fill="{th.secondary}"/>'
        )
        body.append(
            f'<circle cx="{cx + (sx - cx) * 0.68}" cy="{cy + (sy - cy) * 0.68}" r="2" '
            f'fill="{th.highlight}" opacity=".8"/>'
        )
    body.append(
        f'<circle cx="{cx}" cy="{cy}" r="82" fill="{th.panel}" stroke="url(#brand)" stroke-width="2"/>'
    )
    body.append(text(th, cx, cy - 8, "YOUR OLD", 15, "ink", "600", "middle", mono=True, spacing=1.6))
    body.append(text(th, cx, cy + 14, "COMMENTS", 15, "ink", "600", "middle", mono=True, spacing=1.6))
    body.append(text(th, cx, cy + 42, "18 samples / 2 files", 11, "muted", anchor="middle", mono=True))
    for sx, sy, label in satellites:
        bw = 190 if len(label) > 10 else 156
        body.append(card(th, sx - bw / 2, sy - 26, bw, 52, rx=26))
        body.append(text(th, sx, sy + 5, label, 14, "ink", "500", "middle"))
    return svg(
        th,
        w,
        h,
        "TeachVox hero scene",
        "Illustrative static particle graph: one teacher's old comments feeding six extracted style features. No run result is represented.",
        "".join(body),
        animated=False,
        bleed=True,
    )


# ----------------------------------------------------------------- work flow
def workflow_desktop(th: Theme) -> str:
    w, h = 1000, 440
    body = [figure_chrome(th, w, h, 640, 190)]
    body.append(text(th, 48, 48, "WORKFLOW / M1", 11, "muted", "500", mono=True, spacing=2.2))
    body.append(text(th, 48, 86, "18 comments in. An editable pack out.", 27, "ink", "600"))
    body.append(
        text(th, 48, 114, "Rules, not a model: sentence split, lexicon and document frequency.", 13, "muted")
    )

    body.append(text(th, 48, 156, "01 / CORPUS", 11, "muted", "500", mono=True, spacing=1.8))
    body.append(card(th, 48, 174, 230, 82))
    body.append(text(th, 68, 204, "synthetic_comments.md", 14, "ink", "600", mono=True))
    body.append(text(th, 68, 228, "12 comments · prose", 12, "muted"))
    body.append(card(th, 48, 274, 230, 82))
    body.append(text(th, 68, 304, "synthetic_comments.docx", 14, "ink", "600", mono=True))
    body.append(text(th, 68, 328, "6 comments · table cells", 12, "muted"))

    body.append(arrow(th, 290, 265, 336, 265))

    body.append(card(th, 348, 168, 264, 200))
    body.append(text(th, 368, 202, "$ teachvox style init", 15, "primary", "600", mono=True))
    body.append(text(th, 368, 234, "reads .md .txt .docx", 12, "ink", mono=True))
    body.append(text(th, 368, 258, "keeps table cells", 12, "ink", mono=True))
    body.append(text(th, 368, 282, "counts document frequency", 12, "ink", mono=True))
    body.append(text(th, 368, 306, "openers = first 4 characters", 12, "ink", mono=True))
    body.append(text(th, 368, 334, "floor: 5 usable comments", 12, "muted", mono=True))
    body.append(text(th, 368, 354, "below that: exit 1, no files", 12, "muted", mono=True))

    body.append(arrow(th, 622, 265, 668, 265))

    body.append(text(th, 676, 156, "02 / PACK", 11, "muted", "500", mono=True, spacing=1.8))
    body.append(card(th, 676, 174, 276, 82))
    body.append(text(th, 696, 204, "stylepack.yaml", 15, "ink", "600", mono=True))
    body.append(text(th, 696, 228, "same facts, for programs", 12, "muted"))
    body.append(card(th, 676, 274, 276, 82))
    body.append(text(th, 696, 304, "stylecard.md", 15, "ink", "600", mono=True))
    body.append(text(th, 696, 328, "read it, delete what is not you", 12, "muted"))

    pills = [
        (48, 386, 300, "开头语  你是一个  10/18"),
        (364, 386, 300, "连接词  但是  10/18"),
        (680, 386, 272, "平均句长  23.3 字"),
    ]
    for x, y, pw, label in pills:
        body.append(
            f'<rect x="{x}" y="{y}" width="{pw}" height="32" rx="16" '
            f'fill="none" stroke="{th.line}"/>'
        )
        body.append(text(th, x + 16, y + 21, label, 12, "primary", mono=True))
    return svg(
        th,
        w,
        h,
        "TeachVox m1 workflow",
        "Eighteen synthetic past comments, twelve in Markdown and six in a docx table, go through teachvox style init and produce stylepack.yaml plus an editable stylecard.md. Extracted values shown are from the recorded fixture run.",
        "".join(body),
        animated=True,
    )


def workflow_mobile(th: Theme) -> str:
    w, h = 400, 820
    body = [figure_chrome(th, w, h, 210, 120)]
    body.append(text(th, 24, 40, "WORKFLOW / M1", 10, "muted", "500", mono=True, spacing=1.6))
    body.append(text(th, 24, 76, "18 comments in.", 23, "ink", "600"))
    body.append(text(th, 24, 104, "An editable pack out.", 23, "ink", "600"))

    body.append(text(th, 24, 142, "01 / CORPUS", 10, "muted", "500", mono=True, spacing=1.4))
    body.append(card(th, 24, 156, 352, 72))
    body.append(text(th, 40, 184, "synthetic_comments.md", 13, "ink", "600", mono=True))
    body.append(text(th, 40, 206, "12 comments · prose", 11, "muted"))
    body.append(card(th, 24, 240, 352, 72))
    body.append(text(th, 40, 268, "synthetic_comments.docx", 13, "ink", "600", mono=True))
    body.append(text(th, 40, 290, "6 comments · table cells", 11, "muted"))
    body.append(arrow(th, 200, 320, 200, 358))

    body.append(card(th, 24, 366, 352, 122))
    body.append(text(th, 40, 396, "$ teachvox style init", 14, "primary", "600", mono=True))
    body.append(text(th, 40, 422, "sentence split + frequency", 11, "ink", mono=True))
    body.append(text(th, 40, 442, "openers = first 4 characters", 11, "ink", mono=True))
    body.append(text(th, 40, 462, "floor: 5 usable comments", 11, "muted", mono=True))
    body.append(arrow(th, 200, 496, 200, 534))

    body.append(card(th, 24, 542, 168, 72))
    body.append(text(th, 40, 570, "stylepack.yaml", 12, "ink", "600", mono=True))
    body.append(text(th, 40, 592, "for programs", 10, "muted"))
    body.append(card(th, 208, 542, 168, 72))
    body.append(text(th, 224, 570, "stylecard.md", 12, "ink", "600", mono=True))
    body.append(text(th, 224, 592, "for you to edit", 10, "muted"))

    rows = [
        "开头语  你是一个  10/18",
        "连接词  但是  10/18",
        "平均句长  23.3 字",
        "收尾语  老师相信你  2/18",
    ]
    for i, label in enumerate(rows):
        y = 656 + i * 30
        body.append(
            f'<rect x="24" y="{y - 18}" width="352" height="26" rx="13" '
            f'fill="none" stroke="{th.line}"/>'
        )
        body.append(text(th, 38, y, label, 11, "primary", mono=True))
    body.append(text(th, 24, 796, "Fewer than 5 usable comments: exit 1, no files.", 10, "muted"))
    return svg(
        th,
        w,
        h,
        "TeachVox m1 workflow, narrow layout",
        "Narrow workflow: Markdown and docx corpus into style init, then stylepack.yaml and stylecard.md with the recorded extracted values.",
        "".join(body),
        animated=True,
    )


# -------------------------------------------------------------- architecture
def architecture_desktop(th: Theme) -> str:
    w, h = 1000, 540
    body = [figure_chrome(th, w, h, 720, 210)]
    body.append(text(th, 48, 44, "ARCHITECTURE / V0.1.0", 11, "muted", "500", mono=True, spacing=2.2))
    body.append(text(th, 48, 82, "One process. One evidence gate.", 27, "ink", "600"))
    body.append(
        text(
            th,
            48,
            110,
            "Solid border: implemented in v0.1.0. Dashed: registered command, exits 2, writes nothing.",
            12,
            "muted",
        )
    )

    stages = [
        ("01 / CORPUS", ["18 old comments", ".md · .txt · .docx", "12 + 6 in a table"], False, "m1 · implemented"),
        ("02 / STYLE PACK", ["stylepack.yaml", "stylecard.md", "you delete what is not you"], False, "m1 · implemented"),
        ("03 / DRAFT", ["compose + check", "evidence per sentence", "not built yet"], True, "m3 · not implemented"),
        ("04 / GATE", ["cite.py", "unbound / dangling", "refuse that student"], False, "implemented + tested"),
        ("05 / EXPORT", ["评语册.xlsx / .docx", "single column + blocks", "not built yet"], True, "m4 · not implemented"),
    ]
    xs = [48, 238, 428, 618, 808]
    for i, (label, lines, dashed, status) in enumerate(stages):
        x = xs[i]
        body.append(text(th, x, 150, label, 10, "muted", "500", mono=True, spacing=1.4))
        body.append(card(th, x, 162, 160, 112, dashed=dashed))
        body.append(text(th, x + 16, 192, lines[0], 14, "ink", "600", mono=(i in (1, 3))))
        body.append(text(th, x + 16, 216, lines[1], 11, "muted"))
        body.append(text(th, x + 16, 236, lines[2], 11, "muted"))
        body.append(
            text(
                th,
                x + 16,
                260,
                status,
                10,
                "primary" if not dashed else "muted",
                "500" if not dashed else None,
            )
        )
    for i in range(4):
        solid = i < 2
        body.append(
            arrow(
                th,
                xs[i] + 162,
                218,
                xs[i + 1] - 2,
                218,
                accent=solid,
                dashed=not solid,
                animate=solid,
            )
        )

    # student records feed the draft stage
    body.append(card(th, 428, 340, 160, 82, dashed=True))
    body.append(text(th, 444, 366, "student records", 12, "ink", "600"))
    body.append(text(th, 444, 386, "records.jsonl · r1, r2", 10, "muted", mono=True))
    body.append(text(th, 444, 406, "m2 · not implemented", 10, "muted"))
    body.append(
        arrow(th, 508, 340, 508, 278, accent=False, dashed=True, animate=False)
    )

    body.append(
        f'<rect x="48" y="446" width="14" height="10" rx="2" fill="{th.panel}" stroke="{th.line}"/>'
    )
    body.append(text(th, 70, 456, "implemented in v0.1.0", 11, "muted"))
    body.append(
        f'<rect x="228" y="446" width="14" height="10" rx="2" fill="{th.panel}" '
        f'stroke="{th.line}" stroke-dasharray="4 4"/>'
    )
    body.append(text(th, 250, 456, "registered stub: exit 2, no output", 11, "muted"))
    body.append(
        text(
            th,
            48,
            492,
            "The gate is shipped now because m3 and m4 must both call the same check, not write it twice.",
            12,
            "muted",
        )
    )
    body.append(
        text(th, 48, 514, "One Python process. No service, no database, no account.", 12, "muted")
    )
    return svg(
        th,
        w,
        h,
        "TeachVox module map",
        "Pipeline from eighteen old comments through style init and stylepack.yaml, then the evidence gate cite.py; compose, records and export are registered stubs that exit with code 2.",
        "".join(body),
        animated=True,
    )


def architecture_mobile(th: Theme) -> str:
    w, h = 400, 840
    body = [figure_chrome(th, w, h, 210, 130)]
    body.append(text(th, 24, 40, "ARCHITECTURE / V0.1.0", 10, "muted", "500", mono=True, spacing=1.6))
    body.append(text(th, 24, 76, "One process.", 23, "ink", "600"))
    body.append(text(th, 24, 104, "One evidence gate.", 23, "ink", "600"))
    body.append(text(th, 24, 132, "Solid: shipped. Dashed: exit 2, no output.", 10, "muted"))

    nodes = [
        ("18 old comments", ".md / .txt / .docx", "12 + 6 in a table", "m1 · implemented", False),
        ("stylepack.yaml", "stylecard.md", "you edit the card", "m1 · implemented", False),
        ("compose + check", "evidence per sentence", "input: records.jsonl · m2", "m3 · not implemented", True),
        ("cite.py gate", "unbound / dangling", "refuse that student", "implemented + tested", False),
        ("评语册.xlsx / .docx", "single column + blocks", "not built yet", "m4 · not implemented", True),
    ]
    y = 158
    for i, (name, sub1, sub2, status, dashed) in enumerate(nodes):
        body.append(card(th, 24, y, 352, 86, dashed=dashed))
        body.append(text(th, 40, y + 26, name, 13, "ink", "600", mono=(i in (1, 3))))
        body.append(text(th, 40, y + 46, sub1, 10, "muted", mono=True))
        body.append(text(th, 40, y + 62, sub2, 10, "muted"))
        body.append(text(th, 40, y + 78, status, 10, "primary" if not dashed else "muted"))
        if i < 4:
            body.append(arrow(th, 200, y + 86, 200, y + 108, accent=not dashed, dashed=dashed, animate=not dashed))
        y += 110

    body.append(text(th, 24, 736, "The same cite.py check will run in m3 and m4.", 10, "muted"))
    body.append(text(th, 24, 758, "No service, no database, no account.", 10, "muted"))
    body.append(text(th, 24, 792, "v0.1.0 stops at the style pack.", 11, "primary", "500"))
    return svg(
        th,
        w,
        h,
        "TeachVox module map, narrow layout",
        "Narrow module map: style init and style show are implemented, cite.py is implemented and tested, records/compose/check/export are dashed stubs.",
        "".join(body),
        animated=True,
    )


# --------------------------------------------------------------- integration
def integration_desktop(th: Theme) -> str:
    w, h = 1000, 470
    body = [figure_chrome(th, w, h, 250, 160)]
    body.append(text(th, 48, 44, "INTEGRATION / LOCAL FILES", 11, "muted", "500", mono=True, spacing=2.2))
    body.append(text(th, 48, 82, "Everything runs where the records already are.", 26, "ink", "600"))
    body.append(
        text(th, 48, 110, "No account, no upload, no API key in v0.1.0.", 12, "muted")
    )

    body.append(
        f'<rect x="48" y="134" width="904" height="268" rx="18" fill="none" '
        f'stroke="{th.line}" stroke-width="1.2"/>'
    )
    body.append(text(th, 68, 160, "YOUR MACHINE", 10, "muted", "500", mono=True, spacing=2))

    body.append(card(th, 68, 178, 248, 72))
    body.append(text(th, 86, 204, "past comments", 13, "ink", "600"))
    body.append(text(th, 86, 226, ".md / .txt / .docx", 10, "muted", mono=True))
    body.append(text(th, 86, 242, "10–20 per teacher", 10, "muted"))
    body.append(card(th, 68, 266, 248, 72, dashed=True))
    body.append(text(th, 86, 292, "student records", 13, "ink", "600"))
    body.append(text(th, 86, 314, "CSV / XLSX → records.jsonl", 10, "muted", mono=True))
    body.append(text(th, 86, 330, "m2 · not implemented", 10, "muted"))

    body.append(card(th, 350, 178, 268, 160))
    body.append(text(th, 368, 206, "teachvox CLI", 15, "primary", "600", mono=True))
    body.append(text(th, 368, 232, "style init · style show", 11, "ink", mono=True))
    body.append(text(th, 368, 252, "m1 · implemented", 10, "muted"))
    body.append(text(th, 368, 280, "records / compose", 11, "ink", mono=True))
    body.append(text(th, 368, 300, "check / export", 11, "ink", mono=True))
    body.append(text(th, 368, 320, "m2–m4 · exit 2", 10, "muted"))

    body.append(card(th, 654, 178, 274, 72))
    body.append(text(th, 672, 204, "style/", 14, "ink", "600", mono=True))
    body.append(text(th, 672, 226, "stylepack.yaml + stylecard.md", 10, "muted"))
    body.append(card(th, 654, 266, 274, 72, dashed=True))
    body.append(text(th, 672, 292, "评语册.xlsx / 评语册.docx", 12, "ink", "600"))
    body.append(text(th, 672, 314, "one column + per-student blocks", 10, "muted"))
    body.append(text(th, 672, 330, "m4 · not implemented", 10, "muted"))

    body.append(arrow(th, 316, 214, 346, 214))
    body.append(arrow(th, 316, 302, 346, 302, dashed=True, animate=False))
    body.append(arrow(th, 618, 214, 650, 214))
    body.append(arrow(th, 618, 302, 650, 302, dashed=True, animate=False))

    badges = ["no account", "no cloud sync", "no network request in v0.1.0"]
    x = 68
    for label in badges:
        width = 30 + len(label) * 7.2
        body.append(
            f'<rect x="{x}" y="356" width="{width}" height="28" rx="14" '
            f'fill="none" stroke="{th.line}"/>'
        )
        body.append(text(th, x + 14, 375, label, 10, "primary", mono=True))
        x += width + 12

    body.append(
        text(
            th,
            48,
            438,
            "m3 plans your own OpenAI-compatible endpoint; the key is read from an environment variable.",
            12,
            "muted",
        )
    )
    return svg(
        th,
        w,
        h,
        "TeachVox local boundary",
        "Inputs and outputs inside the teacher's machine: past comments and student records in, style pack and later comment-book files out. No account or cloud in the path.",
        "".join(body),
        animated=True,
    )


def integration_mobile(th: Theme) -> str:
    w, h = 400, 760
    body = [figure_chrome(th, w, h, 210, 120)]
    body.append(text(th, 24, 40, "INTEGRATION / LOCAL", 10, "muted", "500", mono=True, spacing=1.6))
    body.append(text(th, 24, 76, "Runs where the", 23, "ink", "600"))
    body.append(text(th, 24, 104, "records already are.", 23, "ink", "600"))
    body.append(text(th, 24, 132, "No account. No upload. No API key.", 10, "muted"))

    body.append(
        f'<rect x="24" y="150" width="352" height="470" rx="16" fill="none" '
        f'stroke="{th.line}" stroke-width="1.2"/>'
    )
    body.append(text(th, 42, 174, "YOUR MACHINE", 10, "muted", "500", mono=True, spacing=1.8))

    body.append(card(th, 42, 188, 316, 66))
    body.append(text(th, 58, 212, "past comments", 12, "ink", "600"))
    body.append(text(th, 58, 232, ".md / .txt / .docx · 10–20", 10, "muted", mono=True))
    body.append(card(th, 42, 268, 316, 66, dashed=True))
    body.append(text(th, 58, 292, "student records · m2", 12, "ink", "600"))
    body.append(text(th, 58, 312, "CSV / XLSX → records.jsonl", 10, "muted", mono=True))
    body.append(arrow(th, 200, 334, 200, 360))

    body.append(card(th, 42, 368, 316, 92))
    body.append(text(th, 58, 394, "teachvox CLI", 13, "primary", "600", mono=True))
    body.append(text(th, 58, 416, "style init · style show · m1", 10, "ink", mono=True))
    body.append(text(th, 58, 436, "records / compose / check / export", 10, "ink", mono=True))
    body.append(text(th, 58, 452, "m2–m4 · exit 2", 10, "muted"))
    body.append(arrow(th, 200, 460, 200, 486))

    body.append(card(th, 42, 494, 316, 62))
    body.append(text(th, 58, 518, "style/", 12, "ink", "600", mono=True))
    body.append(text(th, 58, 538, "stylepack.yaml + stylecard.md", 10, "muted"))
    body.append(card(th, 42, 566, 316, 42, dashed=True))
    body.append(text(th, 58, 592, "评语册.xlsx / .docx · m4", 10, "muted"))

    body.append(text(th, 24, 656, "m3: your own OpenAI-compatible endpoint,", 10, "muted"))
    body.append(text(th, 24, 674, "key read from an environment variable only.", 10, "muted"))
    body.append(text(th, 24, 714, "v0.1.0 calls no model and makes no request.", 10, "primary"))
    return svg(
        th,
        w,
        h,
        "TeachVox local boundary, narrow layout",
        "Narrow integration figure: local inputs, CLI, style pack and later comment-book exports inside the teacher's machine.",
        "".join(body),
        animated=True,
    )


# --------------------------------------------------------------- demo stills
def demo_files(th: Theme) -> str:
    w, h = 760, 300
    body = [figure_chrome(th, w, h, 540, 120)]
    body.append(text(th, 32, 44, "STEP 1 / READ THE CORPUS", 10, "muted", "500", mono=True, spacing=1.4))
    body.append(card(th, 32, 70, 250, 74))
    body.append(text(th, 50, 98, "synthetic_comments.md", 13, "ink", "600", mono=True))
    body.append(text(th, 50, 122, "12 comments · prose", 10, "muted"))
    body.append(card(th, 32, 156, 250, 74))
    body.append(text(th, 50, 184, "synthetic_comments.docx", 13, "ink", "600", mono=True))
    body.append(text(th, 50, 208, "6 comments · table cells", 10, "muted"))
    body.append(arrow(th, 292, 150, 336, 150))
    body.append(card(th, 344, 88, 384, 128))
    body.append(text(th, 366, 126, "18", 40, "primary", "600", mono=True))
    body.append(text(th, 414, 118, "usable comments", 15, "ink", "600"))
    body.append(text(th, 414, 140, "2 files · 12 + 6 in a .docx table", 11, "muted"))
    body.append(text(th, 366, 180, "sp_1a52274e", 12, "ink", mono=True))
    body.append(text(th, 366, 200, "skipped: 15 short fragments, 0 duplicates", 10, "muted"))
    return svg(
        th,
        w,
        h,
        "Recorded run step 1",
        "Markdown file with twelve comments and a docx table with six comments yield eighteen usable samples across two files.",
        "".join(body),
        animated=True,
    )


def demo_pack(th: Theme) -> str:
    w, h = 760, 300
    body = [figure_chrome(th, w, h, 560, 110)]
    body.append(text(th, 32, 44, "STEP 2 / READ THE PACK", 10, "muted", "500", mono=True, spacing=1.4))
    body.append(text(th, 32, 76, "style pack sp_1a52274e", 17, "primary", "600", mono=True))
    body.append(text(th, 32, 98, "18 条样本 / 2 个文件 · 2026-12-10T21:08:56+00:00", 10, "muted", mono=True))
    facts = [
        ("人称", "第二人称"),
        ("平均句长", "23.3 字"),
        ("开头语", "你是一个 10/18"),
        ("连接词", "但是 10/18"),
        ("收尾语", "老师相信你 2/18"),
        ("口头禅", "老师希望你继续加油 2/18"),
    ]
    for i, (label, value) in enumerate(facts):
        col, row = i % 2, i // 2
        x = 32 + col * 356
        y = 128 + row * 50
        body.append(card(th, x, y, 340, 40, rx=8))
        body.append(text(th, x + 14, y + 25, label, 10, "muted"))
        body.append(text(th, x + 92, y + 25, value, 11, "ink", mono=True))
    body.append(text(th, 32, 288, "禁语：未提供；用 --banned <文件> 加入，一行一条", 9, "muted"))
    return svg(
        th,
        w,
        h,
        "Recorded run step 2",
        "The style pack readout: person second person, average sentence length 23.3 characters, opener 你是一个 in 10 of 18 comments, connector 但是 in 10 of 18, closer and signature phrase counts.",
        "".join(body),
        animated=True,
    )


def demo_thin(th: Theme) -> str:
    w, h = 760, 300
    body = [figure_chrome(th, w, h, 540, 120)]
    body.append(text(th, 32, 44, "STEP 3 / TOO THIN", 10, "muted", "500", mono=True, spacing=1.4))
    body.append(card(th, 32, 78, 238, 108))
    body.append(text(th, 50, 116, "3", 40, "primary", "600", mono=True))
    body.append(text(th, 88, 108, "usable comments", 13, "ink", "600"))
    body.append(text(th, 88, 128, "from one short file", 10, "muted"))
    body.append(text(th, 50, 166, "minimum: 5", 11, "muted", mono=True))
    body.append(
        f'<line x1="50" y1="174" x2="252" y2="174" stroke="{th.line}" '
        'stroke-width="1.2"/>'
    )
    body.append(arrow(th, 286, 132, 330, 132, accent=False, dashed=True, animate=False))
    body.append(card(th, 338, 78, 390, 108))
    body.append(text(th, 360, 114, "错误：只抽取到 3 条可用的历史评语，", 12, "ink"))
    body.append(text(th, 360, 136, "至少需要 5 条。", 12, "ink"))
    body.append(text(th, 360, 166, "exit 1 · no file written", 12, "primary", "600", mono=True))
    body.append(text(th, 32, 232, "Fewer than five usable comments fails instead of returning an empty pack.", 11, "muted"))
    body.append(text(th, 32, 256, "Skipped cells and fragments are counted, not silently treated as corpus.", 11, "muted"))
    return svg(
        th,
        w,
        h,
        "Recorded run step 3",
        "A three-comment corpus is below the five-comment floor: the command prints an error, exits with code 1 and writes no files.",
        "".join(body),
        animated=True,
    )


def demo_stub(th: Theme) -> str:
    w, h = 760, 300
    body = [figure_chrome(th, w, h, 520, 120)]
    body.append(text(th, 32, 44, "STEP 4 / NOT IMPLEMENTED", 10, "muted", "500", mono=True, spacing=1.4))
    body.append(card(th, 32, 78, 226, 108))
    body.append(text(th, 50, 116, "teachvox compose", 14, "ink", "600", mono=True))
    body.append(text(th, 50, 140, "registered in the CLI", 10, "muted"))
    body.append(text(th, 50, 160, "--help works", 10, "muted", mono=True))
    body.append(text(th, 50, 176, "execution does not", 10, "muted"))
    body.append(arrow(th, 274, 132, 318, 132, accent=False, dashed=True, animate=False))
    body.append(card(th, 326, 78, 402, 108, dashed=True))
    body.append(text(th, 348, 112, "m3_compose_bound_comments", 13, "ink", "600", mono=True))
    body.append(text(th, 348, 136, "Not implemented in v0.1.0.", 10, "muted", mono=True))
    body.append(text(th, 348, 166, "exit 2 · no file written", 12, "primary", "600", mono=True))
    body.append(text(th, 32, 232, "records / compose / check / export are the same: registered, honest, code 2.", 11, "muted"))
    body.append(text(th, 32, 256, "v0.1.0 does not claim to write comments.", 11, "muted"))
    return svg(
        th,
        w,
        h,
        "Recorded run step 4",
        "Calling teachvox compose prints that the command belongs to m3, exits with code 2 and writes no files.",
        "".join(body),
        animated=True,
    )


BUILDERS = {
    "scene": scene,
    "workflow": (workflow_desktop, workflow_mobile),
    "architecture": (architecture_desktop, architecture_mobile),
    "integration": (integration_desktop, integration_mobile),
    "demo-1": demo_files,
    "demo-2": demo_pack,
    "demo-3": demo_thin,
    "demo-4": demo_stub,
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--palette", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    palette = json.loads(pathlib.Path(args.palette).read_text(encoding="utf-8"))
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    written = []

    def write(name: str, content: str) -> None:
        (out / name).write_text(content + "\n", encoding="utf-8")
        written.append(name)

    for theme_name in ("dark", "light"):
        th = Theme(palette, theme_name)
        write(f"scene-{theme_name}.svg", BUILDERS["scene"](th))
        for group in ("workflow", "architecture", "integration"):
            desktop, mobile = BUILDERS[group]
            write(f"{group}-{theme_name}.svg", desktop(th))
            write(f"{group}-mobile-{theme_name}.svg", mobile(th))
        for step in ("demo-1", "demo-2", "demo-3", "demo-4"):
            write(f"{step}-{theme_name}.svg", BUILDERS[step](th))

    print(f"palette {palette['id']}")
    for name in written:
        print(f"  {name}")


if __name__ == "__main__":
    main()
