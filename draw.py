#!/usr/bin/env python3
"""Draw Thursday 3 December 2026 world news as one 1024x1024 front page.

Deterministic Pillow rendering: fixed grid, fixed palette, no network,
no randomness. Output is entry.png beside this file.
"""
from PIL import Image, ImageDraw, ImageFont
import os
import textwrap

W = H = 1024
M = 24                      # page margin; every block aligns to it
CW = W - 2 * M              # content width = 976
PAPER = (250, 246, 236)
INK = (24, 26, 32)
NAVY = (16, 36, 64)
RED = (178, 34, 34)
TEAL = (13, 110, 110)
AMBER = (196, 120, 18)
GREEN = (28, 122, 62)
GREY = (96, 100, 108)
LINE = (196, 190, 176)
CARD = (255, 253, 247)

FDIR = "/usr/share/fonts/truetype"
SERIF_B = f"{FDIR}/liberation/LiberationSerif-Bold.ttf"
SERIF = f"{FDIR}/liberation/LiberationSerif-Regular.ttf"
SANS_B = f"{FDIR}/liberation/LiberationSans-Bold.ttf"
SANS = f"{FDIR}/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def text(x, y, s, f, fill=INK, anchor="la"):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)


def wrap(s, f, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, f, width, leading, fill=INK, max_lines=4):
    for i, ln in enumerate(wrap(s, f, width)[:max_lines]):
        text(x, y + i * leading, ln, f, fill)
    return y + min(len(wrap(s, f, width)), max_lines) * leading


def pill(x, y, label, colour):
    f = font(SANS_B, 10)
    w = int(d.textlength(label, font=f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 15], 7, fill=colour)
    text(x + w / 2, y + 2, label, f, (255, 255, 255), "ma")
    return w


# ---------------------------------------------------------------- scenes
def scene(kind, x, y, w, h):
    """One flat drawn scene per pictured story, clipped to its box."""
    global d
    layer = Image.new("RGB", (w, h), PAPER)
    main_d = d
    d = ImageDraw.Draw(layer)
    _scene_body(kind, 0, 0, w, h)
    d = main_d
    img.paste(layer, (x, y))


