"""Synthesize authentic 8-bit chiptune SFX and a looping BGM using pure numpy."""
import os
import math
import wave
import numpy as np

ASSETS = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ASSETS, 'audio')
os.makedirs(AUDIO_DIR, exist_ok=True)
SR = 22050


def env(n, attack=0.005, decay=0.12, sustain=0.0, release=0.02):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-5), 0, 1)
    d = np.exp(-t / max(decay, 1e-5))
    r = np.clip((t[-1] - t) / max(release, 1e-5), 0, 1) if n > 0 else 1
    return a * d * r


def tone(freq, dur, wave_type='square', duty=0.5, vibrato=0.0, phase=0.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = freq * (1 + vibrato * np.sin(2 * np.pi * 6 * t))
    ph = np.cumsum(f) / SR + phase
    if wave_type == 'square':
        sig = np.where((ph % 1.0) < duty, 1.0, -1.0)
    elif wave_type == 'triangle':
        sig = 4 * np.abs((ph % 1.0) - 0.5) - 1.0
    elif wave_type == 'saw':
        sig = 2 * (ph % 1.0) - 1.0
    else:
        sig = np.sin(2 * np.pi * ph)
    return sig


def sweep(f0, f1, dur, wave_type='square', duty=0.5):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / dur)
    ph = np.cumsum(f) / SR
    if wave_type == 'square':
        return np.where((ph % 1.0) < duty, 1.0, -1.0)
    elif wave_type == 'triangle':
        return 4 * np.abs((ph % 1.0) - 0.5) - 1.0
    return 2 * (ph % 1.0) - 1.0


def noise(dur, seed=0):
    n = int(SR * dur)
    rng = np.random.default_rng(seed)
    return rng.uniform(-1, 1, n)


def mix(*parts):
    L = max(len(p) for p in parts)
    out = np.zeros(L)
    for p in parts:
        out[:len(p)] += p
    return out


