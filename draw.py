#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news front page (1024x1024 PNG) with PIL.

Layout: masthead, dateline bar, one lead story, four boxed stories in a
2x2 grid, and a dark "also today" strip at the foot. All text is set in the
Liberation fonts bundled with the system; every shape is drawn, no photos.
Run: python3 draw.py  (writes entry.png next to this file)
"""
import math
from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
PAPER = (247, 242, 231)
INK = (24, 26, 31)
CREAM = (255, 253, 246)
RED = (186, 32, 38)
GOLD = (219, 158, 28)
TEAL = (13, 92, 78)
NAVY = (28, 68, 140)
RUST = (146, 74, 18)
PLUM = (88, 52, 128)
MUTED = (74, 70, 64)
BODY = (38, 41, 48)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(d, text, fnt, width):
    """Greedy word wrap measured in pixels; returns a list of lines."""
    out, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        elif cur:
            out.append(cur)
            cur = word
        else:
            out.append(word)
            cur = ""
    if cur:
        out.append(cur)
    return out


def shrink_to_fit(d, text, path, start, width):
    size = start
    while size > 12 and d.textlength(text, font=load(path, size)) > width:
        size -= 2
    return load(path, size)


def burst(d, cx, cy, outer, inner, colour, spikes=12):
    pts = []
    for i in range(spikes * 2):
        r = outer if i % 2 == 0 else inner
        a = math.radians(i * 180 / spikes)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=colour)


def draw_burst_mark(d, cx, cy, colour):
    burst(d, cx, cy, 44, 20, colour)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=GOLD)


def draw_columns_mark(d, cx, cy, colour):
    d.rectangle([cx - 34, cy - 26, cx + 34, cy - 16], fill=colour)
    for x in (-26, 0, 26):
        d.rectangle([cx + x - 6, cy - 12, cx + x + 6, cy + 26], fill=colour)
    d.rectangle([cx - 34, cy + 30, cx + 34, cy + 40], fill=colour)


def draw_waves_mark(d, cx, cy, colour):
    for k, y in enumerate((-24, -6, 12)):
        d.arc([cx - 34, cy + y - 8, cx + 34, cy + y + 22], 200, 340,
              fill=colour, width=7)
    d.ellipse([cx - 8, cy - 40, cx + 8, cy - 24], fill=GOLD)


def draw_star_mark(d, cx, cy, colour):
    pts = []
    for i in range(10):
        r = 42 if i % 2 == 0 else 17
        a = math.radians(-90 + i * 36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=colour)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=PAPER)


canvas = Image.new("RGB", (SIDE, SIDE), PAPER)
d = ImageDraw.Draw(canvas)

# double-ruled outer frame
d.rectangle([6, 6, SIDE - 7, SIDE - 7], outline=INK, width=5)
d.rectangle([18, 18, SIDE - 19, SIDE - 19], outline=INK, width=1)

M0, M1 = 38, SIDE - 38
SPAN = M1 - M0

# kicker line
kick = load(SANSB, 19)
d.text((M0, 32), "ALL THE NEWS OF ONE DAY — ON ONE PAGE", font=kick, fill=MUTED)
no = "FRONT PAGE · No. 4"
d.text((M1 - d.textlength(no, font=kick), 32), no, font=kick, fill=MUTED)

# masthead
mast = shrink_to_fit(d, "THE WORLD IN ONE DAY", SERIF, 88, SPAN)
tw = d.textlength("THE WORLD IN ONE DAY", font=mast)
d.text(((SIDE - tw) / 2, 58), "THE WORLD IN ONE DAY", font=mast, fill=INK)

# rule under masthead
d.line([M0, 158, M1, 158], fill=INK, width=2)
d.line([M0, 164, M1, 164], fill=INK, width=7)

# dateline bar
d.rectangle([M0, 182, M1, 246], fill=INK)
day = "FRIDAY — 4 DECEMBER 2026"
dayf = shrink_to_fit(d, day, SANSB, 44, SPAN - 60)
tw = d.textlength(day, font=dayf)
d.text(((SIDE - tw) / 2, 192), day, font=dayf, fill=(253, 252, 248))

# ---- lead story: Sarov blast ----
L0, L1 = 262, 508
d.rectangle([M0, L0, M1, L1], fill=(228, 239, 233), outline=TEAL, width=3)
art_cx, art_cy = 852, (L0 + L1) // 2
tx = M0 + 22
text_span = art_cx - 118 - 26 - tx

tag = "LEAD STORY — SAROV, RUSSIA"
tf = load(SANSB, 19)
tag_w = d.textlength(tag, font=tf) + 24
d.rectangle([tx, L0 + 18, tx + tag_w, L0 + 48], fill=RED)
d.text((tx + 12, L0 + 23), tag, font=tf, fill=CREAM)

hf = load(SANSB, 40)
y = L0 + 60
for ln in wrap_text(d, "BLAST KILLS FIVE AT RUSSIA'S NUCLEAR ARMS CENTRE", hf, text_span):
    d.text((tx, y), ln, font=hf, fill=INK)
    y += 46
sf = load(SANS, 23)
y += 8
for ln in wrap_text(d, "Fire at the Sarov research site leaves five dead; "
                        "officials say no radiation leaked.", sf, text_span):
    d.text((tx, y), ln, font=sf, fill=BODY)
    y += 30

burst(d, art_cx, art_cy, 84, 38, RED)
d.ellipse([art_cx - 26, art_cy - 26, art_cx + 26, art_cy + 26], fill=GOLD)
d.ellipse([art_cx - 11, art_cy - 11, art_cx + 11, art_cy + 11], fill=RED)

# ---- four boxed stories, 2 x 2 ----
stories = [
    (NAVY, "LONDON & PARIS",
     "Kremlin airs 'fake' Burnham–Macron call",
     "Britain and France denounce the transcript Moscow read out as fabricated.",
     "columns"),
    (RED, "RIYADH",
     "Houthi strike kills Syrian navy chief",
     "Attack on a Saudi base kills the commander and three Syrian officers.",
     "burst"),
    (TEAL, "UKRAINE WAR",
     "Rubio: Russia 'not serious' on peace",
     "US secretary tells NATO allies; EU frees €1.8bn for Kyiv's defence.",
     "star"),
    (PLUM, "GAZA",
     "Peace force 'could enter in a month'",
     "Board of Peace chief tells AP an international force is nearly ready.",
     "waves"),
]
G0, ROW, GAP = 524, 176, 14
COL = (SPAN - GAP) // 2
tagf = load(SANSB, 17)
headf = load(SANSB, 27)
capf = load(SANS, 19)

for i, (colour, tag, head, cap, mark) in enumerate(stories):
    col, row = i % 2, i // 2
    px = M0 + col * (COL + GAP)
    py = G0 + row * (ROW + GAP)
    d.rectangle([px, py, px + COL, py + ROW], fill=CREAM, outline=INK, width=3)
    ix = px + 14
    tw = d.textlength(tag, font=tagf) + 20
    d.rectangle([ix, py + 12, ix + tw, py + 38], fill=colour)
    d.text((ix + 10, py + 16), tag, font=tagf, fill=CREAM)
    body_w = COL - 28 - 84
    y = py + 46
    for ln in wrap_text(d, head, headf, body_w):
        d.text((ix, y), ln, font=headf, fill=INK)
        y += 31
    y += 3
    for ln in wrap_text(d, cap, capf, body_w):
        d.text((ix, y), ln, font=capf, fill=BODY)
        y += 24
    mx, my = px + COL - 50, py + ROW // 2 + 8
    if mark == "columns":
        draw_columns_mark(d, mx, my, colour)
    elif mark == "burst":
        draw_burst_mark(d, mx, my, colour)
    elif mark == "star":
        draw_star_mark(d, mx, my, colour)
    else:
        draw_waves_mark(d, mx, my, colour)

# ---- foot strip: also today ----
F0, F1 = 892, 988
d.rectangle([M0, F0, M1, F1], fill=INK)
labf = load(SANSB, 17)
d.text((M0 + 20, F0 + 10), "ALSO TODAY", font=labf, fill=GOLD)
items = [
    ("PAPUA", "Death toll reaches 62 in unrest."),
    ("VENEZUELA", "González returns from exile."),
    ("SYDNEY", "Heatwave hits 39°C; fire bans in force."),
]
cell = (SPAN - 40 - 2 * 22) // 3
bf = load(SANSB, 16)
btf = load(SANS, 18)
for j, (beat, text) in enumerate(items):
    cx = M0 + 20 + j * (cell + 22)
    d.text((cx, F0 + 34), beat, font=bf, fill=GOLD)
    y = F0 + 54
    for ln in wrap_text(d, text, btf, cell):
        d.text((cx, y), ln, font=btf, fill=(243, 239, 227))
        y += 22

canvas.save("entry.png", optimize=True)
print("saved entry.png")
