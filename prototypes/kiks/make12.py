import sys; from engine import *; import klavir as kl; HM = 'bez' not in sys.argv
R = 'norender' not in sys.argv; W = [a for a in sys.argv[1:] if a in ('z', 'p')]
def cat(*p): return np.concatenate(p)
sil = lambda d: np.zeros(int(d * SR))
pop = add(slide(420, 900, .07, 12), noise(.03, 1500, 7000, 90) * .4)
glitch = cat(*[np.sign(np.sin(2 * np.pi * f * np.arange(int(.022 * SR)) / SR)) * g for f, g in ((880, 1), (220, .7), (1320, .8), (330, .5))]); glitch = sosfilt(butter(2, 4200, 'low', fs=SR, output='sos'), glitch)
klik = add(noise(.04, 900, 5000, 70), tone(240, .12, 26)); key = lambda i: add(noise(.022, 1200 + 260 * (i % 4), 6500, 150), tone(170 + 22 * (i % 3), .03, 70) * .5)
whoosh = noise(.42, 500, 5200, 7) * np.sin(np.linspace(0, np.pi, int(.42 * SR))); skrt = add(noise(.17, 1700, 6200, 9), noise(.17, 300, 900, 14) * .4); buch = add(slide(150, 48, .32, 9), noise(.05, 200, 2400, 60) * .6)
tuk = add(slide(230, 120, .12, 30) * 1.2, noise(.025, 700, 3800, 120)); ding = lambda *fs: add(*[cat(sil(i * .07), tone(f, .55, 6, (1, .15, .08))) for i, f in enumerate(fs)])
podpis = add(cat(tone(659, .1, 14)), cat(sil(.11), glitch * .35), cat(sil(.21), tone(988, .5, 7, (1, .15, .08))))  # tá, zasek, dá
# dva stále podklady, kým neprídu skladby zo Suna: každý typ obsahu má svoj a začína sa vždy tým istým miestom
sq = lambda f, d, k: sosfilt(butter(2, 1500, 'low', fs=SR, output='sos'), np.sign(np.sin(2 * np.pi * f * np.arange(int(d * SR)) / SR))) * np.exp(-k * np.arange(int(d * SR)) / SR)
def bed(bas, mel, tb, tm, hit, off):
    def f(b, total, put, mute, bpm):
        e = 60 / bpm / 2
        for k in range(int(total / e)):
            at = k * e; i = k % 16
            if mute[0] - .05 < at < mute[1]: continue
            if bas[i]: put(b, at, tb(bas[i]), .6)
            if mel[i]: put(b, at, tm(mel[i]), .26)
            if i in (4, 12): put(b, at, hit, .3)
            if off and k % 2: put(b, at, noise(.025, 6000, 11000, 130), .07)
    return f
B_Z = bed([110, 0, 0, 0, 0, 0, 131, 0, 147, 0, 0, 0, 165, 0, 0, 104], [0, 0, 440, 0, 523, 0, 0, 494, 0, 0, 392, 0, 0, 0, 415, 0], lambda f: tone(f, .4, 9, (1, .5, .25)), lambda f: tone(f, .3, 17, (1, .1, .3)), noise(.05, 1800, 5200, 80), False)
B_P = bed([98, 98, 0, 98, 0, 0, 117, 0, 131, 131, 0, 131, 0, 147, 0, 0], [0, 784, 0, 0, 932, 0, 784, 0, 0, 1047, 0, 932, 0, 0, 784, 784], lambda f: sq(f, .2, 9) * .7, lambda f: sq(f, .09, 26) * .8, add(noise(.09, 900, 5200, 34), noise(.03, 1200, 7000, 90)), True)
motor = lambda d: add(noise(d, 300, 1900, .6) * .5, sq(74, d, .6) * .4) * np.minimum(1, np.linspace(0, 12, int(d * SR))) * np.minimum(1, np.linspace(12, 0, int(d * SR)))
pip = lambda f, d=.13: sq(f, d, 5) * .8; drz = lambda say, tail: dict(say=say, tail=max(tail, 0))
# stály koniec: veta kto to spôsobil, ticho, "Zapisujem si."
TF = 2.5
koniec = lambda veta: [dict(id='v', mood='kamen', say=veta, tail=.5, min=0), dict(id='f', mood='podfuk', say='Zapisujem si.', tail=TF - .63, fs=116)]
def zaver(at, G, m=1): return [(at('f', .02), pop, .25)] + [(at('f', .34 + i * .27), skrt, .55) for i in range(m)]
def klopanie(at, hl=0): return [(at + t, kl.klop(v, hl, i), .95) for i, (t, v) in enumerate(zip(kl.KLOP, kl.SILA))]
def hudba(noty, hm, okna, total, seme):
    y = kl.stlm(kl.zahraj(noty, total, seme), okna); y = y[:int(total * SR) + SR] * .68
    if HM:
        for f in hm: t0, h = kl.hmka(f, seme); a = int(t0 * SR); y[a:a + len(h)] += h[:, None] * .17
    return y
