#!/usr/bin/env python3
"""Sofa Fluff Denial: a proud golden retriever enthroned on exploded
sofa-cushion fluff, insisting nothing happened.

Flat editorial cartoon drawn programmatically with PIL. Deterministic
(fixed seed), supersampled 3x and downscaled to 1024x1024, written to
/output/entry.png ($MAKEFUN_OUTPUT_DIR/entry.png when that is set).
"""

import math
import os
import random
import stat
from pathlib import Path

from PIL import Image, ImageDraw

S = 3  # supersample factor; coordinates below are in 1024-space
W = 1024

INK = (46, 27, 16)
WALL = (255, 241, 214)
WALL_D = (250, 226, 188)
FLOOR = (201, 139, 90)
FLOOR_D = (176, 116, 70)
RUG = (232, 93, 77)
RUG_D = (205, 72, 58)
TEAL = (31, 122, 120)
TEAL_D = (23, 97, 95)
TEAL_L = (47, 143, 140)
CORAL = (232, 93, 77)
CORAL_D = (198, 70, 56)
GOLD = (233, 166, 59)
GOLD_D = (196, 127, 38)
GOLD_DD = (170, 105, 28)
CREAM = (255, 227, 184)
CREAM_L = (255, 240, 210)
FLUFF = (255, 255, 255)
FLUFF_S = (224, 210, 190)
FLUFF_F = (205, 188, 164)
NOSE = (58, 36, 21)
PINK = (244, 164, 150)

rng = random.Random(20261219)
img = Image.new("RGB", (W * S, W * S), WALL)
d = ImageDraw.Draw(img, "RGBA")


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ell(cx, cy, rx, ry, fill, outline=None, width=0):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
              outline=outline, width=sc(width) if width else 1)


def rrect(x0, y0, x1, y1, r, fill, outline=None, width=0):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=sc(width) if width else 1)


def poly(pts, fill, outline=None, width=0):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline and width:
        d.line(p + [p[0]], fill=outline, width=sc(width), joint="curve")


def line(pts, fill, width):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.line(p, fill=fill, width=sc(width), joint="curve")
    for x, y in (p[0], p[-1]):
        r = sc(width) / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def spline(pts, closed=True, samples=16):
    pts = list(pts)
    if closed:
        ext = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        ext = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    if closed:
        out.append(out[0])
    else:
        out.append(pts[-1])
    return out


def blob(pts, fill, outline=INK, width=9):
    poly(spline(pts), fill, outline, width)


def puff(cx, cy, r, shadow=True):
    """One cotton-stuffing clump: irregular wispy blob, warm shadow,
    a couple of fibre strokes so it reads as stuffing, not foam."""
    pts = []
    for i in range(11):
        a = i / 11 * math.tau
        rr = r * rng.uniform(0.78, 1.12)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.80))
    if shadow:
        poly(spline([(x + r * 0.10, y + r * 0.26) for x, y in pts],
                    samples=6), FLUFF_S)
    poly(spline(pts, samples=6), FLUFF)
    if r > 17:
        for _ in range(2):
            fx = cx + rng.uniform(-0.45, 0.3) * r
            fy = cy + rng.uniform(-0.3, 0.35) * r
            line(spline([(fx, fy), (fx + r * 0.34, fy - r * 0.10),
                         (fx + r * 0.58, fy + r * 0.08)], closed=False),
                 FLUFF_F, max(2.5, r * 0.07))


def puff_cluster(cx, cy, spread_x, spread_y, n, rmin, rmax):
    balls = []
    for _ in range(n):
        a = rng.uniform(0, math.tau)
        rr = math.sqrt(rng.uniform(0, 1))
        balls.append((cx + math.cos(a) * spread_x * rr,
                      cy + math.sin(a) * spread_y * rr,
                      rng.uniform(rmin, rmax)))
    for x, y, r in sorted(balls, key=lambda b: b[1]):
        puff(x, y, r)


# ---------------------------------------------------------------- room
d.rectangle(box(0, 0, W, 700), fill=WALL)
for i in range(7):  # faint wallpaper stripes
    x = 40 + i * 150
    d.rectangle(box(x, 0, x + 46, 700), fill=WALL_D)
