#!/usr/bin/env python3
"""Sofa Fluff Denial: a proud golden retriever enthroned in the crater of
an exploded sofa, side-eyeing the viewer as if nothing happened.

Pure Python standard library only (no Pillow): the scene is rasterised by
hand into a supersampled framebuffer and encoded as a PNG with zlib.
Deterministic; writes a 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png,
falling back to /output/entry.png.
"""

import math
import os
import random
import struct
import zlib

W = 1024          # output size
SS = 2            # supersample factor for smooth edges
S = W * SS        # framebuffer size

INK = (38, 24, 14)
WALL = (23, 94, 99)
WALL_D = (17, 74, 79)
FLOOR = (74, 50, 38)
FLOOR_D = (58, 38, 28)
TEAL = (42, 157, 143)
TEAL_D = (31, 122, 110)
TEAL_DD = (22, 92, 84)
GOLD = (232, 169, 76)
GOLD_L = (246, 200, 119)
GOLD_D = (196, 127, 46)
CREAM = (255, 232, 190)
FLUFF = (255, 255, 255)
FLUFF_S = (214, 230, 233)
RUST = (199, 81, 70)
RUST_D = (164, 60, 50)
SPRING = (159, 179, 184)
NOSE = (36, 22, 16)
PINK = (244, 164, 150)

fb = bytearray(bytes(WALL) * (S * S))
rng = random.Random(20261219)


def _span(y, x0, x1, color):
    if y < 0 or y >= S:
        return
    x0 = max(0, x0)
    x1 = min(S - 1, x1)
    if x1 < x0:
        return
    i = (y * S + x0) * 3
    fb[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        _span(y, int(x0 * SS), int(x1 * SS), color)


def ellipse(cx, cy, rx, ry, color, outline=None, width=0):
    if outline is not None and width:
        ellipse(cx, cy, rx + width, ry + width, outline)
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        dy = (yy / SS - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1.0 - dy * dy)
        _span(yy, int((cx - dx) * SS), int((cx + dx) * SS), color)


def circle(cx, cy, r, color, outline=None, width=0):
    ellipse(cx, cy, r, r, color, outline, width)


def polygon(points, color, outline=None, width=0):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(yy, int(nodes[i] * SS), int(nodes[i + 1] * SS), color)
    if outline is not None and width:
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            line(x1, y1, x2, y2, width, outline)


def line(x1, y1, x2, y2, width, color):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)


def polyline(points, width, color):
    for i in range(len(points) - 1):
        line(points[i][0], points[i][1], points[i + 1][0],
             points[i + 1][1], width, color)


def rounded_rect(x0, y0, x1, y1, r, color, outline=None, width=0):
    if outline is not None and width:
        rounded_rect(x0 - width, y0 - width, x1 + width, y1 + width,
                     r + width, outline)
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color)


def puff(cx, cy, r):
    """One stuffing puff: shadow ellipse under a white cluster."""
    ellipse(cx + r * 0.08, cy + r * 0.42, r * 0.92, r * 0.62, FLUFF_S)
    circle(cx - r * 0.45, cy + r * 0.18, r * 0.58, FLUFF)
    circle(cx + r * 0.45, cy + r * 0.18, r * 0.58, FLUFF)
    circle(cx, cy - r * 0.28, r * 0.72, FLUFF)
    circle(cx, cy + r * 0.22, r * 0.66, FLUFF)


