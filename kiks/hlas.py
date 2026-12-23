"""Kiksov hlas: hatlanina z 12 vymyslených slabík. Text určuje len dĺžku slov a melódiu, nikdy nie hlásky, preto v nej nie sú slová.
Vlastná syntéza (zdroj + rezonancie). Rytmus a melódia podľa verejne popísaných pravidiel hier s "rečou" bez slov."""
import re, zlib, numpy as np
from scipy.signal import lfilter, butter, sosfilt
SR = 44100
V = dict(a=(730, 1090, 2440), e=(530, 1840, 2480), i=(290, 2290, 3010), o=(570, 840, 2410), u=(320, 870, 2240))
K = dict(m=(260, 1000, 2200, .30), n=(260, 1650, 2600, .32), l=(360, 1250, 2700, .55), w=(300, 640, 2150, .5), j=(270, 2100, 3000, .55), b=(220, 800, 2200, .08), p=(220, 850, 2300, .0))
SYL = ['mi', 'na', 'wo', 'je', 'lu', 'ba', 'po', 'ni', 'we', 'mo', 'la', 'bi']  # celý Kiksov jazyk
EMO = dict(ok=(1, 0, 1), smiech=(1.08, 2, 1.5), podfuk=(.94, -1, 1), sok=(1.12, 4, 1.2), smutok=(.8, -2.5, .6), namaha=(.9, -1.5, .8))  # tempo, poltóny, rozsah
def h(s): return zlib.crc32(s.encode())
def units(w):
    d = re.sub(r'\D', '', w); n = len(re.sub(r'[\W\d_]', '', w)); return max(1, min(5, round(n / 2.4) + len(d)))
def plan(text, mood, rate, pitch, rng_st):
    te, up, ra = EMO.get(mood, EMO['ok']); st = 1 / (rate * te); ws = text.split(); t = 0; ev = []; wt = []; q = text.strip().endswith('?'); tot = sum(map(units, ws)); i = 0
    for w in ws:
        wt.append(t)
        for k in range(units(w)):
            r = h(w.lower() + str(k)); left = tot - i; semi = up - 1.6 * i / max(1, tot) + ((r >> 8) % 100 / 50 - 1) * rng_st / 2 * ra + (4.5 if q and left == 1 else 2 if q and left == 2 else -2 if left == 1 else 0)
            d = st * (.92 + (r >> 16) % 100 / 620) * (1.45 if left == 1 else 1); ev.append((t, d, SYL[r % 12], pitch * 2 ** (semi / 12))); t += d; i += 1
        t += st * (2.6 if w[-1] in '.?!…' else 1.5 if w[-1] in ',:' else .35)
    return ev, wt, ev[-1][0] + ev[-1][1]