def _scene_body(kind, x, y, w, h):
    sky = {"night": (24, 32, 58), "dawn": (250, 214, 160),
           "day": (178, 212, 232), "sea": (150, 198, 220),
           "space": (12, 18, 40), "sand": (240, 220, 180)}[kind[0]]
    d.rectangle([x, y, x + w, y + h], fill=sky)
    cx, cy = x + w // 2, y + h // 2
    name = kind[1]
    if name == "train":
        d.rectangle([x, y + h - 14, x + w, y + h], fill=(150, 40, 36))
        d.rectangle([x + w - 92, y + 12, x + w - 14, y + h - 14], fill=(238, 226, 196))
        for i in range(5):
            d.rectangle([x + w - 84 + i * 15, y + 22, x + w - 76 + i * 15, y + h - 14], fill=(210, 196, 164))
        d.polygon([(x + w - 98, y + 12), (x + w - 53, y + 2), (x + w - 8, y + 12)], fill=RED)
        d.rectangle([x + 12, y + h - 38, x + w - 108, y + h - 14], fill=(30, 92, 62))
        for i in range(6):
            d.rectangle([x + 20 + i * 26, y + h - 33, x + 38 + i * 26, y + h - 24], fill=(250, 230, 170))
    elif name == "un":
        d.rectangle([x + 18, y + 14, x + 92, y + h - 16], fill=(232, 238, 244))
        for i in range(5):
            d.rectangle([x + 24, y + 20 + i * 10, x + 86, y + 25 + i * 10], fill=(120, 160, 200))
        d.rectangle([x + w - 118, y + h - 30, x + w - 22, y + h - 12], fill=(245, 245, 245), outline=GREY)
        for i, c in enumerate([RED, AMBER, TEAL, NAVY, GREEN]):
            fx = x + w - 112 + i * 19
            d.line([fx, y + h - 30, fx, y + 16], fill=INK, width=2)
            d.rectangle([fx, y + 16, fx + 14, y + 25], fill=c)
    elif name == "kyiv":
        for i, bw in enumerate([34, 26, 40, 28, 36, 30, 38]):
            bx = x + 8 + i * (w - 16) // 7
            bh = 30 + (i * 13) % 26
            d.rectangle([bx, y + h - bh, bx + bw - 6, y + h], fill=(52, 60, 84))
            for r in range(3):
                for c in range(2):
                    if (i + r + c) % 3:
                        d.rectangle([bx + 5 + c * 12, y + h - bh + 6 + r * 11,
                                     bx + 11 + c * 12, y + h - bh + 11 + r * 11], fill=(250, 205, 110))
        d.ellipse([cx - 26, y + h - 26, cx + 26, y + h - 6], fill=(246, 150, 40))
        d.ellipse([cx - 14, y + h - 20, cx + 14, y + h - 8], fill=(252, 210, 90))
        for sx, sy in [(cx - 60, y + 18), (cx + 52, y + 12)]:
            d.ellipse([sx - 18, sy - 8, sx + 18, sy + 10], fill=(110, 112, 118))
    elif name == "doc":
        d.rectangle([x + 14, y + h - 16, x + w - 14, y + h - 8], fill=(120, 84, 52))
        d.rectangle([cx - 34, y + 8, cx + 34, y + h - 14], fill=(255, 255, 255), outline=GREY)
        for i in range(4):
            d.rectangle([cx - 26, y + 18 + i * 9, cx + 26, y + 21 + i * 9], fill=(170, 176, 186))
        d.ellipse([cx + 8, y + h - 34, cx + 28, y + h - 16], fill=RED)
    elif name == "satellite":
        d.ellipse([x - 30, y + h - 22, x + w + 30, y + h + 46], fill=(52, 130, 84))
        d.rectangle([cx - 16, cy - 12, cx + 16, cy + 12], fill=(220, 224, 230))
        d.rectangle([cx - 62, cy - 9, cx - 20, cy + 9], fill=(52, 92, 168))
        d.rectangle([cx + 20, cy - 9, cx + 62, cy + 9], fill=(52, 92, 168))
        d.polygon([(cx + 16, cy), (cx + 52, cy + 16), (cx + 16, cy + 10)], fill=(246, 150, 40))
        for sx, sy in [(x + 22, y + 12), (x + w - 30, y + 16), (cx - 70, y + 10)]:
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 255, 255))
    elif name == "parliament":
        d.polygon([(x + 10, y + 22), (cx, y + 6), (x + w - 10, y + 22)], fill=(196, 84, 52))
        d.rectangle([x + 14, y + 22, x + w - 14, y + 30], fill=(238, 226, 196))
        for i in range(7):
            px = x + 22 + i * (w - 44) // 6
            d.rectangle([px - 4, y + 30, px + 4, y + h - 12], fill=(238, 226, 196))
        d.rectangle([x + 10, y + h - 12, x + w - 10, y + h - 6], fill=(196, 84, 52))
    elif name == "dish":
        for i, (sx, sy) in enumerate([(x + 26, y + 16), (cx, y + 10), (x + w - 26, y + 16)]):
            d.rectangle([sx - 8, sy - 5, sx + 8, sy + 5], fill=(230, 234, 240))
            d.line([sx, sy + 5, cx, y + h - 16], fill=(250, 205, 110), width=2)
        d.polygon([(cx - 24, y + h - 26), (cx + 24, y + h - 26), (cx, y + h - 8)], fill=(220, 224, 230))
        d.rectangle([x, y + h - 8, x + w, y + h], fill=(90, 70, 52))
    elif name == "church":
        d.rectangle([cx - 30, y + 26, cx + 30, y + h - 8], fill=(244, 238, 224))
        d.polygon([(cx - 36, y + 26), (cx, y + 10), (cx + 36, y + 26)], fill=(120, 72, 48))
        d.rectangle([cx - 3, y + 2, cx + 3, y + 16], fill=INK)
        d.rectangle([cx - 8, y + 6, cx + 8, y + 10], fill=INK)
        d.rectangle([cx - 8, y + h - 30, cx + 8, y + h - 8], fill=(90, 60, 40))
        for fx in (cx - 42, cx + 38):
            d.polygon([(fx, y + h - 8), (fx + 7, y + h - 30), (fx + 14, y + h - 8)], fill=(246, 130, 36))
    elif name == "seats":
        for r in range(3):
            for i in range(9):
                c = [TEAL, AMBER, RED, NAVY][(i + r) % 4] if (i + 2 * r) % 5 else (200, 204, 210)
                sx = x + 16 + i * (w - 32) // 8
                d.ellipse([sx - 6, y + 14 + r * 17, sx + 6, y + 26 + r * 17], fill=c)
    elif name == "storm":
        d.ellipse([cx - 52, y + 8, cx + 8, y + 36], fill=(90, 102, 120))
        d.ellipse([cx - 16, y + 4, cx + 52, y + 34], fill=(70, 84, 104))
        for i in range(7):
            rx = x + 18 + i * (w - 36) // 6
            d.line([rx, y + 38, rx - 7, y + h - 16], fill=(52, 110, 190), width=3)
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(52, 110, 190))
    elif name == "chess":
        sq = min(w, h) // 5
        ox, oy = cx - sq * 2, y + (h - sq * 4) // 2
        for r in range(4):
            for c in range(4):
                d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq, oy + (r + 1) * sq],
                            fill=(240, 228, 200) if (r + c) % 2 == 0 else (110, 78, 52))
        d.ellipse([ox + sq - 7, oy + 4, ox + sq + 7, oy + 18], fill=INK)
        d.polygon([(ox + sq - 9, oy + sq), (ox + sq + 9, oy + sq), (ox + sq + 4, oy + 16),
                   (ox + sq - 4, oy + 16)], fill=INK)
    elif name == "clipper":
        d.ellipse([x + w - 74, y + 6, x + w - 6, y + h - 6], fill=(70, 130, 200))
        d.ellipse([x + w - 58, y + 18, x + w - 34, y + 36], fill=(90, 170, 110))
        d.rectangle([x + 34, cy - 8, x + 66, cy + 8], fill=(230, 234, 240))
        d.rectangle([x + 8, cy - 20, x + 32, cy + 20], fill=(52, 92, 168))
        d.arc([x + 20, y + 4, x + w - 30, y + h + 26], 300, 60, fill=(250, 205, 110), width=2)
    elif name == "island":
        d.ellipse([x - 20, y + h - 30, x + w + 20, y + h + 30], fill=(70, 150, 96))
        d.polygon([(cx - 46, y + h - 18), (cx, y + 14), (cx + 46, y + h - 18)], fill=(52, 120, 80))
        d.line([cx, y + 14, cx, y + 2], fill=INK, width=2)
        d.rectangle([cx, y + 2, cx + 22, y + 13], fill=RED)
    elif name == "court":
        d.rectangle([x + 12, y + h - 14, x + w - 12, y + h - 7], fill=(120, 84, 52))
        d.rectangle([cx - 30, cy - 22, cx + 6, cy - 6], fill=(140, 96, 58))
        d.line([cx - 4, cy - 14, cx + 34, cy + 18], fill=(140, 96, 58), width=7)
        d.rectangle([cx - 44, y + h - 24, cx + 44, y + h - 15], fill=(90, 60, 40))
    elif name == "heat":
        d.ellipse([cx - 24, y + 8, cx + 24, y + 56], fill=(246, 150, 36))
        for a in range(8):
            import math
            x1 = cx + 30 * math.cos(a * math.pi / 4)
            y1 = y + 32 + 30 * math.sin(a * math.pi / 4)
            x2 = cx + 40 * math.cos(a * math.pi / 4)
            y2 = y + 32 + 40 * math.sin(a * math.pi / 4)
            d.line([x1, y1, x2, y2], fill=(246, 150, 36), width=4)
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(214, 150, 84))


