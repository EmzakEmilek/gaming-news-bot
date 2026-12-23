"""Zo scenára hotový reel alebo obrázok: python3 skladac.py scenar.json --von priecinok --meno 21-michal [--norender] [--koniec kratky]
Vyrobí <meno>.mp4 (alebo .png), <meno>.jpg (úvodná snímka 1080 x 1920, pri obrázku celý obrázok 1080 x 1350), <meno>-harok.jpg (12 snímok s časmi) a <meno>-vysledok.json. Pri chybe ok = false a návratový kód 1.
--norender urobí to isté bez videa (pár sekúnd): hárok a úvodnú snímku vyfotí priamo zo stránky.
--koniec kratky (alebo "koniec": "kratky" v scenári) vynechá vetu „To som bol ja.“: vtip ostane na obraze a Kiks si ho zapíše pri ňom. Reel je o 2 s kratší. Obrázka sa netýka."""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

import skladac_rozvrh as sr
import skladac_scenar as sc

TU = Path(__file__).resolve().parent


class ZlyScenar(Exception):
    pass


# ---------- časová os ----------
def titulok(t: str) -> tuple[str, str]:
    """(text pre hlas, text na obrazovku). Hviezdička pred slovom ho zvýrazní, *dve slová* v hviezdičkách sa zvýraznia spolu."""
    t = re.sub(r'\*([^*]+)\*(?=[\s.,:;!?…]|$)([.,:;!?…]*)', lambda m: '*' + (m[1] + m[2]).strip().replace(' ', '~'), t)
    t = ' '.join(('*' if w.startswith('*') else '') + w.replace('*', '') for w in t.split())
    return t.replace('*', '').replace('~', ' ').replace('_', ' '), t


def zvuk(meno: str):
    import vyroba as v
    if not hasattr(zvuk, 'banka'):
        zvuk.banka = dict(klik=v.klik, pop=v.pop, whoosh=v.whoosh, klaves=v.key(1), ding=v.ding(784, 988), buch=v.buch, tuk=v.tuk, skrt=v.skrt, cvak=v.cvak,
                          chyba=v.pip(185, .35), zvon=v.zvon(), motor=v.motor(1.1), ton=v.tone(425, .45, 2))
    return zvuk.banka[meno]


def zapis(s: dict, r: dict) -> dict:
    """Zápis pre vyroba.urob(): scény s0, s1… podľa rozvrhu a scéna p s pointou."""
    sceny, zvuky = [], {}
    for i, p in enumerate(r['sceny']):
        x = dict(id=f's{i}', mood='ok', tail=p['d'], min=0)
        if p.get('titulok'):
            hlas, tit = titulok(p['titulok'])
            x.update(say=hlas, tit=tit, lead=.1, tail=p['d'] - .1 - sr.rec(hlas))
        sceny.append(x)
        zvuky[x['id']] = [(t * p['tempo'], zvuk(z), sila) for t, z, sila in p['zvuky']]
    sceny.append(dict(id='p', mood='ok', tail=r['pointa'], min=0))
    zvuky['p'] = [(0, zvuk('whoosh'), .2), (.12, zvuk('ding'), .28)]
    for p in r['sceny']:
        p.pop('zvuky')
    obraz = dict(druh=s['druh'], format=s['format'], meno=s['meno'], rod=s['rod'], vec=sr.priprav(s['vec']), sceny=r['sceny'], pointa=s['pointa'])
    obraz['vec'].pop('zvuky')
    return dict(druh=s['druh'], meno=s['meno'], rod=s['rod'], uvod=s['riadok'], nadpis=s['nadpis'], n=sr.ciarky(s), m=1, sceny=sceny, zvuky=zvuky, reci=[], scenar=obraz)


def tl_obrazka(s: dict) -> dict:
    p = sr.priprav(s['obrazok'])
    p.pop('zvuky')
    return dict(druh=s['druh'], meno=s['meno'], nazov=s['nadpis'], n=1, m=1, lines=[], segs=[], total=0,
                scenar=dict(druh=s['druh'], format='obrazok', meno=s['meno'], rod=s['rod'], riadok=s['riadok'], pointa=s['pointa'], obrazok=p))


# ---------- snímky ----------
async def stranka(b, dotaz: str, vyska=1920):
    """Otvorí skladac.html a počká na písma, bez nich by text vyšiel inak široký."""
    pg = await b.new_page(viewport=dict(width=1080, height=vyska))
    pg.chyby = []
    pg.on('pageerror', lambda e: pg.chyby.append(str(e)))
    await pg.goto(f'file://{TU}/skladac.html?{dotaz}')
    await pg.evaluate('PISMA')
    return pg


async def prehliadac(p):
    import engine  # cestu k prehliadaču hľadá engine.chrome()
    return await p.chromium.launch(executable_path=engine.chrome(), args=['--allow-file-access-from-files'])