if 'z' in W:
    S = [dict(id='a', mood='podfuk', say='Hej, susedka.', lead=.86, tail=.31, nocap=1), dict(id='b', mood='ok', tail=3.6), dict(id='c', mood='ok', tail=1.65), dict(id='o', mood='ok', tail=2.5), dict(id='k', mood='ok', tail=2.3)] + koniec('Toto si spôsobila *ty.')
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d; tl['tuk'] = [1.5, 1.73]; fk = zaver(at, G, 2) + [(at('f', 1.5), kl.klop(.8, 0, 1), .8), (at('f', 1.73), kl.klop(1., 0, 4), .8)]
    fx = klopanie(0) + [(at('b', 0), whoosh, .18), (at('b', .32), pop, .2), (at('b', 2.48), klik, .7), (at('b', 2.62), whoosh, .35), (at('c', .04), ding(784, 988), .3)]
    fx += [(at('o', .12 + i * .05), key(i), .26) for i in range(9)] + [(at('o', 1.98), klik, .7), (at('o', 2.12), whoosh, .35), (at('k', .1), pop, .25), (at('k', .97), ding(784, 988), .34)] + fk
    for k, d, tx, md in (('b', .85, 'Ehm, príloha?', 'sok'), ('c', .85, 'Hm.', 'smutok'), ('o', 1.2, 'Ehm!', 'sok')): y, *_ = talk(tx, md, 'kiks', 5); snd.append((at(k, d), y))
    b, o, f = at('b'), at('o'), at('f')
    # pôvodná téma: A2 . A4 . C5 . C3 B4 D3 . G4 . E3 . Gis4 Gis2. Prvýkrát pokojne, druhýkrát ponáhľavo, na konci sa dohrá
    N1 = [(b - .2, .55, 'A2', 62), (b + .13, .22, 'A4', 66), (b + .44, .34, 'C5', 74), (b + 1.42, .5, 'C3', 60), (b + 1.56, .2, 'B4', 58), (b + 1.86, .26, 'C5', 70), (b + 2.2, .3, 'B4', 62), (b + 2.5, .5, 'D3', 64), (b + 2.84, .3, 'G4', 60), (b + 3.2, .42, 'E3', 52), (b + 3.24, .5, 'Gis4', 48)]
    N2 = [(o + .02, .3, 'A2', 72), (o + .24, .1, 'A4', 74), (o + .48, .14, 'C5', 84), (o + .72, .2, 'C3', 70), (o + .84, .12, 'B4', 76), (o + 1.02, .12, 'C5', 82), (o + 1.45, .16, 'D3', 78), (o + 1.57, .12, 'G4', 80), (o + 1.75, .16, 'E3', 84), (o + 1.87, .26, 'Gis4', 90)]
    N3 = [(f + 1.5, .2, 'E3', 58), (f + 1.5, .2, 'Gis4', 64), (f + 1.73, .7, 'A2', 66), (f + 1.735, .7, 'A4', 72)]
    hm = [[(b + .15, .24, 'A4'), (b + .47, .3, 'C5')], [(b + 1.6, .24, 'B4'), (b + 1.89, .28, 'C5'), (b + 2.23, .2, 'B4')], [(o + .27, .17, 'A4'), (o + .5, .28, 'C5'), (o + .87, .14, 'B4'), (o + 1.04, .14, 'C5')]]
    build('z', 'reel10.html?n=z', tl, snd, fx, render=R, mus=0, song=hudba(N1 + N2 + N3, hm, [(0, b - .22), (b + .85, b + 1.38), (b + 3.72, o), (o + 1.2, o + 1.42), (o + 2.16, f + 1.48)], tl['total'], 3))
