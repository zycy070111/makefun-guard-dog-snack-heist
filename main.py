"""Draw the world's worst guard dog helping a raccoon raid the snacks.

Pure standard library: pixels are painted into a bytearray and encoded
as a 1024x1024 PNG with zlib. The picture is wordless: no text, letters
or signage anywhere -- the joke is told by the dog proudly boosting the
raccoon up to the counter while the cookie jar tips over.
"""

import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.set(x, y, color)

    def rot_ellipse(self, cx, cy, rx, ry, angle, color):
        """Ellipse rotated by angle radians, for ears, tails and leaning jars."""
        ca, sa = math.cos(angle), math.sin(angle)
        reach = int(math.hypot(rx, ry)) + 1
        for y in range(int(cy - reach), int(cy + reach) + 1):
            for x in range(int(cx - reach), int(cx + reach) + 1):
                dx, dy = x - cx, y - cy
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1:
                    self.set(x, y, color)

    def ring(self, cx, cy, rx, ry, width, color):
        for y in range(int(cy - ry - width), int(cy + ry + width) + 1):
            for x in range(int(cx - rx - width), int(cx + rx + width) + 1):
                d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
                if abs(d - 1) * min(rx, ry) <= width / 2:
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)) * 2)
        for s in range(steps + 1):
            t = s / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                         width / 2, width / 2, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                for x in range(int(a), int(b) + 1):
                    self.set(x, y, color)

    def arc(self, cx, cy, r, start, end, width, color):
        steps = max(8, int(abs(end - start) * r))
        for s in range(steps + 1):
            a = start + (end - start) * s / steps
            self.ellipse(cx + r * math.cos(a), cy + r * math.sin(a),
                         width / 2, width / 2, color)

    def heart(self, cx, cy, size, color):
        self.ellipse(cx - size * 0.45, cy - size * 0.25, size * 0.5, size * 0.45, color)
        self.ellipse(cx + size * 0.45, cy - size * 0.25, size * 0.5, size * 0.45, color)
        self.polygon([(cx - size * 0.92, cy - size * 0.05),
                      (cx + size * 0.92, cy - size * 0.05),
                      (cx, cy + size)], color)

    def save_png(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
                       for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        path.write_bytes(png)
        return len(png)


# Palette: a moonlit teal kitchen against a warm golden dog.
WALL_TOP = (34, 74, 92)
WALL_LOW = (52, 104, 116)
TILE_A = (224, 214, 196)
TILE_B = (120, 160, 158)
COUNTER = (238, 220, 190)
CABINET = (146, 92, 64)
CABINET_DARK = (116, 68, 46)
WOOD = (172, 116, 76)
MOON = (250, 230, 160)
NIGHT = (26, 38, 78)
GOLD_FUR = (240, 178, 92)
GOLD_DARK = (204, 132, 56)
CREAM = (255, 238, 205)
PINK = (248, 150, 160)
INK = (48, 34, 40)
WHITE = (255, 255, 255)
CAP_BLUE = (52, 92, 168)
CAP_DARK = (36, 64, 124)
BADGE = (250, 200, 70)
RED = (216, 72, 80)
GREY = (150, 154, 164)
GREY_DARK = (92, 96, 110)
GREY_LIGHT = (206, 208, 214)
COOKIE = (196, 134, 76)
COOKIE_DARK = (150, 96, 50)
CHOC = (96, 56, 38)
GLASS = (186, 226, 232)
CHEESE = (250, 198, 74)
SACK = (140, 108, 76)


def draw_kitchen(c):
    for y in range(H):
        t = y / H
        c.rect(0, y, W - 1, y,
               tuple(int(WALL_TOP[i] + (WALL_LOW[i] - WALL_TOP[i]) * t)
                     for i in range(3)))
    # Window with a crescent moon: it is the middle of the night.
    c.rect(56, 56, 330, 330, WOOD)
    c.rect(76, 76, 310, 310, NIGHT)
    c.ellipse(238, 150, 46, 46, MOON)
    c.ellipse(262, 134, 40, 40, NIGHT)
    for i in range(26):
        x = 92 + (i * 67) % 200
        y = 92 + (i * 43) % 200
        c.ellipse(x, y, 3, 3, MOON)
    c.rect(186, 76, 200, 310, WOOD)
    c.rect(76, 186, 310, 200, WOOD)
    # Hanging pans on the back wall (shapes only, no writing).
    for cx, r in ((470, 44), (586, 34)):
        c.line(cx, 70, cx, 118, 8, INK)
        c.ellipse(cx, 118 + r, r, r, GREY)
        c.ellipse(cx, 118 + r, r - 14, r - 14, GREY_LIGHT)
    # Checkered floor.
    for row in range(4):
        for col in range(8):
            color = TILE_A if (row + col) % 2 == 0 else TILE_B
            c.rect(col * 128, 820 + row * 51, col * 128 + 127,
                   820 + row * 51 + 50, color)
    # Counter the raccoon is being boosted onto, right half.
    c.rect(560, 470, W - 1, 512, COUNTER)
    c.rect(560, 470, W - 1, 486, WHITE)
    c.rect(584, 512, W - 1, 820, CABINET)
    for x0 in (620, 800):
        c.rect(x0, 548, x0 + 140, 700, CABINET_DARK)
        c.rect(x0 + 14, 562, x0 + 126, 686, CABINET)
        c.ellipse(x0 + 70, 624, 12, 12, BADGE)
    c.rect(620, 726, 940, 786, CABINET_DARK)
    c.rect(634, 738, 926, 774, CABINET)
    c.line(720, 756, 840, 756, 12, BADGE)
    # Paw prints trailing across the floor toward the counter.
    for cx, cy in ((150, 910), (250, 880), (350, 916), (452, 884)):
        c.ellipse(cx, cy, 22, 17, (96, 130, 128))
        for dx in (-24, -8, 8, 24):
            c.ellipse(cx + dx, cy - 24, 8, 11, (96, 130, 128))


def cookie(c, cx, cy, r):
    c.ellipse(cx, cy, r, r, COOKIE)
    c.ring(cx, cy, r - 3, r - 3, 5, COOKIE_DARK)
    for dx, dy in ((-0.4, -0.3), (0.35, -0.45), (0.05, 0.15),
                   (-0.45, 0.4), (0.5, 0.4)):
        c.ellipse(cx + dx * r, cy + dy * r, r * 0.16, r * 0.16, CHOC)


def draw_snacks(c):
    # Cookie jar tipping over on the counter, lid already flying off.
    c.rot_ellipse(880, 392, 78, 92, 0.65, GLASS)
    c.rot_ellipse(880, 392, 62, 76, 0.65, (214, 238, 242))
    for dx, dy in ((-30, 20), (6, 44), (34, 6), (-8, -16), (26, -38)):
        cookie(c, 880 + dx, 392 + dy, 26)
    c.rot_ellipse(958, 282, 48, 18, -0.7, RED)
    c.ellipse(946, 268, 13, 13, (238, 120, 126))
    # Cookies spilling in an arc off the counter edge.
    for cx, cy, r in ((792, 452, 30), (724, 470, 26), (668, 512, 24),
                      (700, 580, 22), (640, 640, 20)):
        cookie(c, cx, cy, r)
    # A wedge of cheese and a cupcake waiting their turn.
    c.polygon([(600, 470), (692, 470), (692, 404)], CHEESE)
    for cx, cy, r in ((668, 448, 12), (642, 458, 8), (682, 424, 7)):
        c.ellipse(cx, cy, r, r, (226, 168, 48))
    c.polygon([(946, 470), (1006, 470), (992, 416), (960, 416)], (120, 180, 220))
    c.ellipse(976, 410, 38, 26, PINK)
    c.ellipse(976, 386, 24, 20, PINK)
    c.ellipse(976, 362, 12, 12, RED)
    # Sausage links swinging from the raccoon's haul.
    for i in range(4):
        c.rot_ellipse(806 + i * 36, 196 + (i % 2) * 30, 27, 15,
                      0.5 if i % 2 == 0 else -0.5, (178, 84, 70))


def draw_dog(c):
    # Wagging tail with motion arcs: this dog is thrilled, not guarding.
    c.rot_ellipse(168, 706, 104, 36, -0.75, GOLD_FUR)
    c.rot_ellipse(104, 650, 46, 27, -0.75, CREAM)
    # Hind legs planted, body rearing up toward the counter.
    c.rot_ellipse(300, 800, 62, 108, 0.25, GOLD_DARK)
    c.ellipse(268, 918, 76, 34, GOLD_FUR)
    c.ellipse(452, 918, 76, 34, GOLD_FUR)
    for cx in (268, 452):
        for dx in (-30, 0, 30):
            c.line(cx + dx, 900, cx + dx, 922, 6, GOLD_DARK)
    c.rot_ellipse(372, 660, 158, 212, -0.28, GOLD_FUR)
    c.rot_ellipse(420, 692, 104, 158, -0.28, CREAM)
    # Front legs stretched up, paws flat under the raccoon like a lift.
    c.line(452, 580, 560, 448, 58, GOLD_FUR)
    c.line(398, 612, 520, 500, 54, GOLD_DARK)
    c.ellipse(578, 438, 52, 30, CREAM)
    c.ellipse(536, 492, 48, 28, CREAM)
    for cx, cy in ((578, 438), (536, 492)):
        for dx in (-26, 0, 26):
            c.line(cx + dx, cy - 16, cx + dx, cy + 8, 6, GOLD_DARK)
    # Floppy ears flying with enthusiasm.
    c.rot_ellipse(238, 372, 52, 118, 0.55, GOLD_DARK)
    c.rot_ellipse(492, 330, 48, 104, -0.75, GOLD_DARK)
    # Big dopey head, tilted up at his new best friend.
    c.ellipse(368, 392, 148, 132, GOLD_FUR)
    c.ellipse(428, 452, 96, 72, CREAM)
    # Blissfully shut eyes and raised, helpful eyebrows.
    c.arc(316, 378, 34, 0.1 * math.pi, 0.9 * math.pi, 11, INK)
    c.arc(448, 362, 34, 0.1 * math.pi, 0.9 * math.pi, 11, INK)
    c.arc(316, 330, 36, 1.15 * math.pi, 1.85 * math.pi, 10, GOLD_DARK)
    c.arc(448, 314, 36, 1.15 * math.pi, 1.85 * math.pi, 10, GOLD_DARK)
    # Nose, huge grin, tongue lolling out with pride.
    c.ellipse(492, 424, 34, 26, INK)
    c.ellipse(480, 414, 11, 8, WHITE)
    c.arc(420, 452, 58, 0.05 * math.pi, 0.95 * math.pi, 11, INK)
    c.rot_ellipse(452, 536, 30, 52, 0.25, PINK)
    c.line(452, 498, 462, 566, 6, (226, 116, 132))
    c.ellipse(268, 452, 36, 22, PINK)
    # A guard cap worn at a jaunty angle, badge shining, guarding nothing.
    c.rot_ellipse(348, 282, 118, 62, -0.18, CAP_BLUE)
    c.rot_ellipse(452, 306, 84, 24, -0.18, CAP_DARK)
    c.ellipse(348, 268, 24, 24, BADGE)
    c.polygon([(348, 252), (356, 264), (370, 264), (359, 273),
               (363, 286), (348, 278), (333, 286), (337, 273),
               (326, 264), (340, 264)], (255, 226, 130))
    # Collar with a round tag.
    c.arc(392, 500, 104, 0.25 * math.pi, 0.8 * math.pi, 26, RED)
    c.ellipse(452, 592, 20, 20, BADGE)
    c.ellipse(452, 592, 9, 9, (255, 226, 130))


def draw_raccoon(c):
    # Ringed tail curling behind, balancing the climb.
    for i in range(7):
        t = i / 6
        x = 578 - 118 * t
        y = 368 - 58 * math.sin(t * 2.4)
        c.ellipse(x, y, 40 - 12 * t, 34 - 10 * t,
                  GREY if i % 2 == 0 else GREY_DARK)
    # Body perched on the dog's paws, leaning onto the counter.
    c.rot_ellipse(646, 392, 96, 76, -0.35, GREY)
    c.rot_ellipse(664, 414, 62, 48, -0.35, GREY_LIGHT)
    # Hind foot braced on the dog's paw, front paws grabbing a cookie.
    c.ellipse(596, 466, 36, 22, GREY_DARK)
    c.line(700, 372, 764, 420, 30, GREY)
    c.ellipse(772, 426, 24, 20, GREY_DARK)
    cookie(c, 806, 414, 34)
    c.line(684, 420, 736, 470, 28, GREY)
    c.ellipse(744, 476, 22, 18, GREY_DARK)
    # Pointy ears and the bandit mask.
    c.polygon([(618, 268), (640, 196), (682, 252)], GREY)
    c.polygon([(706, 252), (756, 196), (768, 272)], GREY)
    c.polygon([(632, 252), (644, 216), (666, 244)], PINK)
    c.polygon([(720, 244), (748, 216), (754, 254)], PINK)
    c.ellipse(692, 318, 84, 72, GREY_LIGHT)
    c.rot_ellipse(692, 312, 82, 34, -0.08, GREY_DARK)
    # Delighted eyes inside the mask, looking at the loot.
    for cx in (656, 728):
        c.ellipse(cx, 310, 17, 20, WHITE)
        c.ellipse(cx + 6, 314, 8, 10, INK)
        c.ellipse(cx + 9, 308, 3, 3, WHITE)
    # Snout, grin and one cookie already in the other paw's reach.
    c.ellipse(700, 362, 42, 30, WHITE)
    c.ellipse(712, 348, 14, 10, INK)
    c.arc(696, 362, 30, 0.1 * math.pi, 0.9 * math.pi, 8, INK)
    c.polygon([(706, 384), (722, 384), (714, 402)], WHITE)
    c.ellipse(628, 356, 22, 14, PINK)
    # A bulging loot sack at the dog's feet: the first load is already packed.
    c.ellipse(522, 842, 70, 80, SACK)
    c.ellipse(522, 770, 34, 24, (118, 88, 60))
    cookie(c, 498, 758, 24)
    cookie(c, 544, 764, 20)
    c.ellipse(524, 742, 19, 14, CHEESE)
    c.arc(522, 848, 42, 0.15 * math.pi, 0.85 * math.pi, 8, (118, 88, 60))


def main():
    canvas = Canvas()
    draw_kitchen(canvas)
    # Soft shadows under the dog and the counter.
    canvas.ellipse(380, 946, 280, 40, (96, 130, 128))
    draw_snacks(canvas)
    draw_dog(canvas)
    draw_raccoon(canvas)
    # The dog's paws, redrawn over the raccoon's feet so the boost reads:
    # he is quite literally giving the thief a leg up.
    canvas.line(470, 596, 566, 470, 52, GOLD_FUR)
    canvas.ellipse(584, 458, 54, 30, CREAM)
    canvas.ellipse(640, 486, 48, 27, CREAM)
    for cx, cy in ((584, 458), (640, 486)):
        for dx in (-26, 0, 26):
            canvas.line(cx + dx, cy - 15, cx + dx, cy + 8, 6, GOLD_DARK)
    # Cheese wedge on the counter edge, next to go.
    canvas.polygon([(566, 470), (648, 470), (648, 414)], CHEESE)
    for cx, cy, r in ((626, 450, 11), (600, 458, 8), (638, 430, 6)):
        canvas.ellipse(cx, cy, r, r, (226, 168, 48))
    # Hearts: the guard dog has made a friend, and that is the whole job now.
    canvas.heart(398, 118, 28, PINK)
    canvas.heart(716, 116, 24, RED)
    canvas.heart(512, 92, 19, PINK)
    # Crumbs and sparkles around the haul.
    for i in range(22):
        x = 560 + (i * 89) % 420
        y = 210 + (i * 61) % 330
        canvas.ellipse(x, y, 5, 5, MOON)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    size = canvas.save_png(out_dir / "entry.png")
    assert size > 10_000
    print(f"entry.png: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
