"""
Deterministically generate 20 playable levels with reachability validation.
Outputs assets/levels.js containing `const LEVELS = [...]`.
"""
import os
import json
import random

ASSETS = os.path.dirname(os.path.abspath(__file__))

NAMES = [
    '苔径初醒', '残碑低语', '荆棘回廊', '枯骨哨岗', '血月断桥',
    '毒孢苗圃', '伸缩铁牙', '垂刺墓道', '腐叶深井', '幽根圣殿',
    '碎石悬梯', '疫菌长廊', '断柱迷阵', '铁棘夹道', '暮色祭坛',
    '苔痕绝壁', '枯影回旋', '尖牙之庭', '腐心深处', '苔缚终焉',
]

# Physics envelope (from index.html)
# single jump reach ~82px horizontally, ~63px up; double jump ~150px / ~110px
MAX_GAP = 92
MAX_RISE = 56


def clamp(v, a, b):
    return max(a, min(b, v))


def build_level(idx):
    rnd = random.Random(9001 + idx * 131)
    diff = idx / 19.0
    name = NAMES[idx]

    n_plat = 11 + int(diff * 6)          # 11..16 platforms
    plats = []
    spikes = []      # persistent ground spikes: [x, y, w]
    pops = []        # retractable spikes: [x, y, w, period, phase, duty]
    ceils = []       # ceiling spikes: [x, y, w]
    enemies = []     # [x, y, type, minX, maxX, speed]
    cps = []         # [x, y, label]

    # Platform 0: safe spawn
    x0, y0, w0 = 0, 222, 210
    plats.append([x0, y0, w0, 48])

    prev_x, prev_y, prev_w = x0, y0, w0
    for i in range(1, n_plat):
        gap_max = 58 + diff * 34           # 58..92
        gap = int(rnd.uniform(34, gap_max))
        w = int(rnd.uniform(120 - diff * 42, 155 - diff * 40))
        w = max(72, w)
        rise_max = 26 + diff * 30          # 26..56
        dy = rnd.uniform(-rise_max, 34 + diff * 10)
        ny = int(clamp(prev_y + dy, 104, 224))
        # guarantee reachability: if rising, cap rise
        if ny < prev_y - MAX_RISE:
            ny = prev_y - MAX_RISE
        nx = prev_x + prev_w + gap
        nh = 270 - ny
        plats.append([nx, ny, w, nh])

        plat = [nx, ny, w, nh]
        safe_left = nx + 44   # landing zone kept clear of hazards

        # --- Persistent ground spikes (all levels) ---
        ch_spike = 0.42 + diff * 0.35
        if i < n_plat - 1 and rnd.random() < ch_spike and w >= 90:
            sw = int(rnd.uniform(16, min(34, (w - 52) * 0.45)))
            if sw >= 12:
                sx = int(rnd.uniform(safe_left, nx + w - sw - 10))
                spikes.append([sx, ny, sw])

        # --- Retractable spikes (from level 4) ---
        if idx >= 3 and i < n_plat - 1 and rnd.random() < 0.18 + diff * 0.3 and w >= 100:
            # avoid overlap with persistent spikes
            sw = 24
            ok = True
            for s in spikes:
                if abs(s[0] - nx) < w and not (s[0] > nx + w or s[0] + s[2] < nx):
                    ok = False
            if ok:
                sx = int(rnd.uniform(safe_left, nx + w - sw - 8))
                period = int(rnd.uniform(84, 132) - diff * 20)
                period = max(58, period)
                phase = int(rnd.uniform(0, period))
                pops.append([sx, ny, sw, period, phase, 0.42])

        # --- Ceiling spikes (from level 8): high enough to punish only high/double jumps ---
        if idx >= 7 and rnd.random() < 0.18 + diff * 0.22:
            cw = int(rnd.uniform(20, 28))
            cx = int(nx + gap / 2 - cw / 2 + w * 0.15)
            cy = int(clamp(min(prev_y, ny) - rnd.uniform(96, 106), 40, 140))
            ceils.append([cx, cy, cw])

        # --- Enemies DISABLED: user wants spikes only (keep rnd sequence unchanged) ---
        ch_enemy = 0.40 + diff * 0.35
        if i < n_plat - 1 and w >= 92 and rnd.random() < ch_enemy:
            pool = ['slime']
            if idx >= 2:
                pool.append('skeleton')
            if idx >= 5:
                pool.append('spore')
            etype = rnd.choice(pool)
            ew = 18 if etype != 'spore' else 20
            eh = 22 if etype == 'skeleton' else (20 if etype == 'spore' else 16)
            # keep landing zone (left ~50px) clear, especially for non-stompable spore
            minX = nx + (58 if etype == 'spore' else 44)
            maxX = nx + w - ew - 8
            if maxX - minX >= 12:
                ex = int(rnd.uniform(minX, maxX))
                spd = {'slime': 0.45, 'skeleton': 0.85, 'spore': 0.32}[etype] + diff * 0.25
                # enemies.append([ex, ny - eh, etype, minX, maxX, round(spd, 2)])  # disabled: spikes only

        # --- Checkpoints: middle & 3/4 platform ---
        if i == n_plat // 2 or (idx >= 8 and i == int(n_plat * 0.78)):
            cps.append([nx + 18, ny, '烛台'])

        prev_x, prev_y, prev_w = nx, ny, w

    # Final platform: safe goal
    gx = prev_x + prev_w + int(rnd.uniform(44, 66))
    gy = int(clamp(prev_y + rnd.uniform(-10, 10), 140, 220))
    gw = 170
    plats.append([gx, gy, gw, 270 - gy])
    goal = [gx + 130, gy]

    # strip any hazards accidentally on final platform (none by construction)
    return {
        'name': name,
        'len': gx + gw + 20,
        'plat': plats,
        'spikes': spikes,
        'pop': pops,
        'ceil': ceils,
        'enemies': enemies,
        'cps': cps,
        'goal': goal,
        'spawn': [40, 192],
    }


