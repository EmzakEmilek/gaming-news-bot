"""Zo scenára urobí časový rozvrh: ktorá scéna trvá koľko, kedy sa v nej čo stane a aké má zvuky. Povie aj, prečo sa scenár vyrobiť nedá.
Čistý Python bez knižníc: server môže zavolať chyby(scenar) ešte pred výrobou."""
from __future__ import annotations

import re
import zlib

import skladac_katalog as sk
import skladac_scenar as sc

sk.nacitaj()
KONIEC, PO = 2.1, .56                                 # to isté, čo vyroba.py: zápisník, dozvuk hudby
KONIEC_KRATKY = 1.15                                  # zápisník pri koniec = kratky, tiež ako vo vyroba.py
FRAZA = 1.1435                                        # krok hudby, dve doby
HUDBA = [9.165 + FRAZA * k for k in range(-1, 5)]     # dĺžky, na ktoré sa dá skrátiť alebo predĺžiť hudba
NAJMENEJ, NAJVIAC = 11.7, 15.3                       # dĺžka reelu v sekundách
RYCHLO, POMALY = .66, 1.3                             # ako veľmi sa smie scéna zrýchliť a spomaliť
NAJMENEJ_KRATKY = 9.6                                 # pri kratšom konci je reel o krok hudby a kratší zápisník kratší
DLHY = 14.2                                           # dlhší reel sa berie, len keď by sa scény museli veľmi zrýchliť
PRVA = 1.3                                            # prvá scéna („ako to malo byť“) netrvá dlhšie, ak v nej nie je nič nové na čítanie
CELA = .22                                            # o koľko po začiatku pointy je veta celá na obraze (skladac.js: vyrok, nast)
ZNAKY = re.compile(r"[^\sA-Za-z0-9À-ÖØ-öø-ž.,:;!?…'\"„“”‚‘’()\[\]%&+\-=/#@*€°×²_|$§]")
NEVIDNO = ('kulisa', 'kiks', 'typ', 'ikona', 'akcia', 'stav', 'kto_pise')


def citanie(uvod: str) -> float:
    """Koľko stojí úvod, aby sa stihol prečítať. To isté, čo vyroba.py."""
    return round(min(3.9, max(2.9, len(uvod) / 18.5)), 2)


def rec(text: str, nalada: str = 'ok') -> float:
    """Dĺžka Kiksovej reči: ten istý výpočet ako hlas.plan, len bez zvuku."""
    tempo = {'ok': 1, 'podfuk': .94}.get(nalada, 1)
    st, t, e = 1 / (11.5 * tempo), 0.0, 0.0
    slova = [(w, max(1, min(5, round(len(re.sub(r'[\W\d_]', '', w)) / 2.4) + len(re.sub(r'\D', '', w))))) for w in text.split()]
    zostava = sum(n for _, n in slova)
    for w, n in slova:
        for k in range(n):
            t += st * (.92 + (zlib.crc32((w.lower() + str(k)).encode()) >> 16) % 100 / 620) * (1.45 if zostava == 1 else 1)
            e, zostava = t, zostava - 1
        t += st * (2.6 if w[-1] in '.?!…' else 1.5 if w[-1] in ',:' else .35)
    return e


def uprav(x):
    """Zjednotí medzery a zalomenia, aby text od AI nerozbil kresbu."""
    if isinstance(x, str):
        return re.sub(r'\s+', ' ', x).strip()
    if isinstance(x, list):
        return [uprav(v) for v in x]
    return {k: uprav(v) for k, v in x.items()} if isinstance(x, dict) else x


def v_medziach(p: dict, polia: dict) -> dict:
    """Čísla mimo rozsahu z katalógu pritiahne na okraj."""
    return {k: max(polia[k].get('minimum', v), min(polia[k].get('maximum', v), v)) if isinstance(v, (int, float)) and not isinstance(v, bool) and k in polia else v
            for k, v in p.items()}


def cin(p: dict) -> str:
    """Čo Kiks urobí rukou, prázdne keď len pozerá."""
    return p.get('kiks', '') if p.get('kiks') in sk.AKCIE[p['kulisa']] else ''


def priprav(p: dict) -> dict:
    """Kulisa zo scenára + jej časy a zvuky (kľúče z, d0, zvuky)."""
    meno = p['kulisa']
    p = v_medziach(p, sk.KATALOG[meno]['polia'])
    c = sk.CASY[meno](p, cin(p))
    return dict(p, z=dict(vstup=c.vstup, akcie=c.akcie), d0=round(max(1.1, c.d), 3), zvuky=c.zvuky)


def texty_s_miestom(x, kde=''):
    if isinstance(x, str):
        yield kde, x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in NEVIDNO:
                yield from texty_s_miestom(v, f'{kde}.{k}' if kde else k)
    elif isinstance(x, list):
        for i, v in enumerate(x, 1):
            yield from texty_s_miestom(v, f'{kde} {i}')


