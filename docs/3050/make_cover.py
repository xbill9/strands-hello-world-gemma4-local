"""Textless cover: two GPU cards race in two lanes; the larger two-fan card is near the finish, the small one halfway.

python3 docs/3050/make_cover.py     # writes docs/3050/devto-cover.<hash>.jpg and builder-cover.<hash>.jpg
"""

import hashlib
import math
import pathlib

from PIL import Image, ImageDraw

SURFACE = (26, 26, 25)
LANE = (36, 36, 34)
PAPER = (236, 233, 222)
MUTED = (128, 127, 120)
BLUE = (57, 135, 229)
BLUE_D = (38, 96, 168)
ORANGE = (217, 89, 38)
ORANGE_D = (160, 62, 24)
GOLD = (201, 162, 39)
FAN = (44, 44, 42)

S = 2
OUT = pathlib.Path(__file__).parent


def card(d, x, y, w, h, body, dark, fans, u):
    """A graphics card seen from the side: board, gold contacts, bracket, fans."""
    r = 14 * u
    d.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=body)
    pins = int(w / (22 * u))
    for i in range(pins):
        px = x + 30 * u + i * 22 * u
        if px + 12 * u > x + w - 30 * u:
            break
        d.rectangle([px, y + h, px + 12 * u, y + h + 16 * u], fill=GOLD)
    d.rectangle([x + w, y - 8 * u, x + w + 18 * u, y + h + 8 * u], fill=MUTED)
    fr = h * 0.36
    for i in range(fans):
        cx = x + w - (fr + 24 * u) - i * (2 * fr + 24 * u)
        cy = y + h / 2
        d.ellipse(
            [cx - fr - 8 * u, cy - fr - 8 * u, cx + fr + 8 * u, cy + fr + 8 * u],
            fill=dark,
        )
        d.ellipse([cx - fr, cy - fr, cx + fr, cy + fr], fill=FAN)
        for k in range(6):
            a = k * math.pi / 3
            d.line(
                [cx, cy, cx + fr * 0.85 * math.cos(a), cy + fr * 0.85 * math.sin(a)],
                fill=MUTED,
                width=int(6 * u),
            )
        d.ellipse([cx - 10 * u, cy - 10 * u, cx + 10 * u, cy + 10 * u], fill=PAPER)
    for i in range(3):
        sx = x + 30 * u + i * 46 * u
        if sx + 34 * u > x + w - fans * (2 * fr + 24 * u) - 10 * u:
            break
        d.rectangle(
            [sx, y + h / 2 - 17 * u, sx + 34 * u, y + h / 2 + 17 * u], fill=dark
        )


def speed_lines(d, x, y, h, n, length, u):
    for i in range(n):
        yy = y + (i + 1) * h / (n + 1)
        L = length * (0.6 + 0.4 * ((i * 7) % 5) / 4)
        d.rounded_rectangle(
            [x - L, yy - 4 * u, x - 14 * u, yy + 4 * u], radius=4 * u, fill=MUTED
        )


def scene(w, h):
    img = Image.new("RGB", (w * S, h * S), SURFACE)
    d = ImageDraw.Draw(img)
    W, H = w * S, h * S
    u = H / 578
    top, bot = H * 0.16, H * 0.84
    mid = (top + bot) / 2
    d.rectangle([0, top, W, mid - 6 * u], fill=LANE)
    d.rectangle([0, mid + 6 * u, W, bot], fill=LANE)
    for x in range(int(40 * u), W, int(90 * u)):
        d.rectangle([x, mid - 3 * u, x + 44 * u, mid + 3 * u], fill=MUTED)
    fx = W * 0.86
    sq = 23 * u
    rows = int((bot - top) / sq)
    for r in range(rows):
        for c in range(2):
            col = PAPER if (r + c) % 2 == 0 else SURFACE
            d.rectangle(
                [fx + c * sq, top + r * sq, fx + (c + 1) * sq, top + (r + 1) * sq],
                fill=col,
            )
    # small card, one fan, halfway down the top lane
    ch = 92 * u
    sw = 250 * u
    sx = W * 0.40 - sw / 2
    sy = top + (mid - top - ch) / 2 - 6 * u
    speed_lines(d, sx, sy, ch, 3, 110 * u, u)
    card(d, sx, sy, sw, ch, BLUE, BLUE_D, 1, u)
    # larger card, two fans, near the finish in the bottom lane
    bh = 112 * u
    bw = 400 * u
    bx = fx - 40 * u - bw
    by = mid + (bot - mid - bh) / 2 - 6 * u
    speed_lines(d, bx, by, bh, 4, 260 * u, u)
    card(d, bx, by, bw, bh, ORANGE, ORANGE_D, 2, u)
    return img.resize((w, h), Image.LANCZOS)


for name, (w, h) in {"devto-cover": (1376, 578), "builder-cover": (1200, 675)}.items():
    img = scene(w, h)
    tmp = OUT / f"{name}.jpg"
    img.save(tmp, quality=90)
    digest = hashlib.sha256(tmp.read_bytes()).hexdigest()[:8]
    final = OUT / f"{name}.{digest}.jpg"
    tmp.rename(final)
    print("wrote", final.name, f"{w}x{h}")
