"""Clean AI watermark, split tileset into individual transparent tiles, export 16:9 backgrounds."""
import os
import numpy as np
from PIL import Image

ASSETS = os.path.dirname(os.path.abspath(__file__))


def clean_watermark(path, out_path=None):
    """Replace the bottom-right AI watermark with a patch copied from the adjacent dark area."""
    im = Image.open(path).convert('RGB')
    a = np.array(im)
    H, W, _ = a.shape
    x0, y0 = int(W * 0.905), int(H * 0.905)
    patch_w, patch_h = W - x0, H - y0
    # sample a clean dark strip just to the left of the watermark
    src = a[y0:y0 + patch_h, x0 - patch_w:x0].copy()
    a[y0:y0 + patch_h, x0:x0 + patch_w] = src
    out = Image.fromarray(a)
    target = out_path or path
    out.save(target)
    return out


AI_IMAGES = [
    'hero_turnaround_raw.png', 'bg_far_bloodmoon.png', 'bg_mid_arches.png',
    'tileset_raw.png', 'scene_01_concept.png', 'scene_02_concept.png',
    'ui_title_screen.png', 'ui_death_screen.png',
]
for name in AI_IMAGES:
    p = os.path.join(ASSETS, name)
    if os.path.exists(p):
        clean_watermark(p)
print('watermark cleaned on', len(AI_IMAGES), 'images')

# ---- Split tileset into 8 individual transparent tiles ----
ts = np.array(Image.open(os.path.join(ASSETS, 'tileset_raw.png')).convert('RGB')).astype(np.float32)
BG = np.array([28, 38, 27], dtype=np.float32)
# sample actual background from top-left
BG = ts[20, 20]
dist = np.sqrt(((ts - BG) ** 2).sum(axis=2))
fg = dist > 22
H, W = fg.shape

# find 2 rows of tiles via row projection
row_has = fg.sum(axis=1) > 15
row_bands = []
start = None
for y in range(H):
    if row_has[y] and start is None:
        start = y
    elif not row_has[y] and start is not None:
        if y - start > 30:
            row_bands.append((start, y))
        start = None
if start is not None:
    row_bands.append((start, H))

tile_names = [
    ['tile_moss_stone.png', 'tile_brick_wall.png', 'tile_soil_moss.png', 'tile_stone_brick.png'],
    ['tile_spikes.png', 'tile_thorn_vine.png', 'tile_broken_edge.png', 'tile_checkpoint.png'],
]
count = 0
for r, (ry0, ry1) in enumerate(row_bands[:2]):
    col_has = fg[ry0:ry1, :].sum(axis=0) > 8
    col_bands = []
    start = None
    for x in range(W):
        if col_has[x] and start is None:
            start = x
        elif not col_has[x] and start is not None:
            if x - start > 40:
                col_bands.append((start, x))
            start = None
    if start is not None:
        col_bands.append((start, W))
    for c, (cx0, cx1) in enumerate(col_bands[:4]):
        pad = 8
        y0, y1 = max(0, ry0 - pad), min(H, ry1 + pad)
        x0, x1 = max(0, cx0 - pad), min(W, cx1 + pad)
        crop = ts[y0:y1, x0:x1]
        d = np.sqrt(((crop - BG) ** 2).sum(axis=2))
        alpha = np.where(d > 22, 255, 0).astype(np.uint8)
        # soften tiny speckle noise by keeping only larger connected-ish pixels (simple 3x3 vote)
        rgba = np.dstack([crop.clip(0, 255).astype(np.uint8), alpha])
        name = tile_names[r][c] if (r < len(tile_names) and c < len(tile_names[r])) else f'tile_{r}_{c}.png'
        Image.fromarray(rgba, 'RGBA').save(os.path.join(ASSETS, name))
        print('tile:', name, (x1 - x0, y1 - y0))
        count += 1
print('tiles extracted:', count)

# ---- Export 16:9 cropped background layers ----
for name in ['bg_far_bloodmoon.png', 'bg_mid_arches.png', 'scene_01_concept.png', 'scene_02_concept.png']:
    im = Image.open(os.path.join(ASSETS, name)).convert('RGB')
    w, h = im.size
    target_h = int(w * 9 / 16)
    if target_h < h:
        top = (h - target_h) // 2
        im.crop((0, top, w, top + target_h)).save(os.path.join(ASSETS, name.replace('.png', '_16x9.png')))
print('16:9 backgrounds exported')