def _kiks_chyby(s: dict, kulisy: list[tuple[str, dict]]) -> list[str]:
    out = []
    for kde, p in kulisy:
        akt = cin(p)
        if akt and s['druh'] == 'z':
            out.append(f'{kde}.kiks: v Zázname sa Kiks len pozerá, „{akt}“ patrí do Priznania')
        for pole in sk.TREBA[p['kulisa']].get(akt, []):
            if p.get(pole) in (None, '', [], False):
                out.append(f'{kde}.{pole}: chýba, treba ho pri kiks = {akt}')
    if s['druh'] == 'p' and s['format'] == 'reel' and not any(cin(p) for _, p in kulisy):
        moze = sorted({p['kulisa'] for _, p in kulisy if sk.AKCIE[p['kulisa']]})
        out.append('sceny: v Priznaní musí Kiks aspoň v jednej scéne niečo urobiť rukou (pole kiks)' + (f', dá sa v kulisách {", ".join(moze)}' if moze else ''))
    return out


def chyby(s) -> list[str]:
    """Všetky dôvody, prečo sa scenár nedá vyrobiť. Prázdny zoznam = vyrobí sa."""
    s = uprav(s)
    out = sc.skontroluj(s)
    if out:
        return out
    obr = s['format'] == 'obrazok'
    kulisy = [('obrazok', s['obrazok'])] if obr else [(f'scena {i}', p) for i, p in enumerate(s['sceny'], 1)]
    out = _kiks_chyby(s, kulisy)
    if not obr and cin(s['vec']):
        out.append('vec.kiks: v úvode Kiks ešte nič nerobí')
    casti = {k: s.get(k) for k in ('meno', 'nadpis', 'riadok', 'vec', 'obrazok', 'pointa')} | {f'scena {i}': p for i, p in enumerate(s.get('sceny') or [], 1)}
    for kde, t in texty_s_miestom({k: v for k, v in casti.items() if v}):
        zle = sorted(set(ZNAKY.findall(t)))
        if zle:
            out.append(f'{kde}: písmo nemá znak {" ".join(zle)}')
        elif not re.search(r'\w', t) and t:
            out.append(f'{kde}: v texte nie je žiadne slovo')
    return out or ([] if obr else rozvrh(s)['chyby'])


def pointa_stoji(p: dict) -> tuple[float, float]:
    """(koľko má veta pointy stáť, najviac): od chvíle, keď je celá na obraze, po titulok „To som bol ja.“. Tam ostáva ďalej, dočíta sa aj pod ním."""
    naj = 2.6 if len(p['text']) > 30 else 2.3
    return min(naj, 1.7 + .12 * len(p['text'].split())), naj


def _strop_prvej(p: dict, vec: dict) -> float:
    """Prvá scéna ukáže, ako to malo byť, a ide sa ďalej. Dlhšia smie byť, len keď v nej Kiks niečo robí, keď je to iná hlasovka než v úvode alebo keď pribudol text, ktorý v úvode nebol."""
    if cin(p) or p['kulisa'] == 'hlasovka' != vec['kulisa']:
        return POMALY * p['d0']
    stare = {w for _, t in texty_s_miestom(vec) for w in t.lower().split()}
    nove = [w for k, t in texty_s_miestom({k: v for k, v in p.items() if k not in ('z', 'zvuky', 'titulok')}) for w in t.lower().split() if w not in stare]
    return max(PRVA, p['naj'], min(p['d0'] * POMALY, .5 + .25 * len(nove)))


def klucova(sceny: list[dict]) -> int:
    """Scéna, na ktorej vtip stojí: posledná, v ktorej Kiks niečo urobí, inak posledná pred pointou."""
    return max([i for i, p in enumerate(sceny) if cin(p)] or [len(sceny) - 1])


def _rozdel(sceny: list[dict], ciel: float) -> tuple[list[float], float] | None:
    """Rozdelí sekundy medzi scény: (dĺžky, koľko zvýšilo). Kľúčová sa skracuje najmenej a predlžuje najviac. None = nezmestia sa."""
    if sum(p['dole'] for p in sceny) > ciel + .02:
        return None
    kl, zaklad = klucova(sceny), sum(p['ideal'] for p in sceny)
    skrat = zaklad > ciel

    def dlzky(e):
        if skrat:
            return [max(p['dole'], p['ideal'] * (1 - e * (.5 if i == kl else 1))) for i, p in enumerate(sceny)]
        return [min(p['hore'], p['ideal'] * (1 + e * (1 if i == kl else .4))) for i, p in enumerate(sceny)]
    a, b = 0.0, 2.0
    for _ in range(40):
        e = (a + b) / 2
        if (sum(dlzky(e)) > ciel) == skrat:
            a = e
        else:
            b = e
    d = dlzky(b)
    return d, max(0.0, ciel - sum(d))


