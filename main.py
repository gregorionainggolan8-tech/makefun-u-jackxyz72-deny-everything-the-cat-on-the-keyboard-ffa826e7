#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame picture: an orange cat sits ON the keyboard, caught mid-crime.
One paw is still planted on the big red ENTER key, the other paw is raised
palm-out in denial, a crooked halo floats over its wide innocent eyes --
and the monitor behind it shows the gibberish it just sent to BOSS.

Drawn entirely with Pillow primitives at 2x and downsampled, so edges are
smooth. No network, no model calls, no randomness: fully deterministic.
The joke reads at thumbnail size: denial paw up, guilty paw on ENTER.

Usage:
    python3 -P -s main.py [--output PATH]
Default output is /output/entry.png (the competition harness path); if
/output is not writable, output/entry.png beside this script is used.
"""

import argparse
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
S = 2  # supersampling factor

INK = (43, 30, 24)          # warm near-black outline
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

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(size):
    try:
        return ImageFont.truetype(
            os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), size * S)
    except OSError:
        return ImageFont.load_default()


class Canvas:
    """ImageDraw wrapper that takes 1024-space coordinates."""

    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), WALL_BOT)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    @staticmethod
    def _box(b):
        return [c * S for c in b]

    @staticmethod
    def _pts(p):
        return [(x * S, y * S) for x, y in p]

    def rect(self, b, **kw):
        if "width" in kw:
            kw["width"] *= S
        self.d.rectangle(self._box(b), **kw)

    def rrect(self, b, r, **kw):
        if "width" in kw:
            kw["width"] *= S
        self.d.rounded_rectangle(self._box(b), radius=r * S, **kw)

    def ellipse(self, b, **kw):
        if "width" in kw:
            kw["width"] *= S
        self.d.ellipse(self._box(b), **kw)

    def poly(self, p, **kw):
        self.d.polygon(self._pts(p), **kw)

    def line(self, p, fill, width):
        self.d.line(self._pts(p), fill=fill, width=width * S, joint="curve")
        for x, y in (p[0], p[-1]):  # round caps
            r = width / 2
            self.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, b, start, end, fill, width):
        self.d.arc(self._box(b), start, end, fill=fill, width=width * S)

    def text(self, xy, s, size, fill, anchor="la"):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size),
                    fill=fill, anchor=anchor)

    def paste_rotated(self, layer, center, angle):
        """Paste an RGBA layer (1024-space size) rotated about its center."""
        big = layer.resize((layer.width * S, layer.height * S),
                           Image.LANCZOS)
        rot = big.rotate(angle, expand=True, resample=Image.BICUBIC)
        x = int(center[0] * S - rot.width / 2)
        y = int(center[1] * S - rot.height / 2)
        self.img.paste(rot, (x, y), rot)
        self.d = ImageDraw.Draw(self.img, "RGBA")


def draw_background(c):
    for y in range(H):  # vertical wall gradient, one row at a time
        t = y / H
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        c.rect([0, y, W, y + 1], fill=col)
    c.rect([0, 896, W, H], fill=DESK)
    c.rect([0, 896, W, 908], fill=(150, 102, 64))


def draw_monitor(c):
    c.rrect([52, 40, 972, 586], 34, fill=MONITOR, outline=INK, width=7)
    c.rrect([82, 70, 942, 556], 20, fill=SCREEN)
    # header: who the gibberish went to
    c.ellipse([112, 92, 140, 120], fill=RED)
    c.text((156, 84), "TO: BOSS", 46, MONITOR)
    c.text((910, 88), "9:41", 38, (90, 120, 140), anchor="ra")
    # the gibberish, in a chat bubble, huge enough for a thumbnail
    c.rrect([108, 146, 916, 300], 30, fill=BUBBLE, outline=KEY_D, width=4)
    c.poly([(180, 298), (240, 298), (196, 344)], fill=BUBBLE)
    c.text((140, 168), "asdfghjkl;;;;", 74, MONITOR)
    c.text((140, 238), "qwertyuiop!!!", 54, (70, 90, 110))
    # SENT stamp, slapped over the bubble's corner
    stamp = Image.new("RGBA", (300, 96), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([6, 6, 294, 90], radius=18,
                         outline=RED + (255,), width=9)
    sd.text((150, 48), "SENT!", font=font(32), fill=RED + (255,),
            anchor="mm")
    c.paste_rotated(stamp, (792, 318), -9)
    # monitor stand, mostly hidden behind the cat
    c.rect([472, 586, 552, 640], fill=MONITOR)
    c.rrect([392, 636, 632, 664], 12, fill=MONITOR)


def draw_keyboard(c):
    c.poly([(28, 1024), (116, 782), (908, 782), (996, 1024)],
           fill=BOARD, outline=INK)
    rows = [(806, 58), (872, 58), (938, 62)]
    letters = ["QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,./"]
    for (y, kh), row in zip(rows, letters):
        x = 128
        for ch in row:
            kw = 62
            if x + kw > 700 and y > 850:
                break  # leave room for the ENTER key on the right
            c.rrect([x, y, x + kw, y + kh], 10, fill=KEY,
                    outline=KEY_D, width=3)
            c.text((x + kw / 2, y + kh / 2), ch, 30, (90, 105, 120),
                   anchor="mm")
            x += kw + 12
    # the big red ENTER key the paw is still pressing
    c.rrect([706, 866, 946, 1000], 16, fill=RED, outline=INK, width=6)
    c.text((826, 980), "ENTER", 34, (255, 255, 255), anchor="mm")


def draw_cat(c):
    # tail curling around the left side of the keyboard, striped
    c.line([(330, 930), (205, 955), (120, 905), (105, 825)],
           ORANGE, 64)
    c.line([(330, 930), (205, 955), (120, 905), (105, 825)],
           ORANGE, 64)
    for x, y in [(150, 925), (118, 868)]:
        c.line([(x - 26, y - 18), (x + 26, y + 18)], ORANGE_D, 16)
    c.ellipse([78, 794, 134, 850], fill=CREAM, outline=INK, width=6)

    # body sitting squarely on the keys
    c.ellipse([302, 648, 722, 1006], fill=ORANGE, outline=INK, width=8)
    c.ellipse([402, 738, 622, 992], fill=CREAM)
    for x in (356, 668):  # side stripes
        for dy in (0, 52, 104):
            c.line([(x, 760 + dy), (x + (26 if x < 512 else -26),
                                     786 + dy)], ORANGE_D, 15)

    # raised left paw, palm out: "wasn't me"
    c.line([(352, 792), (238, 668)], ORANGE, 88)
    c.line([(352, 792), (238, 668)], ORANGE, 88)
    c.ellipse([152, 548, 300, 700], fill=ORANGE, outline=INK, width=8)
    for cx, cy in [(188, 586), (226, 568), (262, 586)]:  # toe beans
        c.ellipse([cx - 17, cy - 21, cx + 17, cy + 21], fill=PINK,
                  outline=INK, width=4)
    c.ellipse([196, 618, 256, 672], fill=PINK, outline=INK, width=4)
    # denial motion arcs beside the raised paw
    for r in (104, 140):
        c.arc([226 - r, 624 - r, 226 + r, 624 + r], 140, 225,
              (255, 255, 255), 9)

    # right arm reaching down onto ENTER
    c.line([(664, 796), (788, 884)], ORANGE, 88)
    c.line([(664, 796), (788, 884)], ORANGE, 88)

    # ears (one flattened in guilt, one up)
    c.poly([(348, 452), (330, 282), (492, 372)], fill=ORANGE, outline=INK)
    c.poly([(676, 452), (724, 322), (532, 372)], fill=ORANGE, outline=INK)
    c.poly([(372, 420), (362, 330), (452, 382)], fill=PINK)
    c.poly([(652, 420), (688, 352), (576, 382)], fill=PINK)

    # head
    c.ellipse([312, 362, 712, 742], fill=ORANGE, outline=INK, width=8)
    for x, ln in [(452, 52), (512, 64), (572, 52)]:  # forehead stripes
        c.line([(x, 378), (x, 378 + ln)], ORANGE_D, 17)
    c.ellipse([398, 596, 626, 730], fill=CREAM)  # muzzle

    # huge innocent eyes, pupils slid sideways away from the screen
    for ex in (438, 586):
        c.ellipse([ex - 56, 472, ex + 56, 600], fill=(255, 255, 255),
                  outline=INK, width=7)
        c.ellipse([ex - 50, 484, ex - 4, 564], fill=INK)  # pupil, up-left
        c.ellipse([ex - 36, 494, ex - 12, 524], fill=(255, 255, 255))
        c.ellipse([ex - 16, 532, ex - 2, 550], fill=(255, 255, 255))
    # raised, pleading eyebrows
    c.arc([376, 428, 500, 500], 195, 330, INK, 11)
    c.arc([524, 428, 648, 500], 210, 345, INK, 11)

    # blush, nose, tiny denying mouth
    c.ellipse([344, 588, 420, 634], fill=BLUSH)
    c.ellipse([604, 588, 680, 634], fill=BLUSH)
    c.poly([(490, 614), (534, 614), (512, 640)], fill=PINK, outline=INK)
    c.arc([466, 628, 514, 672], 20, 160, INK, 8)
    c.arc([510, 628, 558, 672], 20, 160, INK, 8)

    # whiskers
    for dy, tilt in [(-16, -14), (8, 2), (32, 18)]:
        c.line([(392, 628 + dy), (268, 628 + dy + tilt)], INK, 6)
        c.line([(632, 628 + dy), (756, 628 + dy + tilt)], INK, 6)

    # crooked halo: innocence, attempted
    halo = Image.new("RGBA", (340, 110), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([14, 22, 326, 88], outline=GOLD + (255,), width=17)
    c.paste_rotated(halo, (512, 318), 10)

    # one guilty sweat drop
    c.poly([(742, 428), (716, 486), (768, 486)], fill=SWEAT, outline=INK)
    c.ellipse([714, 468, 770, 528], fill=SWEAT, outline=INK, width=5)
    c.ellipse([728, 484, 744, 506], fill=(220, 245, 255))

    # the guilty paw, still planted on ENTER (drawn last, on top)
    c.ellipse([748, 842, 902, 962], fill=ORANGE, outline=INK, width=8)
    for cx in (792, 830, 866):
        c.line([(cx, 948), (cx, 916)], INK, 6)
    # key-press burst lines around it
    for (x1, y1, x2, y2) in [(724, 812, 700, 776), (824, 800, 824, 758),
                             (918, 824, 950, 792)]:
        c.line([(x1, y1), (x2, y2)], GOLD, 11)


def build():
    c = Canvas()
    draw_background(c)
    draw_monitor(c)
    draw_keyboard(c)
    draw_cat(c)
    return c.img.resize((W, H), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    img = build()
    if args.output:
        out = args.output
    else:
        out = "/output/entry.png"
        try:
            os.makedirs("/output", exist_ok=True)
            with open(os.path.join("/output", ".probe"), "w") as fh:
                fh.write("ok")
            os.remove(os.path.join("/output", ".probe"))
        except OSError:
            out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "output", "entry.png")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
