#!/usr/bin/env python3
"""THE WORLD IN ONE DAY -- Saturday 5 December 2026.

Draws a newspaper front page (1024x1024 PNG) summing up the world news of
5 December 2026: 6 featured stories with hand-drawn pictograms, 24 stories
in brief across 12 regions, plus a markets / observances / sources strip.

Pure Python standard library only. No network, no Pillow, no image files.
The PNG encoder, the 5x7 bitmap font and every pictogram are built from
scratch in this file. Fully deterministic: run it twice, get identical bytes.

Usage:
    MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
"""

import binascii
import hashlib
import math
import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (252, 250, 244)
INK = (22, 22, 22)
RED = (182, 32, 32)
GRAY = (105, 105, 105)
FAINT = (222, 220, 212)
BLUE = (28, 84, 158)
GOLD = (212, 175, 55)
ORANGE = (224, 110, 20)
GREEN = (46, 110, 60)
OLIVE = (58, 84, 44)
MIDGRAY = (150, 150, 150)
DARKGRAY = (90, 90, 90)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------------------
# 5x7 bitmap font, drawn from scratch. Each glyph is 7 rows of 5 cells.
# '#' is a filled cell, '.' is empty.
# ---------------------------------------------------------------------------

FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#..##", "#..##"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '&': (".###.", "#...#", "#...#", ".#.#.", "#.#..", "#.#.#", ".##.#"),
    'o': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    '\u2022': (".....", ".....", "..#..", ".###.", ".###.", "..#..", "....."),
}

BLANK = (".....", ".....", ".....", ".....", ".....", ".....", ".....")


def glyph_for(ch):
    if ch in FONT:
        return FONT[ch]
    if ch.islower():
        return FONT.get(ch.upper(), BLANK)
    return BLANK