# Stroke glyphs on a 0..1 grid, for the speech bubble.
GLYPHS = {
    "W": [[(0, 0), (0.22, 1), (0.5, 0.25), (0.78, 1), (1, 0)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]],
    "A": [[(0, 1), (0.5, 0), (1, 1)], [(0.24, 0.62), (0.76, 0.62)]],
    "T": [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
    "S": [[(0.95, 0.18), (0.6, 0), (0.22, 0.08), (0.08, 0.34),
           (0.3, 0.52), (0.72, 0.58), (0.94, 0.76), (0.78, 0.97),
           (0.38, 1), (0.05, 0.84)]],
    "O": [[(0.5, 0), (0.88, 0.12), (1, 0.5), (0.88, 0.88), (0.5, 1),
           (0.12, 0.88), (0, 0.5), (0.12, 0.12), (0.5, 0)]],
    "F": [[(1, 0), (0, 0), (0, 1)], [(0, 0.5), (0.72, 0.5)]],
    "?": [[(0.18, 0.2), (0.45, 0), (0.8, 0.1), (0.88, 0.38),
           (0.55, 0.58), (0.5, 0.74)]],
    " ": [],
}


def text(cx, cy, size, word, color=INK):
    """Draw one centred word; size is cap height in canvas pixels."""
    gw = size * 0.72
    gap = size * 0.30
    total = len(word) * gw + (len(word) - 1) * gap
    x = cx - total / 2
    for ch in word:
        for stroke in GLYPHS[ch]:
            pts = [(x + px * gw, cy - size / 2 + py * size)
                   for px, py in stroke]
            polyline(pts, size * 0.17, color)
        if ch == "?":
            circle(x + gw * 0.5, cy + size * 0.46, size * 0.09, color)
        x += gw + gap


def scene():
    # Room: wall, wainscot line, floorboards.
    rect(0, 0, W, 800, WALL)
    rect(0, 800, W, W, FLOOR)
    rect(0, 788, W, 802, WALL_D)
    for y in (852, 908, 964):
        rect(0, y, W, y + 5, FLOOR_D)
    # Crooked picture frame: the blast knocked it sideways.
    polygon([(96, 120), (268, 88), (292, 238), (120, 272)], GOLD_D, INK, 7)
    polygon([(122, 138), (252, 114), (270, 224), (140, 250)], CREAM)
    circle(196, 168, 26, GOLD)
    polygon([(140, 248), (196, 190), (238, 232), (270, 222), (270, 224),
             (140, 250)], TEAL_D)

    # Halo of exploded stuffing behind the dog.
    for i in range(20):
        ang = math.radians(i * 18 + rng.uniform(-6, 6))
        rad = rng.uniform(315, 425)
        cx = 512 + rad * math.cos(ang)
        cy = 450 + rad * 0.92 * math.sin(ang)
        if cy > 800:
            continue
        puff(cx, cy, rng.uniform(52, 96))
    for _ in range(26):  # airborne scraps
        puff(rng.uniform(30, 994), rng.uniform(40, 640),
             rng.uniform(11, 26))

    # Sofa back, split cushions, one torn open.
    rounded_rect(112, 452, 912, 712, 56, TEAL, INK, 8)
    rounded_rect(140, 480, 492, 684, 40, TEAL_D)
    rounded_rect(532, 480, 884, 684, 40, TEAL_D)
    polygon([(196, 520), (262, 566), (222, 612), (300, 648), (214, 676),
             (168, 600)], TEAL_DD, INK, 6)
    puff(238, 596, 52)
    puff(806, 548, 44)

    # Exposed springs in the crater, either side of the dog.
    for base_x in (252, 700):
        for k in range(2):
            x = base_x + k * 40
            pts = [(x + (20 if j % 2 else -20), 668 + j * 20)
                   for j in range(7)]
            polyline(pts, 13, INK)
            polyline(pts, 7, SPRING)
    # Sunken seat.
    rounded_rect(196, 736, 828, 886, 44, TEAL_D, INK, 8)
    ellipse(512, 806, 300, 66, TEAL_DD)

    # Tail sweeping the floor, plume tip, fluff on top.
    polygon([(676, 828), (852, 884), (918, 946), (862, 978), (700, 922),
             (648, 878)], GOLD_D, INK, 7)
    polygon([(838, 884), (918, 946), (862, 978), (800, 934)], GOLD_L)
    puff(856, 922, 34)

    # Haunches and body: chest out, sitting proud.
    ellipse(322, 846, 118, 76, GOLD, INK, 8)
    ellipse(702, 846, 118, 76, GOLD, INK, 8)
    polygon([(368, 580), (656, 580), (736, 872), (288, 872)], GOLD, INK, 8)
    ellipse(512, 596, 168, 74, GOLD)
    ellipse(512, 726, 132, 168, GOLD_L)

    # Front legs planted like pillars, paws forward.
    for cx in (432, 592):
        rounded_rect(cx - 38, 692, cx + 38, 902, 34, GOLD, INK, 7)
        ellipse(cx, 914, 64, 36, GOLD_L, INK, 7)
        line(cx - 20, 892, cx - 20, 922, 6, INK)
        line(cx + 20, 892, cx + 20, 922, 6, INK)
    puff(372, 936, 30)  # stuffing stuck to one paw

    # Ears: long floppy retriever ears, one cocked higher.
    ellipse(330, 428, 72, 158, GOLD_D, INK, 8)
    ellipse(696, 402, 72, 150, GOLD_D, INK, 8)
    ellipse(338, 452, 40, 118, GOLD)
    ellipse(688, 426, 40, 112, GOLD)

    # Head, held high.
    ellipse(512, 388, 198, 178, GOLD, INK, 9)
    ellipse(512, 318, 150, 96, GOLD_L)

    # Muzzle, nose, and a mouth pressed shut in denial.
    ellipse(512, 478, 108, 78, CREAM, INK, 6)
    ellipse(512, 442, 44, 31, NOSE)
    circle(496, 432, 10, (255, 255, 255))
    line(512, 472, 512, 494, 7, INK)
    polyline([(452, 512), (512, 502), (574, 496)], 9, INK)
    # A stuffing moustache: the evidence he forgot to wipe off.
    puff(452, 528, 26)
    puff(512, 540, 30)
    puff(572, 528, 26)
    puff(386, 502, 27)  # and a puff stuck to one cheek

    # Eyes: hard side-eye to the viewer's left, brows uneven.
    for cx in (442, 582):
        ellipse(cx, 378, 36, 42, (255, 255, 255), INK, 6)
        circle(cx - 17, 382, 17, NOSE)
        circle(cx - 23, 374, 6, (255, 255, 255))
    polyline([(402, 308), (442, 292), (484, 304)], 13, INK)   # raised
    polyline([(544, 330), (584, 320), (622, 330)], 13, INK)   # level

    # Stuffing hat, worn at a jaunty angle.
    puff(468, 224, 54)
    puff(548, 202, 64)
    puff(622, 232, 46)

    # Armrests in front of the haunches for depth.
    for x0 in (36, 782):
        rounded_rect(x0, 596, x0 + 206, 876, 54, TEAL, INK, 8)
        rounded_rect(x0 + 18, 560, x0 + 188, 656, 46, TEAL_D, INK, 7)
        rounded_rect(x0 + 42, 578, x0 + 164, 632, 30, TEAL)
        line(x0 + 30, 700, x0 + 176, 700, 6, TEAL_DD)
    puff(140, 548, 36)
    puff(886, 548, 36)

    # The victim: a torn rust cushion spilling stuffing, foreground left.
    polygon([(104, 884), (330, 852), (392, 934), (338, 1002), (128, 1002),
             (76, 942)], RUST, INK, 8)
    polygon([(196, 884), (252, 922), (214, 952), (286, 966), (232, 1000),
             (168, 946)], RUST_D, INK, 6)
    puff(240, 930, 46)
    puff(322, 968, 38)
    puff(158, 972, 34)
    # A scrap of cushion fabric, foreground right.
    polygon([(724, 946), (852, 922), (892, 978), (768, 1004)], RUST, INK, 7)
    puff(806, 958, 30)

    # Fluff drifts across the floor.
    for cx, cy, r in ((452, 972, 40), (596, 986, 46), (676, 944, 32),
                      (96, 820, 30), (932, 828, 34), (512, 940, 30)):
        puff(cx, cy, r)

    # Speech bubble: the whole defence, in two words.
    polygon([(648, 196), (724, 150), (700, 238)], FLUFF, INK, 7)
    ellipse(798, 128, 178, 104, FLUFF, INK, 8)
    text(798, 94, 62, "WHAT")
    text(798, 168, 62, "SOFA?")


def downsample():
    out = bytearray(W * W * 3)
    for y in range(W):
        row = y * SS
        for x in range(W):
            i = (row * S + x * SS) * 3
            j = (y * W + x) * 3
            for c in range(3):
                out[j + c] = (fb[i + c] + fb[i + 3 + c] +
                              fb[i + S * 3 + c] +
                              fb[i + S * 3 + 3 + c]) // 4
    return out


def png_bytes(rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(W):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    scene()
    data = png_bytes(downsample())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        with open(path, "wb") as fh:
            fh.write(data)
    except OSError:
        with open("entry.png", "wb") as fh:
            fh.write(data)


if __name__ == "__main__":
    main()
