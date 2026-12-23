"""Výroba reelov: python3 vyroba.py [norender] meno meno ... Hudba, strih a koniec sa ku každému prispôsobia samy.

Zápis reelu: dict(druh='p'|'z', meno='Mária', nadpis='Slúchadlá', n=čiarok spolu, m=nových, sceny=[m('b', dĺžka, 'Titulok so *zvýraznením.')],
zvuky={'b': [(čas od začiatku scény, zvuk, sila)]}, reci=[(scéna, čas, 'Kiksova veta', nálada)])
uvod='Telefonuješ v plnej kancelárii.' je veta pod oslovením. Úvod (a), veta kto to spôsobil (v) a zápisník (f) sa pridajú samy."""
import sys, fcntl
from zvuky import *
import engine, slucka as sl
SUB, Q, ZAC, UDER, PO, HL = 'suno/lazy.mp3', 60 / 104.95, 3.035, 12.2, .56, .6
KONIEC = 2.1  # dĺžka zápisníka
citanie = lambda s: round(min(3.9, max(2.9, len(s) / 18.5)), 2)  # koľko stojí úvod, aby sa stihol prečítať
_Y, _s = None, {}
def Y():
    global _Y
    if _Y is None: _Y = sl.nacitaj(SUB)
    return _Y
def skok(n):
    if n not in _s: _, A, B = sl.strihy(Y(), Q, ZAC, UDER, n)[0]; _s[n] = (A, sl.dolad(Y(), A, B))
    return _s[n]
def plan(u):
    """Najbližšia dĺžka hudby, ktorá nie je kratšia než u: skladá sa z opakovania frázy (8 dôb) a polovice taktu (2 doby)."""
    n = max(-2, int(np.ceil((u - .02 - (UDER - ZAC)) / Q / 2)) * 2); o = n // 8; z = n - 8 * o
    if z == 6: o += 1; z = -2
    S = [skok(8)] * o + [skok(2 if z > 0 else -2)] * abs(z // 2); return S, UDER - ZAC + sum(a - b for a, b in S)
m = lambda id, tail, say=None, **k: dict(id=id, mood='ok', tail=tail, **(dict(say=say) if say else {}), **k)
kl = lambda x, g=.6: (x, klik, g)
pis = lambda a, b: [(x, key(i), .24) for i, x in enumerate(np.arange(a, b, .085))]
bub = lambda x: (x, ding(784, 988), .26)
def veta(druh, meno, rod=None):
    return 'To som bol *ja.' if druh == 'p' else f"Za toto si môžeš *{'sama' if (rod or ('z' if meno == 'susedka' else 'm')) == 'z' else 'sám'}."
def urob(k, r, render=True, stranka='reely.html', natiahni=None, kratky=False):
    """Vyrobí k.mp4 podľa zápisu r. natiahni = id scén, ktoré smú niesť dorovnanie na hudbu (inak všetky rovnako).
    kratky = skúšobný koniec: bez „To som bol ja.“, Kiks si to zapíše rovno v scéne s pointou. Výstup je k-kratky.mp4."""
    dr, meno, sc, zv, z = r['druh'], r['meno'], r['sceny'], r.get('zvuky', {}), r['druh'] == 'z'; mm = r.get('m', 1)
    osl = f"Hej, {meno}. {r['uvod']}"
    S = [dict(id='a', mood='podfuk', say=osl, lead=.1, tail=.3, min=citanie(osl), nocap=1)] + [dict(x) for x in sc] + [dict(id='v', mood='kamen', say=veta(dr, meno, r.get('rod')), lead=.05, tail=.7, min=0, fs=84 if dr == 'p' else 68), dict(id='f', mood='podfuk', say='Zapisujem si.', lead=.05, tail=.3, min=KONIEC, fs=116)]
    if kratky: S.pop(-2); S[-1].update(lead=.02, tail=.2, min=1.15)
    tl, _ = timeline([dict(x) for x in S]); f = next(x['start'] for x in tl['segs'] if x['id'] == 'f'); sk, u = plan(f + PO); d = u - PO - f
    niesu = [x for x in S[1:-1 if kratky else -2] if not natiahni or x['id'] in natiahni]
    for x in niesu: x['tail'] += d / len(niesu); x['min'] = 0
    for _ in range(3): tl, snd = timeline([dict(x) for x in S]); e = u - PO - next(x['start'] for x in tl['segs'] if x['id'] == 'f'); niesu[-1]['tail'] += e
    tl, snd = timeline(S); G = {s['id']: s for s in tl['segs']}; at = lambda q, d=0: G[q]['start'] + d; tl.update(druh=dr, meno=meno, uvod=r['uvod'], nazov=r['nadpis'], n=r['n'], m=mm, scenar=r.get('scenar'), kratky=kratky)
    fx = ([(at('a', .06), tuk, .8), (at('a', .3), tuk, .9)] if z else [(0, buch, .4), (at('a', .12), glitch, .22), (at('a', .26), glitch, .18), (at('a', .24), pop, .2)]) + [(at(q, x), y, g) for q, l in zv.items() for x, y, g in l] + [(at('f', .02), pop, .2)] + [(at('f', .24 + i * .17), skrt, .5) for i in range(mm)]
    for q, x, tx, md in r.get('reci', []): y, *_ = talk(tx, md, 'kiks', 5); snd.append((at(q, x), y))
    y = sl.zloz(Y(), ZAC, sk, tl['total']); V = np.zeros(len(y))
    for a0, v in snd: a = int(a0 * SR); b = min(len(V), a + len(v)); V[a:b] += v[:b - a] * .8
    e = np.clip(np.convolve(np.abs(V), np.ones(2205) / 2205, 'same') / .05, 0, 1)[:, None]; y = (y - np.stack([sosfilt(butter(2, [450, 2400], 'band', fs=SR, output='sos'), y[:, c]) for c in (0, 1)], 1) * e * .55) * HL
    print(k, 'strihov', len(sk), 'úder', round(u - at('f'), 2), 's po Zapisujem si., scény +', round(d, 2), 'koniec trvá', round(tl['total'] - at('f' if kratky else 'v'), 2))
    n, adr = (k + '-kratky', f'{stranka}?n={k}&v=-kratky') if kratky else (k, f'{stranka}?n={k}')
    if render:
        with open('.render.lock', 'w') as zamok:  # naraz sa kreslí najviac jeden reel, aj keď výrobu spustí viac ľudí
            fcntl.flock(zamok, fcntl.LOCK_EX); build(n, adr, tl, snd, fx, render=True, mus=0, song=y)
    else: build(n, adr, tl, snd, fx, render=False, mus=0, song=y)
    return tl
if __name__ == '__main__':
    from reely import R
    for k in [a for a in sys.argv[1:] if a in R] or list(R): urob(k, R[k], 'norender' not in sys.argv, natiahni=R[k].get('natiahni'), kratky='kratky' in sys.argv)
