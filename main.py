"""Brewed to Perfection: a sleepy owl barista's first latte art.

Procedural storybook painting with Pillow, drawn at 2x and downscaled
to a smooth 1024x1024 PNG at /output/entry.png. The frozen moment:
one eye half-shut, feathers ruffled, tongue out in concentration,
pouring steamed milk into a huge mug whose crooked heart has one
enormous lobe, one tiny lobe and a bent tip.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2
W = 1024 * S
rng = random.Random(20261220)

WALL = (250, 232, 204)
WALL_D = (240, 212, 172)
WOOD = (150, 98, 62)
WOOD_D = (120, 74, 44)
TEAL = (52, 128, 130)
TEAL_D = (36, 98, 102)
OWL = (166, 116, 78)
OWL_D = (128, 84, 52)
OWL_L = (196, 148, 102)
FACE = (250, 238, 214)
APRON = (232, 168, 64)
APRON_D = (198, 134, 42)
COFFEE = (110, 66, 38)
CREAM = (255, 248, 232)
INK = (74, 48, 36)
PINK = (242, 156, 148)


def sc(box):
    return [v * S for v in box]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


class Painter:
    def __init__(self):
        self.img = Image.new("RGB", (W, W), WALL)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rr(self, box, r, fill, outline=None, width=1):
        self.d.rounded_rectangle(sc(box), r * S, fill=fill,
                                 outline=outline, width=width * S)

    def el(self, box, fill, outline=None, width=1):
        self.d.ellipse(sc(box), fill=fill, outline=outline, width=width * S)

    def poly(self, seq, fill, outline=None, width=1):
        self.d.polygon(pts(seq), fill=fill, outline=outline, width=width * S)

    def line(self, seq, fill, width=3):
        self.d.line(pts(seq), fill=fill, width=width * S, joint="curve")

    def arc(self, box, a0, a1, fill, width=3):
        self.d.arc(sc(box), a0, a1, fill=fill, width=width * S)

    def chord(self, box, a0, a1, fill, outline=None, width=1):
        self.d.chord(sc(box), a0, a1, fill=fill, outline=outline,
                     width=width * S)

    def curve(self, p0, p1, p2, fill, width=3, steps=40):
        seq = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            seq.append((x, y))
        self.line(seq, fill, width)

    def font(self, size):
        for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                     "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            try:
                return ImageFont.truetype(path, size * S)
            except OSError:
                continue
        return ImageFont.load_default(size=size * S)

    def text(self, xy, s, size, fill=INK, anchor="mm", angle=0):
        if angle:
            layer = Image.new("RGBA", (420 * S, 140 * S), (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            ld.text((210 * S, 70 * S), s, font=self.font(size), fill=fill,
                    anchor="mm", align="center")
            layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
            self.img.paste(layer, (int((xy[0] - 210) * S),
                                   int((xy[1] - 70) * S)), layer)
            self.d = ImageDraw.Draw(self.img, "RGBA")
        else:
            self.d.text((xy[0] * S, xy[1] * S), s, font=self.font(size),
                        fill=fill, anchor=anchor, align="center")

    def feathers(self, cx, cy, r, n, color, squash=0.8):
        for _ in range(n):
            a = rng.uniform(0, math.tau)
            x = cx + math.cos(a) * r * rng.uniform(0.25, 1.0)
            y = cy + math.sin(a) * r * squash * rng.uniform(0.25, 1.0)
            ln = rng.uniform(12, 30)
            self.arc([x - ln, y - ln * 0.6, x + ln, y + ln * 0.6],
                     15, 165, color, 3)

    def steam(self, x, y, h=120, color=(255, 255, 255, 190), width=9):
        seq = []
        for i in range(41):
            t = i / 40
            seq.append((x + math.sin(t * math.tau * 1.4) * 20 * (0.4 + t),
                        y - h * t))
        self.line(seq, color, width)


def paint():
    p = Painter()
    d = p.d
    # ---- cafe wall, morning gradient
    for i in range(64):
        t = i / 63
        col = tuple(int(WALL[j] + (WALL_D[j] - WALL[j]) * t) for j in range(3))
        d.rectangle([0, i * 16 * S, W, (i + 1) * 16 * S], fill=col)
    # arched sunrise window, left
    p.rr([56, 84, 330, 520], 130, WOOD_D)
    p.rr([76, 104, 310, 500], 112, (255, 214, 150))
    p.el([120, 300, 290, 470], (252, 178, 92))          # rising sun
    p.el([146, 326, 264, 444], (255, 206, 120))
    for bx, by, bs in [(120, 190, 16), (196, 156, 12), (258, 214, 14)]:
        p.arc([bx - bs, by - bs * 0.6, bx + bs, by + bs * 0.6], 200, 340,
              (146, 96, 70), 4)                        # dawn birds
        p.arc([bx, by - bs * 0.6, bx + 2 * bs, by + bs * 0.6], 200, 340,
              (146, 96, 70), 4)
    p.poly([(76, 500), (160, 420), (240, 478), (310, 430), (310, 500)],
           (196, 138, 96))                              # rooftops
    p.line([(193, 104), (193, 500)], WOOD_D, 10)
    p.line([(76, 308), (310, 308)], WOOD_D, 10)
    p.rr([44, 500, 342, 532], 8, WOOD)                  # sill + plant
    p.poly([(268, 500), (322, 500), (312, 452), (278, 452)], (198, 96, 72))
    for a in range(-70, 80, 24):
        rad = math.radians(a - 90)
        p.curve((295, 456), (295 + math.cos(rad) * 34, 456 + math.sin(rad) * 40),
                (295 + math.cos(rad) * 52, 456 + math.sin(rad) * 62),
                (86, 150, 88), 9)
    # hanging lamps with warm glow
    for lx in (470, 700, 912):
        p.line([(lx, 0), (lx, 96)], WOOD_D, 5)
        p.el([lx - 92, 78, lx + 92, 262], (255, 206, 110, 52))
        p.poly([(lx - 58, 150), (lx + 58, 150), (lx + 26, 92), (lx - 26, 92)],
               TEAL_D)
        p.el([lx - 20, 140, lx + 20, 182], (255, 224, 150))
    # menu board, right
    p.rr([756, 196, 972, 452], 16, WOOD_D)
    p.rr([772, 212, 956, 436], 10, (64, 78, 72))
    p.text((864, 252), "MENU", 34, (255, 240, 210))
    p.line([(806, 282), (922, 282)], (255, 240, 210), 3)
    for i, item in enumerate(["latte .... 3", "mocha .... 4", "nap ...... free"]):
        p.text((864, 322 + i * 42), item, 25, (226, 238, 226))
    # shelf of cups, centre-top
    p.rr([386, 300, 716, 320], 6, WOOD)
    for i, cx in enumerate((430, 512, 594, 672)):
        col = [(214, 96, 84), TEAL, (240, 190, 92), (150, 116, 180)][i]
        p.rr([cx - 30, 256, cx + 30, 302], 8, col)
        p.arc([cx + 22, 262, cx + 52, 296], -80, 80, col, 8)
    # bunting across the top
    p.curve((330, 40), (640, 110), (990, 30), WOOD_D, 4)
    cols = [(214, 96, 84), (240, 190, 92), TEAL, PINK, (150, 116, 180)]
    for i in range(9):
        t = 0.06 + i * 0.11
        x = (1 - t) ** 2 * 330 + 2 * (1 - t) * t * 640 + t * t * 990
        y = (1 - t) ** 2 * 40 + 2 * (1 - t) * t * 110 + t * t * 30
        p.poly([(x - 24, y), (x + 24, y), (x, y + 48)], cols[i % len(cols)])

    # ---- counter
    p.rr([-10, 788, 1034, 1034], 4, WOOD_D)
    p.rr([-10, 756, 1034, 806], 10, WOOD)
    p.line([(0, 758), (1024, 758)], (196, 144, 96), 5)
    for x in range(60, 1024, 150):
        p.line([(x, 830), (x, 1010)], (104, 62, 38), 4)
    p.el([120, 862, 910, 930], (0, 0, 0, 34))

    # ---- the owl, centre-left, leaning into the pour
    cx, cy = 408, 520
    p.el([cx - 196, cy + 196, cx + 196, cy + 268], (0, 0, 0, 36))
    # ruffled ear tufts: filled feather spikes, one flopped over
    for sx, flip in [(cx - 128, -1), (cx + 128, 1)]:
        for k, (lean, ln) in enumerate([(6, 96), (34, 84), (62, 64)]):
            a = math.radians(-90 + flip * lean)
            tip = (sx + math.cos(a) * ln, (cy - 192) + math.sin(a) * ln)
            base_a = (sx - flip * 30, cy - 176 + k * 10)
            base_b = (sx + flip * 34, cy - 196 + k * 16)
            p.poly([base_a, tip, base_b], OWL)
            p.line([(sx, cy - 188), tip], OWL_D, 4)
    # round body
    p.el([cx - 202, cy - 226, cx + 202, cy + 252], OWL)
    p.el([cx - 202, cy - 226, cx + 202, cy + 252], None, OWL_D, 4)
    p.feathers(cx, cy + 60, 168, 34, OWL_D)
    p.feathers(cx, cy - 120, 150, 20, OWL_L, squash=0.7)
    # face disc
    p.el([cx - 156, cy - 212, cx + 156, cy + 66], FACE)
    p.el([cx - 156, cy - 212, cx + 156, cy + 66], None, (232, 206, 168), 4)
    # left eye wide and earnest, right eye half-shut with lashes
    p.el([cx - 116, cy - 156, cx - 18, cy - 52], (255, 255, 255), INK, 4)
    p.el([cx - 92, cy - 140, cx - 40, cy - 72], (52, 36, 30))
    p.el([cx - 82, cy - 132, cx - 60, cy - 108], (255, 255, 255))
    p.el([cx + 18, cy - 156, cx + 116, cy - 52], (255, 255, 255), INK, 4)
    p.el([cx + 42, cy - 118, cx + 92, cy - 66], (52, 36, 30))
    p.el([cx + 54, cy - 110, cx + 72, cy - 92], (255, 255, 255))
    # heavy lid sagging over the top half of the eye, curved edge
    p.chord([cx + 16, cy - 160, cx + 118, cy - 48], 180, 360, OWL_L)
    p.arc([cx + 16, cy - 160, cx + 118, cy - 48], 180, 360, OWL_D, 5)
    p.curve((cx + 18, cy - 104), (cx + 67, cy - 84), (cx + 116, cy - 104),
            OWL_D, 8)
    for dx in (30, 58, 86):                             # sleepy lashes
        p.line([(cx + dx, cy - 100), (cx + dx - 6, cy - 82)], INK, 5)
    # brows: one up (effort), one drooping (sleep)
    p.curve((cx - 118, cy - 176), (cx - 67, cy - 198), (cx - 16, cy - 178),
            OWL_D, 10)
    p.curve((cx + 20, cy - 168), (cx + 67, cy - 158), (cx + 114, cy - 170),
            OWL_D, 10)
    # beak + tongue tip of concentration
    p.poly([(cx - 26, cy - 56), (cx + 26, cy - 56), (cx, cy - 8)],
           (240, 158, 62), (206, 120, 40), 3)
    p.el([cx + 14, cy - 24, cx + 44, cy + 8], PINK, (214, 116, 110), 3)
    p.line([(cx + 29, cy - 18), (cx + 29, cy + 2)], (214, 116, 110), 3)
    # blush + a stray feather stuck to the cheek
    p.el([cx - 150, cy - 62, cx - 88, cy - 26], (244, 164, 140, 140))
    p.el([cx + 92, cy - 62, cx + 150, cy - 26], (244, 164, 140, 140))
    p.curve((cx - 138, cy - 40), (cx - 168, cy - 8), (cx - 150, cy + 30),
            (255, 252, 244), 13)
    p.line([(cx - 140, cy - 34), (cx - 152, cy + 24)], (214, 204, 186), 3)
    # floating Zzz
    p.text((cx + 178, cy - 268), "z", 40, (120, 104, 160), angle=-12)
    p.text((cx + 222, cy - 326), "Z", 56, (120, 104, 160), angle=-8)
    p.text((cx + 278, cy - 394), "Z", 76, (104, 88, 150), angle=-4)
    # apron with straps, pocket, first-day badge
    p.line([(cx - 96, cy + 44), (cx - 138, cy - 30)], APRON_D, 17)
    p.line([(cx + 96, cy + 44), (cx + 138, cy - 30)], APRON_D, 17)
    p.poly([(cx - 118, cy + 38), (cx + 118, cy + 38), (cx + 152, cy + 252),
            (cx - 152, cy + 252)], APRON)
    p.poly([(cx - 118, cy + 38), (cx + 118, cy + 38), (cx + 152, cy + 252),
            (cx - 152, cy + 252)], None, APRON_D, 4)
    p.line([(cx - 128, cy + 120), (cx + 128, cy + 120)], APRON_D, 5)
    p.rr([cx - 62, cy + 150, cx + 62, cy + 232], 12, APRON_D)
    p.rr([cx - 52, cy + 160, cx + 52, cy + 222], 9, APRON)
    p.text((cx, cy + 192), "OWL", 30, (255, 250, 238))
    p.el([cx + 58, cy + 56, cx + 126, cy + 124], (255, 252, 244), APRON_D, 4)
    p.text((cx + 92, cy + 82), "1st", 27, (198, 84, 72))
    p.text((cx + 92, cy + 106), "DAY", 20, (198, 84, 72))
    # little feet on the counter
    for fx in (cx - 92, cx + 92):
        for dx in (-24, 0, 24):
            p.curve((fx, cy + 252), (fx + dx, cy + 272), (fx + dx * 1.5, cy + 268),
                    (240, 158, 62), 11)
    # left wing steadying the mug, right wing pouring
    p.curve((cx - 176, cy + 70), (cx - 248, cy + 150), (cx - 196, cy + 224),
            OWL_D, 62)
    p.curve((cx - 176, cy + 70), (cx - 248, cy + 150), (cx - 196, cy + 224),
            OWL, 48)
    p.feathers(cx - 208, cy + 150, 52, 8, OWL_D)
    p.curve((cx + 168, cy + 46), (cx + 268, cy - 6), (cx + 316, cy - 66),
            OWL_D, 64)
    p.curve((cx + 168, cy + 46), (cx + 268, cy - 6), (cx + 316, cy - 66),
            OWL, 50)
    p.feathers(cx + 252, cy + 8, 56, 8, OWL_D)

    # ---- steel milk pitcher, tilted, in the raised wing
    px, py = cx + 348, cy - 104
    pitcher = Image.new("RGBA", (300 * S, 320 * S), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pitcher)
    pd.polygon(pts([(70, 60), (210, 60), (238, 286), (44, 286)]),
               fill=(196, 206, 214), outline=(130, 142, 152), width=5 * S)
    pd.polygon(pts([(70, 60), (120, 60), (104, 286), (44, 286)]),
               fill=(226, 234, 240))
    pd.polygon(pts([(196, 60), (262, 26), (238, 92)]), fill=(176, 188, 198),
               outline=(130, 142, 152), width=4 * S)   # spout
    pd.arc(sc([196, 96, 292, 226]), -84, 84, fill=(130, 142, 152), width=15 * S)
    pd.ellipse(sc([62, 42, 218, 82]), fill=(255, 250, 240),
               outline=(130, 142, 152), width=4 * S)   # milk surface
    pitcher = pitcher.rotate(38, resample=Image.BICUBIC, expand=True)
    p.img.paste(pitcher, (int((px - 150) * S), int((py - 160) * S)), pitcher)
    p.d = ImageDraw.Draw(p.img, "RGBA")
    p.el([px - 66, py + 52, px + 6, py + 116], OWL)    # wing-tip grip
    p.feathers(px - 30, py + 84, 34, 6, OWL_D)

    # ---- the huge mug, foreground right
    mx, my = 764, 700
    p.el([mx - 216, my + 92, mx + 216, my + 140], (0, 0, 0, 38))  # saucer shadow
    p.el([mx - 224, my + 74, mx + 224, my + 132], (255, 252, 246), (206, 196, 182), 4)
    p.arc([mx + 150, my - 66, mx + 268, my + 62], -78, 78, TEAL_D, 30)  # handle
    p.poly([(mx - 196, my - 96), (mx + 196, my - 96), (mx + 168, my + 96),
            (mx - 168, my + 96)], TEAL)
    p.poly([(mx - 196, my - 96), (mx - 110, my - 96), (mx - 96, my + 96),
            (mx - 168, my + 96)], (84, 160, 160))      # glaze sheen
    p.rr([mx - 168, my + 34, mx + 168, my + 58], 10, TEAL_D)  # stripe
    # coffee surface, tall enough for the heart to read as a heart
    p.el([mx - 196, my - 158, mx + 196, my - 38], COFFEE, TEAL_D, 6)
    p.el([mx - 176, my - 150, mx + 176, my - 46], (128, 80, 46))
    # THE crooked heart: one huge lobe, one tiny lobe, bent tip, drip
    def heart_pts(scale=1.0):
        seq = []
        for i in range(121):
            t = i / 120 * math.tau
            hx = 16 * math.sin(t) ** 3
            hy = (13 * math.cos(t) - 5 * math.cos(2 * t)
                  - 2 * math.cos(3 * t) - math.cos(4 * t))
            # lopsided: stretch the left, squash the right, shear the tip
            stretch = 1.38 if hx < 0 else 0.6
            x = mx - 10 + (hx * 4.7 * stretch + (10 - hy) * 0.95) * scale
            y = my - 108 - hy * 4.35 * scale
            seq.append((x, y))
        return seq
    p.poly(heart_pts(1.07), (92, 54, 30))   # dark outline so it pops
    p.poly(heart_pts(), CREAM)
    p.el([mx - 128, my - 138, mx - 76, my - 116], (255, 255, 250))  # sheen
    p.el([mx + 118, my - 84, mx + 150, my - 62], CREAM)   # stray blob
    p.curve((mx + 40, my - 66), (mx + 66, my - 44), (mx + 58, my - 22),
            CREAM, 13)                                    # drip over the rim
    p.el([mx + 44, my - 34, mx + 72, my - 6], CREAM)
    # milk stream arcing from spout to coffee, with splash crown
    sx, sy = px + 88, py - 40
    p.curve((sx, sy), (sx + 52, sy + 120), (mx - 24, my - 104),
            (255, 250, 240), 13)
    p.curve((sx, sy), (sx + 52, sy + 120), (mx - 24, my - 104),
            (255, 255, 255), 7)
    for a in range(-150, -20, 26):
        rad = math.radians(a)
        p.line([(mx - 24, my - 104),
                (mx - 24 + math.cos(rad) * 34, my - 104 + math.sin(rad) * 22)],
               CREAM, 7)
        p.el([mx - 24 + math.cos(rad) * 40 - 6, my - 104 + math.sin(rad) * 26 - 6,
              mx - 24 + math.cos(rad) * 40 + 6, my - 104 + math.sin(rad) * 26 + 6],
             CREAM)
    # faint steam curls off the mug, kept clear of wing and pitcher
    p.steam(mx - 158, my - 162, 96, color=(255, 255, 255, 96), width=11)
    p.steam(mx + 162, my - 156, 80, color=(255, 255, 255, 96), width=11)
    # croissant plate on the counter top, front-left
    p.el([52, 776, 236, 826], (255, 252, 246), (206, 196, 182), 4)
    for i, (ox, r) in enumerate([(-52, 28), (-20, 38), (14, 42), (46, 33),
                                 (72, 23)]):
        p.el([144 + ox - r, 792 - r * 0.72, 144 + ox + r, 792 + r * 0.72],
             (222, 158, 84), (188, 116, 54), 3)
    for ox in (-32, 0, 32):
        p.arc([144 + ox - 21, 762, 144 + ox + 21, 822], 250, 110,
              (188, 116, 54), 4)
    # alarm clock on the counter: far too early
    p.el([902, 706, 986, 790], (214, 96, 84), (160, 62, 52), 6)
    p.el([912, 716, 976, 780], (255, 252, 244))
    p.line([(944, 748), (944, 724)], INK, 5)
    p.line([(944, 748), (962, 756)], INK, 5)
    p.el([938, 742, 950, 754], INK)
    p.el([894, 690, 932, 722], (240, 190, 92), (198, 146, 52), 4)
    p.el([956, 690, 994, 722], (240, 190, 92), (198, 146, 52), 4)
    return p.img.resize((1024, 1024), Image.LANCZOS)


def main():
    out = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img = paint()
    path = os.path.join(out, "entry.png")
    img.save(path, optimize=True)
    if os.path.getsize(path) > 1_048_576:  # gate: at most 1 MiB
        img.quantize(colors=256, method=Image.MEDIANCUT).save(
            path, optimize=True)
    print(path, img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
