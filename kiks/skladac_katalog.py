"""Katalóg kulís: jedna funkcia v skladac_mobil.py alebo skladac_svet.py = popis pre AI + časy a zvuky, kresba je v rovnomennom .js.
python3 skladac_katalog.py zapíše kulisy.json. Čistý Python bez knižníc, aby ho vedel použiť aj server."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

LUDIA = ['ja', 'sef', 'revizor', 'predavacka', 'babka', 'teta', 'pan', 'kurier', 'ochrankar', 'kamaratka', 'kamarat', 'manzelka',
         'sused', 'klient', 'doktor']
IKONY = ['gauc', 'postel', 'stolicka', 'obalka', 'balik', 'darcek', 'kufor', 'taska', 'kluce', 'penazenka', 'kava', 'pizza', 'rozok', 'torta',
         'kvet', 'dazdnik', 'slnecnik', 'ziarovka', 'lampa', 'budik', 'hodinky', 'mobil', 'notebook', 'televizor', 'sluchadla', 'auto', 'autobus',
         'bicykel', 'macka', 'pes', 'holub', 'vysavac', 'pracka', 'chladnicka', 'pokladna', 'kniha', 'noviny', 'listok', 'papier', 'kos', 'tanier',
         'topanka', 'tricko', 'pizza_krabica', 'preukaz', 'panvica', 'dazdnik_zlozeny', 'ponozka']
MIESTA = ['doma', 'kuchyna', 'kancelaria', 'obchod', 'autobus', 'ulica', 'cakaren', 'restauracia', 'skola']
POCASIE = {'slnko': 'svieti slnko', 'dazd': 'prší', 'sneh': 'sneží', 'noc': 'noc s mesiacom'}
NALADY = {'pozera': 'len pozerá', 'zlakne_sa': 'vyvalí oči, keď sa to stane', 'cuduje_sa': 'nechápe', 'spi': 'spí', 'nie_je': 'nie je v scéne'}
PRE = {'kiks': 'Čo robí Kiks. ', 'typ': 'Kto to je: ', 'ikona': 'Predmet z knižnice. '}
KATALOG: dict[str, dict] = {}
CASY, AKCIE, TREBA = {}, {}, {}


@dataclass
class Cas:
    """d = prirodzená dĺžka scény v sekundách; vstup = časy, ktoré v úvode už prebehli; akcie = časy deja, v úvode sa ešte nestali.
    zvuky = [(čas, meno zvuku zo skladac.py, sila)]."""
    d: float
    vstup: dict = field(default_factory=dict)
    akcie: dict = field(default_factory=dict)
    zvuky: list = field(default_factory=list)


def cit(*texty, zac=.35, slovo=.25) -> float:
    """Koľko sekúnd treba na prečítanie."""
    slov = sum(len(str(t).split()) for t in texty if t)
    return zac + slovo * slov if slov else 0.0


def pisanie(text, od=.2, znak=.032, najmenej=.5, najviac=1.3) -> tuple[dict, list, float]:
    """Písanie textu na klávesnici: značky pis0 a pis1, zvuky klávesov, koniec."""
    d = max(najmenej, min(najviac, len(str(text or '')) * znak))
    return dict(pis0=od, pis1=od + d), [(round(od + i * .085, 3), 'klaves', .24) for i in range(int(d / .085))], od + d


def txt(n: int, popis: str) -> dict:
    return dict(type='string', maxLength=n, description=popis)


def cele(a: int, b: int, popis: str) -> dict:
    return dict(type='integer', minimum=a, maximum=b, description=popis)


def ano(popis: str) -> dict:
    return dict(type='boolean', description=popis)


def vyber(moznosti: dict | list, popis='') -> dict:
    if isinstance(moznosti, dict):
        popis += ', '.join(f'{k} = {v}' for k, v in moznosti.items())
    return dict(type='string', enum=list(moznosti), description=popis)


def kto(popis='kto to je') -> dict:
    return vyber(LUDIA, popis + ' (ja = oslovený človek, klient = pán s okuliarmi v saku)')


def ikona(popis='predmet z knižnice') -> dict:
    return vyber(IKONY, popis)


def zoznam(a: int, b: int, polia: dict, povinne: list, popis: str) -> dict:
    return dict(type='array', minItems=a, maxItems=b, description=popis, items=dict(type='object', properties=polia, required=povinne))


def kulisa(popis: str, priklad: dict, polia: dict, povinne: list, kde='vec scena obrazok', kiks: dict | None = None, treba: dict | None = None):
    """Zapíše kulisu do katalógu. kiks = čo v nej vie Kiks urobiť rukou (len Priznanie), treba = {čin: [polia, ktoré vtedy nesmú chýbať]}."""
    def obal(f):
        meno = f.__name__.strip('_')
        ruka = ' V Priznaní aj vlastnou rukou: ' + ', '.join(f'{k} = {v}' for k, v in kiks.items()) + '.' if kiks else ''
        pole = dict(type='string', enum=[*NALADY, *(kiks or {})],
                    description='Čo robí Kiks (bez poľa len pozerá). ' + ', '.join(f'{k} = {v}' for k, v in NALADY.items()) + '.' + ruka)
        KATALOG[meno] = dict(popis=popis, kde=kde.split(), polia={**polia, 'kiks': pole}, povinne=povinne, priklad=dict(kulisa=meno, **priklad))
        CASY[meno], AKCIE[meno], TREBA[meno] = f, set(kiks or {}), treba or {}
        return f
    return obal


def nacitaj() -> dict:
    import skladac_mobil  # noqa: F401
    import skladac_svet  # noqa: F401
    return KATALOG


if __name__ == '__main__':
    from skladac_katalog import nacitaj as n  # aby zápis aj kulisy zdieľali ten istý slovník
    k = n()
    Path(__file__).with_name('kulisy.json').write_text(json.dumps(k, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(k), 'kulís:', ', '.join(k))