d.rectangle(box(0, 688, W, 712), fill=(240, 210, 170))  # skirting
d.rectangle(box(0, 712, W, W), fill=FLOOR)
for y in (770, 845, 925):
    line([(0, y), (W, y - 14)], FLOOR_D, 5)
for x in (150, 430, 720, 940):
    line([(x, 716), (x - 60, W)], FLOOR_D, 4)
# rug
ell(512, 905, 470, 118, RUG_D)
ell(512, 898, 452, 108, RUG)
ell(512, 898, 392, 86, (240, 116, 99))

# crooked picture frame, knocked askew by the explosion (top left)
frame = Image.new("RGBA", (sc(240), sc(240)), (0, 0, 0, 0))
fd = ImageDraw.Draw(frame)
fd.rounded_rectangle([sc(28), sc(28), sc(212), sc(212)], radius=sc(8),
                     fill=(255, 252, 244), outline=INK, width=sc(9))
fd.rectangle([sc(48), sc(48), sc(192), sc(192)], fill=(168, 216, 220))
fd.ellipse([sc(140), sc(62), sc(182), sc(104)], fill=(255, 205, 84))
fd.polygon([(sc(48), sc(192)), (sc(112), sc(112)), (sc(160), sc(160)),
            (sc(192), sc(128)), (sc(192), sc(192))], fill=(94, 160, 110))
img.paste(frame.rotate(11, resample=Image.BICUBIC, expand=False),
          (sc(18), sc(8)),
          frame.rotate(11, resample=Image.BICUBIC, expand=False))
d = ImageDraw.Draw(img, "RGBA")

# ---------------------------------------------------------------- sofa
# legs
for x in (150, 830):
    rrect(x, 770, x + 34, 830, 8, (110, 70, 42), INK, 7)
# backrest
rrect(96, 338, 928, 716, 64, TEAL, INK, 11)
rrect(120, 362, 500, 660, 48, TEAL_L)
rrect(524, 362, 904, 660, 48, TEAL_L)
line([(512, 356), (512, 676)], TEAL_D, 8)
for x in (310, 714):  # cushion buttons
    ell(x, 505, 13, 13, TEAL_D)
# seat cushions peeking either side of the dog
rrect(150, 648, 470, 756, 36, TEAL, INK, 9)
rrect(554, 648, 874, 756, 36, TEAL, INK, 9)
# armrests
rrect(52, 478, 222, 800, 56, TEAL_D, INK, 11)
rrect(802, 478, 972, 800, 56, TEAL_D, INK, 11)
ell(137, 512, 76, 42, TEAL)
ell(887, 512, 76, 42, TEAL)
# torn rips in the backrest with dark insides
for cx, cy, flip in ((232, 470, 1), (792, 452, -1)):
    pts = [(cx - 58 * flip, cy - 66), (cx - 8 * flip, cy - 30),
           (cx - 44 * flip, cy - 6), (cx + 6 * flip, cy + 22),
           (cx - 30 * flip, cy + 58), (cx + 44 * flip, cy + 66),
           (cx + 58 * flip, cy + 6), (cx + 22 * flip, cy - 26),
           (cx + 50 * flip, cy - 62)]
    poly(pts, (16, 66, 64), INK, 7)

for cx, cy in ((232, 470), (792, 452)):
    for ang in (-2.6, -1.9, -1.2, 2.6, 1.9):
        x0 = cx + math.cos(ang) * 118
        y0 = cy + math.sin(ang) * 118
        line([(x0, y0), (cx + math.cos(ang) * 152,
                         cy + math.sin(ang) * 152)], INK, 7)
# fluff bursting from the rips + flying around the sofa
puff_cluster(232, 470, 96, 110, 16, 20, 44)
puff_cluster(792, 452, 96, 110, 16, 20, 44)
puff_cluster(150, 330, 90, 60, 8, 16, 36)
puff_cluster(880, 320, 90, 60, 8, 16, 36)
for _ in range(26):  # airborne bits
    x = rng.uniform(60, 964)
    y = rng.uniform(120, 640)
    if 300 < x < 724 and 190 < y < 620:
        continue  # keep the dog's face clear
    puff(x, y, rng.uniform(9, 24))

# ---------------------------------------------------------------- dog body
# tail curling out to the right, fluff stuck to the tip
blob([(648, 806), (742, 782), (812, 820), (806, 878), (716, 894),
      (650, 862)], GOLD_D, INK, 9)
