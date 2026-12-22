"""Výroba všetkých reelov: python3 vyroba.py [norender] meno meno ... Hudba sa ku každému prispôsobí sama."""
import sys; from engine import *; import slucka as sl
src = open('make14.py').read().split('\n'); i = next(k for k, l in enumerate(src) if l.startswith('def cat(')); j = next(k for k, l in enumerate(src) if l.startswith('# stály koniec'))
exec('\n'.join(src[i:j]))  # spoločné zvuky: pop, klik, whoosh, ding...
SUB, Q, ZAC, UDER, PO, HL = 'suno/lazy.mp3', 60 / 104.95, 3.035, 12.2, .72, .6; TF = 2.5
Y = sl.nacitaj(SUB); _s = {}
def skok(n):
    if n not in _s: _, A, B = sl.strihy(Y, Q, ZAC, UDER, n)[0]; _s[n] = (A, sl.dolad(Y, A, B))
    return _s[n]
def plan(u):
    """Najbližšia dĺžka hudby, ktorá nie je kratšia než u: skladá sa z opakovania frázy (8 dôb) a polovice taktu (2 doby)."""
    n = max(-2, int(np.ceil((u - .02 - (UDER - ZAC)) / Q / 2)) * 2); o = n // 8; z = n - 8 * o
    if z == 6: o += 1; z = -2
    S = [skok(8)] * o + [skok(2 if z > 0 else -2)] * abs(z // 2); return S, UDER - ZAC + sum(a - b for a, b in S)
huu = slide(150, 390, .75, .3); huu = np.concatenate([huu * np.linspace(0, 1, len(huu)) ** .5, slide(390, 210, .8, .4)]); huu = add(huu, .4 * np.roll(huu, 900)); cvak = noise(.05, 1500, 7000, 60)
zvon = lambda: np.concatenate([add(tone(1180, .055, 9, (1, .3)), tone(1480, .055, 9, (1, .3)) * .5) if k % 2 else tone(1480, .055, 9, (1, .3)) for k in range(10)]); bzz = noise(.32, 120, 420, 1.5) * np.sign(np.sin(2 * np.pi * 27 * np.arange(int(.32 * SR)) / SR)); vyp = slide(900, 120, .3, 6)
bu = lambda: add(slide(190, 95, .7, 1.2), slide(380, 190, .7, 1.6) * .5)
m = lambda id, tail, say=None, **k: dict(id=id, mood='ok', tail=tail, **(dict(say=say) if say else {}), **k)
kl = lambda x, g=.6: (x, klik, g)
pis = lambda a, b: [(x, key(i), .24) for i, x in enumerate(np.arange(a, b, .085))]
bub = lambda x: (x, ding(784, 988), .26)
# meno: (druh, oslovenie, nadpis v zápisníku, čiarok spolu, nových, scény, zvuky {scéna: [(čas, zvuk, sila)]}, Kiksove poznámky [(scéna, čas, text, nálada)])
R = dict(
 maria=('p', 'Mária', 'Slúchadlá', 4, 1, [m('b', 1.6, 'V tichej *čakárni:'), m('c', 2.7), m('d', 2.6)], dict(b=[(.0, whoosh, .2)], c=[(.45, pop, .5), (.72, huu, .55)], d=[bub(.25), (1.2, huu, .22)]), []),
 zly=('z', 'sused', 'Zlý príjemca', 6, 1, [m('b', 2.0, 'Píšeš *kamarátovi:'), m('c', 2.4), m('d', 2.0), m('e', 2.7)], dict(b=[(0, whoosh, .2)] + pis(.35, 1.35) + [kl(1.98)], c=[(0, whoosh, .35), (.3, buch, .35)], d=[kl(.66), (.78, whoosh, .25)], e=[bub(.1)]), [('c', .65, 'Ehm, to je šéf.', 'sok')]),
 budik=('z', 'sused', 'Budík', 8, 3, [m('b', 3.2, 'Máš tri *budíky:'), m('c', 1.7), m('d', 2.2, 'Na *zajtra:')], dict(b=[(x, zvon(), .16) for x in (.5, 1.45, 2.4)] + [kl(x) for x in (1.08, 2.03, 2.98)], c=[(0, buch, .5)], d=[kl(.7), (.8, pop, .35), (1.0, zvon(), .1)]), []),
 peter=('p', 'Peter', 'Oprava textu', 7, 1, [m('b', 1.5, 'Píšeš *šéfovi:'), m('c', 2.2), m('d', 3.4)], dict(b=[(0, whoosh, .2)] + pis(.35, 1.15), c=[(.1, pop, .25), (.5, skrt, .6), (.95, tuk, .8), (1.1, ding(988), .2)], d=[(0, whoosh, .3), bub(.95)]), []),
 jozef=('p', 'Jozef', 'Navigácia', 5, 1, [m('b', 1.6, 'Ideš na *svadbu:'), m('c', 2.0), m('d', 1.9), m('e', 2.6)], dict(b=[(0, whoosh, .2), (.3, motor(1.6), .12)], c=[(.1, pop, .3), (.5, skrt, .7), (.75, motor(1.0), .16)], d=[(0, motor(.65), .3), (.68, skrt, .6), (.95, bu(), .5)], e=[bub(.1), (.9, pop, .3)]), []),
 mikrofon=('z', 'susedka', 'Mikrofón', 7, 1, [m('b', 2.4, 'Hovoríš už *tri minúty.'), m('c', 3.2), m('d', 2.2)], dict(b=[(0, whoosh, .2)], c=[kl(.95, .8), (1.05, ding(784, 1175), .2), (1.55, pop, .3)], d=[(0, whoosh, .2), (.45, buch, .5)]), [('b', 1.3, 'Ehm, mikrofón?', 'sok')]),
 anna=('p', 'Anna', 'Semafory', 3, 1, [m('b', 1.5, 'Označ všetky *semafory.'), m('c', 2.4), m('d', 1.9), m('e', 2.4)], dict(b=[(0, whoosh, .2)] + [kl(x, .5) for x in (.7, .95, 1.2)], c=[(.05, pop, .25), (.5, skrt, .7), (1.05, pip(233, .2), .4), (1.75, pip(233, .2), .4)], d=[(.05, pip(185, .35), .5)], e=[kl(.95, .8), (1.15, ding(784, 988, 1175), .28)]), []),
 spat=('z', 'susedka', 'Idem spať', 9, 1, [m('b', 2.0, 'Píšeš *Jane:'), m('c', 2.9), m('d', 2.5)], dict(b=[(.45, pop, .3), (1.0, pop, .3)], c=[(0, whoosh, .25), (.25, whoosh, .2), (1.45, buch, .55), (1.47, pop, .5)], d=[bub(.2)]), [('c', 1.72, 'Ehm!', 'sok')]),
 nina=('p', 'Nina', 'Aktualizácia', 6, 1, [m('b', 1.9, 'Ukazuješ *výsledky:'), m('c', 1.8), m('d', 1.8), m('e', 2.7)], dict(b=[(0, whoosh, .2), (.7, skrt, .35)], c=[(x, skrt, .35) for x in (.2, .7, 1.2)], d=[(0, whoosh, .5), (.2, buch, .7), (.3, ding(523, 659), .2)], e=[bub(.35)]), []),
 macka=('z', 'sused', 'Mačka', 8, 1, [m('b', 1.9, 'Musíš *mazať.'), m('c', 2.4), m('d', 3.0)], dict(b=[(0, whoosh, .2)], c=[(x, tuk, .25) for x in (.32, .64, .96, 1.28)] + [kl(1.6, .7), (1.7, whoosh, .3)], d=[(.6, pop, .3)] + [(1.05 + i * .13, cvak, .5) for i in range(10)]), []),
 zuzana=('p', 'Zuzana', 'Hovor z vrecka', 4, 1, [m('b', 1.6, 'Ideš na *prechádzku:'), m('c', 2.0), m('d', 2.4), m('e', 2.5)], dict(b=[(x, tuk, .3) for x in (.3, .9, 1.5)], c=[(0, whoosh, .25), (.35, pop, .3), kl(1.15, .8), (1.35, tone(425, .5, 1), .16)], d=[(x, tuk, .3) for x in (.3, .9, 1.5, 2.1)] + [(.15 + i * .1, key(i), .12) for i in range(18)], e=[bub(.15)]), []),
 karty=('z', 'susedka', '46 kariet', 6, 1, [m('b', 1.9, 'Niekde hrá *hudba.'), m('c', 2.5), m('d', 1.5, 'Hudba hrá *ďalej.'), m('e', 2.5)], dict(b=[(0, whoosh, .2), kl(1.6)], c=[(.35 + i * .13, cvak, .4) for i in range(15)], d=[(0, tuk, .3)], e=[(.1, whoosh, .35), (.3, pop, .4)]), []),
 kod=('z', 'sused', 'Kód z SMS', 7, 1, [m('b', 1.6, 'Príde ti *kód:'), m('c', 2.9), m('d', 2.3), m('e', 2.7, 'Konečne si ho *pamätáš.')], dict(b=[(.2, ding(784, 988), .14)], c=[(k * .95 + x, key(i), .3) for k in range(3) for i, x in enumerate((.16, .32))] + [(k * .95 + .72, pip(233, .14), .3) for k in range(3)], d=[bub(.1), bub(.9)], e=[(.5 + i * .15, key(i), .3) for i in range(6)] + [(1.75, pip(185, .35), .5)]), [('c', 2.3, 'Hm.', 'smutok')]),
 jan=('p', 'Ján', 'Batéria', 8, 1, [m('b', 1.9, 'Doma vydrží *celý večer:'), m('c', 2.4, 'V *autobuse:'), m('d', 2.6)], dict(b=[(.3 + i * .3, tuk, .25) for i in range(5)], c=[(0, whoosh, .2), (1.33, vyp, .4), (1.42, pop, .4)], d=[bub(.2)]), []))
def urob(k, render):
    dr, meno, naz, n, mm, sc, zv, rec = R[k]; z = dr == 'z'; ty = 'spôsobila' if meno == 'susedka' else 'spôsobil'
    S = [dict(id='a', mood='podfuk', say=f'Hej, {meno}.', lead=.5, tail=.67, nocap=1)] + [dict(x) for x in sc] + [dict(id='v', mood='kamen', say=f'Toto si {ty} *ty.' if z else 'Toto som spôsobil *ja.', tail=.5, min=0), dict(id='f', mood='podfuk', say='Zapisujem si.', tail=TF - .63, fs=116)]
    tl, _ = timeline([dict(x) for x in S]); f = next(x['start'] for x in tl['segs'] if x['id'] == 'f'); d0 = tl['segs'][0]['end']; S[0]['tail'] += 3 * Q - d0; f += 3 * Q - d0; sk, u = plan(f + PO); d = u - PO - f
    for x in S[1:-2]: x['tail'] += d / len(sc); x['min'] = 0
    # scény s textom môže držať minimum na prečítanie, preto sa zvyšok doladí na poslednej scéne
    for _ in range(3): tl, snd = timeline([dict(x) for x in S]); e = u - PO - next(x['start'] for x in tl['segs'] if x['id'] == 'f'); S[-3]['tail'] += e
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda q, d=0: G[q]['start'] + d; tl.update(druh=dr, meno=meno, nazov=naz, n=n, m=mm)
    fx = ([(at('a', .06), tuk, .8), (at('a', .3), tuk, .9)] if z else [(0, buch, .4), (at('a', .22), glitch, .25), (at('a', .36), glitch, .2), (at('a', .44), pop, .2)]) + [(at(q, x), y, g) for q, l in zv.items() for x, y, g in l] + [(at('f', .02), pop, .2)] + [(at('f', .34 + i * .27), skrt, .5) for i in range(mm)]
    for q, x, tx, md in rec: y, *_ = talk(tx, md, 'kiks', 5); snd.append((at(q, x), y))
    y = sl.zloz(Y, ZAC, sk, tl['total']); V = np.zeros(len(y))
    for a0, v in snd: a = int(a0 * SR); b = min(len(V), a + len(v)); V[a:b] += v[:b - a] * .8
    e = np.clip(np.convolve(np.abs(V), np.ones(2205) / 2205, 'same') / .05, 0, 1)[:, None]; y = (y - np.stack([sosfilt(butter(2, [450, 2400], 'band', fs=SR, output='sos'), y[:, c]) for c in (0, 1)], 1) * e * .55) * HL
    print(k, 'strihov', len(sk), 'úder', round(u - at('f'), 2), 's po Zapisujem si., scény +', round(d, 2)); build(k, f'reely.html?n={k}', tl, snd, fx, render=render, mus=0, song=y)
if __name__ == '__main__':
    for k in [a for a in sys.argv[1:] if a in R] or list(R): urob(k, 'norender' not in sys.argv)
