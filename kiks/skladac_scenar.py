"""KÓPIA kiks/core/scenar.py (záväzný formát), aby skladač nepotreboval repo servera. Nemeniť tu, test stráži zhodu.

Scenár postu: spoločný formát pre AI, backoffice a výrobu videa. Kontrola vráti zoznam chýb v slovenčine.

{"druh": "p", "format": "reel", "meno": "Samo", "rod": "m", "nadpis": "Ukážka",
 "riadok": "Telefonuješ v plnej kancelárii.", "vec": {"kulisa": "…", …},
 "sceny": [{"kulisa": "…", "titulok": "Povieš *mobilu:", …}, …],
 "pointa": {"kto": "Kolega", "text": "Dobré ráno."}, "popis": "…", "alt": "…"}
"riadok" je veta pod oslovením, ktorá povie situáciu. Obrázok má namiesto vec a sceny pole "obrazok" (jedna kulisa).
Nepovinné pole "koniec": "kratky" dá reelu kratší koniec, bez vety „To som bol ja.“ alebo „Za toto si môžeš sám.“
Hviezdička pred slovom v titulku = zvýraznené slovo. Zoznam kulís a ich polí je v kulisy.json (dodáva výroba).
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from enum import StrEnum
from pathlib import Path



class Druh(StrEnum):
    ZAZNAM = "z"
    PRIZNANIE = "p"


class Format(StrEnum):
    REEL = "reel"
    OBRAZOK = "obrazok"


KATALOG = Path(__file__).with_name("kulisy.json")
SUSEDIA = {"sused": "m", "susedka": "z"}
NADPIS_MAX, TITULOK_MAX, POINTA_MAX, POPIS_MAX = 18, 34, 48, 400
RIADOK_MAX, RIADOK_OBRAZKA_MAX = 70, 90
SCEN_MIN, SCEN_MAX = 2, 5
KRATKY = "kratky"
TRIEDY = {"string": str, "integer": int, "number": (int, float), "boolean": bool, "array": list, "object": dict}
POMLCKY = re.compile(r"[—–]")


@lru_cache(maxsize=1)
def katalog() -> dict:
    """Kulisy: {meno: {"popis", "kde": ["vec", "scena", "obrazok"], "polia": {pole: JSON schéma}, "povinne",
    "priklad"}}."""
    return json.loads(KATALOG.read_text(encoding="utf-8")) if KATALOG.exists() else {}


def oslovenie(s: dict) -> str:
    return f"Hej, {s['meno']}."


def zaver(s: dict) -> str:
    if s.get("koniec") == KRATKY:
        return "Zapisujem si."
    if s["druh"] == Druh.PRIZNANIE:
        return "To som bol ja. Zapisujem si."
    return f"Za toto si môžeš {'sama' if s.get('rod') == 'z' else 'sám'}. Zapisujem si."


def texty(s: dict) -> list[str]:
    """Všetko, čo divák uvidí napísané, v poradí (na kontrolu jazyka a na zobrazenie v backoffice)."""
    out = [oslovenie(s)]

    def pridaj(hodnota):
        if isinstance(hodnota, str):
            out.append(hodnota.replace("*", ""))
        elif isinstance(hodnota, dict):
            for k, v in hodnota.items():
                if k not in ("kulisa", "kto_pise", "ikona", "akcia", "kiks", "typ", "stav"):
                    pridaj(v)
        elif isinstance(hodnota, list):
            for v in hodnota:
                pridaj(v)
    for cast in (s.get("riadok"), s.get("sceny"), s.get("obrazok"), s.get("pointa")):
        pridaj(cast)
    if s.get("format") == Format.REEL:
        out.append(zaver(s))
    return [t for t in out if t.strip()]


def _text(s: dict, pole: str, najviac: int, chyby: list[str], povinne: bool = True, kde: str = "") -> None:
    hodnota = s.get(pole)
    meno = f"{kde}{pole}"
    if hodnota in (None, ""):
        if povinne:
            chyby.append(f"{meno}: chýba")
    elif not isinstance(hodnota, str):
        chyby.append(f"{meno}: má byť text")
    else:
        if len(hodnota.replace("*", "")) > najviac:
            chyby.append(f"{meno}: {len(hodnota)} znakov, najviac {najviac}")
        if POMLCKY.search(hodnota):
            chyby.append(f"{meno}: pomlčka, použi čiarku alebo bodku")


def _sedi_typ(hodnota, schema: dict) -> bool:
    typ = schema.get("type")
    trieda = TRIEDY.get(typ)
    ok = trieda is None or (isinstance(hodnota, trieda) and (typ == "boolean" or not isinstance(hodnota, bool)))
    if ok and "enum" in schema:
        ok = hodnota in schema["enum"]
    if ok and typ == "string" and "maxLength" in schema:
        ok = len(hodnota) <= schema["maxLength"]
    if ok and typ == "array":
        ok = schema.get("minItems", 0) <= len(hodnota) <= schema.get("maxItems", 99) and \
            all(_sedi_typ(v, schema.get("items", {})) for v in hodnota)
    if ok and typ == "object" and "properties" in schema:
        ok = all(k in schema["properties"] and _sedi_typ(v, schema["properties"][k]) for k, v in hodnota.items()) and \
            all(k in hodnota for k in schema.get("required", []))
    return ok


def _kulisa(k, miesto: str, kde: str, chyby: list[str]) -> None:
    if not isinstance(k, dict) or not isinstance(k.get("kulisa"), str) or not k["kulisa"]:
        chyby.append(f"{miesto}: chýba kulisa")
        return
    zoznam = katalog()
    if not zoznam:
        return
    vzor = zoznam.get(k["kulisa"])
    if vzor is None or kde not in vzor["kde"]:
        chyby.append(f"{miesto}: kulisa „{k['kulisa']}“ sa sem nedá použiť")
        return
    for pole in vzor.get("povinne", []):
        if pole not in k:
            chyby.append(f"{miesto}.{pole}: chýba")
    for pole, hodnota in k.items():
        if pole in ("kulisa", "titulok"):
            continue
        if pole not in vzor["polia"]:
            chyby.append(f"{miesto}.{pole}: kulisa „{k['kulisa']}“ také pole nemá")
        elif not _sedi_typ(hodnota, vzor["polia"][pole]):
            chyby.append(f"{miesto}.{pole}: nesprávna hodnota")


def skontroluj(s: dict) -> list[str]:
    """Prázdny zoznam = scenár sa dá vyrobiť."""
    if not isinstance(s, dict):
        return ["scenár má byť objekt"]
    chyby: list[str] = []
    if s.get("druh") not in list(Druh):
        chyby.append("druh: má byť z alebo p")
    if s.get("format") not in list(Format):
        chyby.append("format: má byť reel alebo obrazok")
    if s.get("rod") not in ("m", "z"):
        chyby.append("rod: má byť m alebo z")
    _text(s, "meno", 14, chyby)
    meno = s.get("meno") if isinstance(s.get("meno"), str) else ""
    if s.get("druh") == Druh.ZAZNAM and SUSEDIA.get(meno, "?") != s.get("rod"):
        chyby.append("meno: v Zázname len sused (m) alebo susedka (z)")
    if s.get("druh") == Druh.PRIZNANIE and meno in SUSEDIA:
        chyby.append("meno: v Priznaní má byť krstné meno")
    _text(s, "nadpis", NADPIS_MAX, chyby)
    _text(s, "popis", POPIS_MAX, chyby)
    _text(s, "alt", 300, chyby)
    if s.get("koniec") not in (None, "", KRATKY):
        chyby.append(f"koniec: má byť {KRATKY} alebo nič")
    pointa = s.get("pointa")
    if not isinstance(pointa, dict):
        chyby.append("pointa: chýba")
    else:
        _text(pointa, "text", POINTA_MAX, chyby, kde="pointa.")
        _text(pointa, "kto", 24, chyby, povinne=False, kde="pointa.")
    _text(s, "riadok", RIADOK_OBRAZKA_MAX if s.get("format") == Format.OBRAZOK else RIADOK_MAX, chyby)
    if s.get("format") == Format.OBRAZOK:
        _kulisa(s.get("obrazok"), "obrazok", "obrazok", chyby)
        return chyby
    _kulisa(s.get("vec"), "vec", "vec", chyby)
    sceny = s.get("sceny")
    if not isinstance(sceny, list) or not SCEN_MIN <= len(sceny) <= SCEN_MAX:
        chyby.append(f"sceny: má ich byť {SCEN_MIN} až {SCEN_MAX}")
        return chyby
    for i, scena in enumerate(sceny, 1):
        _kulisa(scena, f"scena {i}", "scena", chyby)
        if isinstance(scena, dict):
            _text(scena, "titulok", TITULOK_MAX, chyby, povinne=False, kde=f"scena {i}.")
    return chyby
