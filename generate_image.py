#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news front page as a 1024x1024 PNG.

Pure standard library: the PNG is written by hand (zlib + struct) and the
text is drawn with a small built-in 5x7 bitmap font, scaled up. No network,
no external files, no third-party packages. Deterministic: the same bytes
every run.
"""

import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (248, 244, 232)
INK = (26, 26, 26)
NAVY = (31, 58, 95)
RED = (164, 31, 31)
GREY = (110, 105, 92)
LIGHT = (232, 226, 210)
WHITE = (255, 255, 255)
GOLD = (176, 132, 40)

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font: each glyph is 7 rows of 5 characters ('#' = ink).
GLYPHS = {
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    ',': ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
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
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    '\\': ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '^': ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '`': ("01000", "00100", "00010", "00000", "00000", "00000", "00000"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '{': ("00110", "01000", "01000", "11100", "01000", "01000", "00110"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '}': ("01100", "00010", "00010", "00111", "00010", "00010", "01100"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '—': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '–': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '·': ("00000", "00000", "01100", "01100", "00000", "00000", "00000"),
    '×': ("00000", "10001", "01010", "00100", "01010", "10001", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width px."""
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color):
        for xx in range(x, x + w):
            self.set(xx, y, color)

    def vline(self, x, y, h, color):
        for yy in range(y, y + h):
            self.set(x, yy, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        for ci, ch in enumerate(s):
            glyph = GLYPHS.get(ch)
            if glyph is None:
                continue
            ox = x + ci * 6 * scale
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set(ox + col * scale + dx,
                                         y + row * scale + dy, color)

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def paragraph(self, x, y, text, max_width, scale, color, leading=None):
        """Draw wrapped text; return y just below the last line."""
        lh = leading if leading is not None else 7 * scale + 4
        for line in wrap_text(text, max_width, scale):
            self.text(x, y, line, scale, color)
            y += lh
        return y


# ------------------------------------------------------------------ png ---
def write_png(path, canvas):
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(canvas.h):
        raw.append(0)  # filter: none
        start = yy * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
           + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# -------------------------------------------------------------- drawing ---
def draw_skyline(cv, x, y, w, h):
    """Simple Kyiv skyline at dusk: dark buildings, lit windows, smoke."""
    cv.rect(x, y, w, h, (44, 52, 74))            # dusk sky
    cv.circle(x + w - 52, y + 30, 16, (240, 214, 150))  # low sun
    # buildings, left to right
    heights = [0.55, 0.80, 0.45, 0.95, 0.62, 0.75, 0.50]
    bw = w // len(heights)
    for i, frac in enumerate(heights):
        bh = int(h * frac)
        bx = x + i * bw + 2
        cv.rect(bx, y + h - bh, bw - 4, bh, (24, 28, 40))
        # lit windows
        for wy in range(y + h - bh + 8, y + h - 6, 14):
            for wx in range(bx + 5, bx + bw - 9, 12):
                if (wx * 7 + wy * 13) % 5 < 2:
                    cv.rect(wx, wy, 4, 5, (240, 200, 90))
    # smoke rising from the tallest building, kept inside the panel:
    # a short grey column from the roof to the panel top, with embers
    sx = x + 3 * bw + bw // 2
    roof = y + h - int(h * 0.95)
    cv.rect(sx, y + 1, 8, roof - y, (120, 118, 112))
    cv.circle(sx + 4, roof + 4, 4, (230, 120, 40))
    cv.circle(sx - 4, roof + 8, 3, (230, 120, 40))
    cv.circle(sx + 10, roof + 9, 3, (240, 170, 60))
    cv.rect(x, y + h - 4, w, 4, (20, 22, 32))    # ground line


def build():
    cv = Canvas(W, H, PAPER)
    M = 28                      # outer margin
    CW = W - 2 * M              # content width = 968

    # ---- masthead ------------------------------------------------------
    cv.hline(M, 18, CW, RED)
    cv.hline(M, 22, CW, RED)
    cv.text_center(W // 2, 34, "THE WORLD TODAY", 6, NAVY)
    cv.text_center(W // 2, 84, "THURSDAY, 3 DECEMBER 2026", 3, RED)
    cv.text_center(W // 2, 112,
                   "ONE DAY  ·  ONE PAGE  ·  THE WORLD IN ONE IMAGE", 2, GREY)
    cv.hline(M, 140, CW, INK)
    cv.hline(M, 144, CW, INK)

    # ---- lead story ----------------------------------------------------
    ly = 162
    cv.text(M, ly, "LEAD — UKRAINE", 2, RED)
    cv.text(M, ly + 22, "RUSSIAN STRIKES KILL 25", 4, INK)
    cv.text(M, ly + 54, "ACROSS UKRAINE", 4, INK)
    sub = ("German embassy and opera house hit in Kyiv as the US warns "
           "the war could spread")
    cv.paragraph(M, ly + 96, sub, 600, 2, NAVY, leading=20)
    body = ("Russian drone and missile attacks killed at least 25 people "
            "across Ukraine, officials said. At least 10 died in Kyiv, "
            "where the German embassy and the National Opera House were "
            "damaged. NATO ministers met in Brussels as US Secretary of "
            "State Marco Rubio warned the war increasingly risked "
            "spreading to other countries.")
    cv.paragraph(M, ly + 142, body, 600, 2, INK, leading=20)
    draw_skyline(cv, M + 628, ly + 22, 340, 216)
    cv.text(M + 628, ly + 244, "KYIV AFTER THE STRIKES", 1, GREY)
    cv.hline(M, 424, CW, INK)

    # ---- grid of six stories -------------------------------------------
    stories = [
        ("UNITED STATES",
         "Senate passes Epstein files bill",
         "The Senate unanimously passed a bill forcing the release of "
         "more files on Jeffrey Epstein. It now goes to President Trump."),
        ("ASIA",
         "Kim ends first state visit to China in 44 years",
         "Kim Jong Un met Xi Jinping, toured Tianjin and headed home by "
         "train after a two-day visit, the first of its kind since 1982."),
        ("ASIA",
         "Seoul court upholds ex-first lady's 5-year term",
         "South Korea's top court upheld the prison sentence for Kim "
         "Keon Hee over luxury gifts taken for political favours."),
        ("DISASTER",
         "Nepal declares 3,915 missing dead",
         "Three months after the August glacial flood, the death toll "
         "rises to 5,366, the disaster authority said on Thursday."),
        ("EUROPE",
         "Britain to ban ransom payments",
         "Hospitals, schools and power firms will be barred from paying "
         "hackers. Larger companies must report attacks within 72 hours."),
        ("AFRICA",
         "UN warns of famine risk in three nations",
         "Sudan, South Sudan and Somalia face deepening hunger. More "
         "than 19 million people face acute food insecurity in Sudan."),
    ]
    gx, gy = M, 442
    bw, bh = (CW - 24) // 2, 140
    for i, (kicker, head, text) in enumerate(stories):
        x = gx + (i % 2) * (bw + 24)
        y = gy + (i // 2) * (bh + 12)
        cv.rect(x, y, 4, bh, RED if i % 2 == 0 else NAVY)
        cv.text(x + 14, y + 2, kicker, 2, RED if i % 2 == 0 else NAVY)
        cv.paragraph(x + 14, y + 26, head, bw - 14, 2, INK, leading=19)
        cv.paragraph(x + 14, y + 70, text, bw - 14, 2, (70, 66, 58),
                     leading=18)
        if i % 2 == 1:
            cv.hline(M, y + bh + 6, CW, LIGHT)

    # ---- ticker ---------------------------------------------------------
    ty = 442 + 3 * bh + 2 * 12 + 12
    cv.rect(M, ty, CW, 52, NAVY)
    cv.text(M + 12, ty + 18, "ALSO TODAY", 2, GOLD)
    tx = M + 12 + text_width("ALSO TODAY  ", 2)
    cv.text(tx, ty + 8,
            "Mauritania toll rises to 224 · Nvidia chief faces Senate hearing",
            2, WHITE)
    cv.text(tx, ty + 30,
            "China patrols near Japan · Gaza rain floods 20,000 shelters",
            2, WHITE)

    # ---- footer ---------------------------------------------------------
    fy = ty + 52 + 12
    cv.text_center(W // 2, fy,
                   "All stories happened or were first reported on 3 December 2026.",
                   2, GREY)
    cv.text_center(W // 2, fy + 22,
                   "Sources: BBC · Reuters · AP · Yonhap · GOV.UK · AFP",
                   2, GREY)
    return cv


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    cv = build()
    n = write_png(out, cv)
    print(f"wrote {out} ({n} bytes)")


if __name__ == "__main__":
    main()
