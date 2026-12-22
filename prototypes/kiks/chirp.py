"""Zvuky Kiksa: žiadne hlásky. Farba tónu sa v rámci slabiky nemení, takže z toho ucho neposkladá slovo."""
import re, numpy as np
from scipy.signal import butter, sosfilt, lfilter
SR = 44100
BASE = dict(radost=1.12, posadnutost=1.16, nervy=1.26, sok=1.4, drzy=.9, smutok=.78, pokoj=1.0, zombi=.7, hnev=.86)
PENTA = [0, 2, 4, 7, 9, 12, 14]
def beats(w):
    d = re.sub(r'\D', '', w)
    return min(4, len(d) + 1) if d else max(1, min(4, len(re.findall(r'[aeiouyáéíóúýôä]+', w.lower()))))
def syl(style, f, d, rng):
    n = int(d * SR); x = np.arange(n) / SR; u = x / d
    if style == 'bublinky':
        p = 2 * np.pi * np.cumsum(f * (.80 + .30 * np.minimum(1, u * 2.4) - .10 * u)) / SR
        return (np.sin(p) + .22 * np.sin(2 * p) + .07 * np.sin(3 * p)) * np.minimum(1, x / .006) * np.exp(-3.4 * u) * np.minimum(1, (d - x) / .010) * .5
    if style == 'cvrcek':
        p = 2 * np.pi * np.cumsum(f * 3.1 * (.96 + .08 * u)) / SR; am = .5 - .5 * np.cos(2 * np.pi * 46 * x)
        return np.sin(p + .5 * np.sin(p * .5)) * am ** 1.4 * np.sin(np.pi * np.minimum(1, u * 1.02)) ** .6 * .34
    p = np.cumsum(f * .42 * (.94 + .12 * np.sin(np.pi * u))) / SR; src = 2 * (p % 1) - 1
    r = np.exp(-np.pi * 130 / SR); y = lfilter([1 - r], [1, -2 * r * np.cos(2 * np.pi * 430 / SR), r * r], src); y = sosfilt(butter(2, 1100, 'low', fs=SR, output='sos'), y)
    return y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * np.minimum(1, u * 1.01)) ** .7 * .55
def talk(text, mood='pokoj', style='bublinky', seed=0, step=.092):
    rng = np.random.default_rng(seed); ws = text.split(); b = 560 * BASE.get(mood, 1); t = 0; k = 2; ev = []; wt = []
    q = text.strip().endswith('?'); tot = sum(map(beats, ws)); i = 0
    for w in ws:
        wt.append(t)
        for _ in range(beats(w)):
            k = int(np.clip(k + rng.choice([-2, -1, 1, 2]), 0, 6)); left = tot - i; f = b * 2 ** ((PENTA[k] + (5 if q and left <= 2 else 0) - (4 if not q and left == 1 else 0)) / 12)
            ev.append((t, f, step * (1.5 if left == 1 else .92))); t += step; i += 1
        t += .055 + (.14 if w[-1] in '.,?!:' else 0)
    dur = ev[-1][0] + ev[-1][2]; out = np.zeros(int((dur + .05) * SR)); vis = []
    for a, f, d in ev:
        y = syl(style, f, d, rng); s = int(a * SR); out[s:s + len(y)] += y[:len(out) - s]; vis += [[a, float(rng.uniform(.6, 1))], [a + d * .62, .12]]
    return out, vis, wt, dur