def casy_harku(tl: dict, n=12) -> list[float]:
    """Úvod dvakrát, z každej scény aspoň jedna, z pointy dve, koniec dve. Zvyšok dostanú najdlhšie scény."""
    seg = {g['id']: (g['start'], g['end'] - g['start']) for g in tl['segs']}
    sceny = [k for k in seg if k[0] == 's']
    kolko = dict.fromkeys(sceny, 1)
    for _ in range(n - 6 - len(sceny)):
        k = max(sceny, key=lambda k: seg[k][1] / kolko[k])
        kolko[k] += 1
    podiel = {1: (.8,), 2: (.4, .95), 3: (.25, .6, .95), 4: (.2, .45, .7, .95), 5: (.15, .35, .55, .75, .95)}
    t = [.02, 1.0] + [seg[k][0] + seg[k][1] * f for k in sceny for f in podiel[kolko[k]]]
    koniec = [seg['v'][0] + seg['v'][1] * .7, seg['f'][0] + 1.2] if 'v' in seg else [seg['f'][0] + .3, seg['f'][0] + 1.05]
    return t + [seg['p'][0] + seg['p'][1] * f for f in (.3, .95)] + koniec


def harok(subory: list[Path], casy: list, kam: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont
    f, w, h, pas = ImageFont.load_default(size=30), 360, 640, 46
    if len(subory) == 1:
        Image.open(subory[0]).convert('RGB').resize((864, 1080)).save(kam, quality=88)
        return
    a = Image.new('RGB', (6 * (w + 8) + 8, 2 * (h + pas + 8) + 8), '#777')
    d = ImageDraw.Draw(a)
    for i, (s, t) in enumerate(zip(subory, casy)):
        x, y = 8 + i % 6 * (w + 8), 8 + i // 6 * (h + pas + 8)
        a.paste(Image.open(s).convert('RGB').resize((w, h)), (x, y + pas))
        d.text((x + 6, y + 6), f'{i + 1}.   {t:.1f} s', fill='white', font=f)
    a.save(kam, quality=86)


def jpeg(png: Path, kam: Path) -> None:
    """Instagram berie cez API len JPEG: plná veľkosť, bez priehľadnosti, s profilom sRGB."""
    from PIL import Image, ImageCms
    Image.open(png).convert('RGB').save(kam, quality=95, subsampling=0, optimize=True, icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())


async def _zo_stranky(k: str, casy: list, d: Path, vyska: int) -> list[str]:
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await prehliadac(p)
        pg, vady = await stranka(b, f'n={k}' + ('&o=1' if vyska == 1350 else ''), vyska), []
        for i, t in enumerate(casy):
            await pg.evaluate(f'frame({t})')
            vady += [f'{t:.1f} s: {v}' for v in await pg.evaluate('meraj()')]
            await pg.screenshot(path=str(d / f'{i:02d}.png'))
        await b.close()
        if pg.chyby:
            raise RuntimeError('kresba: ' + '; '.join(pg.chyby[:3]))
        return vady


# ---------- zvuk ----------
def zmeraj(mp4: Path) -> dict:
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(mp4)], capture_output=True, text=True, check=True).stdout)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(mp4), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr

    def g(vzor):
        n = re.findall(vzor, e)
        return float(n[-1]) if n else None
    return dict(dlzka=round(d, 2), lufs=g(r'I:\s+(-?[\d.]+) LUFS'), spicka=g(r'Peak:\s+(-?[\d.]+) dBFS'))


def stis_spicky(k: str, limit: float) -> None:
    """AAC občas prekmitne nad -1 dB. Zvuk sa zakóduje znova z .wav s nižším stropom, obraz ostane, ako je."""
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', k + '.mp4', '-i', k + '.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume=2,alimiter=limit={limit}:attack=2:release=60:level=disabled',
                    '-ar', '44100', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', k + '-2.mp4'], check=True)
    os.replace(k + '-2.mp4', k + '.mp4')


# ---------- výroba ----------
@contextlib.contextmanager
def kratsia_hudba(v):
    """vyroba.plan končí pri hudbe kratšej o 2 doby. Najkratšie reely potrebujú pri kratšom konci o 4 doby kratšiu, tú pridá len na chvíľu výroby."""
    povodny = v.plan

    def plan(u):
        if u - .02 > v.UDER - v.ZAC - 4 * v.Q:
            return povodny(u)
        odkial, kam = v.skok(-4)
        return [(odkial, kam)], v.UDER - v.ZAC + odkial - kam
    v.plan = plan
    try:
        yield
    finally:
        v.plan = povodny


