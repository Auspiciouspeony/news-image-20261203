#!/usr/bin/env python3
"""Render the 3 December 2026 world-news front page as a single PNG.

Reads news.json (stories first reported on Thursday 3 December 2026) and
draws a one-page newspaper front page to entry.png. Deterministic: no
network, no clock, no randomness, so two renders write identical bytes.
Requires Pillow and the Liberation fonts on the build machine only; the
shipped entry is the PNG this script produces (main.py just copies it).
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (247, 242, 230)
INK = (20, 20, 20)
GREY = (105, 100, 88)
RED = (176, 32, 44)
NAVY = (24, 48, 80)
DARK = (16, 28, 46)
LIGHT = (238, 232, 214)
PANEL = (250, 246, 236)
BLUE = (11, 95, 165)
TEAL = (14, 124, 123)
GOLD = (201, 162, 39)
GREEN = (30, 122, 52)
CREAM = (232, 222, 196)

FONT_DIR = "/usr/share/fonts/truetype/liberation"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("LiberationSerif-Bold.ttf", s)
SERIF = lambda s: font("LiberationSerif-Regular.ttf", s)
SERIF_I = lambda s: font("LiberationSerif-Italic.ttf", s)
SANS_B = lambda s: font("LiberationSans-Bold.ttf", s)
SANS = lambda s: font("LiberationSans-Regular.ttf", s)


def wrap(d, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, fnt, fill, leading):
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def badge(d, x, y, text, fill):
    """Small rounded badge; returns width used."""
    fnt = SANS_B(10)
    w = int(d.textlength(text, font=fnt)) + 10
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=fill)
    d.text((x + 5, y + 2), text, font=fnt, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- scenes
def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 30, 58))
    for sx, sy, r in [(14, 14, 2), (60, 8, 1), (120, 20, 2), (180, 10, 1),
                      (210, 26, 2), (40, 30, 1), (150, 6, 1)]:
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r],
                  fill=(240, 230, 180))
    # explosion glow
    d.ellipse([x + w - 78, y + 6, x + w - 18, y + 66], fill=(214, 110, 30))
    d.ellipse([x + w - 66, y + 18, x + w - 30, y + 54], fill=(240, 180, 60))
    # opera house: pediment + columns
    bx, by = x + 16, y + h - 52
    d.polygon([(bx, by), (bx + 84, by), (bx + 42, by - 22)], fill=(232, 222, 196))
    d.rectangle([bx, by, bx + 84, by + 52], fill=(232, 222, 196))
    for i in range(5):
        cx = bx + 6 + i * 16
        d.rectangle([cx, by + 6, cx + 7, by + 52], fill=(200, 188, 158))
    d.rectangle([bx - 4, by + 52, bx + 88, by + 56], fill=(180, 168, 138))
    # broken windows: dark slashes on the facade
    d.line([bx + 58, by + 12, bx + 70, by + 24], fill=(40, 40, 40), width=2)
    d.line([bx + 70, by + 12, bx + 58, by + 24], fill=(40, 40, 40), width=2)
    # drones with red trails
    for dx, dy in [(150, 22), (185, 40), (128, 48)]:
        d.ellipse([x + dx - 3, y + dy - 2, x + dx + 3, y + dy + 2], fill=(220, 60, 50))
        d.line([x + dx - 14, y + dy, x + dx - 4, y + dy], fill=(220, 60, 50), width=2)
    # ground
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(12, 20, 40))


def scene_capitol(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 208))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(120, 160, 90))
    cx = x + w // 2
    # dome
    d.pieslice([cx - 30, y + 6, cx + 30, y + 66], 180, 360, fill=(250, 246, 236))
    d.rectangle([cx - 30, y + 34, cx + 30, y + 48], fill=(250, 246, 236))
    d.rectangle([cx - 2, y + 2, cx + 2, y + 10], fill=(120, 120, 110))
    d.ellipse([cx - 4, y, cx + 4, y + 6], fill=(120, 120, 110))
    # wings
    d.rectangle([x + 8, y + 44, cx - 32, y + h - 18], fill=(240, 236, 220))
    d.rectangle([cx + 32, y + 44, x + w - 8, y + h - 18], fill=(240, 236, 220))
    for i in range(4):
        d.rectangle([x + 16 + i * 14, y + 48, x + 22 + i * 14, y + h - 22],
                    fill=(200, 190, 165))
        d.rectangle([cx + 40 + i * 14, y + 48, cx + 46 + i * 14, y + h - 22],
                    fill=(200, 190, 165))
    d.rectangle([x + 8, y + 44, x + w - 8, y + 47], fill=(200, 190, 165))
    # red-white stripes on the lawn edge
    for i in range(6):
        d.rectangle([x + 8 + i * 12, y + h - 10, x + 18 + i * 12, y + h - 6],
                    fill=RED if i % 2 == 0 else (255, 255, 255))


def scene_space(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(8, 12, 28))
    for sx, sy, r in [(10, 12, 2), (44, 26, 1), (90, 8, 2), (150, 18, 1),
                      (200, 10, 2), (30, 44, 1), (120, 40, 1), (180, 48, 1),
                      (70, 14, 1), (220, 34, 1)]:
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r],
                  fill=(255, 255, 255))
    # Earth arc
    d.ellipse([x - 40, y + h - 22, x + w + 40, y + h + 90], fill=(30, 90, 160))
    d.ellipse([x - 20, y + h - 16, x + w + 20, y + h + 70], fill=(45, 120, 190))
    # satellite
    sx, sy = x + w - 96, y + 16
    d.rectangle([sx + 18, sy + 12, sx + 42, sy + 30], fill=(200, 200, 205))
    d.rectangle([sx, sy + 16, sx + 18, sy + 26], fill=(40, 90, 180))
    d.rectangle([sx + 42, sy + 16, sx + 60, sy + 26], fill=(40, 90, 180))
    d.line([sx + 30, sy + 30, sx + 30, sy + 38], fill=(200, 200, 205), width=3)
    # kinetic streak
    d.line([x + 20, y + 66, x + 120, y + 26], fill=(240, 80, 50), width=3)
    d.ellipse([x + 116, y + 22, x + 126, y + 32], fill=(255, 200, 80))


def scene_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    bx, by, s = x + 12, y + 6, 9
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([bx + c * s, by + r * s, bx + (c + 1) * s,
                             by + (r + 1) * s], fill=(180, 170, 145))
    d.rectangle([bx, by, bx + 8 * s, by + 8 * s], outline=INK, width=2)
    # two kings: white left, black right
    for kx, col, oc in [(bx + 18, (250, 246, 236), INK), (bx + 50, INK, (250, 246, 236))]:
        ky = by + 26
        d.polygon([(kx - 8, ky + 12), (kx - 5, ky - 8), (kx, ky - 2),
                   (kx + 5, ky - 8), (kx + 8, ky + 12)], fill=col, outline=oc)
        d.rectangle([kx - 10, ky + 12, kx + 10, ky + 18], fill=col, outline=oc)
    # score chip
    d.rounded_rectangle([x + 108, y + 10, x + w - 10, y + 38], radius=6, fill=NAVY)
    d.text((x + 116, y + 16), "4½–2½", font=SANS_B(15), fill=(255, 255, 255))
    d.text((x + 108, y + 48), "SINDAROV LEADS", font=SANS_B(11), fill=RED)


def scene_beijing(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(172, 28, 36))
    # gate
    gx, gy = x + w // 2 - 52, y + h - 58
    d.rectangle([gx, gy, gx + 104, gy + 58], fill=(214, 170, 60))
    d.rectangle([gx - 8, gy - 6, gx + 112, gy + 4], fill=(140, 20, 28))
    d.polygon([(gx - 8, gy - 6), (gx + 52, gy - 26), (gx + 112, gy - 6)],
              fill=(140, 20, 28))
    for i in range(5):
        d.rectangle([gx + 10 + i * 19, gy + 12, gx + 22 + i * 19, gy + 46],
                    fill=(120, 20, 28))
    d.rectangle([gx, gy + 46, gx + 104, gy + 50], fill=(120, 20, 28))
    # stars
    for sx, sy in [(x + 18, y + 12), (x + 36, y + 22), (x + 14, y + 34)]:
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=GOLD)
    # flags
    for fx in (x + w - 46, x + w - 24):
        d.line([fx, y + 14, fx, y + 52], fill=(230, 220, 200), width=2)
        d.polygon([(fx, y + 14), (fx + 16, y + 20), (fx, y + 26)], fill=GOLD)


def scene_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 40, 56))
    # circuit traces
    for ty in (18, 40, 62, 80):
        d.line([x + 8, y + ty, x + w - 8, y + ty], fill=(30, 120, 130), width=2)
        d.ellipse([x + w - 16, y + ty - 3, x + w - 10, y + ty + 3], fill=(60, 200, 190))
    # chip
    cx, cy = x + w // 2 - 30, y + h // 2 - 26
    for i in range(5):
        d.line([cx + 6 + i * 12, cy - 8, cx + 6 + i * 12, cy], fill=(200, 200, 205), width=3)
        d.line([cx + 6 + i * 12, cy + 52, cx + 6 + i * 12, cy + 60], fill=(200, 200, 205), width=3)
    d.rectangle([cx, cy, cx + 60, cy + 52], fill=(30, 60, 90), outline=(200, 200, 205), width=2)
    d.rectangle([cx + 14, cy + 14, cx + 46, cy + 38], fill=(20, 40, 60))
    d.text((cx + 22, cy + 20), "AI", font=SANS_B(16), fill=(90, 220, 200))


def scene_glasses(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 208))
    cx, cy = x + w // 2, y + h // 2 + 4
    # glasses
    d.rounded_rectangle([cx - 52, cy - 14, cx - 8, cy + 16], radius=8,
                        outline=INK, width=4)
    d.rounded_rectangle([cx + 8, cy - 14, cx + 52, cy + 16], radius=8,
                        outline=INK, width=4)
    d.line([cx - 8, cy - 2, cx + 8, cy - 2], fill=INK, width=4)
    d.line([cx - 52, cy - 6, cx - 62, cy - 12], fill=INK, width=4)
    d.line([cx + 52, cy - 6, cx + 62, cy - 12], fill=INK, width=4)
    # prohibition ring + slash
    d.ellipse([cx - 66, cy - 34, cx + 66, cy + 36], outline=RED, width=7)
    d.line([cx - 50, cy + 26, cx + 50, cy - 26], fill=RED, width=7)


def scene_capetown(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 204, 182))
    # Table Mountain silhouette
    d.polygon([(x, y + h), (x, y + 52), (x + 30, y + 34), (x + 90, y + 34),
               (x + 120, y + 52), (x + w, y + 44), (x + w, y + h)],
              fill=(90, 100, 110))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(70, 80, 88))
    # document + magnifier
    d.rectangle([x + 16, y + 12, x + 66, y + 46], fill=(250, 246, 236),
                outline=INK, width=2)
    for i, ly in enumerate((20, 27, 34)):
        d.line([x + 22, y + ly, x + 60, y + ly], fill=GREY, width=2)
    d.ellipse([x + w - 62, y + 8, x + w - 26, y + 44], outline=RED, width=4)
    d.line([x + w - 30, y + 40, x + w - 14, y + 54], fill=RED, width=4)


def scene_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    # ballot box
    bx, by = x + w // 2 - 46, y + h - 58
    d.rectangle([bx, by + 14, bx + 92, by + 58], fill=(200, 60, 50))
    d.polygon([(bx - 6, by + 14), (bx + 46, by - 8), (bx + 98, by + 14)],
              fill=(176, 32, 44))
    d.rectangle([bx + 36, by - 2, bx + 56, by + 4], fill=INK)
    # paper slip with check
    d.polygon([(bx + 40, by - 34), (bx + 54, by - 34), (bx + 54, by - 4),
               (bx + 40, by - 4)], fill=(255, 255, 255), outline=INK)
    d.line([bx + 43, by - 22, bx + 47, by - 16], fill=GREEN, width=3)
    d.line([bx + 47, by - 16, bx + 52, by - 28], fill=GREEN, width=3)


SCENES = {"kyiv": scene_kyiv, "capitol": scene_capitol, "space": scene_space,
          "chess": scene_chess, "beijing": scene_beijing, "chip": scene_chip,
          "glasses": scene_glasses, "capetown": scene_capetown,
          "ballot": scene_ballot}


# ------------------------------------------------------------- map data
# Coarse continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 72), (-65, 60), (-55, 47), (-60, 45), (-75, 35), (-80, 25),
     (-85, 20), (-90, 15), (-95, 18), (-105, 20), (-115, 30), (-125, 40),
     (-125, 50), (-140, 60), (-155, 58), (-165, 60)],
    [(-55, 60), (-45, 60), (-40, 70), (-50, 76), (-60, 74), (-58, 64)],
    [(-80, 10), (-75, 5), (-80, -5), (-85, -15), (-75, -25), (-70, -35),
     (-65, -45), (-60, -55), (-55, -40), (-45, -30), (-40, -20), (-35, -8),
     (-40, 0), (-50, 0), (-60, 5), (-70, 10)],
    [(-18, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 10), (51, 12), (43, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (8, -5), (8, 5), (-5, 5), (-15, 10)],
    [(-10, 36), (-10, 43), (-2, 48), (0, 50), (5, 55), (10, 58), (18, 56),
     (21, 55), (25, 60), (30, 62), (30, 70), (40, 68), (55, 68), (70, 72),
     (90, 75), (110, 76), (130, 72), (150, 70), (170, 66), (178, 65),
     (170, 60), (160, 55), (145, 45), (140, 40), (130, 35), (127, 35),
     (120, 30), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22),
     (80, 10), (77, 8), (72, 20), (65, 25), (58, 26), (52, 28), (48, 30),
     (42, 28), (38, 35), (35, 36), (30, 36), (25, 38), (20, 40), (15, 44),
     (10, 44), (3, 42), (0, 40), (-5, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (150, -25), (146, -20),
     (142, -15), (140, -12), (135, -12), (130, -13), (125, -15), (120, -18),
     (114, -21)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (144, 44),
     (141, 40), (139, 37), (136, 34), (132, 33)],
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -41), (172, -43),
     (168, -46)],
]


def draw_map(d, x, y, w, h, dots):
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 238),
                outline=(150, 160, 170), width=1)
    def px(lon, lat):
        return (x + (lon + 180) / 360.0 * w,
                y + (78 - lat) / 138.0 * h)
    for poly in CONTINENTS:
        d.polygon([px(lon, lat) for lon, lat in poly], fill=(190, 198, 180),
                  outline=(140, 150, 135))
    for lon, lat, n in dots:
        cx, cy = px(lon, lat)
        r = 7 if n <= 9 else 5
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        if n <= 9:
            t = str(n)
            tw = d.textlength(t, font=SANS_B(8))
            d.text((cx - tw / 2, cy - 4), t, font=SANS_B(8),
                   fill=(255, 255, 255))


def draw_card(img, d, card, x, y, w, h, scene_h, hsize=21):
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=(190, 182, 160),
                width=1)
    # scene, drawn on its own layer so nothing spills past its frame
    layer = Image.new("RGB", (w - 2, scene_h), PAPER)
    sd = ImageDraw.Draw(layer)
    SCENES[card["scene"]](sd, 0, 0, w - 2, scene_h)
    img.paste(layer, (x + 1, y + 1))
    # number badge + tag chip on the scene
    n = card["n"]
    d.ellipse([x + 8, y + 8, x + 30, y + 30], fill=RED, outline=(255, 255, 255),
              width=2)
    t = str(n)
    tw = d.textlength(t, font=SANS_B(13))
    d.text((x + 19 - tw / 2, y + 12), t, font=SANS_B(13), fill=(255, 255, 255))
    badge(d, x + w - 8 - (int(d.textlength(card["tag"], font=SANS_B(10))) + 10),
          y + 8, card["tag"], RED)
    ty = y + scene_h + 7
    # section label + how-sure badge
    d.text((x + 8, ty), card["section"], font=SANS_B(11), fill=BLUE)
    bw = badge(d, x + w - 8 - (int(d.textlength(card["badge"], font=SANS_B(10))) + 10),
               ty, card["badge"], GREEN if card["badge"] == "OFFICIAL" else BLUE)
    ty += 17
    # headline
    hl = wrap(d, card["headline"], SERIF_B(hsize), w - 16)
    ty = draw_lines(d, hl[:2], x + 8, ty, SERIF_B(hsize), INK, hsize + 2)
    ty += 2
    # deck
    dk = wrap(d, card["deck"], SANS(11), w - 16)
    ty = draw_lines(d, dk[:2], x + 8, ty, SANS(11), (40, 40, 40), 14)
    # source line pinned near the card bottom
    d.text((x + 8, y + h - 14), card["source"], font=SANS(10), fill=GREY)


def draw_numbers(d, numbers, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=DARK)
    d.text((x + 12, y + 9), "THE DAY IN NUMBERS", font=SANS_B(13), fill=GOLD)
    d.line([x + 12, y + 28, x + w - 12, y + 28], fill=(80, 100, 130), width=1)
    cy = y + 34
    for num, label in numbers:
        d.text((x + 12, cy), num, font=SERIF_B(19), fill=(255, 255, 255))
        lw = wrap(d, label, SANS(10), w - 96)
        draw_lines(d, lw[:2], x + 88, cy + 1, SANS(10), (200, 205, 215), 12)
        cy += 29


def render(data):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 14
    CW = W - 2 * M
    # ---- top strip
    d.text((M, 8), data["masthead"], font=SANS_B(13), fill=INK)
    counts = data["counts"]
    cw = d.textlength(counts, font=SANS_B(10))
    d.text((W - M - cw, 10), counts, font=SANS_B(10), fill=GREY)
    d.line([M, 28, W - M, 28], fill=INK, width=2)
    # ---- date headline
    d.text((M, 34), data["date"], font=SERIF_B(60), fill=INK)
    # ---- kicker
    d.text((M, 102), data["kicker"], font=SERIF_I(17), fill=RED)
    d.line([M, 124, W - M, 124], fill=INK, width=1)
    # ---- region pills
    px = M
    py = 130
    pill_colors = [NAVY, BLUE, TEAL, GREEN, (120, 70, 140), (90, 90, 90)]
    for (name, count), col in zip(data["regions"], pill_colors):
        label = "%s %d" % (name, count)
        wdt = int(d.textlength(label, font=SANS_B(11))) + 14
        d.rounded_rectangle([px, py, px + wdt, py + 18], radius=9, fill=col)
        d.text((px + 7, py + 3), label, font=SANS_B(11), fill=(255, 255, 255))
        px += wdt + 6
    # ---- UTC timeline strip
    ty = 154
    d.rectangle([M, ty, W - M, ty + 20], fill=NAVY)
    d.text((M + 8, ty + 4), "THURSDAY IN UTC", font=SANS_B(11), fill=GOLD)
    tx = M + 130
    for t, label in data["timeline"]:
        d.text((tx, ty + 4), t, font=SANS_B(11), fill=GOLD)
        tx += int(d.textlength(t, font=SANS_B(11))) + 6
        d.text((tx, ty + 4), label, font=SANS(11), fill=(255, 255, 255))
        tx += int(d.textlength(label, font=SANS(11))) + 26
    # ---- rows of cards
    cards = data["cards"]
    gap = 8
    # row 1: 3 cards + numbers sidebar
    y1, h1 = 180, 206
    cw1 = (CW - 3 * gap) // 4
    for i in range(3):
        draw_card(img, d, cards[i], M + i * (cw1 + gap), y1, cw1, h1, 84, hsize=19)
    draw_numbers(d, data["numbers"], M + 3 * (cw1 + gap), y1, cw1, h1)
    # row 2: 3 cards
    y2, h2 = y1 + h1 + gap, 202
    cw2 = (CW - 2 * gap) // 3
    for i in range(3, 6):
        draw_card(img, d, cards[i], M + (i - 3) * (cw2 + gap), y2, cw2, h2, 84)
    # row 3: 3 cards
    y3, h3 = y2 + h2 + gap, 198
    for i in range(6, 9):
        draw_card(img, d, cards[i], M + (i - 6) * (cw2 + gap), y3, cw2, h3, 84)
    # ---- briefs + map
    by = y3 + h3 + gap
    bh = 134
    d.text((M, by), "ALSO ON THURSDAY 3 DECEMBER", font=SANS_B(13), fill=INK)
    d.line([M, by + 18, M + 630, by + 18], fill=INK, width=1)
    briefs = data["briefs"]
    col_w = 315
    for col in range(2):
        bx = M + col * col_w
        cy = by + 24
        for j, (place, text) in enumerate(briefs[col * 8:(col + 1) * 8]):
            n = 10 + col * 8 + j
            d.text((bx, cy), "%d" % n, font=SANS_B(11), fill=RED)
            line = "%s: %s" % (place, text)
            lines = wrap(d, line, SANS(11), col_w - 24)
            draw_lines(d, lines[:1], bx + 20, cy, SANS(11), INK, 13)
            cy += 13
    # map panel
    mx = M + 640
    mw = W - M - mx
    d.text((mx, by), "WHERE IT HAPPENED", font=SANS_B(13), fill=INK)
    d.line([mx, by + 18, W - M, by + 18], fill=INK, width=1)
    draw_map(d, mx, by + 24, mw, bh - 30, data["map_dots"])
    d.text((mx, by + bh - 4), "numbered: pictured above  ·  dot: also on Thursday",
           font=SANS(9), fill=GREY)
    # ---- footer
    fy = by + bh + 8
    d.line([M, fy, W - M, fy], fill=INK, width=2)
    fy += 6
    dc = wrap(d, data["datecheck"], SANS(11), CW)
    fy = draw_lines(d, dc, M, fy, SANS(11), INK, 14)
    fy += 2
    d.text((M, fy), data["howsure"], font=SANS_B(10), fill=GREY)
    fn = data["footnote"]
    fw = d.textlength(fn, font=SANS(10))
    d.text((W - M - fw, fy), fn, font=SANS(10), fill=GREY)
    return img


def main():
    with open(os.path.join(HERE, "news.json"), encoding="utf-8") as f:
        data = json.load(f)
    img = render(data)
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes", img.size)


if __name__ == "__main__":
    main()
