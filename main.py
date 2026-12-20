#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame picture: an orange cat sits ON the keyboard, caught mid-crime.
One paw is still planted on the big red ENTER key, the other paw is raised
palm-out in denial, a crooked halo floats over its wide innocent eyes --
and the monitor behind it shows the gibberish it just sent to BOSS.

Drawn with a tiny standard-library rasterizer (the grading image has no
Pillow): filled spans for rectangles, ellipses and polygons, stamped
circles for thick lines and arcs, a 5x7 bitmap font for the lettering,
and a hand-rolled PNG encoder (zlib + struct). No network, no model
calls, no randomness: fully deterministic.

Usage:
    python3 -P -s main.py [--output PATH]
Default output is $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png.
"""

import argparse
import math
import os
import struct
import zlib

W = H = 1024

INK = (43, 30, 24)
WALL_TOP = (23, 74, 88)
WALL_BOT = (13, 44, 56)
DESK = (122, 79, 48)
MONITOR = (24, 32, 48)
SCREEN = (219, 246, 255)
BUBBLE = (255, 255, 255)
RED = (214, 40, 57)
ORANGE = (245, 146, 44)
ORANGE_D = (214, 106, 24)
CREAM = (255, 238, 205)
PINK = (255, 150, 165)
GOLD = (255, 201, 40)
KEY = (232, 238, 244)
KEY_D = (178, 192, 205)
BOARD = (44, 56, 74)
BLUSH = (255, 170, 150)
SWEAT = (110, 200, 255)
WHITE = (255, 255, 255)
GREY = (90, 105, 120)

# 5x7 bitmap font, rows top to bottom, '#' = ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "a": [".....", ".....", ".####", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".####", "#....", "#....", "#....", ".####"],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##.", ".#...", "####.", ".#...", ".#...", ".#...", ".#..."],
    "g": [".....", ".####", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "j": ["...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."],
    "k": ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "####.", "#....", "#...."],
    "q": [".....", ".....", ".####", "#...#", ".####", "....#", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#...", ".#...", "####.", ".#...", ".#...", ".#..#", "..##."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", ".....", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    ";": [".....", "..#..", "..#..", ".....", "..#..", "..#..", ".#..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    " ": ["....."] * 7,
}


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def span(self, y, x0, x1, col):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(x0))
        x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)

    def rect(self, b, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [int(v) for v in b]
        if fill:
            for y in range(y0, y1 + 1):
                self.span(y, x0, x1, fill)
        if outline:
            for t in range(width):
                self.span(y0 + t, x0, x1, outline)
                self.span(y1 - t, x0, x1, outline)
                for y in range(y0, y1 + 1):
                    self.span(y, x0 + t, x0 + t, outline)
                    self.span(y, x1 - t, x1 - t, outline)

    def ellipse(self, b, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = b
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(1.0, (x1 - x0) / 2), max(1.0, (y1 - y0) / 2)
        if fill:
            for y in range(int(y0), int(y1) + 1):
                t = (y - cy) / ry
                if abs(t) <= 1:
                    dx = rx * math.sqrt(1 - t * t)
                    self.span(y, cx - dx, cx + dx, fill)
        if outline:
            steps = max(48, int(2 * math.pi * max(rx, ry)))
            for i in range(steps + 1):
                a = 2 * math.pi * i / steps
                self.disc(cx + rx * math.cos(a), cy + ry * math.sin(a),
                          width / 2, outline)

    def disc(self, cx, cy, r, col):
        for y in range(int(cy - r), int(cy + r) + 1):
            t = (y - cy) / max(1.0, r)
            if abs(t) <= 1:
                dx = r * math.sqrt(1 - t * t)
                self.span(y, cx - dx, cx + dx, col)

    def rrect(self, b, r, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [int(v) for v in b]
        if fill:
            for y in range(y0, y1 + 1):
                dy = min(y - y0, y1 - y)
                inset = 0
                if dy < r:
                    inset = r - math.sqrt(max(0, r * r - (r - dy) ** 2))
                self.span(y, x0 + inset, x1 - inset, fill)
        if outline:
            self.line([(x0 + r, y0), (x1 - r, y0)], outline, width)
            self.line([(x0 + r, y1), (x1 - r, y1)], outline, width)
            self.line([(x0, y0 + r), (x0, y1 - r)], outline, width)
            self.line([(x1, y0 + r), (x1, y1 - r)], outline, width)
            for cx, cy, a0 in [(x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270),
                               (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)]:
                self.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 90,
                         outline, width)

    def poly(self, pts, fill=None, outline=None, width=1):
        if fill:
            ys = [p[1] for p in pts]
            for y in range(int(min(ys)), int(max(ys)) + 1):
                nodes = []
                for i in range(len(pts)):
                    x1, y1 = pts[i]
                    x2, y2 = pts[(i + 1) % len(pts)]
                    if (y1 <= y < y2) or (y2 <= y < y1):
                        nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
                nodes.sort()
                for i in range(0, len(nodes) - 1, 2):
                    self.span(y, nodes[i], nodes[i + 1], fill)
        if outline:
            for i in range(len(pts)):
                self.line([pts[i], pts[(i + 1) % len(pts)]], outline, width)

    def line(self, pts, col, width):
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            dist = math.hypot(x2 - x1, y2 - y1)
            steps = max(1, int(dist / 2))
            for s in range(steps + 1):
                t = s / steps
                self.disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                          width / 2, col)

    def arc(self, b, start, end, col, width):
        x0, y0, x1, y1 = b
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        steps = max(24, int(abs(end - start) * max(rx, ry) / 90))
        for i in range(steps + 1):
            a = math.radians(start + (end - start) * i / steps)
            self.disc(cx + rx * math.cos(a), cy + ry * math.sin(a),
                      width / 2, col)

    def text(self, xy, s, size, col, anchor="la"):
        scale = max(1, round(size / 9))
        tw = len(s) * 6 * scale - scale
        x, y = xy
        if anchor[0] == "m":
            x -= tw / 2
        elif anchor[0] == "r":
            x -= tw
        if len(anchor) > 1 and anchor[1] == "m":
            y -= 7 * scale / 2
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == "#":
                        gx = x + col_i * scale
                        gy = y + row_i * scale
                        for yy in range(int(gy), int(gy) + scale):
                            self.span(yy, gx, gx + scale - 1, col)
            x += 6 * scale

    def png(self):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            body = kind + data
            return (struct.pack(">I", len(data)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
                + chunk(b"IEND", b""))


def draw_background(c):
    for y in range(H):
        t = y / H
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        c.span(y, 0, W - 1, col)
    c.rect([0, 896, W, H], fill=DESK)
    c.rect([0, 896, W, 908], fill=(150, 102, 64))


def draw_monitor(c):
    c.rrect([52, 40, 972, 586], 34, fill=MONITOR, outline=INK, width=7)
    c.rrect([82, 70, 942, 556], 20, fill=SCREEN)
    c.ellipse([112, 92, 140, 120], fill=RED)
    c.text((156, 84), "TO: BOSS", 46, MONITOR)
    c.text((910, 88), "9:41", 38, (90, 120, 140), anchor="ra")
    c.rrect([108, 146, 916, 300], 30, fill=BUBBLE, outline=KEY_D, width=4)
    c.poly([(180, 298), (240, 298), (196, 344)], fill=BUBBLE)
    c.text((140, 162), "asdfghjkl;;;;", 66, MONITOR)
    c.text((140, 240), "qwertyuiop!!!", 48, (70, 90, 110))
    # SENT stamp, tilted, over the bubble's corner
    cx, cy, ang = 806, 292, math.radians(-9)
    hw, hh = 128, 42
    corners = []
    for dx, dy in [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]:
        corners.append((cx + dx * math.cos(ang) - dy * math.sin(ang),
                        cy + dx * math.sin(ang) + dy * math.cos(ang)))
    c.poly(corners, outline=RED, width=9)
    c.text((cx, cy), "SENT!", 44, RED, anchor="mm")
    c.rect([472, 586, 552, 640], fill=MONITOR)
    c.rrect([392, 636, 632, 664], 12, fill=MONITOR)


def draw_keyboard(c):
    c.poly([(28, 1024), (116, 782), (908, 782), (996, 1024)],
           fill=BOARD, outline=INK, width=4)
    rows = [(806, 58), (872, 58), (938, 62)]
    letters = ["QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,./"]
    for (y, kh), row in zip(rows, letters):
        x = 128
        for ch in row:
            kw = 62
            if x + kw > 700 and y > 850:
                break
            c.rrect([x, y, x + kw, y + kh], 10, fill=KEY,
                    outline=KEY_D, width=3)
            c.text((x + kw / 2, y + kh / 2), ch, 30, GREY, anchor="mm")
            x += kw + 12
    c.rrect([706, 866, 946, 1000], 16, fill=RED, outline=INK, width=6)
    c.text((826, 980), "ENTER", 34, WHITE, anchor="mm")


def draw_cat(c):
    c.line([(330, 930), (205, 955), (120, 905), (105, 825)], ORANGE, 64)
    for x, y in [(150, 925), (118, 868)]:
        c.line([(x - 26, y - 18), (x + 26, y + 18)], ORANGE_D, 16)
    c.ellipse([78, 794, 134, 850], fill=CREAM, outline=INK, width=6)

    c.ellipse([302, 648, 722, 1006], fill=ORANGE, outline=INK, width=8)
    c.ellipse([402, 738, 622, 992], fill=CREAM)
    for x in (356, 668):
        for dy in (0, 52, 104):
            c.line([(x, 760 + dy), (x + (26 if x < 512 else -26),
                                     786 + dy)], ORANGE_D, 15)

    # raised left paw, palm out: "wasn't me"
    c.line([(352, 792), (238, 668)], ORANGE, 88)
    c.ellipse([152, 548, 300, 700], fill=ORANGE, outline=INK, width=8)
    for cx, cy in [(188, 586), (226, 568), (262, 586)]:
        c.ellipse([cx - 17, cy - 21, cx + 17, cy + 21], fill=PINK,
                  outline=INK, width=4)
    c.ellipse([196, 618, 256, 672], fill=PINK, outline=INK, width=4)
    for r in (104, 140):
        c.arc([226 - r, 624 - r, 226 + r, 624 + r], 140, 225, WHITE, 9)

    c.line([(664, 796), (788, 884)], ORANGE, 88)

    c.poly([(348, 452), (330, 282), (492, 372)], fill=ORANGE,
           outline=INK, width=5)
    c.poly([(676, 452), (724, 322), (532, 372)], fill=ORANGE,
           outline=INK, width=5)
    c.poly([(372, 420), (362, 330), (452, 382)], fill=PINK)
    c.poly([(652, 420), (688, 352), (576, 382)], fill=PINK)

    c.ellipse([312, 362, 712, 742], fill=ORANGE, outline=INK, width=8)
    for x, ln in [(452, 52), (512, 64), (572, 52)]:
        c.line([(x, 378), (x, 378 + ln)], ORANGE_D, 17)
    c.ellipse([398, 596, 626, 730], fill=CREAM)

    for ex in (438, 586):
        c.ellipse([ex - 56, 472, ex + 56, 600], fill=WHITE,
                  outline=INK, width=7)
        c.ellipse([ex - 50, 484, ex - 4, 564], fill=INK)
        c.ellipse([ex - 36, 494, ex - 12, 524], fill=WHITE)
        c.ellipse([ex - 16, 532, ex - 2, 550], fill=WHITE)
    c.arc([376, 428, 500, 500], 195, 330, INK, 11)
    c.arc([524, 428, 648, 500], 210, 345, INK, 11)

    c.ellipse([344, 588, 420, 634], fill=BLUSH)
    c.ellipse([604, 588, 680, 634], fill=BLUSH)
    c.poly([(490, 614), (534, 614), (512, 640)], fill=PINK,
           outline=INK, width=4)
    c.arc([466, 628, 514, 672], 20, 160, INK, 8)
    c.arc([510, 628, 558, 672], 20, 160, INK, 8)

    for dy, tilt in [(-16, -14), (8, 2), (32, 18)]:
        c.line([(392, 628 + dy), (268, 628 + dy + tilt)], INK, 6)
        c.line([(632, 628 + dy), (756, 628 + dy + tilt)], INK, 6)

    # crooked halo: innocence, attempted (tilted ellipse, stamped)
    for i in range(181):
        a = 2 * math.pi * i / 180
        ex, ey = 156 * math.cos(a), 33 * math.sin(a)
        t = math.radians(10)
        c.disc(512 + ex * math.cos(t) - ey * math.sin(t),
               318 + ex * math.sin(t) + ey * math.cos(t), 9, GOLD)

    c.poly([(742, 428), (716, 486), (768, 486)], fill=SWEAT,
           outline=INK, width=4)
    c.ellipse([714, 468, 770, 528], fill=SWEAT, outline=INK, width=5)
    c.ellipse([728, 484, 744, 506], fill=(220, 245, 255))

    # the guilty paw, still planted on ENTER (drawn last, on top)
    c.ellipse([748, 842, 902, 962], fill=ORANGE, outline=INK, width=8)
    for cx in (792, 830, 866):
        c.line([(cx, 948), (cx, 916)], INK, 6)
    for (x1, y1, x2, y2) in [(724, 812, 700, 776), (824, 800, 824, 758),
                             (918, 824, 950, 792)]:
        c.line([(x1, y1), (x2, y2)], GOLD, 11)


def build():
    c = Canvas()
    draw_background(c)
    draw_monitor(c)
    draw_keyboard(c)
    draw_cat(c)
    return c.png()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    if args.output:
        out = args.output
    else:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        out = os.path.join(out_dir, "entry.png")
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(build())
    print(out)


if __name__ == "__main__":
    main()
