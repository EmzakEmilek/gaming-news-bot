import sys; from engine import *; import skladba as sk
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
koniec = lambda veta: [dict(id='v', mood='kamen', say=veta, tail=.5, min=0), dict(id='f', mood='podfuk', say='Zapisujem si.', tail=5 * sk.D + .25 - .63, fs=116)]
def zaver(at, G, m=1): return [(at('f', .02), pop, .25)] + [(at('f', .34 + i * .27), skrt, .55) for i in range(m)]
if 'z' in W:
    S = [dict(id='a', mood='podfuk', say='Hej, susedka.', lead=.56, tail=.31, nocap=1), dict(id='b', mood='ok', tail=3.6), dict(id='c', mood='ok', tail=1.65), dict(id='o', mood='ok', tail=2.5), dict(id='k', mood='ok', tail=2.3)] + koniec('Toto si spôsobila *ty.')
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d; fk = zaver(at, G, 2)
    fx = [(at('a', .06), tuk, 1.), (at('a', .3), tuk, 1.1), (at('b', 0), whoosh, .25), (at('b', .32), pop, .22), (at('b', 2.48), klik, .7), (at('b', 2.62), whoosh, .4), (at('c', .04), ding(784, 988), .3)]
    fx += [(at('o', .12 + i * .05), key(i), .3) for i in range(9)] + [(at('o', 1.98), klik, .7), (at('o', 2.12), whoosh, .4), (at('k', .1), pop, .25), (at('k', .97), ding(784, 988), .34)] + fk
    for k, d, tx, md in (('b', .8, 'Ehm, príloha?', 'sok'), ('c', .85, 'Hm.', 'smutok'), ('o', 1.25, 'Ehm!', 'sok')): y, *_ = talk(tx, md, 'kiks', 5); snd.append((at(k, d), y))
    g = sk.D0 - sk.ZAC; s1 = g + 7 * sk.D; Gz = dict(stop1=s1, start2=at('o'), stop2=at('o') + 4 * sk.D, vrchol=at('f')); print('z: prvé ticho', round(s1, 2), '= b +', round(s1 - at('b'), 2), '| b na dobe', round((at('b') - g) / sk.D, 2))
    build('z', 'reel9.html?n=z', tl, snd, fx, render=R, mus=0, song=sk.stopa('z', tl['total'], Gz) * .72)
if 'p' in W:
    S = [dict(id='a', mood='podfuk', say='Hej, Adam.', lead=.56, tail=.679, nocap=1), dict(id='b', mood='ok', say='Keď *nič netreba:', tail=4 * sk.D - .63), dict(id='c', mood='ok', say='Keď treba *zmluvu:', tail=1.5), dict(id='d', mood='ok', tail=2.15)] + koniec('Toto som spôsobil *ja.')
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d; fk = zaver(at, G)
    fx = [(0, buch, .5), (at('a', .22), glitch, .35), (at('a', .36), glitch, .3), (at('a', .44), pop, .25), (at('b', 0), whoosh, .25), (at('b', .3), motor(1.0), .3), (at('b', 1.36), ding(784, 1047), .2)] + [(at('c', x), motor(.17), .5) for x in (.35, .6, .85)]
    fx += [(at('c', 1.08), skrt, .7), (at('c', 1.12), buch, .6)] + [(at('c', 1.25 + i * .4), pip(311), .35) for i in range(3)] + [(at('d', .43), klik, .7), (at('d', .6), tuk, .9)] + [(at('d', x), skrt, .6) for x in (.85, 1.25, 1.65)] + fk
    g = sk.D0 - sk.ZAC; s1 = g + 8 * sk.D; print('p: zaseknutie', round(s1, 2), '= c +', round(s1 - at('c'), 2), '| b, c na dobe', round((at('b') - g) / sk.D, 2), round((at('c') - g) / sk.D, 2))
    build('p', 'reel9.html?n=p', tl, snd, fx, render=R, mus=0, song=sk.stopa('p', tl['total'], dict(stop1=s1, vrchol=at('f'))) * .72)