if 'p' in W:
    S = [dict(id='a', mood='podfuk', say='Hej, Adam.', lead=.86, tail=.35, nocap=1), dict(id='b', mood='ok', say='Keď *nič netreba:', tail=1.45), dict(id='c', mood='ok', say='Keď treba *zmluvu:', tail=1.5), dict(id='d', mood='ok', tail=2.15)] + koniec('Toto som spôsobil *ja.')
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d; tl['tuk'] = [1.3, 1.92]; fk = zaver(at, G) + [(at('f', 1.3), kl.klop(.9, 1, 1), .8), (at('f', 1.92), kl.klop(.8, 1, 4), .7)]
    fx = klopanie(0, 1) + [(at('b', 0), whoosh, .18), (at('b', .3), motor(1.0), .2), (at('b', 1.36), ding(784, 1047), .14)] + [(at('c', x), motor(.17), .32) for x in (.35, .6, .85)]
    fx += [(at('c', 1.08), skrt, .7), (at('c', 1.12), buch, .6)] + [(at('c', 1.25 + i * .4), pip(311), .25) for i in (1, 2)] + [(at('d', .43), klik, .7), (at('d', .6), tuk, .9)] + [(at('d', x), skrt, .6) for x in (.85, 1.25, 1.65)] + fk
    b, c, f = at('b'), at('c'), at('f')
    # pôvodná téma: G2 G2 . G2, vrch G5 Ais5 G5 C6. Prvýkrát sa dohrá aj s cinknutím, druhýkrát sa zasekne kláves, na konci zlý tón a oprava
    N1 = [(b + .7, .1, 'G2', 80), (b + .84, .1, 'G2', 66), (b + .85, .1, 'G5', 78), (b + 1.0, .12, 'G2', 76), (b + 1.12, .1, 'Ais5', 80), (b + 1.37, .12, 'G5', 82), (b + 1.38, .12, 'Ais2', 74), (b + 1.54, .42, 'C6', 90), (b + 1.54, .42, 'C3', 80)]
    N2 = [(c + .7, .1, 'G2', 82), (c + .84, .1, 'G2', 68), (c + .85, .1, 'G5', 80), (c + 1.0, .1, 'G2', 78)] + [(c + 1.1 + i * (.082 + .008 * i), .06, 'Ais5', 92 - i * 11) for i in range(6)]
    N3 = [(f + 1.3, .3, 'Gis4', 78), (f + 1.3, .3, 'G2', 66), (f + 1.92, .5, 'G4', 54), (f + 1.93, .5, 'G2', 50)]
    hm = [[(b + .88, .2, 'G4'), (b + 1.14, .22, 'Ais4'), (b + 1.4, .14, 'G4'), (b + 1.56, .34, 'C5')], [(c + .88, .2, 'G4')]]
    build('p', 'reel10.html?n=p', tl, snd, fx, render=R, mus=0, song=hudba(N1 + N2 + N3, hm, [(0, b + .68), (c - .04, c + .68), (c + 1.78, f + 1.28), (f + 1.66, f + 1.9)], tl['total'], 5))
