"""
Draws the hand-drawn ("Excalidraw style") cheat sheets for every Node.js day.

Run from the repo root:
    python3 NodeJS/sketches/make_sketches.py

It reads the day specs in specs.py and writes one SVG per day into this folder.
The Kalam font (SIL Open Font License, see fonts/OFL.txt) is embedded inside each
SVG, so the sheets look hand-written on GitHub without loading anything.

Spec format (see specs.py):
    {
      "file": "01-what-is-node-and-npm",
      "day": 1,
      "title": "What Node is + npm",
      "sub": "one line under the title",
      "flow": {"label": "...", "steps": ["a", "b", "c"]},   # optional arrow chain
      "cards": [
          {"t": "Card title", "c": "yellow", "l": ["line", "!highlighted line", "$code line"]},
      ],
      "tip": "sticky note at the bottom",
    }
Line prefixes: "!" = marker highlight, "$" = code (monospace), "-" = bullet.
"""

import base64
import os
import random
from xml.sax.saxutils import escape

from specs import SPECS

HERE = os.path.dirname(os.path.abspath(__file__))

W = 1200
PAD = 40
GAP = 28
COL_W = (W - 2 * PAD - GAP) // 2
LINE_H = 28
CHAR_W = 9.6       # rough width of one Kalam character at 19px
CODE_CHAR_W = 10.2  # monospace at 17px

COLORS = {
    "yellow": ("#fff3bf", "#f08c00"),
    "blue": ("#d0ebff", "#1971c2"),
    "green": ("#d3f9d8", "#2f9e44"),
    "pink": ("#ffdeeb", "#c2255c"),
    "purple": ("#e5dbff", "#6741d9"),
    "orange": ("#ffe8cc", "#e8590c"),
    "red": ("#ffe3e3", "#e03131"),
    "teal": ("#c3fae8", "#0c8599"),
    "gray": ("#f1f3f5", "#495057"),
}
CYCLE = ["yellow", "blue", "green", "pink", "purple", "orange", "teal", "red"]


def font_css():
    def b64(name):
        with open(os.path.join(HERE, "fonts", name), "rb") as f:
            return base64.b64encode(f.read()).decode()

    return (
        "@font-face{font-family:'KalamE';font-weight:400;"
        f"src:url(data:font/woff2;base64,{b64('Kalam-Regular-subset.woff2')}) format('woff2');}}"
        "@font-face{font-family:'KalamE';font-weight:700;"
        f"src:url(data:font/woff2;base64,{b64('Kalam-Bold-subset.woff2')}) format('woff2');}}"
        ".h{font-family:'KalamE','Comic Sans MS',cursive;}"
        ".m{font-family:'Cascadia Code','Fira Code',Consolas,Menlo,monospace;}"
    )


class Pen:
    """Makes slightly wobbly lines so shapes look hand-drawn."""

    def __init__(self, seed):
        self.r = random.Random(seed)

    def j(self, a=1.8):
        return self.r.uniform(-a, a)

    def line(self, x1, y1, x2, y2, amp=1.6):
        mx = (x1 + x2) / 2 + self.j(amp * 1.5)
        my = (y1 + y2) / 2 + self.j(amp * 1.5)
        return (f"M{x1 + self.j(amp):.1f},{y1 + self.j(amp):.1f} "
                f"Q{mx:.1f},{my:.1f} {x2 + self.j(amp):.1f},{y2 + self.j(amp):.1f}")

    def rect(self, x, y, w, h, stroke, fill=None, sw=2.2):
        out = []
        if fill:
            pts = [(x + self.j(3), y + self.j(3)), (x + w + self.j(3), y + self.j(3)),
                   (x + w + self.j(3), y + h + self.j(3)), (x + self.j(3), y + h + self.j(3))]
            d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts) + " Z"
            out.append(f'<path d="{d}" fill="{fill}" stroke="none"/>')
        for _ in range(2):  # two passes = sketchy double line
            d = " ".join([
                self.line(x, y, x + w, y), self.line(x + w, y, x + w, y + h),
                self.line(x + w, y + h, x, y + h), self.line(x, y + h, x, y),
            ])
            out.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" '
                       f'stroke-linecap="round" stroke-linejoin="round"/>')
        return "\n".join(out)

    def arrow(self, x1, y1, x2, y2, stroke="#343a40"):
        out = []
        for _ in range(2):
            out.append(f'<path d="{self.line(x1, y1, x2, y2, 1.2)}" fill="none" '
                       f'stroke="{stroke}" stroke-width="2.2" stroke-linecap="round"/>')
        # arrow head (pointing right or down, based on direction)
        if abs(x2 - x1) >= abs(y2 - y1):
            s = 1 if x2 > x1 else -1
            hd = f"M{x2 - 12 * s},{y2 - 8} L{x2},{y2} L{x2 - 12 * s},{y2 + 8}"
        else:
            s = 1 if y2 > y1 else -1
            hd = f"M{x2 - 8},{y2 - 12 * s} L{x2},{y2} L{x2 + 8},{y2 - 12 * s}"
        out.append(f'<path d="{hd}" fill="none" stroke="{stroke}" stroke-width="2.4" '
                   f'stroke-linecap="round" stroke-linejoin="round"/>')
        return "\n".join(out)

    def underline(self, x, y, w, stroke):
        d = f"M{x},{y} C{x + w * 0.3},{y + 6 + self.j(2)} {x + w * 0.7},{y - 4 + self.j(2)} {x + w},{y + 2}"
        return (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="5" '
                f'stroke-linecap="round" opacity="0.55"/>')


