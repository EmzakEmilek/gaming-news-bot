"""Hotová slučka (napr. zo Suna) pod celý reel: rovnaký začiatok, neviditeľný strih na dobe a záverečný úder presne tam, kde ho treba."""
import numpy as np, subprocess
from scipy.signal import butter, sosfilt, stft
SR = 44100
def nacitaj(f): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, 2).astype(float)
def strihy(y, q, zac, uder, n, okno=.6):
    """Všetky skoky o n dôb (n > 0 pridá, n < 0 uberie), zoradené podľa toho, ako sa podobá zvuk okolo strihu."""
    m = y.mean(1); d = n * q; w = int(okno * SR); o = []
    def F(a): return np.log1p(60 * np.abs(stft(m[a:a + w], SR, nperseg=2048, noverlap=1536)[2])[:400]).ravel()
    for s in np.arange(.3 + max(0, -d), uder - 1 - max(0, d), q / 4):  # skok z miesta A na miesto B
        A, B = (s + d, s) if n > 0 else (s, s - d); a, b = int((A - okno / 2) * SR), int((B - okno / 2) * SR)
        if min(a, b) < 0 or max(a, b) + w > len(m) or A < zac + .4 or B > uder - .5: continue
        o.append((round(float(np.corrcoef(F(a), F(b))[0, 1]), 3), round(float(A), 3), round(float(B), 3)))
    return sorted(o, reverse=True)
def dolad(y, A, B, rozptyl=.012):
    """Posunie cieľ strihu o pár milisekúnd tak, aby na seba vlny sadli."""
    m = y.mean(1); w = int(.05 * SR); a = int(A * SR); x = m[a - w:a + w]; best = max(range(-int(rozptyl * SR), int(rozptyl * SR), 4), key=lambda k: (lambda z: float(np.dot(x, z) / (np.linalg.norm(x) * np.linalg.norm(z) + 1e-9)))(m[int(B * SR) + k - w:int(B * SR) + k + w]))
    return B + best / SR
def zloz(y, zac, skoky, total, xf=.03):
    """zac = kde v skladbe reel začína; skoky = [(z miesta, na miesto)]."""
    k = int(xf * SR); out = []; p = int(zac * SR); up = np.sin(np.linspace(0, np.pi / 2, 2 * k))[:, None]; pren = None
    for A, B in list(skoky) + [(None, None)]:
        e = len(y) if A is None else int(A * SR) + k
        s = y[p:e].copy()
        if pren is not None: s[:2 * k] = s[:2 * k] * up + pren * up[::-1]
        if A is not None: pren = s[-2 * k:].copy(); s = s[:-2 * k]; p = int(B * SR) - k
        out.append(s)
    z = np.concatenate(out)[:int(total * SR)]; z = np.vstack([z, np.zeros((max(0, int(total * SR) - len(z)), 2))]); z[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR))[:, None]; return z