def validate(lv, idx):
    """Check reachability and hazard safety."""
    plats = lv['plat']
    errs = []
    for i in range(len(plats) - 1):
        a, b = plats[i], plats[i + 1]
        gap = b[0] - (a[0] + a[2])
        rise = a[1] - b[1]  # positive if b is higher
        if gap < 0:
            errs.append(f'overlap {i}')
        if gap > MAX_GAP:
            errs.append(f'gap {i}={gap}>{MAX_GAP}')
        if rise > MAX_RISE:
            errs.append(f'rise {i}={rise}>{MAX_RISE}')
    # spawn & goal platform free of hazards
    for s in lv['spikes'] + lv['pop']:
        if s[0] < 190:
            errs.append('hazard near spawn')
        if s[0] + s[2] > lv['goal'][0] - 25:
            errs.append('hazard near goal')
    return errs


levels = []
for i in range(20):
    lv = build_level(i)
    errs = validate(lv, i)
    if errs:
        print(f'LEVEL {i+1:02d} ERRORS:', errs)
    levels.append(lv)
    print(f'L{i+1:02d} {lv["name"]:6s} len={lv["len"]:4d} plat={len(lv["plat"]):2d} '
          f'spike={len(lv["spikes"]):2d} pop={len(lv["pop"]):2d} '
          f'ceil={len(lv["ceil"]):2d} enemy={len(lv["enemies"]):2d} cp={len(lv["cps"])}')

js = '// Auto-generated by gen_levels.py — 20 deterministic, reachability-validated levels\n'
js += 'const LEVELS = ' + json.dumps(levels, ensure_ascii=False, separators=(',', ':')) + ';\n'
with open(os.path.join(ASSETS, 'levels.js'), 'w', encoding='utf-8') as f:
    f.write(js)
print('\nwrote assets/levels.js', len(js), 'bytes')