def wrap(text, max_chars):
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= max_chars:
            cur = (cur + " " + w) if cur else w
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


def layout_lines(raw_lines, width):
    """Turns spec lines into (kind, text, indent) rows that fit the card."""
    rows = []
    for raw in raw_lines:
        kind, text = "text", raw
        if raw.startswith("!"):
            kind, text = "mark", raw[1:].strip()
        elif raw.startswith("$"):
            kind, text = "code", raw[1:].rstrip()
        elif raw.startswith("-"):
            kind, text = "bullet", raw[1:].strip()
        if kind == "code":
            limit = int((width - 40) / CODE_CHAR_W)
            parts = [text] if len(text) <= limit else wrap(text.strip(), limit)
            for i, part in enumerate(parts):
                rows.append((kind, part, 0 if i == 0 else 1))
        else:
            indent = 22 if kind == "bullet" else 0
            parts = wrap(text, int((width - 40 - indent) / CHAR_W))
            for i, part in enumerate(parts):
                rows.append((kind if i == 0 else ("bulletcont" if kind == "bullet" else kind), part, 0))
    return rows


def card_svg(pen, x, y, w, card, color_name):
    fill, stroke = COLORS[color_name]
    rows = layout_lines(card["l"], w)
    h = 62 + LINE_H * len(rows) + 10
    out = [pen.rect(x, y, w, h, stroke, fill)]
    out.append(f'<text x="{x + 20}" y="{y + 38}" class="h" font-size="25" font-weight="700" '
               f'fill="{stroke}">{escape(card["t"])}</text>')
    ty = y + 38 + 36
    for kind, text, cont in rows:
        tx = x + 22
        if kind == "mark":
            tw = min(len(text) * CHAR_W + 12, w - 30)
            out.append(f'<path d="M{tx - 4},{ty - 17} L{tx + tw},{ty - 19 + pen.j(1.5)} '
                       f'L{tx + tw + pen.j(2)},{ty + 6} L{tx - 6},{ty + 7} Z" fill="#ffec99" opacity="0.9"/>')
        if kind == "bullet":
            out.append(f'<circle cx="{tx + 6}" cy="{ty - 6}" r="3.6" fill="{stroke}"/>')
        if kind in ("bullet", "bulletcont"):
            tx += 22
        if kind == "code":
            out.append(f'<rect x="{x + 16}" y="{ty - 20}" width="{w - 32}" height="{LINE_H}" '
                       f'rx="4" fill="#ffffff" opacity="0.65"/>')
            out.append(f'<text x="{tx + (14 if cont else 0)}" y="{ty}" class="m" font-size="17" '
                       f'fill="#212529" xml:space="preserve">{escape(text)}</text>')
        else:
            weight = ' font-weight="700"' if kind == "mark" else ""
            out.append(f'<text x="{tx}" y="{ty}" class="h" font-size="20"{weight} '
                       f'fill="#212529">{escape(text)}</text>')
        ty += LINE_H
    return "\n".join(out), h


