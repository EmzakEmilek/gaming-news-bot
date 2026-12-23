"""Zvuky, ktoré používajú všetky reely: pop, klik, whoosh, ding... Čas v zápise zvukov je od začiatku scény."""
from engine import *
def cat(*p): return np.concatenate(p)
sil = lambda d: np.zeros(int(d * SR))
pop = add(slide(420, 900, .07, 12), noise(.03, 1500, 7000, 90) * .4)
glitch = cat(*[np.sign(np.sin(2 * np.pi * f * np.arange(int(.022 * SR)) / SR)) * g for f, g in ((880, 1), (220, .7), (1320, .8), (330, .5))]); glitch = sosfilt(butter(2, 4200, 'low', fs=SR, output='sos'), glitch)
klik = add(noise(.04, 900, 5000, 70), tone(240, .12, 26)); key = lambda i: add(noise(.022, 1200 + 260 * (i % 4), 6500, 150), tone(170 + 22 * (i % 3), .03, 70) * .5)
whoosh = noise(.42, 500, 5200, 7) * np.sin(np.linspace(0, np.pi, int(.42 * SR))); skrt = add(noise(.17, 1700, 6200, 9), noise(.17, 300, 900, 14) * .4); buch = add(slide(150, 48, .32, 9), noise(.05, 200, 2400, 60) * .6)
tuk = add(slide(230, 120, .12, 30) * 1.2, noise(.025, 700, 3800, 120)); ding = lambda *fs: add(*[cat(sil(i * .07), tone(f, .55, 6, (1, .15, .08))) for i, f in enumerate(fs)])
podpis = add(cat(tone(659, .1, 14)), cat(sil(.11), glitch * .35), cat(sil(.21), tone(988, .5, 7, (1, .15, .08))))  # tá, zasek, dá
sq = lambda f, d, k: sosfilt(butter(2, 1500, 'low', fs=SR, output='sos'), np.sign(np.sin(2 * np.pi * f * np.arange(int(d * SR)) / SR))) * np.exp(-k * np.arange(int(d * SR)) / SR)
motor = lambda d: add(noise(d, 300, 1900, .6) * .5, sq(74, d, .6) * .4) * np.minimum(1, np.linspace(0, 12, int(d * SR))) * np.minimum(1, np.linspace(12, 0, int(d * SR)))
pip = lambda f, d=.13: sq(f, d, 5) * .8; drz = lambda say, tail: dict(say=say, tail=max(tail, 0))
huu = slide(150, 390, .75, .3); huu = np.concatenate([huu * np.linspace(0, 1, len(huu)) ** .5, slide(390, 210, .8, .4)]); huu = add(huu, .4 * np.roll(huu, 900)); cvak = noise(.05, 1500, 7000, 60)
zvon = lambda: np.concatenate([add(tone(1180, .055, 9, (1, .3)), tone(1480, .055, 9, (1, .3)) * .5) if k % 2 else tone(1480, .055, 9, (1, .3)) for k in range(10)]); bzz = noise(.32, 120, 420, 1.5) * np.sign(np.sin(2 * np.pi * 27 * np.arange(int(.32 * SR)) / SR)); vyp = slide(900, 120, .3, 6)
bu = lambda: add(slide(190, 95, .7, 1.2), slide(380, 190, .7, 1.6) * .5)
