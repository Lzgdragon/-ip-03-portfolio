"""Extra 8-bit SFX: stomp kill, spike deploy, stage clear, boss/enemy hit."""
import os
import wave
import numpy as np

ASSETS = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ASSETS, 'audio')
SR = 22050


def env(n, attack=0.003, decay=0.1, release=0.02):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-5), 0, 1)
    d = np.exp(-t / max(decay, 1e-5))
    r = np.clip((t[-1] - t) / max(release, 1e-5), 0, 1) if n > 0 else 1
    return a * d * r


def tone(freq, dur, wave_type='square', duty=0.5):
    n = int(SR * dur); t = np.arange(n) / SR
    ph = np.cumsum(np.full(n, freq)) / SR
    if wave_type == 'square':
        return np.where((ph % 1.0) < duty, 1.0, -1.0)
    if wave_type == 'triangle':
        return 4 * np.abs((ph % 1.0) - 0.5) - 1.0
    return 2 * (ph % 1.0) - 1.0


def sweep(f0, f1, dur, wave_type='square', duty=0.5):
    n = int(SR * dur); t = np.arange(n) / SR
    ph = np.cumsum(f0 + (f1 - f0) * (t / dur)) / SR
    if wave_type == 'square':
        return np.where((ph % 1.0) < duty, 1.0, -1.0)
    return 4 * np.abs((ph % 1.0) - 0.5) - 1.0


def noise(dur, seed=0):
    return np.random.default_rng(seed).uniform(-1, 1, int(SR * dur))


def mix(*parts):
    L = max(len(p) for p in parts)
    out = np.zeros(L)
    for p in parts:
        out[:len(p)] += p
    return out


def save_wav(name, sig, gain=0.38):
    sig = np.tanh(sig * gain)
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(os.path.join(AUDIO_DIR, name), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print('wav:', name, f'{len(sig)/SR:.2f}s')


def sfx_stomp():
    """Crunchy stomp + upward pop."""
    d = 0.16
    n = noise(0.05, 21) * env(int(SR * 0.05), 0.001, 0.018)
    low = sweep(180, 70, 0.08, 'triangle') * env(int(SR * 0.08), 0.001, 0.03)
    pop = sweep(420, 900, 0.10, 'square', 0.25) * env(int(SR * 0.10), 0.002, 0.04)
    return mix(np.pad(n, (0, int(SR * d) - len(n))) * 0.7,
               np.pad(low, (0, int(SR * d) - len(low))),
               np.pad(pop, (int(SR * 0.03), 0)) * 0.6)


def sfx_spike_up():
    """Metallic clank of retractable ground spikes deploying."""
    d = 0.15
    a = noise(0.04, 31) * env(int(SR * 0.04), 0.001, 0.014) * 0.6
    b = tone(1320, d, 'square', 0.25) * env(int(SR * d), 0.001, 0.035)
    c = sweep(900, 1500, 0.07, 'square', 0.5) * env(int(SR * 0.07), 0.001, 0.025)
    return mix(np.pad(a, (0, int(SR * d) - len(a))), b * 0.45, np.pad(c, (0, int(SR * d) - len(c))) * 0.4)


def sfx_stage_clear():
    """Brighter ascending fanfare for clearing a stage."""
    notes = [587.33, 739.99, 880.0, 1174.66, 1479.98]
    parts = []
    for i, f in enumerate(notes):
        d = 0.30 if i == 4 else 0.14
        s = tone(f, d, 'square', 0.25) * env(int(SR * d), 0.002, 0.07 if i < 4 else 0.2)
        parts.append(np.pad(s, (int(SR * i * 0.09), 0)))
    return mix(*parts) * 0.5


def sfx_enemy_hurt():
    """Short hostile chirp."""
    d = 0.12
    return sweep(640, 240, d, 'saw') * env(int(SR * d), 0.001, 0.05)


save_wav('sfx_stomp.wav', sfx_stomp())
save_wav('sfx_spike_up.wav', sfx_spike_up())
save_wav('sfx_stage_clear.wav', sfx_stage_clear())
save_wav('sfx_enemy_hurt.wav', sfx_enemy_hurt())
