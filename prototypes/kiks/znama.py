"""Známe voľné melódie zahrané elektronicky pod celý reel: kankán (Offenbach, 1858) a V sieni kráľa hôr (Grieg, 1875).
Hrá od prvej po poslednú sekundu, posledný tón melódie padne presne na 'Zapisujem si.' a po ňom príde krátka bodka."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from engine import SR
rng = np.random.default_rng(3)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR
def flt(y, f, kind): return sosfilt(butter(2, f, kind, fs=SR, output='sos'), y)
def pluck(m, d, vel=1, jas=1., odd=.0, det=(0,), dec=5., rel=.05):
    """Aditívny syntetizátor: vyššie harmonické doznievajú rýchlejšie, čo znie ako zatvárajúci sa filter."""
    x = T(d + rel); y = np.zeros(len(x)); f = hz(m)
    for c in det:
        g = f * 2 ** (c / 1200)
        for h in range(1, int(min(28, 9000 / g)) + 1):
            a = (1 - odd * (h % 2 == 0)) / h; k = dec * .35 + (h * g / 420) * 3.1 / (jas * (.7 + .5 * vel))
            y += a * np.exp(-k * x) * np.sin(2 * np.pi * h * g * x + h * c * .7)
    e = np.minimum(1, x * 500) * np.clip((d + rel - x) / rel, 0, 1)
    return y * e * vel / len(det)
def kop(): x = T(.24); return np.sin(2 * np.pi * (47 * x + 118 / 34 * (1 - np.exp(-34 * x)))) * np.exp(-11 * x) * np.minimum(1, x * 900) + flt(rng.normal(size=len(x)), [1500, 6000], 'band') * np.exp(-260 * x) * .35
def tlesk(): x = T(.2); n = flt(rng.normal(size=len(x)), [950, 5200], 'band'); e = sum(np.exp(-190 * np.maximum(0, x - s)) * (x >= s) * .6 for s in (0, .011, .021)) + np.exp(-24 * np.maximum(0, x - .03)) * (x >= .03) * .75; return n * e
def cin(d, k): x = T(d); return flt(rng.normal(size=len(x)), 7200, 'high') * np.exp(-k * x)
KOP, TL, HH, OH = kop(), tlesk(), cin(.05, 95), cin(.16, 22)
def miestnost(y, d=.55):
    n = int(d * SR); ir = rng.normal(size=(n, 2)) * np.exp(-np.arange(n) / SR * 9)[:, None]; ir = np.stack([flt(ir[:, c], [350, 5200], 'band') for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
    return np.stack([fftconvolve(y[:, c], ir[:, c])[:len(y)] for c in (0, 1)], 1)
# ---- noty: (poltón od základu, dĺžka v dobách) ----
C, D, E, F, G, A, H, C2 = 0, 2, 4, 5, 7, 9, 11, 12
bodka = [(C, .5), (G, .5), (D, .5), (E, .5)]
kan = [(C, 2), (D, .5), (F, .5), (E, .5), (D, .5), (G, 1), (G, 1), (G, .5), (A, .5), (E, .5), (F, .5), (D, 1), (D, 1), (D, .5), (F, .5), (E, .5), (D, .5)]
KANKAN = bodka + kan + [(C, .5), (C2, .5), (H, .5), (A, .5), (G, .5), (F, .5), (E, .5), (D, .5)] + kan + bodka
KANKAN_A = [('I', 2)] + [('I', 2), ('V', 2), ('I', 2), ('I', 2), ('V', 2), ('V', 2), ('I', 2), ('V', 2)] + [('I', 2), ('V', 2), ('I', 2), ('I', 2), ('V', 2), ('V', 2), ('I', 1), ('V', 1)]
b1 = [(0, .5), (2, .5), (3, .5), (5, .5), (7, .5), (3, .5), (7, 1)]; b2 = [(6, .5), (2, .5), (6, 1), (5, .5), (1, .5), (5, 1)]
b3 = [(0, .5), (2, .5), (3, .5), (5, .5), (7, .5), (3, .5), (7, .5), (12, .5)]; b4 = [(10, .5), (7, .5), (3, .5), (7, .5), (10, 2)]
HORY = b1 + b2 + b3 + b4 + b3 + b4[:4] + [(10, 1), (10, .5), (11, .5)]
HORY_A = [('i', 4), ('II', 2), ('bII', 2), ('i', 4), ('III', 4), ('i', 4), ('III', 3), ('V', 1)]
AK = dict(I=(0, 4, 7), V=(7, 11, 14, 17), i=(0, 3, 7), II=(2, 6, 9), bII=(1, 5, 8), III=(3, 7, 10))
def skladba(co, total, tf):
    """tf = kedy padne 'Zapisujem si.'; z neho vychádza tempo."""
    M, Ch, root, kon = (KANKAN, KANKAN_A, 55, bodka) if co == 'z' else (HORY, HORY_A, 59, [(10, .5), (7, .5), (3, .5), (7, .5)])
    n = sum(d for _, d in M); assert n == sum(d for _, d in Ch), (n, sum(d for _, d in Ch)); q = tf / n; N = int(total * SR); L, B, P, R, CIN = (np.zeros((N + SR, 2)) for _ in range(5)); noty = []
    def put(b, at, y, g=1., pan=0.):
        a = int(max(0, at) * SR); e = min(len(b), a + len(y))
        if e > a: b[a:e, 0] += y[:e - a] * g * (1 - max(0, pan)); b[a:e, 1] += y[:e - a] * g * (1 + min(0, pan))
    def hraj(seq, t, hore):
        for m, d in seq:
            v = (1. if abs(t - round(t)) < .01 else .8) * rng.uniform(.93, 1.04); at = t * q + (.012 * q if t % 1 else 0) + rng.normal(0, .002); dl = min(d * q * .82, .42) if co == 'z' else min(d * q * .62, .3)
            put(L, at, pluck(root + m, dl, v, 1.9 if co == 'z' else 1.7, .55 if co == 'z' else .85, (-7, 6), 4.5), 1.)
            put(L, at, pluck(root + m - 12, dl * .8, v, .8, .3, (0,), 6), .5)
            if hore: put(L, at + .004, pluck(root + m + 12, dl * .7, v, .8, .8, (-9, 9), 7), .26, .35 if t % 1 else -.35)
            noty.append((round(at, 3), root + m, round(dl, 3))); t += d
        return t
    pol = 18 if co == 'z' else 16
    t = 0
    for i, (m, d) in enumerate(M): hraj([(m, d)], t, t >= pol); t += d
    # bodka po 'Zapisujem si.': tón, miesto pre hlas, krátky záver a posledný úder
    zakl = 0 if co == 'z' else 12
    hraj([(zakl, 1)], n, True); hraj(kon, n + 2, True); hraj([(zakl, 1.6)], n + 4, True); kc = n + 4
    ak = []; t = 0
    for a, d in Ch: ak.append((t, t + d, a)); t += d
    I = 'I' if co == 'z' else 'i'; ak += [(n, n + 2, I), (n + 2, n + 3, I if co == 'z' else 'III'), (n + 3, n + 4, 'V' if co == 'z' else 'III'), (n + 4, n + 9, I)]
    kde = lambda x: AK[next(a for s, e, a in ak if s <= x < e)]; bas = root - 24 if co == 'z' else root - 24
    for k in range(int(kc * 4)):
        x = k / 4; at = x * q; c = kde(x); sw = .02 * q if k % 2 else 0; dn = int(x)
        if k % 4 == 0: put(R, at, KOP, 1.)
        if k % 8 == 4: put(R, at, TL, .5)
        if k % 4 == 2: put(CIN, at, OH, .17, .2)
        put(CIN, at + sw, HH, (.12, .05, .0, .07)[k % 4] * rng.uniform(.8, 1.15), -.25)
        if co == 'z':  # skákavá basa v protidobe, akordy s ňou
            if k % 4 == 0: put(B, at, pluck(bas + c[0] % 12, q * .4, .9, 1.1, .2, (0,), 5), .55)
            if k % 4 == 2:
                put(B, at, pluck(bas + 12 + (c[0] % 12 if dn % 2 == 0 else c[2] % 12 - (12 if c[2] % 12 > 7 else 0)), q * .36, 1., 1.3, .7, (0,), 6), .8)
                for j, s in enumerate(c[:3]): put(P, at, pluck(root + (s % 12), q * .3, .8, .8, .2, (-11, 0, 11), 8), .2, (-.6, 0, .6)[j])
        else:  # zakrádavá basa po osminách, základ a kvinta ako v origináli
            if k % 2 == 0: put(B, at, pluck(bas + (c[0] if k % 4 == 0 else c[0] + (7 if k % 8 == 6 else 12)), q * .34, 1. if k % 4 else .8, 1.35, .6, (0, 8), 6), .85)
            if k % 4 == 2:
                for j, s in enumerate(c[:3]): put(P, at, pluck(root + s, q * .22, .7, .7, .5, (-10, 10), 10), .17, (-.6, 0, .6)[j])
    for t0 in ((16, 17, 30, 31) if co == 'z' else (14, 15, 22, 23)):  # krátky prechod na konci frázy
        for j in (.5, .75): put(R, (t0 + j) * q, TL, .2 + .12 * j)
    put(R, kc * q, KOP, 1.); put(R, kc * q, TL, .55)
    for s in AK[I]: put(P, kc * q, pluck(root + s, 1.1, 1., 1., .2, (-11, 0, 11), 2.2, .3), .34)
    put(B, kc * q, pluck(bas + 12, .9, 1., 1.2, .4, (0,), 2.5, .3), .8)
    # delay a miestnosť držia nástroje pokope, kopák ich jemne stláča
    dl = int(.75 * q * SR); ech = np.zeros_like(L)
    for i, g in ((1, .2), (2, .1), (3, .05)): e = np.zeros_like(L); e[dl * i:] = L[:-dl * i] * g; ech += e[:, ::-1] if i % 2 else e
    ech = np.stack([flt(ech[:, c], [300, 2400], 'band') for c in (0, 1)], 1)
    x = np.arange(N + SR) / SR; ph = x % q; pump = 1 - .38 * np.exp(-ph / (.16 * q)) * (x < kc * q + q)
    mel = (L + ech) * (.45 + .55 * pump)[:, None]; pod = (B * .62 + P) * pump[:, None]; mix = mel * .78 + pod * .4 + np.stack([flt(R[:, c], 55, 'high') for c in (0, 1)], 1) * .3 + CIN * .75
    mix = mix + miestnost(mel * .5 + P * .5 + R * .12) * .13; mix = np.tanh(mix * 1.25) / 1.25
    mix = mix[:N]; mix[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
    t = np.stack([flt(flt(mix[:, c], 250, 'high'), 8000, 'low') for c in (0, 1)], 1)  # hlasitosť podľa toho, čo zahrá telefón
    return mix / np.sqrt((t ** 2).mean()) * .062, noty, q
def miesto(song, V, hl=.6):
    """Kde hovorí Kiks, uhne mu hudba v jeho pásme (600 až 2400 Hz)."""
    n = len(song); env = np.convolve(np.abs(V[:n]), np.ones(2205) / 2205, 'same'); e = np.clip(env / .05, 0, 1)[:, None]
    return song - np.stack([flt(song[:, c], [600, 2400], 'band') for c in (0, 1)], 1) * e * hl