# ---------------------------------------------------------------------------
# Canvas: an RGB pixel buffer plus drawing primitives.
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set_pixel(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def border_rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set_pixel(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def thick_line(self, x0, y0, x1, y1, color, w=3):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        half = w // 2
        while True:
            self.fill_rect(x - half, y - half, w, w, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_circle(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            rem = r * r - dy * dy
            if rem < 0:
                continue
            dx = int(math.sqrt(rem))
            self.fill_rect(cx - dx, y, 2 * dx + 1, 1, color)

    def circle_outline(self, cx, cy, r, color):
        x, y, d = 0, r, 1 - r
        while x <= y:
            for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                           (cx + x, cy - y), (cx - x, cy - y),
                           (cx + y, cy + x), (cx - y, cy + x),
                           (cx + y, cy - x), (cx - y, cy - x)):
                self.set_pixel(px, py, color)
            x += 1
            if d < 0:
                d += 2 * x + 1
            else:
                y -= 1
                d += 2 * (x - y) + 1

    def fill_triangle(self, p1, p2, p3, color):
        def edge(ax, ay, bx, by, cx, cy):
            return (cx - ax) * (by - ay) - (cy - ay) * (bx - ax)

        xs = (p1[0], p2[0], p3[0])
        ys = (p1[1], p2[1], p3[1])
        area = edge(p1[0], p1[1], p2[0], p2[1], p3[0], p3[1])
        if area == 0:
            return
        minx = max(0, min(xs))
        maxx = min(self.w - 1, max(xs))
        miny = max(0, min(ys))
        maxy = min(self.h - 1, max(ys))
        for y in range(miny, maxy + 1):
            for x in range(minx, maxx + 1):
                w0 = edge(p2[0], p2[1], p3[0], p3[1], x, y)
                w1 = edge(p3[0], p3[1], p1[0], p1[1], x, y)
                w2 = edge(p1[0], p1[1], p2[0], p2[1], x, y)
                if area > 0:
                    inside = w0 >= 0 and w1 >= 0 and w2 >= 0
                else:
                    inside = w0 <= 0 and w1 <= 0 and w2 <= 0
                if inside:
                    self.set_pixel(x, y, color)

    # -- text ---------------------------------------------------------------

    def text_width(self, text, scale, spacing=1):
        if not text:
            return 0
        return len(text) * (5 * scale + spacing) - spacing

    def draw_text(self, x, y, text, scale, color, spacing=1):
        cx = x
        for ch in text:
            glyph = glyph_for(ch)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 5 * scale + spacing

    def draw_text_centered(self, cx, y, text, scale, color, spacing=1):
        w = self.text_width(text, scale, spacing)
        self.draw_text(cx - w // 2, y, text, scale, color, spacing)


# ---------------------------------------------------------------------------
# Pictograms -- simple scenes built from circles, rectangles, triangles
# and lines. Each draws inside a ~304 px wide, ~66 px tall band whose top
# edge is `top` and whose horizontal centre is `cx`.
# ---------------------------------------------------------------------------

def wavy_line(c, x0, x1, y, color, amp=3, step=12):
    pts = []
    x = x0
    up = True
    while x < x1:
        pts.append((x, y - amp if up else y + amp))
        up = not up
        x += step
    pts.append((x1, y))
    for a, b in zip(pts, pts[1:]):
        c.line(a[0], a[1], b[0], b[1], color)


def draw_jet(c, cx, top):
    """Fighter jet over sea waves."""
    cy = top + 30
    # tail fin
    c.fill_triangle((cx - 68, cy - 6), (cx - 52, cy - 30), (cx - 40, cy - 6), INK)
    # fuselage, nose pointing right
    c.fill_triangle((cx - 68, cy + 5), (cx + 84, cy - 3), (cx - 68, cy - 9), INK)
    # swept wing below the body
    c.fill_triangle((cx + 8, cy + 1), (cx - 28, cy + 26), (cx - 44, cy + 1), INK)
    # cockpit window
    c.fill_circle(cx + 52, cy - 5, 4, PAPER)
    # exhaust flame
    c.fill_triangle((cx - 68, cy - 6), (cx - 84, cy - 2), (cx - 68, cy + 2), ORANGE)
    # sea waves
    wavy_line(c, cx - 88, cx + 88, top + 56, BLUE)
    wavy_line(c, cx - 88, cx + 88, top + 61, BLUE)
    wavy_line(c, cx - 88, cx + 88, top + 66, BLUE)


def draw_tunnel(c, cx, top):
    """Tunnel arch with fire inside and smoke above."""
    base = top + 64
    # outer dome
    c.fill_circle(cx, base, 50, INK)
    c.fill_rect(cx - 50, base, 100, 60, PAPER)
    # inner dome cut out
    c.fill_circle(cx, base, 38, PAPER)
    c.fill_rect(cx - 38, base, 76, 60, PAPER)
    # flames inside the arch
    c.fill_triangle((cx - 18, base), (cx, top + 34), (cx + 18, base), ORANGE)
    c.fill_triangle((cx - 10, base), (cx, top + 44), (cx + 10, base), RED)
    c.fill_triangle((cx - 5, base), (cx, top + 52), (cx + 5, base), GOLD)
    # smoke puffs above the arch
    c.fill_circle(cx - 20, top + 8, 6, MIDGRAY)
    c.fill_circle(cx + 2, top + 4, 7, MIDGRAY)
    c.fill_circle(cx + 22, top + 9, 5, MIDGRAY)
    # road line at the base
    c.thick_line(cx - 50, base, cx + 50, base, INK, 2)


def draw_bitcoin(c, cx, top):
    """Gold coin with a B and a sharp red down arrow."""
    cy = top + 32
    coin_cx = cx - 18
    c.fill_circle(coin_cx, cy, 28, GOLD)
    c.circle_outline(coin_cx, cy, 28, INK)
    c.circle_outline(coin_cx, cy, 27, INK)
    c.draw_text(coin_cx - 10, cy - 14, "B", 4, INK)
    # red down arrow
    ax = cx + 42
    c.thick_line(ax, cy - 26, ax, cy + 12, RED, 6)
    c.fill_triangle((ax - 12, cy + 10), (ax + 12, cy + 10), (ax, cy + 30), RED)


def draw_prison(c, cx, top):
    """Figure behind vertical prison bars."""
    # figure (drawn first, bars go over it)
    c.fill_circle(cx, top + 24, 9, DARKGRAY)
    c.fill_rect(cx - 20, top + 36, 40, 26, DARKGRAY)
    c.fill_triangle((cx - 20, top + 36), (cx + 20, top + 36), (cx, top + 28), DARKGRAY)
    # bars
    for i in range(6):
        bx = cx - 75 + i * 30
        c.fill_rect(bx, top + 6, 9, 58, INK)
    # floor
    c.thick_line(cx - 84, top + 64, cx + 84, top + 64, INK, 2)


def draw_grenade(c, cx, top):
    """Grenade with pin ring and blast lines."""
    bx, by = cx - 8, top + 38
    # blast rays around the body
    for k in range(8):
        ang = math.pi * k / 4.0 + math.pi / 8.0
        x0 = int(bx + 26 * math.cos(ang))
        y0 = int(by + 26 * math.sin(ang))
        x1 = int(bx + 38 * math.cos(ang))
        y1 = int(by + 38 * math.sin(ang))
        c.line(x0, y0, x1, y1, ORANGE if k % 2 == 0 else RED)
    # body
    c.fill_circle(bx, by, 21, OLIVE)
    c.circle_outline(bx, by, 21, INK)
    c.circle_outline(bx, by, 20, INK)
    # fuse neck and pin ring
    c.fill_rect(bx - 8, top + 12, 16, 8, INK)
    c.line(bx + 8, top + 14, cx + 14, top + 10, INK)
    c.circle_outline(cx + 18, top + 10, 7, INK)
    c.circle_outline(cx + 18, top + 10, 6, INK)


def draw_flags(c, cx, top):
    """North Korea and China flags side by side, handshake below."""
    # poles
    c.thick_line(cx - 62, top + 8, cx - 62, top + 56, INK, 3)
    c.thick_line(cx + 16, top + 8, cx + 16, top + 56, INK, 3)
    # North Korea flag: blue / white / red / white / blue bands
    fx, fy = cx - 62, top + 8
    c.fill_rect(fx, fy, 44, 6, BLUE)
    c.fill_rect(fx, fy + 6, 44, 3, WHITE)
    c.fill_rect(fx, fy + 9, 44, 7, RED)
    c.fill_rect(fx, fy + 16, 44, 3, WHITE)
    c.fill_rect(fx, fy + 19, 44, 5, BLUE)
    c.border_rect(fx, fy, 44, 24, INK, 1)
    c.fill_circle(fx + 22, fy + 12, 5, WHITE)
    c.fill_circle(fx + 22, fy + 12, 2, RED)
    # China flag: red field, five gold stars
    gx, gy = cx + 16, top + 8
    c.fill_rect(gx, gy, 44, 24, RED)
    c.border_rect(gx, gy, 44, 24, INK, 1)
    c.fill_circle(gx + 10, gy + 9, 3, GOLD)
    for sx, sy in ((gx + 20, gy + 5), (gx + 24, gy + 10),
                   (gx + 20, gy + 15), (gx + 15, gy + 13)):
        c.fill_circle(sx, sy, 2, GOLD)
    # handshake: two forearms meeting at clasped hands
    c.thick_line(cx - 56, top + 60, cx - 6, top + 48, INK, 7)
    c.thick_line(cx + 56, top + 60, cx + 6, top + 48, INK, 7)
    c.fill_circle(cx, top + 48, 7, PAPER)
    c.circle_outline(cx, top + 48, 7, INK)
    c.line(cx - 14, top + 40, cx - 6, top + 36, INK)
    c.line(cx + 14, top + 40, cx + 6, top + 36, INK)


# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------

FEATURED = [
    ("MIDDLE EAST",
     ("F-16 DOWN NEAR", "STRAIT OF HORMUZ"),
     ("US JET CRASHES,", "PILOT RESCUED"),
     draw_jet),
    ("ASIA",
     ("TUNNEL FIRE KILLS", "26 IN CHINA"),
     ("TRUCK BLAZE SPREADS", "IN FUJIAN TUNNEL"),
     draw_tunnel),
    ("MARKETS",
     ("BITCOIN BELOW $43K", "DOWN 16% IN A DAY"),
     ("POST-QUANTUM FEARS", "RATTLE CRYPTO MARKETS"),
     draw_bitcoin),
    ("AMERICAS",
     ("BOLTON JAILED FOR", "SIX MONTHS"),
     ("EX-TRUMP ADVISER SENTENCED", "OVER CLASSIFIED FILES"),
     draw_prison),
    ("MIDDLE EAST",
     ("GRENADE ATTACK IN", "LEBANON WOUNDS 3"),
     ("THREE SOLDIERS HURT", "AMID HEZBOLLAH PROTESTS"),
     draw_grenade),
    ("ASIA",
     ("KIM ENDS CHINA", "STATE VISIT"),
     ("NORTH KOREA LEADER", "MEETS XI JINPING IN BEIJING"),
     draw_flags),
]

BRIEF = [
    ("RUSSIA", "NUCLEAR CENTRE BLAST KILLS 5"),
    ("PAKISTAN", "30 HOSTAGES SEIZED AT REKO DIQ MINE"),
    ("UKRAINE", "RUSSIAN STRIKE ON KYIV KILLS 2"),
    ("EUROPE", "GERMANY SUMMONS RUSSIAN ENVOY"),
    ("SPORT", "GUKESH V SINDAROV DRAW IN GAME 9"),
    ("AMERICAS", "FORT HOOD EXECUTION GOES AHEAD"),
    ("AFRICA", "UN SEEKS $2.8BN AID FOR HORN OF AFRICA"),
    ("AFRICA", "23 MIGRANTS DEAD OFF TUNISIA COAST"),
    ("AFRICA", "GAMBIA VOTES AS BARROW SEEKS 3RD TERM"),
    ("AMERICAS", "US SHEDS 6,000 JOBS, UNEMPLOYMENT FALLS"),
    ("MIDDLE EAST", "GAZA HOSPITALS WARN FUEL NEARLY OUT"),
    ("MIDDLE EAST", "SAUDI COALITION STOPS MISSILE TO RIYADH"),
    ("ASIA", "CHINA FIRES SATELLITE WEAPON IN SPACE TEST"),
    ("TECH", "NVIDIA DELAYS FILING AMID CEO PROBE"),
    ("ASIA", "PAPUA UNREST DEATH TOLL RISES TO 62"),
    ("EUROPE", "RUSSIA EXPANDS BASES NEAR FINLAND"),
    ("ASIA", "JAPAN SCRAMBLES JETS OVER RUSSIAN HELICOPTER"),
    ("AMERICAS", "CUBA LEAFLET DROP CALLS FOR ELECTIONS"),
    ("AMERICAS", "OECD CUTS ARGENTINA GROWTH TO 0.8%"),
    ("OCEANIA", "SYDNEY 40C HEAT, TOTAL FIRE BANS"),
    ("AFRICA", "GALES AND HAIL BATTER KWAZULU-NATAL"),
    ("EUROPE", "MELONI KEYNOTE AT ROME ATREJU RALLY"),
    ("AMERICAS", "MIKE WALTZ NAMED WHITE HOUSE SPOKESMAN"),
    ("SPACE", "SPACEX TARGETS FALCON 9 NROL-132 LAUNCH"),
]

REGION_COLORS = {
    "MIDDLE EAST": (178, 34, 34),
    "ASIA": (198, 96, 8),
    "EUROPE": (30, 84, 160),
    "AMERICAS": (0, 120, 95),
    "AFRICA": (146, 96, 32),
    "OCEANIA": (0, 128, 158),
    "MARKETS": (96, 64, 144),
    "TECH": (88, 88, 88),
    "SPORT": (34, 138, 54),
    "SPACE": (44, 44, 96),
    "RUSSIA": (128, 32, 88),
    "PAKISTAN": (198, 96, 8),
    "UKRAINE": (30, 84, 160),
}

MARKETS_LINE = ("MARKETS: S&P 500 -1.47%  o  NASDAQ -2.37%  o  "
                "NIKKEI -2.70%  o  GOLD +0.33%  o  BRENT $91.63")
DAYS_LINE = "WORLD SOIL DAY  o  INTERNATIONAL VOLUNTEER DAY  o  5 DECEMBER 2026"
SOURCES_LINE = "REPORTED BY AL JAZEERA, BBC AND THE WALL STREET JOURNAL"

COL_X = (16, 352, 688)
COL_W = 320


# ---------------------------------------------------------------------------
# PNG encoder (from scratch: IHDR / IDAT / IEND, zlib, CRC32)
# ---------------------------------------------------------------------------

def _chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", binascii.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    raw = bytearray()
    stride = WIDTH * 3
    for y in range(HEIGHT):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return png


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

def draw_page(c):
    # double frame
    c.border_rect(4, 4, WIDTH - 8, HEIGHT - 8, INK, 4)
    c.border_rect(13, 13, WIDTH - 26, HEIGHT - 26, INK, 1)

    # ---- masthead ----
    c.draw_text_centered(WIDTH // 2, 18, "THE WORLD IN ONE DAY", 8, INK)
    c.draw_text_centered(WIDTH // 2, 88, "SATURDAY 5 DECEMBER 2026", 3, RED)
    c.fill_rect(24, 120, WIDTH - 48, 4, INK)
    c.fill_rect(24, 130, WIDTH - 48, 1, INK)

    # ---- featured grid: 3 columns x 2 rows ----
    for i, (region, headline, sub, pictogram) in enumerate(FEATURED):
        col = i % 3
        row = i // 3
        x = COL_X[col]
        y = 162 + row * 218
        c.border_rect(x, y, COL_W, 200, INK, 2)
        pictogram(c, x + COL_W // 2, y + 8)
        c.draw_text_centered(x + COL_W // 2, y + 82, headline[0], 3, INK)
        c.draw_text_centered(x + COL_W // 2, y + 106, headline[1], 3, INK)
        c.draw_text_centered(x + COL_W // 2, y + 134, sub[0], 2, GRAY)
        c.draw_text_centered(x + COL_W // 2, y + 152, sub[1], 2, GRAY)
        c.draw_text_centered(x + COL_W // 2, y + 176, region, 1, RED)

    # ---- the day in brief: 3 columns x 8 rows ----
    c.draw_text(16, 592, "THE DAY IN BRIEF", 3, INK)
    head_w = c.text_width("THE DAY IN BRIEF", 3)
    c.fill_rect(16 + head_w + 12, 601, WIDTH - 32 - head_w - 12 - 150, 1, INK)
    c.draw_text(WIDTH - 16 - c.text_width("24 STORIES", 2), 595, "24 STORIES", 2, GRAY)
    for i, (region, headline) in enumerate(BRIEF):
        col = i % 3
        row = i // 3
        x = COL_X[col]
        y = 626 + row * 33
        chip_w = c.text_width(region, 1) + 10
        color = REGION_COLORS.get(region, INK)
        c.fill_rect(x, y, chip_w, 16, color)
        c.draw_text_centered(x + chip_w // 2, y + 4, region, 1, WHITE)
        c.draw_text(x + chip_w + 8, y + 4, headline, 1, INK)
        c.fill_rect(x, y + 26, COL_W, 1, FAINT)

    # ---- bottom strip ----
    c.fill_rect(16, 906, WIDTH - 32, 3, INK)
    c.draw_text_centered(WIDTH // 2, 920, MARKETS_LINE, 2, INK, spacing=0)
    c.draw_text_centered(WIDTH // 2, 950, DAYS_LINE, 2, RED)
    c.draw_text_centered(WIDTH // 2, 978, SOURCES_LINE, 2, GRAY)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    canvas = Canvas(WIDTH, HEIGHT, PAPER)
    draw_page(canvas)
    png = write_png(path, canvas)
    digest = hashlib.sha256(png).hexdigest()
    print("WROTE %s %d bytes sha256=%s" % (path, len(png), digest))
    print("STORIES 30 (6 featured + 24 brief), SCENES 6, REGIONS 12")


if __name__ == "__main__":
    main()
