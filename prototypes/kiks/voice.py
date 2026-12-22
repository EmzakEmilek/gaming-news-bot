"""Bzikov hlas: bzučivá hatlanina poskladaná z čistej syntézy (žiadne nahrávky, žiadne TTS).
Každé písmeno je krátka slabika, melódia ide podľa viet, takže znie ako reč, ale nie je to žiadny jazyk."""
import numpy as np, unicodedata, wave
from scipy.signal import lfilter, butter, sosfilt
SR = 44100
V = {'a': (850, 1450), 'e': (560, 2100), 'i': (360, 2700), 'y': (360, 2500), 'o': (560, 1050), 'u': (400, 850)}
VOICED, NASAL = set('lrvzjgbd'), set('mn')
NOISE = {'s': 7000, 'z': 6500, 'c': 6200, 'f': 5200, 'h': 2600, 'x': 5000, 'š': 4200, 'č': 4200, 'ž': 4000}
def reso(x, f, bw):
    r = np.exp(-np.pi * bw / SR); a = [1, -2 * r * np.cos(2 * np.pi * f / SR), r * r]; return lfilter([1 - r], a, x)
def buzz(f0, n, rough=.35):
    ph = 2 * np.pi * np.cumsum(f0) / SR; s = sum(np.sin(k * ph) / k ** .9 for k in range(1, 15))
    am = 1 - rough * .5 * (1 + np.sin(2 * np.pi * 63 * np.arange(n) / SR)); return s * am      # 63 Hz chvenie = bzučanie krídel
def say(text, pitch=300, speed=1.0, energy=1.0, seed=0):
    rng = np.random.default_rng(seed + len(text)); base = text.lower(); out, vis, words, t = [], [], [], 0.0
    letters = [c for c in base if c.isalpha()]; total = max(1, len(letters)); k = 0
    for w in base.split():
        words.append(t); wp = pitch * rng.choice([.89, 1, 1.12, 1.26]); 
        for c in w:
            if c in '.,!?…:': d = int(SR * (.13 if c in '.!?…' else .07)); out.append(np.zeros(d)); vis.append((t, 0)); t += d / SR; continue
            if not c.isalpha(): continue
            pos = k / total; k += 1; raw = c if c in NOISE else unicodedata.normalize('NFD', c)[0]
            bend = 1 + (.30 * max(0, pos - .7) / .3 if '?' in text else -.16 * pos) ; n = int(SR * (.072 if raw in V else .048) / speed * rng.uniform(.9, 1.12))
            f0 = wp * bend * np.linspace(1.05, .95, n) * (1 + .012 * np.sin(np.linspace(0, 9, n)))
            env = np.minimum(1, np.minimum(np.arange(n) / 160, (n - np.arange(n)) / 420))
            if raw in V:
                f1, f2 = V[raw]; src = buzz(f0, n); y = reso(src, f1 * 1.18, 130) * 1.0 + reso(src, f2 * 1.18, 190) * .75 + reso(src, 4300, 420) * .28; y /= np.abs(y).max() + 1e-6; op = .95 if raw in 'aeo' else .6
            elif raw in NASAL: src = buzz(f0 * .94, n, .2); y = reso(src, 330, 110) + .25 * reso(src, 1500, 260); y = .6 * y / (np.abs(y).max() + 1e-6); op = .08
            elif raw in NOISE:
                f = NOISE[raw]; nz = sosfilt(butter(2, [f * .7, min(f * 1.35, 19000)], 'band', fs=SR, output='sos'), rng.normal(size=n)); y = .30 * nz / (np.abs(nz).max() + 1e-6); op = .25
                if raw in 'zž': y = y + .25 * buzz(f0, n) / 3
            elif raw in 'pkt': y = np.zeros(n); m = n // 3; nz = rng.normal(size=n - m) * np.exp(-np.arange(n - m) / 260); y[m:] = .45 * sosfilt(butter(2, {'p': 900, 't': 3500, 'k': 1800}[raw], 'high', fs=SR, output='sos'), nz) / 2.2; op = .05
            else: src = buzz(f0, n, .45); y = reso(src, 420, 140) + .5 * reso(src, 1400, 240); y = .62 * y / (np.abs(y).max() + 1e-6); op = .35
            out.append(y * env * energy); vis.append((t, op)); t += n / SR
        d = int(SR * .035 / speed); out.append(np.zeros(d)); vis.append((t, .05)); t += d / SR
    y = np.concatenate(out) if out else np.zeros(1); y = sosfilt(butter(2, 9500, 'low', fs=SR, output='sos'), y); y = np.tanh(y * 1.3) * .8
    return y, vis + [(t, 0)], words, t
def save(path, y):
    y = np.asarray(y); y = np.stack([y, y], 1) if y.ndim == 1 else y
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32000).astype('<i2').tobytes())
if __name__ == '__main__':
    y = np.concatenate([say(t, seed=3)[0] if t else np.zeros(12000) for t in ['Ahoj! Ja som Bzik.', '', 'Som chyba, ktorá ušla z hry?', '', 'A mám na hry bzik.']]); save('voice_test.wav', y); print(len(y) / SR, 's', float(np.abs(y).max()), float(np.sqrt((y ** 2).mean())))
