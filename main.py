#!/usr/bin/env python3
"""News-image entry: one image summing up Thursday 3 December 2026 world news.

Pure standard library. Draws a 1024x1024 newspaper front page with a tiny
embedded 5x7 bitmap font, encodes it as PNG with zlib, and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png). Deterministic:
no network, no randomness, no timestamps in the output bytes.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
PAPER = (247, 243, 232)
INK = (22, 35, 63)        # deep navy
INK_SOFT = (58, 68, 92)
RED = (193, 39, 45)
GOLD = (212, 175, 55)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
GREY_LINE = (203, 196, 180)
TEAL = (14, 116, 144)
GREEN = (34, 120, 74)
BLUE = (30, 80, 160)
MAROON = (128, 32, 40)
ORANGE = (232, 120, 30)
YELLOW = (250, 200, 40)

# ------------------------------------------------------------- bitmap font --
# 5x7 glyphs, '#' = on. Uppercase, digits and punctuation only; all image
# text is set in capitals.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

CHAR_W = 6  # glyph cell width in font units (5 + 1 spacing)


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap_text(text, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            span = min(self.w, x + w) - max(0, x)
            if span > 0:
                self.px[base:base + span * 3] = bytes(color) * span

    def border(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def hline(self, x, y, length, color, t=1):
        self.rect(x, y, length, t, color)

    def vline(self, x, y, length, color, t=1):
        self.rect(x, y, t, length, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, t=3):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d <= r * r:
                    self.set(xx, yy, color)

    def polygon(self, pts, color):
        """Even-odd scanline fill for a simple polygon."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                    self.set(x, y, color)

    def text(self, x, y, s, color, scale):
        s = s.upper()  # the embedded font carries capitals only
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(x + col * scale, y + row * scale,
                                  scale, scale, color)
            x += CHAR_W * scale

    def text_center(self, cx, y, s, color, scale):
        self.text(cx - text_width(s, scale) // 2, y, s, color, scale)

    def para(self, x, y, s, color, scale, max_w, leading=None):
        if leading is None:
            leading = 9 * scale
        for line in wrap_text(s, scale, max_w):
            self.text(x, y, line, color, scale)
            y += leading
        return y


# -------------------------------------------------------------- PNG output --
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        c = struct.pack('>I', len(data)) + kind + data
        return c + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ------------------------------------------------------------------- icons --
def icon_burst(c, cx, cy, r):
    """Explosion burst for the Kyiv lead story."""
    c.circle(cx, cy, r // 2, YELLOW)
    c.circle(cx, cy, r // 3, ORANGE)
    c.circle(cx, cy, r // 5, RED)
    for k in range(12):
        import math
        a = k * 3.141592653589793 / 6.0
        x1 = cx + int((r * 0.55) * math.cos(a))
        y1 = cy + int((r * 0.55) * math.sin(a))
        x2 = cx + int(r * math.cos(a))
        y2 = cy + int(r * math.sin(a))
        c.line(x1, y1, x2, y2, ORANGE, 4)
        c.circle(x2, y2, 5, RED)


def icon_drop(c, cx, cy, r):
    """Oil drop over waves for the Hormuz story."""
    c.polygon([(cx, cy - r), (cx + r * 3 // 5, cy - r // 4),
               (cx - r * 3 // 5, cy - r // 4)], INK)
    c.circle(cx, cy - r // 6, r * 3 // 5, INK)
    for j, wy in enumerate((cy + r * 2 // 3, cy + r)):
        c.line(cx - r, wy, cx + r, wy, TEAL, 4)
        c.line(cx - r + 8, wy + 7, cx + r - 8, wy + 7, TEAL, 3)


def icon_chip(c, cx, cy, r):
    """Microchip for the Nvidia story."""
    c.rect(cx - r, cy - r, 2 * r, 2 * r, INK)
    c.rect(cx - r // 2, cy - r // 2, r, r, GOLD)
    c.text(cx - 12, cy - 9, 'NV', WHITE, 2)
    for k in range(4):
        off = -r // 2 + k * (r // 2)
        c.rect(cx + off - 3, cy - r - 10, 6, 10, INK)
        c.rect(cx + off - 3, cy + r, 6, 10, INK)
        c.rect(cx - r - 10, cy + off - 3, 10, 6, INK)
        c.rect(cx + r, cy + off - 3, 10, 6, INK)


def icon_boat(c, cx, cy, r):
    """Boat on waves for the Mauritania story."""
    c.polygon([(cx - r, cy - r // 4), (cx + r, cy - r // 4),
               (cx + r * 3 // 5, cy + r // 3),
               (cx - r * 3 // 5, cy + r // 3)], MAROON)
    c.line(cx, cy - r, cx, cy - r // 4, INK, 4)
    c.polygon([(cx + 4, cy - r), (cx + 4, cy - r // 4),
               (cx + r * 3 // 5, cy - r // 4)], WHITE)
    for wy in (cy + r * 2 // 3, cy + r):
        c.line(cx - r, wy, cx + r, wy, BLUE, 4)


def icon_train(c, cx, cy, r):
    """Train for the Kim-in-Beijing story."""
    c.rect(cx - r, cy - r // 2, 2 * r, r, RED)
    c.rect(cx - r, cy - r // 2, 2 * r, 8, MAROON)
    for k in range(3):
        wx = cx - r + 12 + k * (r * 2 // 3 - 8)
        c.rect(wx, cy - r // 2 + 16, 22, 18, WHITE)
    c.circle(cx - r // 2, cy + r // 2 + 6, 8, INK)
    c.circle(cx + r // 2, cy + r // 2 + 6, 8, INK)
    c.line(cx - r - 8, cy + r // 2 + 16, cx + r + 8, cy + r // 2 + 16,
           INK, 3)


# ------------------------------------------------------------------ layout --
def draw_image():
    c = Canvas(W, H, PAPER)
    mx = 24                      # outer margin
    cw = W - 2 * mx              # content width = 976

    # --- masthead ------------------------------------------------------
    c.rect(mx, 24, cw, 126, INK)
    c.rect(mx, 24, cw, 6, RED)
    c.rect(mx, 144, cw, 6, RED)
    c.text_center(W // 2, 44, 'THE WORLD IN ONE DAY', WHITE, 5)
    c.text_center(W // 2, 104, 'THURSDAY 3 DECEMBER 2026', GOLD, 3)

    # --- lead story: Kyiv ----------------------------------------------
    ly, lh = 166, 230
    c.rect(mx, ly, cw, lh, CARD)
    c.border(mx, ly, cw, lh, GREY_LINE, 2)
    c.rect(mx, ly, 10, lh, RED)
    c.text(mx + 28, ly + 18, 'LEAD STORY  -  UKRAINE', RED, 2)
    c.text(mx + 28, ly + 52, 'KYIV HIT IN DAYLIGHT', INK, 5)
    c.para(mx + 28, ly + 108,
           'Russian missiles and drones strike central Kyiv and other '
           'cities in daylight, killing at least 17 people. The German '
           'embassy is damaged in the attack.', INK_SOFT, 2, 640)
    c.text(mx + 28, ly + 196, 'ZELENSKIY: UKRAINE HALTED THE RUSSIAN '
           'ADVANCE ON ZAPORIZHZHIA', INK, 2)
    icon_burst(c, 880, ly + 118, 62)

    # --- 2x2 grid of stories -------------------------------------------
    gy, gh, gap = 412, 224, 16
    cell_w = (cw - gap) // 2
    stories = [
        ('MIDDLE EAST', TEAL, 'MINES IN THE STRAIT',
         'Iran says more tankers struck mines near the Strait of Hormuz. '
         'Brent crude climbs to about $93 a barrel.', icon_drop),
        ('TECHNOLOGY', GREEN, 'HUANG ON THE HILL',
         'Nvidia chief Jensen Huang faces 12 hours of questions from US '
         'lawmakers over chip sales to China.', icon_chip),
        ('MIGRATION', BLUE, 'BOAT DISASTER',
         'More than 100 migrants are feared dead after a boat capsizes '
         'off the coast of Mauritania.', icon_boat),
        ('ASIA', MAROON, 'KIM IN BEIJING',
         "North Korea's Kim Jong-un meets Xi Jinping in China and vows "
         'closer ties with Beijing.', icon_train),
    ]
    for idx, (kicker, accent, head, body, icon) in enumerate(stories):
        x = mx + (idx % 2) * (cell_w + gap)
        y = gy + (idx // 2) * (gh + gap)
        c.rect(x, y, cell_w, gh, CARD)
        c.border(x, y, cell_w, gh, GREY_LINE, 2)
        c.rect(x, y, cell_w, 8, accent)
        c.text(x + 20, y + 22, kicker, accent, 2)
        c.text(x + 20, y + 54, head, INK, 3)
        c.para(x + 20, y + 100, body, INK_SOFT, 2, 300)
        icon(c, x + cell_w - 72, y + 148, 42)

    # --- also-today ticker ----------------------------------------------
    ty = 888
    c.rect(mx, ty, cw, 72, INK)
    c.text(mx + 20, ty + 12, 'ALSO TODAY:', GOLD, 2)
    c.para(mx + 20, ty + 34,
           'Rain floods tents and hospitals in Gaza  -  Ebola vaccine '
           'trial in Congo  -  Yen at 160 to the dollar  -  Pope Leo on '
           'West Bank church attacks', WHITE, 2, 936)

    # --- footer ----------------------------------------------------------
    c.text_center(W // 2, 972, 'ONE IMAGE. ONE DAY. THE WORLD.',
                  INK_SOFT, 2)
    return c


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'entry.png')
    size = write_png(draw_image(), path)
    print('wrote %s (%d bytes)' % (path, size))


if __name__ == '__main__':
    main()
