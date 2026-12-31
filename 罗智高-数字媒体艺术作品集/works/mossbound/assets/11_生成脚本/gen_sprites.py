"""
Generate crisp, game-ready 24x32 pixel hero animation frames and VFX sprites.
Palette is strictly matched to the AI turnaround sheet.
"""
import os
import math
import random
from PIL import Image, ImageDraw

ASSETS = os.path.dirname(os.path.abspath(__file__))
HERO_DIR = os.path.join(ASSETS, 'sprites', 'hero')
FX_DIR = os.path.join(ASSETS, 'sprites', 'fx')
os.makedirs(HERO_DIR, exist_ok=True)
os.makedirs(FX_DIR, exist_ok=True)

PAL = {
    'W': (232, 228, 216), 'w': (188, 184, 170),  # silver-white hair
    'S': (242, 208, 180), 's': (212, 168, 136),  # skin
    'E': (30, 30, 28),                            # eye
    'R': (217, 52, 52),  'r': (158, 32, 32),     # crimson scarf
    'C': (45, 99, 60),   'c': (27, 63, 38),      # dark green cloak
    'T': (107, 112, 72), 't': (74, 79, 50),      # olive tunic
    'P': (154, 147, 120),'p': (114, 107, 84),    # khaki pants
    'B': (107, 74, 56),  'b': (70, 47, 36),      # brown boots
    'K': (16, 22, 18),                            # outline
    'G': (126, 217, 87), 'g': (79, 168, 92),     # bog glow
    'Y': (247, 226, 122),                         # firefly gold
    'I': (155, 165, 170), 'i': (95, 102, 108),   # iron
    'D': (184, 50, 50),  'd': (122, 28, 28),     # blood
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

    def to_image(self, scale=1):
        im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        data = []
        for y in range(self.h):
            for x in range(self.w):
                c = self.buf[y][x]
                data.append((c[0], c[1], c[2], 255) if c else (0, 0, 0, 0))
        im.putdata(data)
        if scale > 1:
            im = im.resize((self.w * scale, self.h * scale), Image.NEAREST)
        return im


def draw_hero(pose='idle', frame=0):
    """Draw a 24x32 hero facing right with pose-specific limb/scarf placement."""
    c = Canvas(24, 32)
    breath = 0 if frame % 2 == 0 else 1
    # pose offsets
    body_dx = 0
    body_dy = 0
    if pose == 'run':
        body_dy = -1 if frame in (1, 3) else 0
        body_dx = 1
    elif pose == 'jump':
        body_dy = -1
    elif pose == 'fall':
        body_dy = 0
    elif pose == 'dash':
        body_dx = 2
        body_dy = 1
    elif pose == 'wall':
        body_dx = -1
    elif pose == 'dead':
        body_dy = 3

    ox, oy = body_dx, body_dy

    # ---- Hair & head (silver spiky) ----
    c.rect(8 + ox, 3 + oy, 8, 8, 'W')
    c.rect(7 + ox, 4 + oy, 10, 6, 'W')
    c.rect(9 + ox, 2 + oy, 2, 1, 'W')
    c.rect(13 + ox, 2 + oy, 3, 1, 'W')
    c.px(6 + ox, 5 + oy, 'W')
    c.px(17 + ox, 5 + oy, 'W')
    c.px(7 + ox, 3 + oy, 'w')
    c.px(16 + ox, 6 + oy, 'w')
    c.rect(8 + ox, 9 + oy, 2, 2, 'w')
    # face
    c.rect(9 + ox, 8 + oy, 7, 6, 'S')
    c.rect(9 + ox, 12 + oy, 6, 2, 's')
    c.px(14 + ox, 10 + oy, 'E')
    c.px(10 + ox, 10 + oy, 'E')
    c.px(15 + ox, 11 + oy, 's')
    # hair fringe over forehead
    c.rect(9 + ox, 7 + oy, 7, 2, 'W')
    c.px(12 + ox, 8 + oy, 'W')
    c.px(15 + ox, 8 + oy, 'w')

    # ---- Scarf (wrapped neck + trailing tail) ----
    c.rect(8 + ox, 13 + oy, 8, 2, 'R')
    c.rect(8 + ox, 14 + oy, 8, 1, 'r')
    tail_len = 7
    tail_y = 14 + oy
    if pose == 'run':
        tail_len = 9
        tail_y = 13 + oy + (frame % 2)
    elif pose in ('jump', 'fall'):
        tail_len = 8
        tail_y = 11 + oy
    elif pose == 'dash':
        tail_len = 11
        tail_y = 14 + oy
    elif pose == 'dead':
        tail_len = 5
        tail_y = 17 + oy
    for i in range(tail_len):
        x = 7 + ox - i
        y = tail_y + (1 if i > 4 else 0)
        c.px(x, y, 'R')
        if i > 2:
            c.px(x, y + 1, 'r')
    c.px(7 + ox - tail_len + 1, tail_y - 1, 'R')

    # ---- Torso: olive tunic + tattered green hooded cloak ----
    c.rect(9 + ox, 15 + oy, 6, 8, 'T')
    c.rect(9 + ox, 20 + oy, 6, 3, 't')
    # cloak on back / shoulders
    c.rect(7 + ox, 14 + oy, 3, 10, 'C')
    c.rect(6 + ox, 17 + oy, 3, 7, 'c')
    c.rect(8 + ox, 14 + oy, 7, 1, 'C')  # hood collar
    cloak_sway = 0
    if pose == 'run':
        cloak_sway = -1 - (frame % 2)
    elif pose in ('jump', 'fall', 'dash'):
        cloak_sway = -2
    for i in range(7):
        y = 22 + oy + (i // 3)
        c.px(6 + ox + cloak_sway - (i // 3), y, 'C' if i % 2 == 0 else 'c')
        c.px(7 + ox + cloak_sway - (i // 3), y + 1, 'c')
    if pose == 'dash':
        c.rect(4 + ox, 18 + oy, 3, 5, 'c')

    # ---- Arms ----
    arm_y = 16 + oy
    if pose == 'run':
        f = frame % 4
        if f in (0, 2):
            c.rect(15 + ox, arm_y, 2, 4, 'S')
            c.rect(7 + ox, arm_y + 1, 2, 4, 'S')
        else:
            c.rect(15 + ox, arm_y - 1, 2, 3, 'S')
            c.rect(7 + ox, arm_y + 2, 2, 4, 'S')
    elif pose in ('jump', 'fall'):
        c.rect(15 + ox, arm_y - 2, 2, 4, 'S')
        c.px(16 + ox, arm_y - 3, 'S')
        c.rect(7 + ox, arm_y + 1, 2, 4, 'S')
    elif pose == 'dash':
        c.rect(15 + ox, arm_y + 1, 4, 2, 'S')
        c.rect(6 + ox, arm_y + 1, 2, 3, 'S')
    elif pose == 'wall':
        c.rect(15 + ox, arm_y - 2, 2, 5, 'S')
        c.rect(7 + ox, arm_y + 2, 2, 4, 'S')
    else:
        c.rect(15 + ox, arm_y + 1, 2, 4, 'S')
        c.rect(7 + ox, arm_y + 1, 2, 4, 'S')
        if breath:
            c.px(15 + ox, arm_y, 'S')

    # ---- Legs & boots ----
    leg_y = 23 + oy
    if pose == 'run':
        f = frame % 4
        # front leg / back leg swing
        swings = [(2, -2), (1, 1), (-2, 2), (-1, -1)]
        l1, l2 = swings[f]
        c.rect(10 + ox + l1, leg_y, 2, 5, 'P')
        c.rect(10 + ox + l1, leg_y + 3, 2, 1, 'p')
        c.rect(9 + ox + l1, leg_y + 5, 4, 2, 'B')
        c.rect(9 + ox + l1, leg_y + 6, 4, 1, 'b')
        c.rect(13 + ox + l2, leg_y, 2, 5, 'P')
        c.rect(13 + ox + l2, leg_y + 3, 2, 1, 'p')
        c.rect(12 + ox + l2, leg_y + 5, 4, 2, 'B')
        c.rect(12 + ox + l2, leg_y + 6, 4, 1, 'b')
    elif pose == 'jump':
        c.rect(10 + ox, leg_y, 2, 4, 'P')
        c.rect(9 + ox, leg_y + 3, 4, 2, 'B')
        c.rect(14 + ox, leg_y - 1, 2, 4, 'P')
        c.rect(14 + ox, leg_y + 2, 4, 2, 'B')
        c.px(17 + ox, leg_y + 3, 'b')
    elif pose == 'fall':
        c.rect(9 + ox, leg_y, 2, 5, 'P')
        c.rect(8 + ox, leg_y + 4, 4, 2, 'B')
        c.rect(14 + ox, leg_y, 2, 5, 'P')
        c.rect(14 + ox, leg_y + 4, 4, 2, 'B')
    elif pose == 'dash':
        c.rect(7 + ox, leg_y + 1, 3, 4, 'P')
        c.rect(6 + ox, leg_y + 4, 4, 2, 'B')
        c.rect(13 + ox, leg_y, 2, 5, 'P')
        c.rect(13 + ox, leg_y + 4, 4, 2, 'B')
    elif pose == 'wall':
        c.rect(12 + ox, leg_y, 2, 5, 'P')
        c.rect(12 + ox, leg_y + 5, 4, 2, 'B')
        c.rect(9 + ox, leg_y + 1, 2, 4, 'P')
        c.rect(8 + ox, leg_y + 4, 4, 2, 'B')
    else:  # idle / dead
        c.rect(10 + ox, leg_y, 2, 5, 'P')
        c.rect(10 + ox, leg_y + 3, 2, 1, 'p')
        c.rect(9 + ox, leg_y + 5, 4, 2, 'B')
        c.rect(9 + ox, leg_y + 6, 4, 1, 'b')
        c.rect(13 + ox, leg_y, 2, 5, 'P')
        c.rect(13 + ox, leg_y + 3, 2, 1, 'p')
        c.rect(12 + ox, leg_y + 5, 4, 2, 'B')
        c.rect(12 + ox, leg_y + 6, 4, 1, 'b')

    return c.to_image()


# ---- Export hero animation frames ----
ANIMS = {
    'idle': 2, 'run': 4, 'jump': 1, 'fall': 1,
    'dash': 1, 'wall': 1, 'dead': 1,
}
hero_frames = {}
for pose, n in ANIMS.items():
    hero_frames[pose] = []
    for f in range(n):
        im = draw_hero(pose, f)
        im.save(os.path.join(HERO_DIR, f'hero_{pose}_{f}.png'))
        hero_frames[pose].append(im)
print('hero frames:', sum(len(v) for v in hero_frames.values()))

# ---- VFX generators ----
def death_burst(frame, total=6):
    c = Canvas(48, 48)
    rng = random.Random(1337)
    p = frame / (total - 1)
    # expanding red/white/blood shards + scarf ribbons
    for i in range(28):
        ang = rng.uniform(0, 2 * math.pi)
        spd = rng.uniform(6, 22)
        dist = spd * (p ** 0.7)
        x = 24 + math.cos(ang) * dist
        y = 22 + math.sin(ang) * dist + p * p * 14
        col = rng.choice(['D', 'R', 'W', 'd', 'r', 'W'])
        sz = 2 if i < 10 else 1
        c.rect(x, y, sz, sz, col)
    # central star-shaped flash that fades
    if frame < 2:
        rad = 9 - frame * 4
        c.row(22, 24 - rad, 24 + rad, 'W')
        c.rect(24, 22 - rad, 1, rad * 2, 'W')
        for k in range(1, rad):
            c.px(24 - k, 22 - k, 'W'); c.px(24 + k, 22 - k, 'W')
            c.px(24 - k, 22 + k, 'W'); c.px(24 + k, 22 + k, 'W')
    # two fluttering scarf strips
    for k in range(2):
        for s in range(6):
            x = 24 + (s - 3) * (1 + p * 2) * (1 if k else -1)
            y = 20 + s * p * 3 + (s % 2)
            c.px(x, y, 'R' if s % 2 else 'r')
    return c.to_image()


def dust_puff(frame, total=4, jump=False):
    c = Canvas(32, 20)
    p = frame / (total - 1)
    rng = random.Random(42 if not jump else 77)
    for i in range(10):
        ang = rng.uniform(math.pi * 1.05, math.pi * 1.95) if jump else rng.uniform(math.pi * 1.0, math.pi * 2.0)
        spd = rng.uniform(4, 11)
        x = 16 + math.cos(ang) * spd * (0.4 + p)
        y = (16 if jump else 6) + math.sin(ang) * spd * (0.3 + p) * 0.5
        col = 'W' if i % 3 == 0 else ('w' if i % 2 == 0 else 'P')
        c.rect(x, y, 2, 2, col)
    return c.to_image()


def dash_afterimage():
    c = Canvas(24, 32)
    for y in range(c.h):
        for x in range(c.w):
            v = hero_frames['dash'][0].getpixel((x, y))
            if v[3] > 0:
                # tinted cyan-white ghost
                c.px(x, y, (150, 220, 190, 120))
    im = Image.new('RGBA', (c.w, c.h), (0, 0, 0, 0))
    data = []
    for y in range(c.h):
        for x in range(c.w):
            col = c.buf[y][x]
            data.append(col if col else (0, 0, 0, 0))
    im.putdata(data)
    return im


def firefly(frame):
    c = Canvas(8, 8)
    p = frame / 3
    bright = math.sin(p * math.pi)
    if bright > 0.25:
        c.px(4, 4, 'Y')
    if bright > 0.65:
        c.px(3, 4, 'Y'); c.px(5, 4, 'Y'); c.px(4, 3, 'Y'); c.px(4, 5, 'Y')
    return c.to_image()


def checkpoint_spark(frame):
    c = Canvas(20, 20)
    p = frame / 3
    rng = random.Random(9)
    for i in range(8):
        ang = i * math.pi / 4 + p
        r = 3 + p * 7
        x = 10 + math.cos(ang) * r
        y = 10 + math.sin(ang) * r - p * 3
        c.px(x, y, 'Y' if i % 2 else 'G')
    c.px(10, 10, 'W')
    return c.to_image()


def hit_flash():
    c = Canvas(48, 48)
    c.rect(0, 0, 48, 48, (255, 255, 255, 90))
    return c.to_image()


def screen_crack():
    c = Canvas(160, 90)
    rng = random.Random(2020)
    cx, cy = 80, 45
    for i in range(9):
        ang = i * (2 * math.pi / 9) + rng.uniform(-0.2, 0.2)
        length = rng.uniform(30, 85)
        steps = int(length / 3)
        x, y = cx, cy
        for s in range(steps):
            x += math.cos(ang) * 3 + rng.uniform(-1.5, 1.5)
            y += math.sin(ang) * 3 + rng.uniform(-1.5, 1.5)
            c.px(x, y, 'D' if s % 3 else 'd')
            if s % 4 == 0:
                c.px(x + 1, y, 'd')
    return c.to_image()


# Export VFX
for f in range(6):
    death_burst(f).save(os.path.join(FX_DIR, f'fx_death_{f}.png'))
for f in range(4):
    dust_puff(f, 4, False).save(os.path.join(FX_DIR, f'fx_land_dust_{f}.png'))
for f in range(4):
    dust_puff(f, 4, True).save(os.path.join(FX_DIR, f'fx_jump_puff_{f}.png'))
for f in range(4):
    firefly(f).save(os.path.join(FX_DIR, f'fx_firefly_{f}.png'))
for f in range(4):
    checkpoint_spark(f).save(os.path.join(FX_DIR, f'fx_checkpoint_{f}.png'))
dash_afterimage().save(os.path.join(FX_DIR, 'fx_dash_afterimage.png'))
hit_flash().save(os.path.join(FX_DIR, 'fx_hit_flash.png'))
screen_crack().save(os.path.join(FX_DIR, 'fx_screen_crack.png'))
print('VFX frames exported')

# ---- Contact sheet preview ----
S = 4
sheet = Image.new('RGBA', (1100, 620), (22, 34, 26, 255))
d = ImageDraw.Draw(sheet)
d.text((20, 12), 'HERO ANIMATION FRAMES (4x)', fill=(232, 228, 216))
x = 20
for pose, frames in hero_frames.items():
    for i, im in enumerate(frames):
        sheet.alpha_composite(im.resize((im.width * S, im.height * S), Image.NEAREST), (x, 40))
        x += 24 * S + 6
    x += 14
d.text((20, 190), 'VFX: DEATH BURST / LAND DUST / JUMP PUFF / FIREFLY / CHECKPOINT', fill=(232, 228, 216))
x = 20
for i in range(6):
    im = Image.open(os.path.join(FX_DIR, f'fx_death_{i}.png'))
    sheet.alpha_composite(im.resize((im.width * 2, im.height * 2), Image.NEAREST), (x, 220))
    x += 100
x = 20
for name in ['fx_land_dust_0', 'fx_land_dust_2', 'fx_jump_puff_1', 'fx_firefly_1', 'fx_checkpoint_2', 'fx_dash_afterimage', 'fx_screen_crack']:
    im = Image.open(os.path.join(FX_DIR, name + '.png'))
    sc = 1 if 'crack' in name else 2
    sheet.alpha_composite(im.resize((im.width * sc, im.height * sc), Image.NEAREST), (x, 340))
    x += max(60, im.width * sc + 10)
sheet.convert('RGB').save(os.path.join(ASSETS, 'sprites_contact_sheet.png'))
print('contact sheet saved')
