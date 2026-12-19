"""Brewed to Perfection: a sleepy owl barista's first latte art.

Pure-stdlib procedural storybook painting (no Pillow), rendered at 2x and
downscaled to a smooth 1024x1024 PNG. One eye half-shut, feathers ruffled,
tongue out in concentration, pouring steamed milk into a huge mug whose
crooked heart has one enormous lobe, one tiny lobe and a bent tip.
"""
import math
import os
import random
import struct
import zlib

S = 2
N = 1024
W = N * S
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
SILVER = (198, 206, 214)
SILVER_D = (150, 162, 176)

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["00000"] * 7,
}


class Canvas:
    def __init__(self, bg):
        self.buf = bytearray(bytes(bg) * (W * W))

    def _span(self, y, x0, x1, c):
        if y < 0 or y >= W:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        self.buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(y0 * S), int(y1 * S) + 1):
            self._span(y, int(x0 * S), int(x1 * S), c)

    def el(self, cx, cy, rx, ry, c):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry if ry else 0
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(y, int(cx - dx), int(cx + dx), c)

    def rr(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)]:
            self.el(cx, cy, r, r, c)

    def poly(self, pts, c):
        pts = [(x * S, y * S) for x, y in pts]
        ymin = int(min(p[1] for p in pts))
        ymax = int(max(p[1] for p in pts))
        edges = list(zip(pts, pts[1:] + pts[:1]))
        for y in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in edges:
                if (ay <= y < by) or (by <= y < ay):
                    xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(y, int(xs[i]), int(xs[i + 1]), c)

    def line(self, p0, p1, width, c):
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        steps = max(1, int(dist / max(2, width / 3)))
        for i in range(steps + 1):
            t = i / steps
            self.el(p0[0] + (p1[0] - p0[0]) * t,
                    p0[1] + (p1[1] - p0[1]) * t, width / 2, width / 2, c)

    def path(self, pts, width, c):
        for a, b in zip(pts, pts[1:]):
            self.line(a, b, width, c)

    def curve(self, p0, p1, p2, width, c):
        pts = []
        for i in range(41):
            t = i / 40
            pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                        (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
        self.path(pts, width, c)

    def arc(self, cx, cy, rx, ry, a0, a1, width, c):
        pts = []
        for i in range(37):
            a = math.radians(a0 + (a1 - a0) * i / 36)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.path(pts, width, c)

    def text(self, s, cx, y, scale, c):
        width = len(s) * 6 * scale - scale
        x = cx - width / 2
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.rect(x + col * scale, y + row * scale,
                                  x + (col + 1) * scale - 1,
                                  y + (row + 1) * scale - 1, c)
            x += 6 * scale

    def png_bytes(self):
        raw = bytearray()
        buf = self.buf
        row = W * 3
        for y in range(N):
            raw.append(0)
            top = (2 * y) * row
            bot = top + row
            for x in range(N):
                i = top + 6 * x
                j = bot + 6 * x
                raw.append((buf[i] + buf[i + 3] + buf[j] + buf[j + 3]) // 4)
                raw.append((buf[i + 1] + buf[i + 4] + buf[j + 1] + buf[j + 4]) // 4)
                raw.append((buf[i + 2] + buf[i + 5] + buf[j + 2] + buf[j + 5]) // 4)

        def chunk(kind, data):
            return (struct.pack(">I", len(data)) + kind + data +
                    struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
                chunk(b"IEND", b""))


def blend(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def paint():
    d = Canvas(WALL)
    # cafe wall with a warm gradient and speckles
    for y in range(0, 780, 4):
        d.rect(0, y, 1024, y + 4, blend(WALL, WALL_D, y / 780))
    for _ in range(160):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 750)
        r = rng.uniform(1.5, 4)
        d.el(x, y, r, r, blend(WALL, WALL_D, rng.uniform(0.3, 0.8)))
    # arched window, dawn outside
    d.rr(56, 84, 316, 470, 120, WOOD_D)
    d.rr(74, 102, 298, 452, 104, (252, 214, 160))
    d.el(236, 196, 44, 44, (255, 176, 92))
    d.poly([(74, 452), (150, 330), (226, 420), (298, 350), (298, 452)], (140, 168, 140))
    d.poly([(74, 452), (120, 380), (200, 452)], (110, 148, 116))
    d.rect(180, 110, 192, 452, WOOD_D)
    d.rect(74, 268, 298, 280, WOOD_D)
    for x, y in [(110, 150), (140, 210), (250, 140), (120, 320)]:
        d.line((x - 8, y), (x + 8, y), 5, (255, 244, 210))
        d.line((x, y - 8), (x, y + 8), 5, (255, 244, 210))
    # hanging lamps
    for lx in (470, 700, 912):
        d.line((lx, 0), (lx, 92), 6, INK)
        d.el(lx, 150, 76, 76, (255, 226, 160))
        d.poly([(lx - 58, 140), (lx + 58, 140), (lx + 26, 88), (lx - 26, 88)], TEAL_D)
        d.el(lx, 146, 20, 20, (255, 214, 120))
    # menu board
    d.rr(748, 188, 980, 460, 18, WOOD_D)
    d.rr(762, 202, 966, 446, 12, (58, 66, 64))
    d.text("MENU", 864, 224, 6, CREAM)
    d.line((800, 282), (928, 282), 4, (214, 196, 160))
    d.text("LATTE .. 3", 864, 304, 4, (240, 230, 205))
    d.text("MOCHA .. 4", 864, 356, 4, (240, 230, 205))
    d.text("NAP .. FREE", 864, 408, 4, (255, 205, 130))
    # shelf with cups and jars
    d.rect(372, 330, 700, 348, WOOD)
    d.rect(372, 344, 700, 352, WOOD_D)
    for i, col in enumerate([TEAL, PINK, APRON, (170, 196, 220), TEAL]):
        x = 404 + i * 62
        d.rr(x - 20, 292, x + 20, 330, 8, col)
        d.arc(x + 24, 310, 12, 12, -80, 80, 6, col)
    for x, col in [(676, (214, 170, 110)), (640, (190, 140, 90))]:
        d.rr(x - 16, 282, x + 16, 330, 8, col)
        d.rect(x - 18, 274, x + 18, 284, WOOD_D)
        for _ in range(7):
            d.el(x + rng.uniform(-10, 10), rng.uniform(292, 322), 4, 3, (110, 72, 44))
    # bunting
    cols = [PINK, APRON, TEAL, (170, 196, 220), (244, 190, 120)]
    pts = [(330 + i * 42, 60 + 34 * math.sin(i / 16 * math.pi)) for i in range(17)]
    d.path(pts, 4, INK)
    for i in range(16):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        d.poly([(x0, y0), (x1, y1), ((x0 + x1) / 2, max(y0, y1) + 40)], cols[i % len(cols)])
    # counter
    d.rect(0, 756, 1024, 1024, WOOD)
    d.rect(0, 756, 1024, 786, blend(WOOD, (255, 235, 200), 0.25))
    for y in range(820, 1024, 52):
        d.line((0, y), (1024, y), 4, WOOD_D)
    for _ in range(46):
        x, y = rng.uniform(0, 1024), rng.uniform(800, 1010)
        d.line((x, y), (x + rng.uniform(30, 90), y), 3, blend(WOOD, WOOD_D, 0.55))
    # ---- the owl ----
    cx, cy = 446, 520
    d.el(cx, 792, 240, 26, blend(WOOD, INK, 0.35))
    d.poly([(cx - 168, cy - 196), (cx - 236, cy - 318), (cx - 74, cy - 252)], OWL_D)
    d.poly([(cx + 168, cy - 196), (cx + 244, cy - 306), (cx + 78, cy - 254)], OWL_D)
    d.el(cx, cy, 216, 252, OWL_D)
    d.el(cx, cy - 6, 206, 242, OWL)
    for _ in range(70):
        a = rng.uniform(0, 2 * math.pi)
        rr_ = rng.uniform(0.55, 0.97)
        x, y = cx + 200 * rr_ * math.cos(a), cy + 236 * rr_ * math.sin(a)
        d.arc(x, y, rng.uniform(12, 24), rng.uniform(8, 14), 20, 160, 5,
              blend(OWL, OWL_D, rng.uniform(0.25, 0.7)))
    # ruffled crown feathers, one sticking straight up
    for dx, lean, ln in [(-70, -34, 66), (-24, -8, 92), (22, 30, 74), (66, 52, 58)]:
        d.curve((cx + dx, cy - 238), (cx + dx + lean * 0.4, cy - 238 - ln * 0.6),
                (cx + dx + lean, cy - 238 - ln), 13, OWL_D)
    # face disc
    d.el(cx, cy - 118, 158, 138, OWL_L)
    d.el(cx - 66, cy - 132, 82, 88, FACE)
    d.el(cx + 66, cy - 132, 82, 88, FACE)
    d.el(cx, cy - 62, 74, 62, FACE)
    # heavy brows: left drooping, right raised in effort
    d.line((cx - 140, cy - 196), (cx - 34, cy - 176), 20, OWL_D)
    d.line((cx + 36, cy - 214), (cx + 138, cy - 226), 20, OWL_D)
    # left eye nearly shut, right eye wide and fixed on the mug
    d.el(cx - 68, cy - 138, 34, 30, (255, 252, 244))
    d.el(cx - 58, cy - 134, 15, 15, INK)
    d.el(cx - 52, cy - 140, 5, 5, (255, 255, 255))
    d.poly([(cx - 104, cy - 172), (cx - 30, cy - 172), (cx - 30, cy - 140),
            (cx - 62, cy - 128), (cx - 104, cy - 142)], OWL_L)
    d.arc(cx - 68, cy - 146, 38, 30, 15, 165, 7, INK)
    for i in range(3):
        d.line((cx - 96 + i * 26, cy - 122), (cx - 104 + i * 26, cy - 108), 5, INK)
    d.el(cx + 70, cy - 140, 40, 42, (255, 252, 244))
    d.el(cx + 88, cy - 130, 19, 19, INK)
    d.el(cx + 95, cy - 138, 6, 6, (255, 255, 255))
    d.arc(cx + 70, cy - 146, 44, 44, 200, 340, 7, INK)
    # blush, beak, tongue out in concentration
    d.el(cx - 132, cy - 74, 30, 17, PINK)
    d.el(cx + 134, cy - 74, 30, 17, PINK)
    d.poly([(cx - 26, cy - 92), (cx + 28, cy - 92), (cx + 4, cy - 48)], (240, 150, 52))
    d.line((cx - 26, cy - 92), (cx + 28, cy - 92), 6, (198, 110, 34))
    d.el(cx + 30, cy - 44, 17, 26, (244, 128, 140))
    d.line((cx + 30, cy - 62), (cx + 30, cy - 28), 4, (214, 96, 112))
    # Zzz drifting up
    d.text("Z", cx + 196, cy - 262, 6, TEAL_D)
    d.text("Z", cx + 244, cy - 316, 8, TEAL)
    d.text("Z", cx + 306, cy - 386, 11, blend(TEAL, WALL, 0.35))
    # apron with pocket, badge and a coffee stain
    d.poly([(cx - 118, cy + 30), (cx + 118, cy + 30), (cx + 152, cy + 252),
            (cx - 152, cy + 252)], APRON_D)
    d.poly([(cx - 110, cy + 38), (cx + 110, cy + 38), (cx + 142, cy + 244),
            (cx - 142, cy + 244)], APRON)
    d.line((cx - 84, cy + 34), (cx - 40, cy - 30), 16, APRON_D)
    d.line((cx + 84, cy + 34), (cx + 40, cy - 30), 16, APRON_D)
    d.text("OWL", cx, cy + 78, 5, (255, 244, 214))
    d.rr(cx - 58, cy + 150, cx + 58, cy + 222, 12, APRON_D)
    d.rr(cx - 50, cy + 158, cx + 50, cy + 214, 10, blend(APRON, APRON_D, 0.45))
    d.el(cx + 84, cy + 196, 22, 15, blend(APRON, COFFEE, 0.45))
    d.el(cx - 96, cy + 66, 30, 30, TEAL)
    d.el(cx - 96, cy + 66, 24, 24, CREAM)
    d.text("1ST", cx - 96, cy + 48, 3, TEAL_D)
    d.text("DAY", cx - 96, cy + 72, 3, TEAL_D)
    # resting wing and feet
    d.curve((cx - 196, cy + 6), (cx - 252, cy + 130), (cx - 176, cy + 228), 58, OWL_D)
    d.curve((cx - 206, cy + 30), (cx - 244, cy + 128), (cx - 182, cy + 210), 34, OWL)
    for fx in (cx - 92, cx + 92):
        for toe in (-26, 0, 26):
            d.line((fx, 766), (fx + toe, 792), 13, (240, 150, 52))
    # ---- pitcher, wing and the pour ----
    d.curve((cx + 150, cy + 40), (cx + 258, cy - 6), (690, 478), 62, OWL_D)
    d.curve((cx + 158, cy + 34), (cx + 252, cy - 2), (686, 470), 38, OWL)
    d.poly([(664, 336), (806, 296), (856, 472), (714, 522)], SILVER_D)
    d.poly([(676, 344), (798, 308), (842, 464), (718, 508)], SILVER)
    d.poly([(800, 302), (884, 362), (850, 470), (806, 420)], SILVER_D)
    d.poly([(692, 352), (736, 340), (756, 486), (716, 498)], (226, 232, 238))
    d.el(764, 318, 72, 24, SILVER_D)
    d.el(764, 316, 60, 17, CREAM)
    d.arc(668, 420, 44, 64, 90, 280, 16, SILVER_D)
    d.el(692, 486, 40, 30, OWL_D)
    for i in range(3):
        d.arc(676 + i * 18, 500, 12, 16, 0, 180, 7, OWL)
    # milk stream arcing into the mug
    d.curve((868, 378), (906, 500), (768, 600), 13, CREAM)
    d.curve((868, 378), (898, 498), (764, 596), 6, (255, 255, 255))
    for x, y, r in [(884, 470, 6), (856, 540, 5), (806, 592, 6), (742, 618, 5)]:
        d.el(x, y, r, r + 3, CREAM)
    # ---- the huge mug and its crooked heart ----
    mx, my = 764, 700
    d.el(mx, my + 140, 196, 30, blend(WOOD, INK, 0.3))
    d.el(mx, my + 128, 188, 34, TEAL_D)
    d.el(mx, my + 124, 176, 30, TEAL)
    d.arc(mx + 168, my - 20, 62, 78, -78, 78, 30, TEAL_D)
    d.arc(mx + 168, my - 20, 62, 78, -78, 78, 18, TEAL)
    d.poly([(mx - 168, my - 128), (mx + 168, my - 128), (mx + 140, my + 104),
            (mx - 140, my + 104)], TEAL_D)
    d.poly([(mx - 158, my - 120), (mx + 158, my - 120), (mx + 132, my + 96),
            (mx - 132, my + 96)], TEAL)
    d.poly([(mx - 132, my - 108), (mx - 92, my - 108), (mx - 104, my + 84),
            (mx - 122, my + 84)], blend(TEAL, (255, 255, 255), 0.22))
    d.el(mx, my - 122, 168, 52, TEAL_D)
    d.el(mx, my - 124, 156, 46, COFFEE)
    d.el(mx, my - 126, 140, 40, blend(COFFEE, (255, 220, 180), 0.18))
    # crooked heart: huge left lobe, tiny right lobe, bent tip
    heart = []
    for i in range(121):
        t = i / 120 * 2 * math.pi
        hx = 16 * math.sin(t) ** 3
        hy = (13 * math.cos(t) - 5 * math.cos(2 * t)
              - 2 * math.cos(3 * t) - math.cos(4 * t))
        sx = 5.6 if hx < 0 else 2.5
        heart.append((mx - 8 + hx * sx + (14 if hy < -8 else 0),
                      my - 118 - hy * 2.1))
    d.poly(heart, CREAM)
    d.el(mx - 66, my - 140, 16, 8, (255, 255, 255))
    d.el(mx + 96, my - 104, 26, 10, blend(COFFEE, CREAM, 0.35))
    # steam curls (one shaped like a sleepy swirl)
    for sx, ph in [(mx - 96, 0.0), (mx - 10, 1.6), (mx + 82, 3.1)]:
        pts = [(sx + 20 * math.sin(ph + i / 22 * 2.4), my - 190 - i * 4.6)
               for i in range(23)]
        d.path(pts, 11, (255, 252, 244))
    # croissant on a plate, beans, spoon, clock near closing
    d.el(150, 856, 118, 26, TEAL_D)
    d.el(150, 850, 108, 23, CREAM)
    for i, (dx, dy, rx, ry) in enumerate([(-64, 8, 34, 24), (-30, -6, 38, 30),
                                          (8, -10, 42, 34), (46, -4, 36, 28),
                                          (76, 10, 30, 22)]):
        d.el(150 + dx, 832 + dy, rx, ry, (216, 150, 78) if i % 2 else (232, 172, 96))
        d.arc(150 + dx, 832 + dy, rx - 8, ry - 8, 200, 330, 5, (176, 112, 52))
    for _ in range(16):
        x, y = rng.uniform(330, 560), rng.uniform(856, 960)
        d.el(x, y, 13, 9, (96, 58, 34))
        d.line((x - 8, y), (x + 8, y), 3, (64, 36, 20))
    d.line((596, 920), (700, 856), 10, SILVER_D)
    d.el(712, 848, 26, 17, SILVER)
    d.el(928, 884, 62, 62, WOOD_D)
    d.el(928, 884, 52, 52, CREAM)
    for a in range(0, 360, 30):
        x = 928 + 42 * math.cos(math.radians(a))
        y = 884 + 42 * math.sin(math.radians(a))
        d.el(x, y, 4, 4, INK)
    d.line((928, 884), (928, 848), 7, INK)
    d.line((928, 884), (956, 900), 7, INK)
    d.el(928, 884, 7, 7, (214, 84, 72))
    # soft vignette
    for i in range(26):
        c = blend(WALL_D, INK, 0.10 + i * 0.012)
        d.rect(0, i * 2, 1024, i * 2 + 2, blend(c, WALL, 0.55))
        d.rect(0, 1022 - i * 2, 1024, 1024 - i * 2, blend(c, WOOD_D, 0.4))
    return d


def main():
    out = (os.environ.get("MAKEFUN_OUTPUT_DIR")
           or os.environ.get("OUTPUT_DIR") or "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    with open(path, "wb") as fh:
        fh.write(paint().png_bytes())
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
