import sys; from engine import *; import slucka as sl
R = 'norender' not in sys.argv; W = [a for a in sys.argv[1:] if a in ('z', 'p')]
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
# stály koniec: veta kto to spôsobil, krátka pauza v reči, "Zapisujem si." presne na posledný tón melódie
TF = 2.5
koniec = lambda veta: [dict(id='v', mood='kamen', say=veta, tail=.5, min=0), dict(id='f', mood='podfuk', say='Zapisujem si.', tail=TF - .63, fs=116)]
def zaver(at, G, m=1): return [(at('f', .02), pop, .2)] + [(at('f', .34 + i * .27), skrt, .5) for i in range(m)]
# mapa skladby Lazy Loop (Suno, 105 BPM): fráza sa začína na 3,05 s, záverečný úder je na 12,20 s a za ním 1,8 s dozvuku
SUB, Q, ZAC, UDER, PO = 'suno/lazy.mp3', 60 / 104.95, 3.035, 12.2, .72
Y = sl.nacitaj(SUB); HL = .6
def plan(n):
    """n = o koľko dôb slučku predĺžiť; vráti strih a čas záverečného úderu v reeli."""
    _, A, B = sl.strihy(Y, Q, ZAC, UDER, n)[0]; B = sl.dolad(Y, A, B); return [(A, B)], UDER - ZAC + A - B
def cas(S, kto, n):
    """Doladí dĺžku scény kto tak, aby úder prišiel PO sekúnd po začiatku 'Zapisujem si.'"""
    skok, u = plan(n); tl, _ = timeline([dict(x) for x in S]); d = u - PO - next(x['start'] for x in tl['segs'] if x['id'] == 'f'); next(x for x in S if x['id'] == kto)['tail'] += d; print('strih', skok, 'úder', round(u, 2), 'scéna', kto, round(d, 2)); return skok
def pod(skok, tl, snd):
    y = sl.zloz(Y, ZAC, skok, tl['total']); V = np.zeros(len(y))
    for at, v in snd: a = int(at * SR); e = min(len(V), a + len(v)); V[a:e] += v[:e - a] * .8
    e = np.clip(np.convolve(np.abs(V), np.ones(2205) / 2205, 'same') / .05, 0, 1)[:, None]
    return (y - np.stack([sosfilt(butter(2, [450, 2400], 'band', fs=SR, output='sos'), y[:, c]) for c in (0, 1)], 1) * e * .55) * HL
if 'z' in W:
    S = [dict(id='a', mood='podfuk', say='Hej, susedka.', lead=.5, tail=.666, nocap=1), dict(id='b', mood='ok', tail=3.6), dict(id='c', mood='ok', tail=1.65), dict(id='o', mood='ok', tail=2.5), dict(id='k', mood='ok', tail=2.3)] + koniec('Toto si spôsobila *ty.'); skok = cas(S, 'k', 8)
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d; fk = zaver(at, G, 2)
    fx = [(at('a', .06), tuk, .8), (at('a', .3), tuk, .9), (at('b', 0), whoosh, .2), (at('b', .32), pop, .2), (at('b', 2.48), klik, .7), (at('b', 2.62), whoosh, .35), (at('c', .04), ding(784, 988), .3)]
    fx += [(at('o', .12 + i * .05), key(i), .28) for i in range(9)] + [(at('o', 1.98), klik, .7), (at('o', 2.12), whoosh, .35), (at('k', .1), pop, .25), (at('k', .97), ding(784, 988), .34)] + fk
    for k, d, tx, md in (('b', .85, 'Ehm, príloha?', 'sok'), ('c', .85, 'Hm.', 'smutok'), ('o', 1.2, 'Ehm!', 'sok')): y, *_ = talk(tx, md, 'kiks', 5); snd.append((at(k, d), y))
    build('z', 'reel9.html?n=z', tl, snd, fx, render=R, mus=0, song=pod(skok, tl, snd))
if 'p' in W:
    S = [dict(id='a', mood='podfuk', say='Hej, Adam.', lead=.5, tail=.765, nocap=1), dict(id='b', mood='ok', say='Keď *nič netreba:', tail=1.4), dict(id='c', mood='ok', say='Keď treba *zmluvu:', tail=1.55), dict(id='d', mood='ok', tail=2.3)] + koniec('Toto som spôsobil *ja.'); skok = cas(S, 'd', 2)
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d; fk = zaver(at, G)
    fx = [(0, buch, .4), (at('a', .22), glitch, .25), (at('a', .36), glitch, .2), (at('a', .44), pop, .2), (at('b', 0), whoosh, .2), (at('b', .3), motor(1.0), .22), (at('b', 1.36), ding(784, 1047), .16)] + [(at('c', x), motor(.17), .4) for x in (.35, .6, .85)]
    fx += [(at('c', 1.08), skrt, .7), (at('c', 1.12), buch, .6)] + [(at('c', 1.25 + i * .4), pip(311), .3) for i in range(3)] + [(at('d', .43), klik, .7), (at('d', .6), tuk, .9)] + [(at('d', x), skrt, .6) for x in (.85, 1.25, 1.65)] + fk
    build('p', 'reel9.html?n=p', tl, snd, fx, render=R, mus=0, song=pod(skok, tl, snd))