puff(806, 838, 30)
puff(782, 862, 22)
# haunches
blob([(352, 700), (292, 770), (300, 872), (392, 896), (436, 830),
      (420, 730)], GOLD, INK, 10)
blob([(672, 700), (732, 770), (724, 872), (632, 896), (588, 830),
      (604, 730)], GOLD, INK, 10)
# torso: proud upright pear
blob([(512, 520), (404, 560), (356, 700), (372, 856), (512, 892),
      (652, 856), (668, 700), (620, 560)], GOLD, INK, 11)
# soft shade on the right of the torso
blob([(620, 580), (664, 700), (650, 850), (588, 880), (612, 720)],
     GOLD_D + (120,), None, 0)
# cream chest bib with a zigzag fur edge
chest = [(512, 566), (452, 606), (438, 700), (464, 690), (476, 748),
         (494, 720), (512, 772), (530, 720), (548, 748), (560, 690),
         (586, 700), (572, 606)]
poly(spline(chest, samples=8), CREAM_L)
# front legs, straight and regal
for x0 in (402, 556):
    rrect(x0, 690, x0 + 66, 884, 30, GOLD, INK, 9)
    ell(x0 + 33, 888, 46, 28, CREAM, INK, 8)  # paw
    for dx in (-16, 2, 20):  # toe lines
        line([(x0 + 33 + dx, 876), (x0 + 33 + dx, 896)], GOLD_DD, 5)
# hind paws splayed at the base
ell(330, 892, 58, 30, CREAM, INK, 8)
ell(694, 892, 58, 30, CREAM, INK, 8)

# ---------------------------------------------------------------- head
# ears first (behind skull): long, dark, floppy, past the jaw
blob([(392, 282), (318, 330), (296, 470), (322, 586), (382, 606),
      (420, 500), (420, 360)], GOLD_D, INK, 10)
blob([(632, 282), (706, 330), (728, 470), (702, 586), (642, 606),
      (604, 500), (604, 360)], GOLD_D, INK, 10)
# inner-ear shade + wavy fur lines
for pts in ([(352, 360), (340, 470), (356, 556)],
            [(672, 360), (684, 470), (668, 556)]):
    line(spline(pts, closed=False), GOLD_DD, 6)
puff(330, 560, 24)  # fluff stuck to one ear
# skull: broad cheeks, domed top
blob([(512, 208), (396, 238), (344, 352), (368, 486), (452, 566),
      (572, 566), (656, 486), (680, 352), (628, 238)], GOLD, INK, 11)
# forehead highlight
ell(512, 300, 128, 66, (246, 190, 96))
# cheek blush of innocence
ell(396, 470, 34, 22, PINK + (150,))
ell(628, 470, 34, 22, PINK + (150,))
# muzzle
ell(512, 492, 112, 78, CREAM, INK, 8)
ell(512, 522, 74, 44, CREAM_L)
# nose, chin up
blob([(512, 424), (466, 434), (462, 468), (512, 486), (562, 468),
      (558, 434)], NOSE, INK, 7)
ell(490, 446, 15, 9, (255, 255, 255, 200))
# smug closed mouth, lopsided, mostly hidden by the fluff moustache
line(spline([(512, 486), (512, 512), (486, 528), (452, 522)],
            closed=False), INK, 7)
line(spline([(512, 512), (544, 530), (578, 518)], closed=False), INK, 7)
# eyes: big, side-eye hard to the viewer's left
for cx in (430, 594):
    ell(cx, 384, 37, 44, (255, 255, 255), INK, 8)
    ell(cx - 17, 392, 19, 24, NOSE)
    ell(cx - 23, 382, 7, 9, (255, 255, 255))
# brows: left raised high, right flat — the denial asymmetry
line(spline([(386, 318), (430, 296), (474, 310)], closed=False), INK, 11)
line(spline([(552, 330), (596, 326), (638, 334)], closed=False), INK, 11)
# the fluff moustache: evidence, worn proudly
for x, y, r in ((436, 506, 20), (468, 518, 23), (502, 522, 22),
                (536, 520, 23), (566, 512, 21), (592, 498, 17),
                (414, 492, 16)):
    puff(x, y, r)
# fluff crown
for x, y, r in ((452, 222, 30), (500, 202, 38), (550, 218, 32),
                (478, 232, 26), (528, 230, 26)):
    puff(x, y, r)