def vyrob(s: dict, von: Path, meno: str, render=True) -> dict:
    """Vyrobí všetky súbory a vráti výsledok. Pri zlom scenári ZlyScenar."""
    zle = sr.chyby(s)
    if zle:
        raise ZlyScenar('; '.join(zle))
    s = sr.uprav(s)
    von.mkdir(parents=True, exist_ok=True)
    os.chdir(TU)  # vyroba.py a engine.py čítajú hudbu a stránku z aktuálneho priečinka
    Path('tmp/s').mkdir(parents=True, exist_ok=True)
    d = Path(tempfile.mkdtemp(dir='tmp/s', prefix='v-'))
    k = str(d / 'v')
    try:
        if s['format'] == 'obrazok':
            Path(k + '.tl.js').write_text('const TL=' + json.dumps(tl_obrazka(s), ensure_ascii=False), encoding='utf-8')
            vady = asyncio.run(_zo_stranky(k, [0], d, 1350))
            shutil.move(d / '00.png', von / f'{meno}.png')
            jpeg(von / f'{meno}.png', von / f'{meno}.jpg')
            harok([von / f'{meno}.png'], [0], von / f'{meno}-harok.jpg')
            return dict(ok=True, dlzka=0, lufs=None, spicka=None, chyba='', varovania=vady)
        import vyroba
        kratky = s.get('koniec') == sc.KRATKY
        with contextlib.redirect_stdout(sys.stderr), kratsia_hudba(vyroba) if kratky else contextlib.nullcontext():
            r = sr.rozvrh(s)
            tl = vyroba.urob(k, zapis(s, r), render, stranka='skladac.html', natiahni=[f"s{sr.klucova(r['sceny'])}"], kratky=kratky)  # drobné dorovnanie na hudbu nesmie dostať pointa
        k += '-kratky' if kratky else ''  # tak pomenuje výstup vyroba.urob
        casy = casy_harku(tl)
        vady = asyncio.run(_zo_stranky(k, casy, d, 1920))
        jpeg(d / '01.png', von / f'{meno}.jpg')  # titulná snímka v prvej sekunde: „Hej, meno.“ aj vec z úvodu, priamo zo stránky, aby bola ostrá
        vysl = dict(dlzka=round(tl['total'], 2), lufs=None, spicka=None)
        if render:
            vysl = zmeraj(Path(k + '.mp4'))
            for limit in (.74, .66):
                if vysl['spicka'] is not None and vysl['spicka'] > -1:
                    stis_spicky(k, limit)
                    vysl = zmeraj(Path(k + '.mp4'))
            for i, t in enumerate(casy):  # hárok z hotového videa, nech je na ňom to, čo naozaj pôjde von
                subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{t:.3f}', '-i', k + '.mp4', '-frames:v', '1', str(d / f'{i:02d}.png')], check=True)
        harok([d / f'{i:02d}.png' for i in range(12)], casy, von / f'{meno}-harok.jpg')
        chyba, (najmenej, najviac) = '', sr.medze(s)
        if not najmenej - .1 <= vysl['dlzka'] <= najviac + .1:
            chyba = f"video trvá {vysl['dlzka']} s, má mať {najmenej:.0f} až {najviac:.0f} s"
        elif render and (vysl['lufs'] is None or not -18.5 <= vysl['lufs'] <= -13 or vysl['spicka'] is None or vysl['spicka'] > -.5):
            chyba = f"zvuk je mimo normy: {vysl['lufs']} LUFS, špička {vysl['spicka']} dB"
        if render and not chyba:
            shutil.move(k + '.mp4', von / f'{meno}.mp4')
        return dict(ok=not chyba, **vysl, chyba=chyba, varovania=vady)
    finally:
        shutil.rmtree(d, ignore_errors=True)


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('scenar')
    a.add_argument('--von', required=True)
    a.add_argument('--meno', required=True)
    a.add_argument('--norender', action='store_true')
    a.add_argument('--koniec', choices=[sc.KRATKY], help='kratší koniec, prepíše pole koniec v scenári')
    a = a.parse_args(argv)
    von, meno = Path(a.von).resolve(), re.sub(r'[^\w.-]', '-', a.meno, flags=re.ASCII)
    prazdny = dict(ok=False, dlzka=0, lufs=None, spicka=None)
    try:
        s = json.loads(Path(a.scenar).read_text(encoding='utf-8'))
        if a.koniec and isinstance(s, dict):
            s['koniec'] = a.koniec
        v = vyrob(s, von, meno, not a.norender)
    except ZlyScenar as e:
        v = dict(prazdny, chyba=f'zlý scenár: {e}')
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        v = dict(prazdny, chyba=f'scenár sa nedá prečítať: {e}')
    except Exception as e:  # noqa: BLE001 - výsledok musí vzniknúť vždy, server naň čaká
        traceback.print_exc()
        v = dict(prazdny, chyba=f'výroba zlyhala: {type(e).__name__}: {str(e)[:300]}')
    von.mkdir(parents=True, exist_ok=True)
    (von / f'{meno}-vysledok.json').write_text(json.dumps(v, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(v, ensure_ascii=False))
    return 0 if v['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