# ---------------------------------------------------------------- header
d.rectangle([0, 0, W, 30], fill=NAVY)
text(M, 7, "THE WORLD IN ONE DAY", font(SANS_B, 15), (255, 255, 255))
text(W - M, 8, "48 STORIES  ·  10 REGIONS  ·  15 DRAWN SCENES  ·  THU 3 DEC 2026",
     font(SANS_B, 13), (255, 255, 255), "ra")
text(M, 36, "Thursday 3 December 2026", font(SERIF_B, 56))
text(M, 98, "Kim wraps his Beijing visit; the UN charges war crimes in Lebanon; Kyiv counts its dead.",
     font(SERIF, 20), (70, 62, 52))

stats = [("48", "STORIES, ALL DATED THU 3 DEC"), ("10", "REGIONS  ·  18 FIELDS"),
         ("15", "DRAWN SCENES  ·  MAP PINS 1-15")]
sx = M
for i, (num, lab) in enumerate(stats):
    bw = CW // 3 if i < 2 else CW - 2 * (CW // 3)
    d.rectangle([sx, 126, sx + bw, 152], outline=LINE, fill=CARD)
    text(sx + 12, 129, num, font(SERIF_B, 22), RED)
    text(sx + 52, 135, lab, font(SANS_B, 12))
    sx += bw

