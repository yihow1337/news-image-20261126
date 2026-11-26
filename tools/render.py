#!/usr/bin/env python3
"""Render entry.png: the world news of Thursday 26 November 2026 in one image.

Run locally (Pillow required) from the repository root:

    python3 tools/render.py

It writes entry.png (committed, 1024x1024) and preview_300.png (gitignored,
a 300px downscale used to check that the image still reads when small).

Every story shown is sourced in NOTES.md and dated 26 November 2026.
"""

from __future__ import annotations

import math
import os

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- canvas ----

SIZE = 1024
SS = 2  # supersample factor; the whole canvas is drawn at 2x then downscaled
W = SIZE * SS

BG = (9, 11, 15)
INK = (255, 255, 255)
DIM = (150, 160, 176)

FONT_DIR = "/usr/share/fonts/truetype/sand-box/google"
ANTON = f"{FONT_DIR}/Anton/Anton-Regular.ttf"
BEBAS = f"{FONT_DIR}/Bebas Neue/BebasNeue-Regular.ttf"
SANS = f"{FONT_DIR}/Source Sans 3/SourceSans3-VariableFont_wght.ttf"


def anton(px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(ANTON, px * SS)


def bebas(px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(BEBAS, px * SS)


def sans(px: int, weight: int = 700) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(SANS, px * SS)
    try:
        f.set_variation_by_axes([weight])
    except OSError:
        pass
    return f


# ------------------------------------------------------------- text help ----


def text_w(d: ImageDraw.ImageDraw, s: str, font) -> int:
    return int(d.textlength(s, font=font))


def fit_one_line(d, s: str, maker, max_w_px: int, hi: int, lo: int):
    """Largest font from `maker` that fits `s` on a single line."""
    for px in range(hi, lo - 1, -1):
        f = maker(px)
        if text_w(d, s, f) <= max_w_px * SS:
            return f, px
    return maker(lo), lo


def wrap_at(d, s: str, font, max_w_px: int):
    """Greedy word wrap; returns the lines or None if a single word is too wide."""
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if text_w(d, trial, font) <= max_w_px * SS:
            cur = trial
        else:
            if not cur:
                return None
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_block(d, s: str, maker, max_w_px: int, max_lines: int, hi: int, lo: int):
    """Largest font that wraps `s` into at most `max_lines` lines."""
    for px in range(hi, lo - 1, -1):
        f = maker(px)
        lines = wrap_at(d, s, f, max_w_px)
        if lines and len(lines) <= max_lines:
            return f, px, lines
    f = maker(lo)
    return f, lo, wrap_at(d, s, f, max_w_px) or [s]


def draw_tracked(d, xy, s: str, font, fill, track_px: float = 0.0):
    """Draw text with manual letter tracking (in 1024-space pixels)."""
    x, y = xy[0] * SS, xy[1] * SS
    for ch in s:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + track_px * SS


# ----------------------------------------------------------- pictograms -----
# Each pictogram is drawn inside a square box: (x, y) top-left and side s,
# all in 1024-space pixels. Coordinates below are fractions of that box.


class Pen:
    """Tiny helper that maps 0..1 box coordinates to supersampled pixels."""

    def __init__(self, d, x: float, y: float, s: float):
        self.d, self.x, self.y, self.s = d, x, y, s

    def p(self, u: float, v: float):
        return ((self.x + u * self.s) * SS, (self.y + v * self.s) * SS)

    def line(self, pts, fill, w: float):
        self.d.line([self.p(*q) for q in pts], fill=fill, width=max(1, int(w * self.s * SS)),
                    joint="curve")

    def poly(self, pts, fill):
        self.d.polygon([self.p(*q) for q in pts], fill=fill)

    def rect(self, u0, v0, u1, v1, fill=None, outline=None, w: float = 0.0):
        box = [self.p(u0, v0), self.p(u1, v1)]
        self.d.rectangle(box, fill=fill, outline=outline,
                         width=max(1, int(w * self.s * SS)) if w else 0)

    def circle(self, u, v, r, fill=None, outline=None, w: float = 0.0):
        box = [self.p(u - r, v - r), self.p(u + r, v + r)]
        self.d.ellipse(box, fill=fill, outline=outline,
                       width=max(1, int(w * self.s * SS)) if w else 0)

    def arc(self, u0, v0, u1, v1, a0, a1, fill, w: float):
        self.d.arc([self.p(u0, v0), self.p(u1, v1)], a0, a1, fill=fill,
                   width=max(1, int(w * self.s * SS)))


def picto_riyadh(d, x, y, s, fg, bg):
    """Interception over a city: skyline, incoming trail, starburst."""
    p = Pen(d, x, y, s)
    # city skyline
    p.rect(0.04, 0.74, 0.22, 1.00, fill=fg)
    p.rect(0.26, 0.62, 0.42, 1.00, fill=fg)
    p.line([(0.34, 0.62), (0.34, 0.46)], fg, 0.035)   # mast
    p.rect(0.46, 0.80, 0.62, 1.00, fill=fg)
    p.poly([(0.68, 1.00), (0.78, 0.56), (0.88, 1.00)], fg)  # tapered tower
    cx, cy = 0.54, 0.24
    # incoming missile from the top left, trailing dashes
    for i in range(3):
        t = i * 0.075
        p.line([(0.02 + t, 0.02 + t * 0.62), (0.08 + t, 0.06 + t * 0.62)], fg, 0.05)
    # interceptor streaking up from the lower right
    for i in range(3):
        t = i * 0.075
        p.line([(0.98 - t, 0.74 - t * 1.05), (0.92 - t, 0.68 - t * 1.05)], fg, 0.05)
    # the burst where they meet: many thin spikes, not a cartoon star
    for k in range(16):
        a = math.radians(k * 22.5 + 11)
        r = 0.30 if k % 2 == 0 else 0.21
        p.poly([(cx + 0.055 * math.cos(a + 1.571), cy + 0.055 * math.sin(a + 1.571)),
                (cx + r * math.cos(a), cy + r * math.sin(a)),
                (cx - 0.055 * math.cos(a + 1.571), cy - 0.055 * math.sin(a + 1.571))],
               fg)
    p.circle(cx, cy, 0.105, fill=fg)


def picto_ukraine(d, x, y, s, fg, bg):
    """Drone diving on burning tanks."""
    p = Pen(d, x, y, s)
    # one wide storage tank, banded so it reads as a cylinder
    p.rect(0.04, 0.66, 0.70, 1.00, fill=fg)
    p.line([(0.04, 0.82), (0.70, 0.82)], bg, 0.05)
    # one big flame, clear of the tank rim so the two shapes stay separate
    p.poly([(0.16, 0.60), (0.27, 0.22), (0.35, 0.40), (0.45, 0.10),
            (0.55, 0.42), (0.62, 0.28), (0.63, 0.60)], fg)
    p.line([(0.04, 0.63), (0.70, 0.63)], bg, 0.06)
    # delta-wing drone diving in from the top right
    p.poly([(1.00, 0.00), (0.70, 0.26), (0.88, 0.30), (0.82, 0.46)], fg)


def picto_hongkong(d, x, y, s, fg, bg):
    """Burnt-out tower block and a white flower laid for the dead."""
    p = Pen(d, x, y, s)
    p.rect(0.10, 0.04, 0.54, 0.96, fill=fg)
    # window grid; the upper rows are scorched out (background colour)
    for row in range(8):
        for col in range(3):
            u0 = 0.16 + col * 0.125
            v0 = 0.11 + row * 0.105
            dark = row < 5
            p.rect(u0, v0, u0 + 0.082, v0 + 0.064, fill=bg if dark else fg)
    p.line([(0.04, 0.96), (0.98, 0.96)], fg, 0.035)
    # flower: six petals and a hollow centre
    cx, cy, pr = 0.76, 0.56, 0.095
    for k in range(6):
        a = math.radians(k * 60 - 90)
        p.circle(cx + 0.125 * math.cos(a), cy + 0.125 * math.sin(a), pr, fill=fg)
    p.circle(cx, cy, 0.062, fill=bg)
    p.line([(cx, cy + 0.17), (cx - 0.04, 0.94)], fg, 0.03)


def picto_storm(d, x, y, s, fg, bg):
    """Gale and a grounded parade balloon."""
    p = Pen(d, x, y, s)
    # a parade balloon, blown off its line
    p.circle(0.66, 0.36, 0.30, fill=fg)
    p.line([(0.52, 0.60), (0.34, 1.00)], fg, 0.045)
    p.line([(0.72, 0.65), (0.66, 1.00)], fg, 0.045)
    # gale blowing in from the left
    p.line([(0.00, 0.14), (0.30, 0.14)], fg, 0.055)
    p.line([(0.00, 0.40), (0.22, 0.40)], fg, 0.055)
    p.line([(0.00, 0.66), (0.26, 0.66)], fg, 0.055)
    p.line([(0.26, 0.14), (0.36, 0.06)], fg, 0.055)
    p.line([(0.18, 0.40), (0.28, 0.32)], fg, 0.055)


def picto_mine(d, x, y, s, fg, bg):
    """Flooded mine shaft with a rescue line down it."""
    p = Pen(d, x, y, s)
    # miner's helmet with a lamp, set to one side so it reads on its own
    p.d.pieslice([p.p(0.02, 0.06), p.p(0.36, 0.40)], 180, 360, fill=fg)
    p.rect(0.00, 0.21, 0.38, 0.28, fill=fg)
    p.circle(0.19, 0.15, 0.052, fill=bg)
    # the ground, broken by the mouth of the shaft
    p.line([(0.00, 0.37), (0.44, 0.37)], fg, 0.06)
    p.line([(0.92, 0.37), (1.00, 0.37)], fg, 0.06)
    # shaft walls going down
    p.rect(0.44, 0.37, 0.50, 1.00, fill=fg)
    p.rect(0.86, 0.37, 0.92, 1.00, fill=fg)
    # flood water filling the shaft, wavy at the top
    pts = []
    n = 14
    for i in range(n + 1):
        u = 0.50 + (0.36 * i / n)
        pts.append((u, 0.58 + 0.065 * math.sin(i * 1.05)))
    pts += [(0.86, 1.00), (0.50, 1.00)]
    p.poly(pts, fg)


# --------------------------------------------------------------- stories ----

LEAD = {
    "head": "HOUTHI MISSILES DOWNED OVER RIYADH",
    "kick": "EXPLOSIONS HEARD IN THE SAUDI CAPITAL",
    "tag": "SAUDI ARABIA / YEMEN",
    "color": (196, 32, 36),
    "picto": picto_riyadh,
}

STORIES = [
    {
        "head": "DRONES HIT UKRAINE, RUSSIAN REFINERIES BURN",
        "tag": "UKRAINE / RUSSIA",
        "color": (29, 94, 158),
        "picto": picto_ukraine,
    },
    {
        "head": "ONE YEAR SINCE HONG KONG FIRE KILLED 168",
        "tag": "HONG KONG",
        "color": (36, 112, 92),
        "picto": picto_hongkong,
    },
    {
        "head": "STORM MOVES MACY'S PARADE OFF THANKSGIVING",
        "tag": "UNITED STATES",
        "color": (92, 62, 156),
        "picto": picto_storm,
    },
    {
        "head": "SEARCH GOES ON IN FLOODED JAVA GOLD MINE",
        "tag": "INDONESIA",
        "color": (166, 104, 18),
        "picto": picto_mine,
    },
]


# ---------------------------------------------------------------- layout ----

M = 30                      # page margin
CW = SIZE - 2 * M           # content width
HEAD_TOP = 22
LEAD_H = 268                # the rest of the layout is measured from the header
STRIP_GAP = 13


def rounded(d, box, r, fill):
    d.rounded_rectangle([(box[0] * SS, box[1] * SS), (box[2] * SS, box[3] * SS)],
                        radius=int(r * SS), fill=fill)


def render() -> Image.Image:
    img = Image.new("RGB", (W, W), BG)
    d = ImageDraw.Draw(img)

    # ---- header: the date, as large and plain as possible
    label = sans(33, 800)
    draw_tracked(d, (M + 2, HEAD_TOP), "THE WORLD TODAY", label, DIM, 3.0)
    date_f, date_px = fit_one_line(d, "THURSDAY 26 NOVEMBER 2026", anton, CW, 108, 60)
    d.text((M * SS, (HEAD_TOP + 44) * SS), "THURSDAY 26 NOVEMBER 2026",
           font=date_f, fill=INK)
    rule_y = HEAD_TOP + 44 + int(date_px * 1.22)
    d.rectangle([(M * SS, rule_y * SS), ((SIZE - M) * SS, (rule_y + 5) * SS)],
                fill=(58, 64, 76))

    # ---- lead story
    LEAD_Y = rule_y + 24
    c = LEAD["color"]
    rounded(d, (M, LEAD_Y, SIZE - M, LEAD_Y + LEAD_H), 18, c)
    ps = 196
    LEAD["picto"](d, M + 24, LEAD_Y + (LEAD_H - ps) / 2, ps, INK, c)
    tx = M + 24 + ps + 28
    tw = SIZE - M - 26 - tx
    head_f, head_px, head_lines = fit_block(d, LEAD["head"], anton, tw, 2, 82, 46)
    kick_f, kick_px = fit_one_line(d, LEAD["kick"], bebas, tw, 50, 30)
    print(f"  lead {head_px}px / kicker {kick_px}px  {LEAD['head']}")
    lh = int(head_px * 1.04)
    block_h = lh * len(head_lines) + int(kick_px * 1.30)
    ty = LEAD_Y + (LEAD_H - block_h) / 2 - head_px * 0.14
    for ln in head_lines:
        d.text((tx * SS, ty * SS), ln, font=head_f, fill=INK)
        ty += lh
    d.text((tx * SS, (ty + kick_px * 0.22) * SS), LEAD["kick"], font=kick_f,
           fill=(255, 219, 219))

    # ---- supporting strips, sized to fill what is left above the bottom margin
    y = LEAD_Y + LEAD_H + 22
    strip_h = int(((SIZE - M - y) - STRIP_GAP * (len(STORIES) - 1)) / len(STORIES))
    STRIP_H = strip_h
    for st in STORIES:
        c = st["color"]
        rounded(d, (M, y, SIZE - M, y + STRIP_H), 16, c)
        ps = 104
        st["picto"](d, M + 18, y + (STRIP_H - ps) / 2, ps, INK, c)
        tx = M + 18 + ps + 26
        tw = SIZE - M - 24 - tx
        head_f, head_px = fit_one_line(d, st["head"], anton, tw, 62, 38)
        print(f"  headline {head_px:>3}px  {st['head']}")
        d.text((tx * SS, (y + (STRIP_H - head_px * 1.04) / 2 - head_px * 0.12) * SS),
               st["head"], font=head_f, fill=INK)
        y += STRIP_H + STRIP_GAP

    return img.resize((SIZE, SIZE), Image.LANCZOS)


def main() -> None:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    img = render()
    out = os.path.join(root, "entry.png")
    img.save(out, format="PNG", optimize=True)
    img.resize((300, 300), Image.LANCZOS).save(
        os.path.join(root, "preview_300.png"), format="PNG", optimize=True)
    print(f"{out}  {img.size[0]}x{img.size[1]}  {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
