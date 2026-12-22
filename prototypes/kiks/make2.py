import sys; from engine import *
R = 'norender' not in sys.argv; W = [a for a in sys.argv[1:] if a in ('r1', 'r2', 'hl')]
if 'r1' in W:
    S = [dict(id='a', bg='butter', mood='posadnutost', say='Nový Final Fantasy chce *250_GB.', now=4, free=12, tail=.75, note='Final Fantasy VII Revelation, PC verzia'),
         dict(id='b', bg='pink', mood='nervy', say='Ja mám *12.', free=12, tail=.6), dict(id='c', bg='mint', mood='radost', say='Zmazal som fotky z dovolenky.', free=12, freeTo=40, freeAt=1.3, tail=.3),
         dict(id='d', mood='drzy', say='Zmazal som Windows.', free=40, freeTo=96, freeAt=.6, tail=.6), dict(id='e', bg='lilac', mood='nervy', say='Chýba už len *154_GB.', free=96, tail=1.35),
         dict(id='x', bg='lilac', mood='nervy', free=96, freeTo=250, freeAt=1.3, tail=1.75), dict(id='f', bg='sky', mood='radost', say='Pošli to kamošovi, čo má plný disk.', free=250, lead=1.05, tail=1.7, fs=74)]
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d; T = at('a', G['a']['w'][4])
    thud = add(tone(62, .5, 9) * 1.2, slide(170, 45, .3, 9), noise(.25, 200, 2500, 16) * .6); x = np.arange(int(.6 * SR)) / SR
    gl = sosfilt(butter(2, 3500, 'low', fs=SR, output='sos'), np.sign(np.sin(2 * np.pi * np.cumsum(700 * np.exp(-3 * x) * (1 + .5 * np.sign(np.sin(2 * np.pi * 24 * x)))) / SR)) * np.exp(-3 * x))
    fx = [(T - .02, thud, .7), (at('c', .35), slide(500, 1300, .3, 5), .12), (at('c', 1.3), add(noise(.16, 400, 4000, 20), tone(140, .2, 16)), .4), (at('d'), add(tone(220, .6, 5), tone(277, .6, 5)), .2), (at('e', G['e']['said'] + .25), tone(880, .25, 12), .2),
          (at('x', .94), add(noise(.03, 1500, 8000, 90), tone(1700, .04, 70)), .6), (at('x', 1.0), gl, .16), (at('f', .8), slide(300, 900, .2, 6), .22)] + [(at('f', .85 + j * .08), tone(f, .5, 7), .14) for j, f in enumerate((523, 659, 784, 1047))]
    build('r1', 'reel2.html?n=r1', tl, snd, fx, (at('x'), at('f', .8)), render=R)
if 'r2' in W:
    S = [dict(id='a', mood='pokoj', say='Dnes zadarmo na Epicu: *Dungeon_Clawler', now=99, tail=.7, fs=66), dict(id='b', mood='nervy', say='Bojuješ tým, čo vytiahneš žeriavom.', tail=.35),
         dict(id='c', mood='sok', tail=1.45), dict(id='d', mood='nervy', say='Hru si zober. Mňa nechaj.', tail=.6), dict(id='d2', mood='pokoj', say='Máš čas do zajtra *17:00.', tail=.3), dict(id='e', mood='drzy', say='Ďalšiu ti postrážim. Sleduj_ma.', tail=1.6)]
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda k, d=0: G[k]['start'] + d
    mot = add(tone(92, 1.5, .6, (1, .6, .4, .2)) * .5, noise(1.5, 300, 900, .6) * .12)
    fx = [(at('b', .5), mot * np.minimum(1, np.arange(len(mot))[::-1] / 6000), .35), (at('c', .2), add(noise(.08, 900, 6000, 40), tone(300, .15, 20)), .5), (at('c', .26), slide(700, 1500, .3, 4), .22), (at('c', .35), mot[:SR] * np.minimum(1, np.arange(SR)[::-1] / 6000), .3)]
    build('r2', 'reel2.html?n=r2', tl, snd, fx, bpm=112, render=R)
if 'hl' in W:
    S = [dict(id=s, style=s, bg=b, mood='radost', say=n, tail=.2, now=99, fs=104) for s, b, n in (('bublinky', 'sky', '1. Bublinky'), ('cvrcek', 'mint', '2. Cvrček'), ('mrmlanie', 'lilac', '3. Mrmlanie'))]
    tl, snd = timeline(S); snd = []; t = 0
    for i, (s, l) in enumerate(zip(tl['segs'], tl['lines'])):
        y, v, w, d = talk('Ahoj, ja som Kiks. Dnes je niečo zadarmo! Čo mám robiť?', 'radost', s['style'], 4); s['start'] = t; l.update(t0=t + .35, dur=d, vis=v); snd.append((t + .35, y)); t += d + .9; s['end'] = t
    tl['total'] = t; build('hl', 'reel2.html?n=hl', tl, snd, render=R, mus=0)
