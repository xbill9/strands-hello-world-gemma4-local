"""Textless cover: three braided strands run into a small GPU card, which holds up a clock.

    python3 docs/make_cover.py       # writes docs/devto-cover.<hash>.jpg and docs/builder-cover.<hash>.jpg
"""

import hashlib
import math
import pathlib

from PIL import Image, ImageDraw

SURFACE = (26, 26, 25)
TILE = (40, 40, 38)
PAPER = (236, 233, 222)
MUTED = (128, 127, 120)
BLUE = (57, 135, 229)
ORANGE = (217, 89, 38)
GREEN = (46, 125, 82)
GREEN_D = (32, 92, 60)
GOLD = (201, 162, 39)

S = 2
OUT = pathlib.Path(__file__).parent


def scene(w, h):
    img = Image.new("RGB", (w * S, h * S), SURFACE)
    d = ImageDraw.Draw(img)
    cx, cy = w * S // 2, h * S // 2
    u = h * S / 578

    def P(x, y):
        return (cx + x * u, cy + y * u)

    def R(x0, y0, x1, y1):
        return [cx + x0 * u, cy + y0 * u, cx + x1 * u, cy + y1 * u]

    for x in range(0, w * S, int(46 * u)):
        d.line([x, 0, x, h * S], fill=(31, 31, 30), width=1)
    for y in range(0, h * S, int(46 * u)):
        d.line([0, y, w * S, y], fill=(31, 31, 30), width=1)

    # three strands braided from the left into the card
    for k, col in enumerate((BLUE, ORANGE, PAPER)):
        pts = []
        for i in range(161):
            x = -560 + i * 3.6
            ph = 2 * math.pi * k / 3
            amp = 46 * (1 - i / 200)
            pts.append(P(x, 120 + amp * math.sin(x / 38 + ph)))
        d.line(pts, fill=col, width=int(11 * u), joint="curve")

    # GPU card
    d.rounded_rectangle(R(0, 60, 400, 190), radius=14 * u, fill=GREEN)
    d.rectangle(R(400, 50, 422, 200), fill=MUTED)
    for i in range(14):
        x = 30 + i * 22
        d.rectangle(R(x, 190, x + 13, 206), fill=GOLD)
    d.ellipse(R(220, 75, 330, 185), fill=GREEN_D)
    d.ellipse(R(236, 91, 314, 169), fill=TILE)
    for k in range(6):
        a = k * math.pi / 3
        d.line(R(275, 130, 275 + 38 * math.cos(a), 130 + 38 * math.sin(a)), fill=MUTED, width=int(6 * u))
    d.ellipse(R(265, 120, 285, 140), fill=PAPER)
    for i in range(3):
        d.rectangle(R(40 + i * 50, 95, 76 + i * 50, 131), fill=(24, 60, 42))

    # clock held above the card on a post
    d.line(R(120, 60, 120, -40), fill=PAPER, width=int(12 * u))
    d.ellipse(R(30, -220, 210, -40), fill=PAPER, outline=ORANGE, width=int(10 * u))
    for k in range(12):
        a = k * math.pi / 6
        r0, r1 = (64, 78) if k % 3 else (54, 78)
        d.line(R(120 + r0 * math.cos(a), -130 + r0 * math.sin(a), 120 + r1 * math.cos(a), -130 + r1 * math.sin(a)),
               fill=SURFACE, width=int(5 * u))
    d.line(R(120, -130, 120 + 42 * math.cos(-2.4), -130 + 42 * math.sin(-2.4)), fill=SURFACE, width=int(9 * u))
    d.line(R(120, -130, 120 + 62 * math.cos(-0.3), -130 + 62 * math.sin(-0.3)), fill=SURFACE, width=int(6 * u))
    d.ellipse(R(112, -138, 128, -122), fill=ORANGE)
    return img.resize((w, h), Image.LANCZOS)


for name, (w, h) in {"devto-cover": (1376, 578), "builder-cover": (1200, 675)}.items():
    im = scene(w, h)
    tmp = OUT / f"{name}.tmp.jpg"
    im.save(tmp, quality=90)
    digest = hashlib.sha256(tmp.read_bytes()).hexdigest()[:8]
    dst = OUT / f"{name}.{digest}.jpg"
    tmp.rename(dst)
    print("wrote", dst.name, f"{w}x{h}")
