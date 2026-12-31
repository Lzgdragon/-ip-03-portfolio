"""Generate 3 decayed-forest enemy sprites (2 frames each) + stomp pop VFX."""
import os
import random
from PIL import Image, ImageDraw

ASSETS = os.path.dirname(os.path.abspath(__file__))
ENEMY_DIR = os.path.join(ASSETS, 'sprites', 'enemies')
FX_DIR = os.path.join(ASSETS, 'sprites', 'fx')
os.makedirs(ENEMY_DIR, exist_ok=True)
os.makedirs(FX_DIR, exist_ok=True)

PAL = {
    'G': (126, 217, 87), 'g': (79, 168, 92), 'm': (45, 99, 60), 'M': (27, 63, 38),
    'W': (232, 228, 216), 'w': (188, 184, 170), 'K': (16, 22, 18),
    'R': (217, 52, 52), 'r': (158, 32, 32), 'D': (184, 50, 50),
    'Y': (247, 226, 122), 'B': (107, 74, 56), 'b': (70, 47, 36),
    'I': (155, 165, 170), 'i': (95, 102, 108), 'P': (154, 147, 120),
    'V': (150, 90, 190), 'v': (100, 55, 135),
}


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.buf = [[None] * w for _ in range(h)]

    def px(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            self.buf[y][x] = PAL.get(c, c)

    def rect(self, x, y, w, h, c):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.px(xx, yy, c)

    def row(self, y, x0, x1, c):
        for xx in range(int(x0), int(x1)):
            self.px(xx, y, c)

    def to_image(self):
        im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        data = []
        for y in range(self.h):
            for x in range(self.w):
                c = self.buf[y][x]
                data.append((c[0], c[1], c[2], 255) if c else (0, 0, 0, 0))
        im.putdata(data)
        return im


def slime(frame):
    """Moss slime: 20x16, squish/stretch bounce."""
    c = Canvas(20, 16)
    squash = frame == 0
    top = 4 if squash else 2
    bot = 15
    half = 9 if squash else 8
    cx = 10
    for y in range(top, bot):
        t = (y - top) / max(1, bot - top)
        span = int(half * (0.55 + 0.45 * (1 - abs(t - 0.55) * 1.4)))
        span = max(3, span)
        c.rect(cx - span, y, span * 2, 1, 'g' if t < 0.35 else 'm')
    # mossy cap
    c.rect(cx - 6, top, 12, 2, 'G')
    c.rect(cx - 4, top - 1, 8, 1, 'G')
    c.px(cx - 3, top, 'Y')
    c.px(cx + 4, top + 1, 'Y')
    # glowing eyes
    c.rect(cx - 4, top + 4, 2, 2, 'R')
    c.rect(cx + 2, top + 4, 2, 2, 'R')
    c.px(cx - 4, top + 4, 'Y')
    c.px(cx + 2, top + 4, 'Y')
    # mouth
    c.rect(cx - 1, top + 7, 2, 1, 'K')
    # highlight
    c.rect(cx - 6, top + 3, 1, 3, 'G')
    return c.to_image()


def skeleton(frame):
    """Bone sentinel: 18x22, walking."""
    c = Canvas(18, 22)
    # skull
    c.rect(5, 1, 8, 7, 'W')
    c.rect(4, 2, 10, 5, 'W')
    c.rect(6, 8, 6, 2, 'w')
    c.rect(6, 3, 2, 2, 'K')
    c.rect(10, 3, 2, 2, 'K')
    c.px(7, 3, 'R'); c.px(11, 3, 'R')
    c.rect(8, 6, 2, 1, 'K')
    # ribs / tattered cloak
    c.rect(6, 10, 6, 6, 'm')
    for y in (11, 13):
        c.rect(7, y, 4, 1, 'W')
    c.rect(5, 10, 1, 5, 'M')
    c.rect(12, 10, 1, 5, 'M')
    # arms
    a = 0 if frame == 0 else 1
    c.rect(3, 10 + a, 2, 5, 'W')
    c.rect(13, 11 - a, 2, 5, 'W')
    # rusty sword
    c.rect(15, 6 - a, 1, 8, 'I')
    c.rect(14, 13 - a, 3, 1, 'B')
    # legs
    if frame == 0:
        c.rect(6, 16, 2, 5, 'W'); c.rect(10, 16, 2, 5, 'W')
        c.rect(5, 20, 3, 2, 'w'); c.rect(10, 20, 3, 2, 'w')
    else:
        c.rect(5, 16, 2, 5, 'W'); c.rect(11, 16, 2, 5, 'W')
        c.rect(4, 20, 3, 2, 'w'); c.rect(11, 20, 3, 2, 'w')
    return c.to_image()


def spore(frame):
    """Venom mushroom: 20x20, toxic cap."""
    c = Canvas(20, 20)
    lift = 0 if frame == 0 else 1
    # stalk
    c.rect(8, 9, 4, 9 - lift, 'W')
    c.rect(8, 13, 4, 2 - lift, 'w')
    c.rect(6, 17 - lift, 8, 2, 'w')
    # cap
    c.rect(3, 4 + lift, 14, 5, 'R')
    c.rect(5, 2 + lift, 10, 3, 'D')
    c.rect(2, 6 + lift, 16, 3, 'r')
    c.rect(4, 9 + lift, 12, 1, 'r')
    # spots
    for sx, sy in [(5, 4), (10, 3), (14, 5), (8, 7), (13, 8)]:
        c.rect(sx, sy + lift, 2, 2, 'W')
    # angry eyes on stalk
    c.rect(8, 11 - lift, 1, 2, 'K')
    c.rect(11, 11 - lift, 1, 2, 'K')
    # toxic drips
    c.px(3, 9 + lift, 'G'); c.px(16, 9 + lift, 'G')
    c.px(3, 10 + lift, 'g')
    return c.to_image()


def enemy_pop(frame):
    """Stomp pop VFX 20x20, 4 frames."""
    c = Canvas(20, 20)
    rng = random.Random(555)
    p = frame / 3
    for i in range(16):
        ang = rng.uniform(0, 2 * 3.14159)
        d = rng.uniform(3, 9) * (0.4 + p)
        x = 10 + __import__('math').cos(ang) * d
        y = 10 + __import__('math').sin(ang) * d + p * p * 4
        col = rng.choice(['G', 'g', 'W', 'R', 'Y'])
        c.rect(x, y, 2 if i < 6 else 1, 2 if i < 6 else 1, col)
    if frame == 0:
        c.row(10, 7, 13, 'W')
        c.rect(10, 7, 1, 7, 'W')
    return c.to_image()


for name, fn in [('slime', slime), ('skeleton', skeleton), ('spore', spore)]:
    for f in range(2):
        fn(f).save(os.path.join(ENEMY_DIR, f'enemy_{name}_{f}.png'))
for f in range(4):
    enemy_pop(f).save(os.path.join(FX_DIR, f'fx_enemy_pop_{f}.png'))
print('enemies: 3 types x 2 frames, enemy_pop: 4 frames')