ticks = [("OVERNIGHT", "Kim-Xi talks end"), ("MORNING", "UN: Lebanon crimes"),
         ("MIDDAY", "Kyiv strikes"), ("AFTERNOON", "Epstein bill to Trump"),
         ("EVENING", "Eisenkot coalition"), ("TONIGHT", "Gukesh Game 8")]
tw = CW // 6
for i, (when, what) in enumerate(ticks):
    x = M + i * tw
    d.line([x, 158, x + tw - 8, 158], fill=RED, width=2)
    text(x, 162, when, font(SANS_B, 10), RED)
    text(x, 175, what, font(SANS, 11))

# ---------------------------------------------------------------- cards
# (kicker, headline, deck, source, confidence, scene)
lead = [
    ("1 · EAST ASIA · CHINA — DIPLOMACY", "Kim wraps Beijing visit, heads home",
     "First state visit since 1982 ends in talks and a banquet; Xi pledges steadfast support.",
     "BBC · Reuters", "CONFIRMED", ("dawn", "train")),
    ("2 · MIDDLE EAST · LEBANON — WAR", "UN: Israel war crimes in Lebanon",
     "Rights report finds reasonable grounds; Hezbollah attacks on civilians also war crimes.",
     "UN OHCHR", "OFFICIAL", ("day", "un")),
    ("3 · EUROPE · UKRAINE — WAR", "Kyiv hit again; 25 dead across Ukraine",
     "Drones damage the German embassy; Rubio warns the war may spread beyond Ukraine.",
     "Reuters · BBC", "CONFIRMED", ("night", "kyiv")),
]
row2 = [
    ("4 · N. AMERICA · U.S. — LAW", "Epstein bill goes to Trump's desk",
     "Senate passes it; House voted 419-4.", "AP", "CONFIRMED", ("day", "doc")),
    ("5 · WORLD · ORBIT — SPACE", "China space weapon, Pentagon says",
     "October test put a weapon in low orbit.", "Pentagon", "REPORTED", ("space", "satellite")),
    ("6 · SOUTH ASIA · INDIA — POLITICS", "India passes delimitation, 363-166",
     "Lok Sabha seats may rise to 850; women's quota advances.", "The Hindu", "CONFIRMED", ("dawn", "parliament")),
    ("7 · IRAN — TECH WAR", "Iran used Starlink in attacks",
     "Tehran used SpaceX satellites in strikes.", "Wash. Post", "REPORTED", ("space", "dish")),
    ("8 · MIDDLE EAST · WEST BANK", "Settlers set fire to two churches",
     "Attacks in Taybeh draw condemnation.", "AP", "REPORTED", ("night", "church")),
    ("9 · MIDDLE EAST · ISRAEL", "Eisenkot's path to power narrows",
     "Bennett rules out a minority government.", "Reuters", "CONFIRMED", ("day", "seats")),
]
row3 = [
    ("10 · CALIFORNIA — WEATHER", "Storm threatens Southern California",
     "Flash-flood warnings as winter storm nears coast.", "NWS", "CONFIRMED", ("day", "storm")),
    ("11 · EUROPE · GENEVA — CHESS", "Gukesh faces must-win Game 8",
     "Trails Sindarov 2.5-4.5; has White today.", "FIDE", "CONFIRMED", ("sand", "chess")),
    ("12 · WORLD · SPACE — SCIENCE", "Europa Clipper swings past Earth",
     "Final gravity assist today, bound for Jupiter.", "NASA", "OFFICIAL", ("space", "clipper")),
    ("13 · BOUGAINVILLE", "PNG rejects independence bid",
     "Toroama vows to pursue the 97.7% vote.", "PINA", "CONFIRMED", ("sea", "island")),
    ("14 · EL SALVADOR", "Mass trial of 563 gang suspects",
     "Largest gang trial opens under Bukele.", "AP", "CONFIRMED", ("sand", "court")),
    ("15 · AUSTRALIA — CLIMATE", "Heat dome grips eastern Australia",
     "Sydney warned of 40C; Birdsville 47C.", "BOM", "OFFICIAL", ("dawn", "heat")),
]
CONF = {"CONFIRMED": GREEN, "OFFICIAL": NAVY, "REPORTED": AMBER}
LEAD_STAT = {
    "1": ("1982", "last North Korean state visit to Beijing"),
    "2": ("2 SIDES", "Israel and Hezbollah both cited by the UN"),
    "3": ("25 DEAD", "across Ukraine; German embassy damaged"),
}


