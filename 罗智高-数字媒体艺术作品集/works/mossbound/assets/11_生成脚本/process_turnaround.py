"""Crop and normalize the AI-generated character turnaround into 3 clean transparent sprites."""
import glob
import os
import numpy as np
from PIL import Image

ASSETS = os.path.dirname(os.path.abspath(__file__))
src = glob.glob(os.path.join(ASSETS, '16_bit_retro*.png'))[0]
im = Image.open(src).convert('RGB')
a = np.array(im).astype(np.float32)
H, W, _ = a.shape

# Background is a noisy dark olive ~ (51, 61, 34)
BG = np.array([51, 61, 34], dtype=np.float32)
dist = np.sqrt(((a - BG) ** 2).sum(axis=2))
bg_mask = dist < 16

# Exclude watermark bottom-right from any bbox computation
wm = np.zeros((H, W), dtype=bool)
wm[int(H * 0.90):, int(W * 0.86):] = True

fg = (~bg_mask) & (~wm)

segments = [('front', 0, W // 3), ('side', W // 3, 2 * W // 3), ('back', 2 * W // 3, W)]
results = {}
for name, x0, x1 in segments:
    sub = fg[:, x0:x1]
    ys, xs = np.where(sub)
    # drop the ground shadow (bright saturated green at the very bottom)
    ymax = int(ys.max())
    band = a[max(0, ymax - 26):ymax + 1, x0:x1]
    green_shadow = (band[:, :, 1] > band[:, :, 0] + 45) & (band[:, :, 1] > band[:, :, 2] + 45)
    # rows belonging to shadow
    for r in range(band.shape[0]):
        if green_shadow[r].mean() > 0.35:
            ys_local_global = max(0, ymax - 26) + r
            fg[ys_local_global, x0:x1] = False
    ys, xs = np.where(fg[:, x0:x1])
    pad = 14
    yy0, yy1 = max(0, int(ys.min()) - pad), min(H, int(ys.max()) + pad + 1)
    xx0, xx1 = max(0, int(xs.min()) + x0 - pad), min(W, int(xs.max()) + x0 + pad + 1)
    crop = a[yy0:yy1, xx0:xx1].copy()
    crop_dist = np.sqrt(((crop - BG) ** 2).sum(axis=2))
    # alpha: solid for foreground, transparent for background; preserve hard pixel edges
    alpha = np.where(crop_dist < 16, 0, 255).astype(np.uint8)
    # remove ground shadow pixels inside crop (bright saturated green near the feet)
    g = (crop[:, :, 1] > crop[:, :, 0] + 40) & (crop[:, :, 1] > crop[:, :, 2] + 40) & (crop[:, :, 1] > 55)
    low = np.arange(crop.shape[0])[:, None] > crop.shape[0] - 46
    alpha[(g & low)] = 0
    rgba = np.dstack([crop.clip(0, 255).astype(np.uint8), alpha])
    out = Image.fromarray(rgba, 'RGBA')
    # snap to a consistent pixel grid (block size ~ 10 px in source)
    path = os.path.join(ASSETS, f'hero_{name}.png')
    out.save(path)
    results[name] = (out.size, path)
    print(name, out.size, path)

# Also export a labeled turnaround presentation sheet on a clean dark panel
panel_w, panel_h = 1500, 760
panel = Image.new('RGB', (panel_w, panel_h), (22, 34, 26))
from PIL import ImageDraw, ImageFont
for i, name in enumerate(['front', 'side', 'back']):
    spr = Image.open(results[name][1]).convert('RGBA')
    scale = min(1.0, 560 / spr.width, 560 / spr.height)
    spr = spr.resize((int(spr.width * scale), int(spr.height * scale)), Image.NEAREST)
    x = 60 + i * 490 + (440 - spr.width) // 2
    y = 100 + (560 - spr.height) // 2
    panel.paste(spr, (x, y), spr)
    d = ImageDraw.Draw(panel)
    label = {'front': 'FRONT / 正面', 'side': 'SIDE / 侧面', 'back': 'BACK / 背面'}[name]
    d.text((60 + i * 490 + 100, 690), label, fill=(200, 218, 178))
d = ImageDraw.Draw(panel)
d.text((60, 35), 'HERO TURNAROUND  -  THE MOSSBOUND TRIAL', fill=(232, 228, 216))
panel.save(os.path.join(ASSETS, 'hero_turnaround_sheet.png'))
print('saved turnaround sheet')