def save_wav(name, sig, gain=0.35):
    sig = np.tanh(sig * gain)
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(os.path.join(AUDIO_DIR, name), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print('wav:', name, f'{len(sig)/SR:.2f}s')


# ---- SFX ----
def sfx_jump():
    d = 0.16
    return sweep(220, 560, d, 'square', 0.5) * env(int(SR*d), 0.002, 0.075, release=0.02)

def sfx_double_jump():
    d = 0.18
    a = sweep(340, 820, d, 'square', 0.25) * env(int(SR*d), 0.002, 0.08)
    b = tone(880, 0.08, 'square', 0.5) * env(int(SR*0.08), 0.001, 0.035)
    return mix(a, b * 0.4)

def sfx_dash():
    d = 0.20
    a = sweep(680, 160, d, 'saw') * env(int(SR*d), 0.002, 0.07)
    b = noise(d, 7) * env(int(SR*d), 0.002, 0.05) * 0.45
    return mix(a, b)

def sfx_land():
    d = 0.09
    a = noise(d, 11) * env(int(SR*d), 0.001, 0.028) * 0.5
    b = tone(110, d, 'triangle') * env(int(SR*d), 0.001, 0.03)
    return mix(a, b)

def sfx_death():
    d = 0.72
    t = np.arange(int(SR*d)) / SR
    # downward chaotic sweep + noise burst + bitcrush flutter
    ph = np.cumsum(520 * np.exp(-t * 3.2) + 55) / SR
    sq = np.where((ph % 1.0) < (0.5 + 0.25 * np.sin(2*np.pi*23*t)), 1.0, -1.0)
    n = noise(d, 99) * np.exp(-t * 4.5)
    hit = noise(0.09, 3) * env(int(SR*0.09), 0.001, 0.03)
    out = mix(sq * env(int(SR*d), 0.001, 0.34, release=0.08) * 0.7,
              n * 0.55,
              np.pad(hit, (0, int(SR*d) - len(hit))) * 0.6)
    return out

def sfx_spike():
    d = 0.22
    a = noise(0.06, 5) * env(int(SR*0.06), 0.001, 0.02) * 0.6
    b = tone(1480, d, 'square', 0.25) * env(int(SR*d), 0.001, 0.06)
    c = tone(980, d, 'triangle') * env(int(SR*d), 0.001, 0.08) * 0.5
    return mix(np.pad(a, (0, int(SR*d)-len(a))), b * 0.5, c)

def sfx_checkpoint():
    notes = [523.25, 659.25, 783.99, 1046.50]
    parts = []
    for i, f in enumerate(notes):
        d = 0.22
        s = tone(f, d, 'square', 0.25) * env(int(SR*d), 0.002, 0.09)
        parts.append(np.pad(s, (int(SR*i*0.085), 0)))
    return mix(*parts) * 0.55

def sfx_win():
    notes = [523.25, 659.25, 783.99, 1046.50, 1318.51]
    parts = []
    for i, f in enumerate(notes):
        d = 0.34 if i == 4 else 0.16
        s = tone(f, d, 'square', 0.5) * env(int(SR*d), 0.002, 0.09 if i < 4 else 0.22)
        parts.append(np.pad(s, (int(SR*i*0.11), 0)))
    return mix(*parts) * 0.5

def sfx_menu_move():
    d = 0.05
    return tone(660, d, 'square', 0.5) * env(int(SR*d), 0.001, 0.02)

def sfx_menu_select():
    d = 0.12
    a = tone(660, 0.05, 'square', 0.5) * env(int(SR*0.05), 0.001, 0.02)
    b = np.pad(tone(990, 0.07, 'square', 0.5) * env(int(SR*0.07), 0.001, 0.03), (int(SR*0.045), 0))
    return mix(a, b)

SFX = {
    'sfx_jump.wav': sfx_jump,
    'sfx_double_jump.wav': sfx_double_jump,
    'sfx_dash.wav': sfx_dash,
    'sfx_land.wav': sfx_land,
    'sfx_death.wav': sfx_death,
    'sfx_spike.wav': sfx_spike,
    'sfx_checkpoint.wav': sfx_checkpoint,
    'sfx_win.wav': sfx_win,
    'sfx_menu_move.wav': sfx_menu_move,
    'sfx_menu_select.wav': sfx_menu_select,
}
for name, fn in SFX.items():
    save_wav(name, fn(), gain=0.38)

# ---- Looping BGM: "Mossbound Trial" (D harmonic minor, 8 bars, 128 BPM) ----
BPM = 128
STEP = 60 / BPM / 2  # eighth-note step
N_STEPS = 64         # 8 bars x 8 eighths
TOTAL = N_STEPS * STEP

# Note frequency helper
def nf(semi):
    return 440.0 * (2 ** ((semi - 69) / 12))

# D harmonic minor scale MIDI notes
# D4=62, E4=64, F4=65, G4=67, A4=69, Bb4=70, C#5=73, D5=74
melody = [
    74, None, 77, 76, 74, None, 73, 74,   # bar 1
    70, None, 69, 70, 74, None, 73, None, # bar 2
    77, None, 81, 77, 76, None, 74, 73,   # bar 3
    74, None, 70, 69, 67, None, 69, None, # bar 4
    74, None, 77, 79, 81, None, 79, 77,   # bar 5
    76, None, 73, 76, 74, None, 73, 70,   # bar 6
    69, None, 73, 74, 77, None, 76, 73,   # bar 7
    74, None, 70, 69, 74, None, None, None # bar 8
]
bass = [
    38, 38, 45, 38, 38, 38, 45, 38,
    46, 46, 45, 46, 38, 38, 45, 38,
    43, 43, 50, 43, 45, 45, 50, 45,
    38, 38, 45, 38, 33, 33, 40, 33,
    38, 38, 45, 38, 46, 46, 45, 46,
    49, 49, 45, 49, 45, 45, 40, 45,
    50, 50, 45, 50, 46, 46, 45, 46,
    38, 38, 45, 38, 38, None, 45, None,
]
bgm = np.zeros(int(SR * TOTAL))
for i, m in enumerate(melody):
    if m is None:
        continue
    start = int(i * STEP * SR)
    d = STEP * 1.6
    s = tone(nf(m), d, 'square', 0.25, vibrato=0.004) * env(int(SR*d), 0.004, 0.13, release=0.02)
    end = min(len(bgm), start + len(s))
    bgm[start:end] += s[:end-start] * 0.22
for i, b in enumerate(bass):
    if b is None:
        continue
    start = int(i * STEP * SR)
    d = STEP * 1.1
    s = tone(nf(b), d, 'triangle') * env(int(SR*d), 0.003, 0.14, release=0.02)
    end = min(len(bgm), start + len(s))
    bgm[start:end] += s[:end-start] * 0.30
# percussive noise hats + kick
rng = np.random.default_rng(2026)
for i in range(N_STEPS):
    start = int(i * STEP * SR)
    if i % 2 == 1:
        d = 0.035
        h = noise(d, i) * env(int(SR*d), 0.001, 0.012) * 0.08
        end = min(len(bgm), start + len(h))
        bgm[start:end] += h[:end-start]
    if i % 4 == 0:
        d = 0.09
        k = tone(90, d, 'triangle') * env(int(SR*d), 0.001, 0.035) * 0.25
        end = min(len(bgm), start + len(k))
        bgm[start:end] += k[:end-start]
# slight fade at loop boundary to avoid click
fade = int(SR * 0.015)
bgm[:fade] *= np.linspace(0, 1, fade)
bgm[-fade:] *= np.linspace(1, 0, fade)
save_wav('bgm_mossbound_trial.wav', bgm, gain=0.55)
print('all audio done')