def card(x, y, w, h, item, big=False):
    kicker, head, deck, src, conf, sc = item
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE)
    sh = 68 if big else 58
    scene(sc, x + 1, y + 1, w - 2, sh)
    ty = y + sh + 6
    text(x + 8, ty, kicker, font(SANS_B, 10 if big else 8), RED)
    ty += 14 if big else 12
    hf = font(SERIF_B, 22 if big else 15)
    ty = para(x + 8, ty, head, hf, w - 16, 24 if big else 17, max_lines=3)
    ty += 2
    ty = para(x + 8, ty, deck, font(SANS, 12 if big else 10), w - 16,
              15 if big else 12, (58, 60, 66), max_lines=3)
    if big:
        num, lab = LEAD_STAT[kicker.split(" ")[0]]
        d.line([x + 8, y + h - 40, x + w - 8, y + h - 40], fill=LINE, width=1)
        text(x + 8, y + h - 36, num, font(SERIF_B, 18), RED)
        text(x + 8 + d.textlength(num, font(SERIF_B, 18)) + 10, y + h - 31,
             lab, font(SANS, 11), (58, 60, 66))
    text(x + 8, y + h - 18, "SOURCE: " + src, font(SANS, 9), GREY)
    pw = int(d.textlength(conf, font(SANS_B, 10))) + 12
    pill(x + w - pw - 6, y + 6, conf, CONF[conf])


y = 196
lw = (CW - 16) // 3
for i, item in enumerate(lead):
    card(M + i * (lw + 8), y, lw, 212, item, big=True)
y += 220
sw = (CW - 40) // 6
for i, item in enumerate(row2):
    card(M + i * (sw + 8), y, sw, 158, item)
y += 166
for i, item in enumerate(row3):
    card(M + i * (sw + 8), y, sw, 158, item)
y += 166

# ---------------------------------------------------------------- bottom
# Map (left) with pins 1-15 on a simple world silhouette.
map_w, map_h = 252, 200
d.rectangle([M, y, M + map_w, y + map_h], fill=(222, 236, 242), outline=LINE)
text(M + 8, y + 5, "WHERE IT HAPPENED — PINS 1-15", font(SANS_B, 10), NAVY)
land = (168, 188, 160)
# crude continents as polygons in map box coordinates
continents = [
    [(14, 58), (30, 40), (58, 34), (88, 40), (96, 56), (80, 66), (84, 80), (64, 88),
     (52, 78), (34, 82), (24, 70)],                                                   # N America
    [(58, 100), (80, 96), (92, 112), (84, 140), (72, 164), (62, 138), (54, 116)],   # S America
    [(108, 52), (118, 38), (142, 34), (152, 48), (140, 60), (122, 62), (110, 62)],  # Europe
    [(112, 72), (140, 66), (158, 78), (156, 106), (140, 140), (126, 142),
     (116, 112), (108, 88)],                                                         # Africa
    [(150, 42), (190, 32), (226, 38), (238, 56), (220, 72), (206, 66), (196, 88),
     (184, 96), (176, 76), (158, 70), (148, 56)],                                    # Asia
    [(196, 124), (224, 116), (240, 128), (234, 148), (206, 150), (194, 138)],       # Australia
]
for poly in continents:
    d.polygon([(M + px, y + py) for px, py in poly], fill=land)