def critter(ev, dur, size, robot=False, seed=1):
    n = int((dur + .06) * SR); B = 48; rng = np.random.default_rng(seed); f0 = np.zeros(n); amp = np.zeros(n); F = np.zeros((3, n))
    for j, (t, d, s, p) in enumerate(ev):
        a, b = int(t * SR), min(n, int((t + d) * SR)); m = b - a; u = np.linspace(0, 1, m); c = K[s[0]]; v = V[s[1]]; x = np.clip((u - .22) / .22, 0, 1); x = x * x * (3 - 2 * x)
        prev = ev[j - 1][3] if j and t - ev[j - 1][0] - ev[j - 1][1] < .01 else p; f0[a:b] = p if robot else prev + (p - prev) * np.clip(u / .3, 0, 1); f0[a:b] *= 1 + .02 * np.sin(np.pi * u) if not robot else 1
        amp[a:b] = (c[3] + (1 - c[3]) * x) * np.minimum(1, (1 - u) / .16) ** .7 * np.minimum(1, u / .05)
        for k in range(3): F[k, a:b] = (c[k] + (v[k] - c[k]) * x) / size
    f0[f0 == 0] = 300; F[F == 0] = 900; f0 *= 1 + .006 * np.repeat(rng.normal(size=n // 400 + 1), 400)[:n]; ph = np.cumsum(f0) / SR % 1
    src = np.where(ph < .55, .5 - .5 * np.cos(np.pi * ph / .55), np.where(ph < .72, np.cos(np.pi / 2 * (ph - .55) / .17), 0)); src = np.diff(src, prepend=0) * 9 + rng.normal(size=n) * .010
    if robot: src = np.where(ph < .5, 1, -1) * .22 + src * .5
    y = src.copy()
    for k, bw in enumerate((95, 130, 190)):  # tri rezonancie za sebou, menia sa po 1 ms
        z = np.zeros(2); o = np.empty(n)
        for s in range(0, n, B):
            f = min(F[k, s], SR * .42); r = np.exp(-np.pi * bw / size * .8 / SR); a1, a2 = -2 * r * np.cos(2 * np.pi * f / SR), r * r; o[s:s + B], z = lfilter([1 + a1 + a2], [1, a1, a2], y[s:s + B], zi=z)
        y = o
    y = sosfilt(butter(2, [170, 8500], 'band', fs=SR, output='sos'), y) * amp; return y / (np.abs(y).max() + 1e-9)
def crush(y, hold=5, bits=6): q = 2 ** (bits - 1); z = np.repeat(y[::hold], hold)[:len(y)]; return sosfilt(butter(3, 5200, 'low', fs=SR, output='sos'), np.round(z * q) / q)
def stutter(y, ev, every=9):  # občas zasekne začiatok slabiky, ako poškodený zvuk
    y = y.copy()
    for j, (t, d, *_r) in enumerate(ev):
        if h(str(j) + str(len(ev))) % every == 0 and j:
            a = int(t * SR); g = int(.026 * SR); s = y[a + g:a + 2 * g] * np.hanning(g) ** .3
            for r in range(3): e = min(len(y), a + (r + 1) * g); y[a + r * g:e] = s[:e - a - r * g]
    return y
def textovka(text, mood, pitch=430):
    te, up, ra = EMO.get(mood, EMO['ok']); st = .052 / te; t = 0; ev = []; wt = []; q = text.strip().endswith('?'); ws = text.split(); tot = sum(len(re.sub(r'\W', '', w)) for w in ws); i = 0
    for w in ws:
        wt.append(t)
        for ch in w:
            if ch.isalnum(): f = pitch * 2 ** ((up + (h(ch) % 100 / 50 - 1) * 1.6 * ra + (3 if q and tot - i <= 3 else 0)) / 12); ev.append((t, st, ch, f)); t += st; i += 1
            else: t += st * (3.5 if ch in '.?!…' else 2)
        t += st
    dur = ev[-1][0] + st; y = np.zeros(int((dur + .06) * SR))
    for t, d, c, f in ev:
        x = np.arange(int(d * .72 * SR)) / SR; p = f * x % 1; a = int(t * SR); y[a:a + len(x)] += (4 * np.abs(p - .5) - 1) * np.minimum(1, x / .003) * np.minimum(1, (x[-1] - x) / .014 + 1e-3)
    return y * .7, ev, wt, dur
def talk(text, mood='ok', style='kiks', seed=0):
    if style == 'textovka': y, ev, wt, dur = textovka(text, mood)
    else:
        ev, wt, dur = plan(text, mood, 11.5, 390 if style == 'kiks' else 430, 4.5)
        if style == 'drobcek': y = critter(ev, dur, .56)
        else: y = .72 * crush(critter(ev, dur, .56), 4, 6) + .35 * crush(critter(ev, dur, .56, robot=True), 6, 5); y = stutter(y / np.abs(y).max(), ev)
    vis = []
    for t, d, *_ in ev: vis += [[t + d * .2, .55 + h(str(t)) % 45 / 100], [t + d * .8, .15]]
    return y * .8, vis, wt, dur
if __name__ == '__main__':
    for s in ('kiks', 'drobcek', 'textovka'):
        y, v, w, d = talk('Prečo sa to vždy zasekne na 99 %?', 'ok', s); f = np.fft.rfftfreq(len(y), 1 / SR); E = np.cumsum(np.abs(np.fft.rfft(y)) ** 2); E /= E[-1]; print(s, round(d, 2), 's, vrchol', round(np.abs(y).max(), 2), 'NaN' if np.isnan(y).any() else '', '50/90 % energie', [int(f[np.searchsorted(E, q)]) for q in (.5, .9)], 'slabík/s', round(len(v) / 2 / d, 1))
