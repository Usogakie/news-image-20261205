#!/usr/bin/env python3
"""news-image-20261205: sums up Saturday 5 December 2026 in one image.

Draws a 1024x1024 newspaper front page with pure stdlib Python: a small
bitmap font designed here, simple flat pictograms, and a minimal PNG
writer (zlib + struct). No network, no randomness, no time: two runs
produce byte-identical output.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)
INK = (26, 26, 26)
RED = (176, 32, 32)
BLUE = (31, 78, 121)
GOLD = (201, 162, 39)
GREEN = (46, 125, 50)
LIGHT_GREY = (210, 203, 186)
DARK_RED = (140, 20, 20)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 characters, '#' = ink, '.' = empty.
# Designed for this entry: A-Z, 0-9 and the punctuation used below.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "o": ("00000", "00000", "00100", "01110", "00100", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.px), 3):
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def rect_outline(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        half = t // 2
        while True:
            for oy in range(-half, half + 1):
                for ox in range(-half, half + 1):
                    self.set(x + ox, y + oy, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, yy, color)

    def circle_outline(self, cx, cy, r, color, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t <= d <= r + 1:
                    self.set(xx, yy, color)

    def triangle(self, p1, p2, p3, color):
        pts = sorted([p1, p2, p3], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return
        def interp(y, pa, pb):
            if pb[1] == pa[1]:
                return pa[0]
            return pa[0] + (pb[0] - pa[0]) * (y - pa[1]) / (pb[1] - pa[1])
        for y in range(y0, y2 + 1):
            if y < y1:
                xa = interp(y, (x0, y0), (x1, y1))
                xb = interp(y, (x0, y0), (x2, y2))
            else:
                xa = interp(y, (x1, y1), (x2, y2))
                xb = interp(y, (x0, y0), (x2, y2))
            if xa > xb:
                xa, xb = xb, xa
            for x in range(int(xa), int(xb) + 1):
                self.set(x, y, color)

    # ---- text ----
    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, color):
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(x + col * scale, y + row * scale,
                                  scale, scale, color)
            x += 6 * scale

    def draw_text_center(self, cx, y, s, scale, color):
        x = cx - self.text_width(s, scale) // 2
        self.draw_text(x, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- PNG writer
def write_png(path, canvas):
    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- pictograms
def pic_lebanon(c, cx, y0):
    # Lebanese flag: red / white / red, green cedar in the middle.
    x = cx - 62
    c.rect(x, y0 + 4, 124, 20, RED)
    c.rect(x, y0 + 24, 124, 20, (255, 255, 255))
    c.rect(x, y0 + 44, 124, 20, RED)
    c.triangle((cx, y0 + 27), (cx - 13, y0 + 42), (cx + 13, y0 + 42), GREEN)
    c.rect(cx - 2, y0 + 41, 4, 4, GREEN)


def pic_bitcoin(c, cx, y0):
    # Gold coin with B, and a red falling arrow beside it.
    c.circle(cx - 28, y0 + 34, 30, GOLD)
    c.circle_outline(cx - 28, y0 + 34, 30, (120, 90, 10), 2)
    c.draw_text_center(cx - 28, y0 + 23, "B", 3, INK)
    c.line(cx + 22, y0 + 8, cx + 22, y0 + 52, RED, 5)
    c.triangle((cx + 10, y0 + 44), (cx + 34, y0 + 44), (cx + 22, y0 + 62), RED)
    # small chart zigzag falling
    c.line(cx + 42, y0 + 14, cx + 52, y0 + 26, INK, 2)
    c.line(cx + 52, y0 + 26, cx + 62, y0 + 20, INK, 2)
    c.line(cx + 62, y0 + 20, cx + 72, y0 + 38, INK, 2)


def pic_chess(c, cx, y0):
    # 4x4 board with a white pawn and a red pawn.
    x = cx - 36
    sq = 18
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                c.rect(x + col * sq, y0 + 2 + r * sq, sq, sq, INK)
    c.circle(x + 1 * sq + 9, y0 + 2 + 1 * sq + 9, 7, (255, 255, 255))
    c.circle(x + 2 * sq + 9, y0 + 2 + 2 * sq + 9, 7, RED)


def pic_bolton(c, cx, y0):
    # Scales of justice.
    c.rect(cx - 2, y0 + 6, 4, 52, INK)
    c.rect(cx - 46, y0 + 10, 92, 4, INK)
    c.circle(cx, y0 + 8, 4, GOLD)
    for s in (-1, 1):
        px = cx + s * 44
        c.line(px, y0 + 14, px, y0 + 34, INK, 2)
        # hanging bowl: point where the string meets it, wide flat base
        c.triangle((px, y0 + 34), (px - 14, y0 + 50), (px + 14, y0 + 50), GOLD)
    c.rect(cx - 16, y0 + 58, 32, 4, INK)


def pic_kim_china(c, cx, y0):
    # China flag (red, yellow stars) and North Korea flag side by side.
    x1 = cx - 76
    c.rect(x1, y0 + 12, 66, 42, RED)
    c.circle(x1 + 14, y0 + 26, 5, GOLD)
    for sx, sy in ((34, 18), (44, 24), (44, 34), (34, 40)):
        c.circle(x1 + sx, y0 + sy, 3, GOLD)
    x2 = cx + 10
    c.rect(x2, y0 + 12, 66, 42, RED)
    c.rect(x2, y0 + 12, 66, 7, BLUE)
    c.rect(x2, y0 + 19, 66, 3, (255, 255, 255))
    c.rect(x2, y0 + 47, 66, 3, (255, 255, 255))
    c.rect(x2, y0 + 50, 66, 4, BLUE)
    c.circle(x2 + 16, y0 + 33, 8, (255, 255, 255))
    c.circle(x2 + 16, y0 + 33, 5, RED)


def pic_germany(c, cx, y0):
    # German embassy building with flag, and a small drone above.
    bx = cx - 58
    c.rect(bx, y0 + 26, 96, 36, (232, 222, 200))
    c.rect_outline(bx, y0 + 26, 96, 36, INK, 2)
    c.triangle((bx - 4, y0 + 26), (bx + 100, y0 + 26), (bx + 48, y0 + 8), INK)
    c.rect(bx + 42, y0 + 46, 12, 16, INK)
    for wx in (bx + 10, bx + 70):
        c.rect(wx, y0 + 34, 14, 12, BLUE)
    # German flag on a pole
    c.rect(cx + 62, y0 + 6, 3, 44, INK)
    c.rect(cx + 65, y0 + 6, 30, 6, INK)
    c.rect(cx + 65, y0 + 12, 30, 6, RED)
    c.rect(cx + 65, y0 + 18, 30, 6, GOLD)
    # drone
    dx, dy = cx + 18, y0 + 2
    c.rect(dx - 8, dy - 2, 16, 5, INK)
    c.line(dx - 16, dy - 6, dx + 16, dy - 6, INK, 2)
    c.circle(dx - 16, dy - 6, 3, INK)
    c.circle(dx + 16, dy - 6, 3, INK)


# ---------------------------------------------------------------- stories
# (pictogram, headline lines, sub-line)
STORIES = [
    (pic_lebanon,
     ["GRENADE ATTACK IN", "LEBANON WOUNDS 3"],
     "THREE SOLDIERS HURT AMID HEZBOLLAH PROTESTS"),
    (pic_bitcoin,
     ["BITCOIN UNDER $50K", "ON SECURITY FEARS"],
     "FEARS OVER ENCRYPTION SECURITY HIT CRYPTO MARKETS"),
    (pic_chess,
     ["GUKESH V SINDAROV", "DRAW IN GAME 9"],
     "SINDAROV LEADS 5.5-3.5 AFTER 41 MOVES"),
    (pic_bolton,
     ["BOLTON JAILED FOR", "SIX MONTHS"],
     "EX-TRUMP ADVISER SENTENCED OVER CLASSIFIED FILES"),
    (pic_kim_china,
     ["KIM ENDS CHINA", "STATE VISIT"],
     "NORTH KOREA LEADER MEETS XI JINPING IN BEIJING"),
    (pic_germany,
     ["GERMANY SUMMONS", "RUSSIAN ENVOY"],
     "DRONE STRIKE DAMAGED BERLIN'S EMBASSY IN KYIV"),
]


def build():
    c = Canvas(W, H, PAPER)

    # outer double frame
    c.rect_outline(10, 10, W - 20, H - 20, INK, 3)
    c.rect_outline(18, 18, W - 36, H - 36, INK, 1)

    # ---- masthead ----
    c.draw_text_center(W // 2, 34, "THE WORLD IN ONE DAY", 6, INK)
    c.hline(60, 92, W - 120, INK, 1)
    c.draw_text_center(W // 2, 104, "SATURDAY 5 DECEMBER 2026", 4, RED)
    c.hline(24, 142, W - 48, INK, 4)
    c.hline(24, 150, W - 48, INK, 1)

    # ---- story grid: 2 cols x 3 rows ----
    px, py = 24, 162
    pw, ph = 480, 240
    gapx, gapy = 16, 12
    for i, (pic, headline, sub) in enumerate(STORIES):
        col = i % 2
        row = i // 2
        x0 = px + col * (pw + gapx)
        y0 = py + row * (ph + gapy)
        c.rect_outline(x0, y0, pw, ph, INK, 2)
        cx = x0 + pw // 2
        pic(c, cx, y0 + 10)
        hy = y0 + 96
        for line in headline:
            c.draw_text_center(cx, hy, line, 4, INK)
            hy += 32
        sub_lines = c.wrap(sub, 2, pw - 28)
        sy = y0 + 168
        for line in sub_lines[:2]:
            c.draw_text_center(cx, sy, line, 2, (60, 60, 60))
            sy += 18

    # ---- bottom strip ----
    by = 906
    c.hline(24, by, W - 48, INK, 3)
    c.draw_text_center(
        W // 2, by + 14,
        "ALSO: FORT HOOD EXECUTION GOES AHEAD  o  UN SEEKS $2.8BN AID FOR HORN OF AFRICA",
        2, INK)
    c.draw_text_center(
        W // 2, by + 40,
        "WORLD SOIL DAY  o  INTERNATIONAL VOLUNTEER DAY  o  5 DECEMBER 2026",
        2, RED)
    c.hline(60, by + 66, W - 120, INK, 1)
    c.draw_text_center(
        W // 2, by + 76,
        "REPORTED BY AL JAZEERA, BBC AND THE WALL STREET JOURNAL",
        2, (90, 90, 90))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), c)


if __name__ == "__main__":
    build()
