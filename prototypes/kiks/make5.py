import sys; from engine import *
R = 'norender' not in sys.argv; W = [a for a in sys.argv[1:] if a in ('rz', 'rp')]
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
if 'rz' in W:
    S = [dict(id='a', mood='podfuk', say='Hej, susedka.', lead=.52, tail=.35, nocap=1), dict(id='b', mood='ok', tail=2.15), dict(id='c', mood='ok', say='Mail odišiel bez_prílohy.', tail=.4), dict(id='d', mood='podfuk', say='Šiesty_raz tento mesiac.', tail=.6), dict(id='e', mood='podfuk', say='Ja som chyba.', tail=.45, fs=104),
         dict(id='f', mood='smiech', say='Ale toto by sa nestalo ani_mne.', tail=.5), dict(id='g', mood='ok', tail=1.7), dict(id='h', mood='ok', tail=.7), dict(id='i', mood='podfuk', say='Zapisujem si.', tail=1.25, fs=104)]
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d
    fx = [(at('a', .06), tuk, 1.), (at('a', .3), tuk, 1.1)] + [(at('b', .1 + i * .062), key(i), .3) for i in range(14)] + [(at('g', .05 + i * .055), key(i), .3) for i in range(13)]
    fx += [(at('b', 1.17), klik, .6), (at('b', 1.27), whoosh, .35), (at('b', 1.67), pop, .2), (at('d', .55), skrt, .42), (at('e'), glitch, .2), (at('f', .1), ding(988, 1319), .12), (at('g', .97), klik, .6), (at('g', 1.07), whoosh, .35), (at('i', .5), skrt, .42), (at('i', 1.0), podpis, .4)]
    build('rz', 'reel5.html?n=rz', tl, snd, fx, (at('g', .9), at('i', .45)), bpm=92, render=R, mus=B_Z)
if 'rp' in W:
    S = [dict(id='a', mood='podfuk', say='Hej, Adam.', lead=.62, tail=.5, nocap=1), dict(id='b', mood='ok', say='Tlačiareň vie, kedy sa ponáhľaš.', tail=.7), dict(id='c', mood='podfuk', say='Povedal som jej to_ja.', tail=.5), dict(id='d', mood='ok', tail=1.35), dict(id='e', mood='smiech', say='Nie je zač.', tail=1.35, fs=104)]
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d; motor = lambda d: add(noise(d, 300, 1900, 3) * .8, sq(74, d, 3) * .5)
    fx = [(0, buch, .5), (at('a', .22), glitch, .35), (at('a', .36), glitch, .3), (at('a', .44), pop, .25)] + [(at('b', x), motor(.2), .55) for x in (.05, .42, .79)] + [(at('b', 1.16), skrt, .4), (at('b', 1.2), tuk, .5)]
    fx += [(at('d', .35), whoosh, .4), (at('d', .66), tuk, .9), (at('d', .8), pop, .2), (at('e', .75), podpis, .42)]
    build('rp', 'reel5.html?n=rp', tl, snd, fx, (at('d', .3), at('e', .05)), bpm=108, render=R, mus=B_P)
