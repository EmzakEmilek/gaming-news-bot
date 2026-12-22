import sys; from engine import *
R = 'norender' not in sys.argv; W = [a for a in sys.argv[1:] if a in ('r1', 'hk')]
def cat(*p): return np.concatenate(p)
sil = lambda d: np.zeros(int(d * SR))
pop = add(slide(420, 900, .07, 12), noise(.03, 1500, 7000, 90) * .4)
glitch = cat(*[np.sign(np.sin(2 * np.pi * f * np.arange(int(.022 * SR)) / SR)) * g for f, g in ((880, 1), (220, .7), (1320, .8), (330, .5))]); glitch = sosfilt(butter(2, 4200, 'low', fs=SR, output='sos'), glitch)
klik = add(noise(.04, 900, 5000, 70), tone(240, .12, 26)); key = lambda i: add(noise(.022, 1200 + 260 * (i % 4), 6500, 150), tone(170 + 22 * (i % 3), .03, 70) * .5)
whoosh = noise(.42, 500, 5200, 7) * np.sin(np.linspace(0, np.pi, int(.42 * SR))); skrt = add(noise(.17, 1700, 6200, 9), noise(.17, 300, 900, 14) * .4); buch = add(slide(150, 48, .32, 9), noise(.05, 200, 2400, 60) * .6)
tuk = add(slide(230, 120, .12, 30) * 1.2, noise(.025, 700, 3800, 120)); ding = lambda *fs: add(*[cat(sil(i * .07), tone(f, .55, 6, (1, .15, .08))) for i, f in enumerate(fs)])
podpis = add(cat(tone(659, .1, 14)), cat(sil(.11), glitch * .35), cat(sil(.21), tone(988, .5, 7, (1, .15, .08))))  # tá, zasek, dá
if 'r1' in W:
    S = [dict(id='a', mood='ok', tail=2.15), dict(id='b', mood='ok', say='Zuzka poslala mail bez_prílohy.', tail=.45), dict(id='c', mood='podfuk', say='Šiesty_raz tento mesiac.', tail=.6), dict(id='d', mood='podfuk', say='Ja som chyba.', tail=.45, fs=104),
         dict(id='e', mood='smiech', say='Ale toto by sa nestalo ani_mne.', tail=.55), dict(id='f', mood='ok', tail=1.75), dict(id='g', mood='ok', tail=.85), dict(id='h', mood='podfuk', say='Zapisujem si.', tail=1.05, fs=104)]
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d; fx = [(at('a', .02 + i * .062), key(i), .3) for i in range(15)] + [(at('f', .05 + i * .055), key(i), .3) for i in range(13)]
    fx += [(at('a', 1.17), klik, .6), (at('a', 1.27), whoosh, .35), (at('a', 1.67), pop, .2), (at('c', .55), skrt, .42), (at('d'), glitch, .2), (at('e', .1), ding(988, 1319), .12), (at('f', .97), klik, .6), (at('f', 1.07), whoosh, .35), (at('h', .5), skrt, .42)]
    build('r1', 'reel4.html?n=r1', tl, snd, fx, (at('f', .9), at('h', .45)), bpm=96, render=R, mus=1)
if 'hk' in W:
    S = [dict(id='h1', mood='ok', tail=1.75), dict(id='h2', mood='ok', say='', tail=1.7), dict(id='h3', mood='ok', tail=1.95), dict(id='h4', mood='ok', tail=1.95), dict(id='h5', mood='ok', tail=2.0), dict(id='h6', mood='ok', tail=1.5)]
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d
    ticks = []; u = 0
    for i in range(26): ticks.append((at('h5', u), tone(900 + i * 26, .025, 90), .22)); u += .018 + (i / 26) ** 2 * .07
    fx = [(at('h1', .0), klik, .3), (at('h1', .45), buch, .7), (at('h1', .45), glitch, .35), (at('h1', .6), glitch, .2), (at('h2', .33), tuk, .9), (at('h2', .65), tuk, 1.), (at('h2', 1.05), pop, .15)]
    fx += [(at('h3', .17 + i * .11 + j * .7), tone(500 + i * 90, .05, 40), .2) for j in range(2) for i in range(3) if .17 + i * .11 + j * .7 < 1.03] + [(at('h3', 1.05), glitch, .3), (at('h3', 1.08), pop, .3), (at('h4', .02), slide(180, 520, .09, 12), .25), (at('h4', 1.15), glitch, .3), (at('h4', 1.17), ding(784, 1047), .2)] + ticks + [(at('h5', 1.06), ding(1047), .25), (at('h5', 1.1), buch, .3), (at('h6', .3), podpis, .4)]
    for k, d, tx, m in (('h2', 1.05, 'Ahoj.', 'podfuk'), ('h3', 1.2, 'To som ja.', 'podfuk'), ('h4', 1.3, 'Nespíš.', 'smiech'), ('h5', 1.4, 'Zapisujem.', 'ok')): y, *_ = talk(tx, m, 'kiks', 7); snd.append((at(k, d), y))
    build('hk', 'reel4.html?n=hk', tl, snd, fx, render=R, mus=0)