# ------------------------------------------------------- foreground wreck
# torn coral cushion, left foreground, fluff erupting from the rip
cush = Image.new("RGBA", (sc(360), sc(280)), (0, 0, 0, 0))
cd = ImageDraw.Draw(cush)
cd.rounded_rectangle([sc(24), sc(52), sc(336), sc(240)], radius=sc(46),
                     fill=CORAL, outline=INK, width=sc(10))
cd.rounded_rectangle([sc(48), sc(74), sc(312), sc(150)], radius=sc(34),
                     fill=(242, 116, 99))
rip = [(sc(120), sc(120)), (sc(168), sc(158)), (sc(142), sc(196)),
       (sc(196), sc(214)), (sc(238), sc(172)), (sc(214), sc(128)),
       (sc(252), sc(104)), (sc(196), sc(88)), (sc(158), sc(112))]
cd.polygon(rip, fill=(150, 48, 38), outline=INK, width=sc(7))
cush = cush.rotate(14, resample=Image.BICUBIC, expand=True)
img.paste(cush, (sc(16), sc(688)), cush)
d = ImageDraw.Draw(img, "RGBA")
puff_cluster(308, 902, 78, 40, 12, 18, 38)
# deflated teal cushion skin, right foreground
blob([(742, 852), (828, 824), (916, 856), (928, 922), (838, 950),
      (748, 928)], TEAL_D, INK, 9)
line(spline([(780, 884), (846, 868), (900, 890)], closed=False), TEAL, 7)
puff_cluster(838, 868, 80, 40, 10, 18, 38)
# the fluff throne mound the dog sits on
puff_cluster(512, 946, 390, 40, 30, 30, 58)
puff_cluster(512, 978, 440, 30, 20, 26, 50)
for _ in range(14):  # stray bits on the floor
    puff(rng.uniform(50, 974), rng.uniform(930, 1000), rng.uniform(10, 24))
for cx in (435, 589):  # front paws planted proudly on the fluff
    ell(cx, 902, 48, 29, CREAM, INK, 8)
    for dx in (-17, 0, 17):
        line([(cx + dx, 890), (cx + dx, 912)], GOLD_DD, 5)
# paw prints trailing away through the fluff (someone walked here...)
for x, y in ((196, 962), (286, 982), (800, 976)):
    ell(x, y, 17, 13, FLUFF_S)
    for dx in (-20, -7, 7, 20):
        ell(x + dx, y - 18, 6, 8, FLUFF_S)

# ---------------------------------------------------------- speech bubble
# tail first, pointing at the dog's head
poly([(668, 168), (612, 258), (724, 186)], FLUFF, INK, 9)
poly([(676, 160), (640, 222), (716, 178)], FLUFF)
rrect(646, 36, 984, 216, 52, FLUFF, INK, 10)

# Chunky bitmap letters (no font files needed in the sandbox).
GLYPHS = {
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "h": ["10000", "10000", "10110", "11001", "10001", "10001", "10001"],
    "a": ["00000", "00000", "01110", "00001", "01111", "10001", "01111"],
    "t": ["00100", "00100", "01110", "00100", "00100", "00101", "00010"],
    "s": ["00000", "00000", "01111", "10000", "01110", "00001", "11110"],
    "o": ["00000", "00000", "01110", "10001", "10001", "10001", "01110"],
    "f": ["00110", "01001", "01000", "11110", "01000", "01000", "01000"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}


def draw_text(text, cx, cy, cell):
    w = len(text) * 6 * cell - cell
    x = cx - w / 2
    y = cy - 3.5 * cell
    for ch in text:
        glyph = GLYPHS[ch]
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    px = x + col_i * cell
                    py = y + row_i * cell
                    d.rectangle(box(px - cell * 0.08, py - cell * 0.08,
                                    px + cell * 1.08, py + cell * 1.08),
                                fill=INK)
        x += 6 * cell


draw_text("What", 815, 86, 10)
draw_text("sofa?", 815, 166, 10)

# ---------------------------------------------------------------- output
final = img.resize((W, W), Image.LANCZOS)


def main() -> None:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / "entry.png"
        final.save(path, "PNG", optimize=True)
    except OSError:
        path = Path("entry.png")
        final.save(path, "PNG", optimize=True)
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