pins = [(206, 62), (146, 72), (132, 52), (58, 62), (214, 44), (182, 82), (158, 68),
        (148, 78), (144, 84), (34, 66), (120, 50), (224, 30), (240, 108), (52, 92),
        (222, 134)]
for i, (px, py) in enumerate(pins, 1):
    d.ellipse([M + px - 8, y + py - 8, M + px + 8, y + py + 8], fill=RED)
    text(M + px, y + py - 6, str(i), font(SANS_B, 9), (255, 255, 255), "ma")
text(M + 8, y + map_h - 16, "Drawn scenes, not photographs.", font(SANS, 9), GREY)

also = [
    "16 Rubio: Ukraine war may spread — Reuters",
    "17 Hormuz mines; Brent tops $96 — Reuters",
    "18 NATO aid to Ukraine totals €67bn — NATO",
    "19 UK sanctions 17 over Russia — UK govt",
    "20 Harry & Meghan: no extra police guard — BBC",
    "21 Trump pardons boxer Joe Louis — Reuters",
    "22 Haiti reopens main hospital — Reuters",
    "23 Yen at 161.5; Katayama-Bessent call — Reuters",
    "24 Mexico MPs camp in electoral HQ — Reuters",
    "25 Mexico seeks lower U.S. tariffs — Reuters",
    "26 Trump clears Syria military aid — Reuters",
    "27 Lebanon extradites Assad adviser — Reuters",
    "28 Hezbollah protest, 2nd night in Beirut — Reuters",
    "29 U.S. threatens UN food agency funds — Reuters",
    "30 Canada govt networks hit by AI attack — reports",
    "31 Schumer survives leadership challenge — AP",
    "32 Oxford word of year: 'slopaganda' — Oxford",
    "33 India-NZ Test drawn; series 0-0 — ESPN",
    "34 Four Indian women boxers reach finals — TOI",
    "35 ISRO launches NVS-03 satellite — ISRO",
    "36 India reactor reaches criticality — DAE",
    "37 Tata puts Rs11,500cr into Air India — reports",
    "38 Pacific albacore limit 56,096t set — WCPFC",
    "39 Zambia holds rate at 10.75% — BoZ",
    "40 DR Congo starts Ebola vaccine trial — WHO",
    "41 Guinea-Bissau delays vote to 2028 — reports",
    "42 Gambia's Barrow seeks third term — reports",
    "43 Chile arrests 14 French runners — AP",
    "44 Paraguay ex-first lady arrested — reports",
    "45 Bolivia deploys army amid strike — reports",
    "46 Supreme Court weighs gun ban — AP",
    "47 Huang faces Senate chip hearing — Senate",
    "48 Australia growth slows to 1.9% — ABS",
]
ax = M + map_w + 12
aw = W - M - ax
text(ax, y + 2, "AND ALSO ON THURSDAY — STORIES 16-48", font(SANS_B, 12), NAVY)
col_w = aw // 2
for i, s in enumerate(also):
    cx = ax + (i // 17) * col_w
    cy = y + 20 + (i % 17) * 10
    text(cx, cy, s, font(SANS, 10))
y += map_h + 8

# Date-check + footer: near-miss days are named and excluded, not counted.
d.rectangle([M, y, W - M, y + 34], outline=RED, fill=(252, 240, 238))
text(M + 8, y + 4, "DATE CHECK — NOT 3 DECEMBER, LEFT OUT:", font(SANS_B, 10), RED)
text(M + 8, y + 18,
     "Buffett dies at 96 (1 Dec) · Michael Caine dies at 93 (1 Dec) · Alaska M7.5 (29 Nov) · "
     "Mexico M6.8 (30 Nov) · Estonia border shut (1 Dec) · Myanmar bus crash (29 Nov)",
     font(SANS, 10))
text(M, y + 40,
     "Every story above happened or was first reported on Thursday 3 December 2026, in some time zone.  "
     "HOW SURE: OFFICIAL = authority's word · CONFIRMED = 2+ outlets · REPORTED = one outlet.",
     font(SANS, 10), GREY)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, format="PNG", optimize=True)
print(out, os.path.getsize(out), "bytes")
