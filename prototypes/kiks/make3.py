import sys; from engine import *
R = 'norender' not in sys.argv; W = [a for a in sys.argv[1:] if a in ('v1', 'v2', 'hl')]
pop = add(slide(420, 900, .07, 12), noise(.03, 1500, 7000, 90) * .4); zip_ = add(slide(300, 1500, .16, 8) * .5, noise(.12, 900, 6000, 20) * .3)
glitch = np.concatenate([np.sign(np.sin(2 * np.pi * f * np.arange(int(.022 * SR)) / SR)) * g for f, g in ((880, 1), (220, .7), (1320, .8), (330, .5))]); glitch = sosfilt(butter(2, 4200, 'low', fs=SR, output='sos'), glitch)
klik = add(noise(.04, 900, 5000, 70), tone(240, .12, 26)); ding = lambda *fs: add(*[np.concatenate([np.zeros(int(i * .07 * SR)), tone(f, .55, 6, (1, .15, .08))]) for i, f in enumerate(fs)])
if 'v1' in W:
    S = [dict(id='a', ticho=1, mood='ok', say='Prečo sa to vždy zasekne na_99_%?', tail=.2, fs=96), dict(id='b', mood='podfuk', say='Lebo to posledné percento mám ja.', tail=.75, lead=.3),
         dict(id='c', mood='smiech', say='Dobre, tu_máš.', tail=1.5), dict(id='d', mood='sok', tail=1.15), dict(id='d2', mood='podfuk', say='Toto už nie_som_ja.', tail=.6, fs=78), dict(id='e', mood='ok', say='Pošli to kamošovi, čo stále niečo sťahuje.', tail=1.5, fs=76)]
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d; c = G['c']['w'][1]
    fx = [(at('b'), glitch, .22), (at('b', .32), zip_, .5), (at('c', c + .53), klik, .6), (at('c', c + .58), ding(659, 784, 1047), .2), (at('d', .08), slide(700, 110, .4, 3), .22), (at('d', .5), glitch, .15), (at('d2'), pop, .2), (at('e'), pop, .2)]
    build('v1', 'reel3.html?n=v1', tl, snd, fx, (at('d'), at('d2')), render=R)
if 'v2' in W:
    S = [dict(id='a', ticho=1, mood='ok', say='Hra za_0_€. Chyba v_cene?', tail=.2, fs=104), dict(id='b', mood='podfuk', say='Nie. Chyba som ja.', lead=.3, tail=.4), dict(id='c', mood='smiech', say='Toto je darček.', tail=.4), dict(id='d', mood='ok', say='Dungeon_Clawler je dnes zadarmo na_Epicu.', tail=.4),
         dict(id='e', mood='ok', say='Zbrane v_hre lovíš ako hračky z_automatu.', tail=.5, fs=76), dict(id='f', mood='namaha', say='Vezmi si ju do_zajtra.', tail=.5, fs=76), dict(id='g', mood='smiech', say='Sleduj ma. Hry_zadarmo hlásim hneď.', tail=1.5)]
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d
    fx = [(at('b'), glitch, .22), (at('c'), ding(784, 1047), .16), (at('d'), klik, .5), (at('e', .3), zip_, .35), (at('e', 1.15), klik, .5), (at('e', 2.1), ding(659, 988), .16), (at('f'), klik, .5), (at('g'), pop, .22), (at('g', .55), zip_, .35)]
    build('v2', 'reel3.html?n=v2', tl, snd, fx, bpm=108, render=R)
if 'hl' in W:
    S = [dict(id=s, style=s, mood='ok', say=n, tail=.2, fs=112) for s, n in (('kiks', '1. Pokazený'), ('drobcek', '2. Drobec'), ('textovka', '3. Textovka'))]
    tl, snd = timeline(S); snd = []; t = 0
    for s, l in zip(tl['segs'], tl['lines']):
        l['vis'] = []; s['start'] = t; t += .35; l['t0'] = t; t0 = t
        for txt, m in (('Prečo sa to vždy zasekne na 99 %?', 'ok'), ('Lebo to posledné percento mám ja.', 'podfuk'), ('Dobre, tu máš!', 'smiech')):
            y, v, w, d = talk(txt, m, s['style']); snd.append((t, y)); l['vis'] += [[a + t - t0, o] for a, o in v]; t += d + .3
        l['dur'] = t - t0; t += .35; s['end'] = t
    tl['total'] = t; build('hl', 'reel3.html?n=hl', tl, snd, render=R, mus=0)