def flow_svg(pen, y, flow):
    steps = flow["steps"]
    n = len(steps)
    label_h = 34 if flow.get("label") else 0
    avail = W - 2 * PAD
    arrow_w = 44
    box_w = (avail - arrow_w * (n - 1)) / n
    max_chars = max(4, int((box_w - 16) / CHAR_W))
    wrapped = [wrap(s, max_chars) for s in steps]
    box_h = 34 + 26 * max(len(w) for w in wrapped)
    out = []
    if flow.get("label"):
        out.append(f'<text x="{PAD}" y="{y + 22}" class="h" font-size="22" font-weight="700" '
                   f'fill="#495057">{escape(flow["label"])}</text>')
    by = y + label_h
    for i, lines in enumerate(wrapped):
        bx = PAD + i * (box_w + arrow_w)
        c = CYCLE[i % len(CYCLE)]
        out.append(pen.rect(bx, by, box_w, box_h, COLORS[c][1], COLORS[c][0]))
        longest = max(len(ln) for ln in lines)
        fs = min(20, int(20 * (box_w - 14) / (longest * CHAR_W))) if longest else 20
        start = by + box_h / 2 - (len(lines) - 1) * 13 + 7
        for k, ln in enumerate(lines):
            out.append(f'<text x="{bx + box_w / 2}" y="{start + k * 26}" class="h" font-size="{fs}" '
                       f'font-weight="700" text-anchor="middle" fill="#212529">{escape(ln)}</text>')
        if i < n - 1:
            ax = bx + box_w + 6
            out.append(pen.arrow(ax, by + box_h / 2, ax + arrow_w - 12, by + box_h / 2))
    return "\n".join(out), label_h + box_h


def build(spec):
    pen = Pen(spec["day"] * 7919)
    parts = []
    # title
    title = f"Day {spec['day']}: {spec['title']}"
    parts.append(f'<text x="{PAD}" y="70" class="h" font-size="44" font-weight="700" '
                 f'fill="#1e1e1e">{escape(title)}</text>')
    parts.append(pen.underline(PAD, 84, min(len(title) * 21, W - 2 * PAD), "#f08c00"))
    y = 100
    if spec.get("sub"):
        parts.append(f'<text x="{PAD}" y="{y + 30}" class="h" font-size="22" fill="#495057">'
                     f'{escape(spec["sub"])}</text>')
        y += 50
    y += 16
    if spec.get("flow"):
        svg, h = flow_svg(pen, y, spec["flow"])
        parts.append(svg)
        y += h + 30
    # two-column masonry
    col_y = [y, y]
    for i, card in enumerate(spec["cards"]):
        col = 0 if col_y[0] <= col_y[1] else 1
        if card.get("wide"):
            col = 0
            top = max(col_y)
            svg, h = card_svg(pen, PAD, top, W - 2 * PAD, card, card.get("c", CYCLE[i % len(CYCLE)]))
            parts.append(svg)
            col_y = [top + h + GAP, top + h + GAP]
            continue
        x = PAD + col * (COL_W + GAP)
        svg, h = card_svg(pen, x, col_y[col], COL_W, card, card.get("c", CYCLE[i % len(CYCLE)]))
        parts.append(svg)
        col_y[col] += h + GAP
    y = max(col_y)
    if spec.get("tip"):
        rows = wrap(spec["tip"], int((W - 2 * PAD - 120) / CHAR_W))
        h = 30 + 28 * len(rows)
        parts.append(pen.rect(PAD + 30, y, W - 2 * PAD - 60, h, "#e8590c", "#fff9db"))
        for k, r in enumerate(rows):
            prefix = "Tip: " if k == 0 else ""
            parts.append(f'<text x="{PAD + 54}" y="{y + 36 + k * 28}" class="h" font-size="21" '
                         f'font-weight="{700 if k == 0 else 400}" fill="#212529">{escape(prefix + r)}</text>')
        y += h + 20
    height = int(y + 20)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" '
            f'viewBox="0 0 {W} {height}">\n<style>{CSS}</style>\n'
            f'<rect width="{W}" height="{height}" fill="#fffdf7"/>\n' + "\n".join(parts) + "\n</svg>\n")


CSS = font_css()

if __name__ == "__main__":
    for spec in SPECS:
        path = os.path.join(HERE, spec["file"] + ".svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(build(spec))
        print("wrote", os.path.relpath(path))