def medze(s: dict) -> tuple[float, float]:
    """(najmenej, najviac) sekúnd, koľko smie reel trvať."""
    return NAJMENEJ_KRATKY if s.get('koniec') == sc.KRATKY else NAJMENEJ, NAJVIAC


def rozvrh(s: dict) -> dict:
    """{'sceny': pripravené kulisy s dĺžkou d, 'pointa': dĺžka, 'stoji': koľko z nej veta stojí celá, 'celkom': sekundy, 'hudba': jej dĺžka, 'chyby': [...]}
    Pri koniec = kratky odpadne veta „To som bol ja.“ a hudba sa o krok skráti, čas po vete teda nedostanú scény. Rovnako dlhá ostane, len keď by sa do kratšej scény nezmestili."""
    s = uprav(s)
    kratky = s.get('koniec') == sc.KRATKY
    doteraz = rozvrh({k: v for k, v in s.items() if k != 'koniec'}) if kratky else None
    sceny = [priprav(p) for p in s['sceny']]
    for i, p in enumerate(sceny):
        t = (p.get('titulok') or '').replace('*', '')
        p['naj'] = max(rec(t) + .25, .45 + .2 * len(t.split())) if t else 0  # titulok sa musí stihnúť povedať aj prečítať
        p['dole'], p['ideal'], p['hore'] = max(RYCHLO * p['d0'], p['naj']), max(p['d0'], p['naj']), max(POMALY * p['d0'], p['naj'])
        if i == 0:
            p['hore'] = min(p['hore'], max(_strop_prvej(p, s['vec']), .58 * p['d0']))
            p['ideal'], p['dole'] = min(p['ideal'], p['hore']), min(p['dole'], p['hore'])
    kl = klucova(sceny)
    sceny[kl]['dole'] = max(sceny[kl]['dole'], 1.0)
    stoji, najviac = pointa_stoji(s['pointa'])
    uvod = f"{sc.oslovenie(s)} {s['riadok']}"
    a = max(citanie(uvod), .4 + rec(uvod, 'podfuk'))
    v = 0 if kratky else .75 + rec(sc.zaver(s).split('.')[0] + '.', 'kamen')
    zapisnik, najmenej = KONIEC_KRATKY if kratky else KONIEC, medze(s)[0]
    spolu, moznosti = sum(p['ideal'] for p in sceny), []
    strop = s.get('najviac')  # voliteľné: reel má byť kratší, napríklad 10 sekúnd
    strop = max(NAJMENEJ, min(NAJVIAC, strop)) if isinstance(strop, (int, float)) and not isinstance(strop, bool) else NAJVIAC
    for u in HUDBA if not kratky or doteraz['chyby'] else (doteraz['hudba'] - FRAZA, doteraz['hudba']):
        ciel, celkom = u - PO - a - v - CELA - stoji, u - PO + zapisnik
        if not najmenej - .05 <= celkom <= strop + .15 or ciel <= 0:
            continue
        r = _rozdel(sceny, ciel)
        if r:
            d, navyse = r
            k, vp = ciel / spolu, min(navyse, najviac - stoji)
            # scény sa radšej trochu spomalia, než zrýchlia; dlhší než DLHY sa berie len z núdze; keď je priveľa času, berie sa kratšia hudba
            cena = abs(k - 1) * (1 if k > 1 else 1.5) + .2 * max(0, celkom - DLHY) + 10 * (navyse - vp)
            moznosti.append((cena, u, d, celkom, stoji + vp, navyse - vp))
            if kratky and not doteraz['chyby']:
                break
    if not moznosti:
        dole = sum(p['dole'] for p in sceny) + CELA + stoji + a + v + zapisnik
        return dict(sceny=sceny, pointa=CELA + stoji, stoji=stoji, celkom=dole, chyby=[f'scenár je pridlhý: aj v najrýchlejšom tempe {dole:.0f} s, najviac {strop:.0f} s. Vynechaj scénu alebo skráť titulky a texty'])
    _, hudba, d, celkom, stoji, zvysok = min(moznosti)
    d[kl] += zvysok  # ani najkratšia hudba nie je dosť krátka: čas dostane kľúčová scéna, pointa nikdy
    for p, x in zip(sceny, d):
        p['d'], p['tempo'] = x, x / p['d0']
    return dict(sceny=sceny, pointa=CELA + stoji, stoji=stoji, celkom=celkom, hudba=hudba, chyby=[])


def ciarky(s: dict) -> int:
    n = s.get('ciarky')
    return max(1, min(10, n)) if isinstance(n, int) and not isinstance(n, bool) else 3 + zlib.crc32(s['nadpis'].encode()) % 7
