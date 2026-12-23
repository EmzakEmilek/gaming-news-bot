"""Kulisy zo sveta: popis pre AI, časy a zvuky. Kresba je v skladac_svet.js."""
from skladac_katalog import MIESTA, POCASIE, Cas, ano, cele, cit, ikona, kto, kulisa, txt, vyber, zoznam
from skladac_mobil import _klik


@kulisa('Skok v čase: hodiny s ručičkami, ktoré sa pretočia, alebo kalendár, ktorý lístkuje dni či mesiace. Za oknom môže byť vidno počasie.',
        dict(typ='kalendar', od='Júl', do='December', stav='sneh'),
        dict(typ=vyber({'hodiny': 'od a do sú časy ako 22:00', 'kalendar': 'od a do sú mesiace, dni alebo roky'}), od=txt(10, 'kedy to začína'), do=txt(10, 'kedy to končí'),
             stav=vyber(POCASIE, 'čo je na konci za oknom: '), text=txt(28, 'bublina, ktorá sa medzitým stále opakuje')),
        ['typ', 'od', 'do'], kiks={'pretoci': 'pretočí čas on'})
def cas(p, akt):
    a, d = .55 if akt else .15 if p['typ'] == 'kalendar' else .3, .75 if p['typ'] == 'kalendar' and not akt and not p.get('text') else 1.15
    c = Cas(a + d + .6, dict(od=a, do=a + d, text=a + .1), dict(deje=a + d), [(round(a + i * d / 6, 2), 'tuk', .3) for i in range(6)] + [(a + d, 'ding', .22)])
    if akt:
        c.akcie.update(kiks=a, hotovo=a + d)
    return c


@kulisa('Jedno obrovské číslo, ktoré vybehne z jednej hodnoty na druhú, s jednotkou pod ním. Na kroky, fotky, neprečítané správy, minúty, kilometre. S predmetom hodinky beží číslo priamo na ich displeji cez celý obraz a pri pointe ich hovoriaci drží v ruke.',
        dict(nadpis='Dnes si prešiel', od=300, do=90000, jednotka='krokov', ikona='hodinky', kiks='trasie'),
        dict(nadpis=txt(26, 'riadok nad číslom'), od=cele(0, 9999999, 'od'), do=cele(0, 9999999, 'do'), jednotka=txt(16, 'čo sa počíta, v správnom páde'), ikona=ikona('predmet nad číslom')),
        ['do'], kiks={'trasie': 'trasie predmetom, preto číslo rastie', 'toci': 'ťahá číslo hore'}, treba={'trasie': ['ikona']})
def cislo(p, akt):
    c = Cas(2.2, dict(od=.3, do=1.55), dict(deje=1.55), [(round(.3 + i * .08, 2), 'klaves', .16) for i in range(15)] + [(1.55, 'buch', .3)])
    if akt:
        c.vstup.update(od=.5, do=1.75)
        c.akcie = dict(kiks=.5, hotovo=1.75, deje=1.75)
        c.zvuky = [(round(.5 + i * .12, 2), 'skrt', .3) for i in range(10)] + [(1.75, 'buch', .3)]
        c.d = 2.4
    return c


@kulisa('Tovar v obchode na internete: veľká kresba, názov, cena a tlačidlo. Podrobnosť malým písmom pod cenou, ktorú si divák všimne až spätne, napríklad rozmer.',
        dict(nazov='Stolička', cena='30 €', ikona='gauc', drobne='Bez nôh'),
        dict(nazov=txt(18, 'čo je to'), cena=txt(10, 'cena'), ikona=ikona('kresba tovaru'), drobne=txt(18, 'podrobnosť malým písmom pod cenou, čo najkratšia; v úvode ju nevidno'), tlacidlo=txt(16, 'nápis, inak Kúpiť'),
             akcia=vyber({'kupi': 'človek ťukne na tlačidlo', 'pozera': 'len si to pozerá'}), nova_cena=txt(10, 'na čo Kiks cenu prepíše')),
        ['nazov', 'cena', 'ikona'], kiks={'prepise': 'prepíše cenu na nova_cena', 'klikne': 'kúpi to za človeka'}, treba={'prepise': ['nova_cena']})
def obchod(p, akt):
    x = .25 + cit(p['nazov'], p['cena'], slovo=.18) + (.05 * len(p['drobne'].split()) if p.get('drobne') else 0)
    c = Cas(x + .6, {}, dict(deje=.3), [(0, 'whoosh', .2)])
    if akt == 'prepise':
        c.akcie = dict(kiks=x + .1, hotovo=x + .6, deje=x + .6)
        c.zvuky += [(x + .1, 'skrt', .6), (x + .6, 'tuk', .8)]
        c.d = x + 1.45
    elif akt == 'klikne' or p.get('akcia', 'kupi') == 'kupi':
        _klik(c, x + .2, akt == 'klikne', citat=x + .5)
        c.zvuky.append((c.akcie['poslane'] + .1, 'ding', .25))
    return c


@kulisa('Zatvorené dvere, ozve sa zvonček, otvoria sa a stojí v nich človek, prípadne niečo drží. Na kuriéra, suseda, návštevu. Kto povie pointu, nech je ten istý človek.',
        dict(typ='kurier', ikona='obalka'),
        dict(typ=kto('kto stojí za dverami'), ikona=ikona('čo drží v rukách'), na_dlani=ano('vec je maličká a drží ju na vystretej dlani, napríklad gauč z bábikovského domčeka'), text=txt(40, 'čo povie; pointu sem nepíš'),
             otvara=dict(type='object', properties=dict(typ=kto('kto otvára'), pyzamo=ano('je v pyžame, chystal sa spať'), zupan=ano('je v župane a má uterák na hlave, práve vyšiel zo sprchy')), required=['typ'], description='kto dvere otvára zvnútra, stojí vľavo vedľa nich')),
        ['typ'], kiks={'otvori': 'otvorí dvere on'})
def dvere(p, akt):
    o = .6
    c = Cas(o + 1.05, {}, dict(otvor=o, deje=o + .2), [(.05, 'ding', .35), (o, 'skrt', .3), (o + .2, 'pop', .2)])
    if akt:
        c.akcie.update(kiks=o, hotovo=o + .3)
        c.d += .2
    if p.get('text'):
        c.akcie['text'] = o + .4
        c.d = o + .5 + cit(p['text'])
    return c


@kulisa('Jeden človek na nejakom mieste: niečo robí, drží alebo hovorí. Na situáciu, reakciu alebo na to, čo robí druhá strana medzitým.',
        dict(typ='kamarat', stav='kuchyna', akcia='umyva_riad', hlasovka=6),
        dict(typ=kto('kto to je'), stav=vyber(MIESTA, 'kde je'), akcia=vyber({'stoji': 'stojí', 'umyva_riad': 'umýva riad', 'telefonuje': 'telefonuje', 'pise_do_mobilu': 'ťuká do mobilu', 'mava': 'máva', 'je': 'je rožok alebo to, čo je v poli ikona', 'spi': 'spí'}),
             ikona=ikona('čo drží v rukách, keď stojí, alebo čo práve je'), pyzamo=ano('má na sebe pyžamo'), text=txt(44, 'čo povie'), v_mobile=txt(8, 'krátky nápis na mobile vedľa neho, napríklad 3 %'),
             hlasovka=cele(1, 99, 'na mobile vedľa neho hrá hlasovka, toľkoto minút')),
        ['typ', 'stav'], kiks={'vezme': 'vezme mu predmet z rúk'}, treba={'vezme': ['ikona']})
def clovek(p, akt):
    c = Cas(2.1 if p.get('hlasovka') else 1.75 if p.get('akcia', 'stoji') != 'stoji' or not p.get('ikona') else 1.3, {}, dict(deje=.4), [(0, 'whoosh', .22)])
    x = .3
    if p.get('text'):
        c.vstup['text'] = x
        c.zvuky.append((x, 'pop', .28))
        x += cit(p['text'])
        c.d = max(c.d, x + .3)
    if akt == 'vezme':
        k = max(.8, x)
        c.akcie = dict(kiks=k, hotovo=k + .5, deje=k + .5)
        c.zvuky += [(k, 'skrt', .6), (k + .4, 'whoosh', .35)]
        c.d = k + 1.2
    return c


@kulisa('Dvaja ľudia vedľa seba, každý môže povedať jednu vetu, najprv ľavý, potom pravý. Na krátku výmenu pri stole, na chodbe, v obchode.',
        dict(vlavo=dict(typ='ja', text='Zaplatím ja.'), vpravo=dict(typ='kamarat', text='Dobre.')),
        dict(vlavo=dict(type='object', properties=dict(typ=kto(), text=txt(32, 'čo povie')), required=['typ'], description='človek vľavo, hovorí prvý'),
             vpravo=dict(type='object', properties=dict(typ=kto(), text=txt(32, 'čo povie')), required=['typ'], description='človek vpravo'), ikona=ikona('čo je medzi nimi')),
        ['vlavo', 'vpravo'])
def dvaja(p, akt):
    a, b = p['vlavo'].get('text'), p['vpravo'].get('text')
    x1 = .2
    x2 = x1 + (cit(a) + .1 if a else .2)
    return Cas(max(1.5, x2 + cit(b) + .2), dict(text1=x1, text2=x2), dict(deje=x2), [(x1, 'pop', .28)] * bool(a) + [(x2, 'pop', .28)] * bool(b))


@kulisa('Jedna veľká vec z knižnice a jeden jednoduchý pohyb, prípadne nápis pod ňou. Na úvod reelu a na chvíľu, keď sa s vecou niečo stane.',
        dict(ikona='kava', akcia='spadne', popis='Káva'),
        dict(ikona=ikona(), stav=vyber({'volne': 'na prázdnom pozadí', 'koberec': 'na koberci, vidno ju zhora; hodí sa na robotický vysávač'}), popis=txt(20, 'nápis pod vecou'), akcia=vyber({'stoji': 'stojí', 'trasie_sa': 'trasie sa', 'spadne': 'prevráti sa', 'odide': 'odíde preč', 'pride': 'príde', 'narastie': 'narastie', 'zmensi_sa': 'zmenší sa', 'otoci_sa': 'otočí sa hore nohami'})),
        ['ikona'], kiks={'potlaci': 'odtlačí ju preč', 'vezme': 'vezme ju a odnesie', 'otoci': 'otočí ju hore nohami', 'zhodi': 'prevráti ju'})
def predmet(p, akt):
    ak = p.get('akcia', 'stoji')
    if akt:
        return Cas(1.8, {}, dict(kiks=.6, hotovo=1.15, deje=1.15), [(.6, 'skrt', .6), (1.1, 'buch' if akt == 'zhodi' else 'whoosh', .5)])
    a, b = (0, .35) if ak == 'pride' else (.45, .85)
    return Cas(1.5, {}, dict(od=a, do=b, deje=b), [] if ak == 'stoji' else [(a, 'whoosh', .3), (b, 'buch' if ak == 'spadne' else 'tuk', .5)])


@kulisa('Izba cez deň alebo v noci s gaučom či posteľou, človek v nej spí, sedí alebo tam nie je. Môže svietiť televízor s nápisom a hodiny.',
        dict(stav='noc', ikona='gauc', typ='ja', akcia='spi', tv='Titulky'),
        dict(stav=vyber({'den': 'cez deň', 'noc': 'v noci'}), ikona=vyber({'gauc': 'gauč', 'postel': 'posteľ'}), typ=kto('kto je v izbe'), akcia=vyber({'spi': 'spí', 'sedi': 'sedí', 'prazdna': 'nikto tam nie je'}),
             tv=txt(24, 'nápis na televízore; bez poľa tam televízor nie je'), cas=txt(5, 'hodiny na stene, napríklad 1:15')),
        ['stav'], kiks={'zhasne': 'zhasne svetlo', 'zasvieti': 'zasvieti'})
def izba(p, akt):
    if akt:
        return Cas(1.9, {}, dict(kiks=.65, hotovo=.8, deje=.8), [(.65, 'cvak', .8)])
    return Cas(1.3 + cit(p.get('tv'), p.get('cas'), slovo=.2), {}, dict(deje=.3), [(0, 'whoosh', .2)])


@kulisa('Mapa so šípkou, ktorá ide k cieľu, alebo s bodkou, ktorá stojí na mieste. Na navigáciu, meškanie, zdieľanie polohy.',
        dict(ciel='Svadba', akcia='ide', kiks='otoci'),
        dict(ciel=txt(14, 'nápis pri cieli'), akcia=vyber({'ide': 'šípka ide k cieľu', 'stoji': 'bodka stojí na mieste'}), ikona=ikona('na čom bodka stojí, napríklad gauč'), popis=txt(16, 'nápis pri tebe, napríklad Meškám 5 min')),
        ['ciel'], kiks={'otoci': 'otočí šípku a cesta vedie inam'})
def mapa(p, akt):
    if akt:
        return Cas(2.5, dict(od=.1), dict(do=.7, kiks=.7, hotovo=1.15, deje=1.15), [(.1, 'motor', .12), (.7, 'skrt', .7), (1.2, 'motor', .16)])
    if p.get('akcia') == 'stoji':
        return Cas(1.3 + cit(p['ciel'], p.get('popis'), slovo=.2), {}, dict(deje=.4), [(.1, 'pop', .3)])
    return Cas(2.0, dict(od=.2, do=1.5), dict(deje=1.5), [(.2, 'motor', .14)])


@kulisa('Jedna veľká fotka s nápisom (dátum, miesto) a srdcom alebo košom. Na omylom označenú starú fotku, mazanie, profilovku.',
        dict(typ='kamaratka', stav='ulica', popis='Júl 2019', akcia='lajk'),
        dict(typ=kto('kto je na fotke'), ikona=ikona('čo je na fotke, ak tam nie je človek'), stav=vyber(MIESTA, 'kde bola odfotená'), popis=txt(16, 'nápis pod fotkou'), akcia=vyber({'lajk': 'človek ťukne na srdce', 'zmaze': 'človek ju vyhodí', 'nic': 'len si ju pozerá'})),
        [], kiks={'lajkne': 'ťukne na srdce', 'zmaze': 'vyhodí ju'})
def fotka(p, akt):
    x = .35 + (cit(p['popis'], slovo=.2) if p.get('popis') else .4)
    c = Cas(x + .7, {}, dict(deje=.3), [(0, 'whoosh', .25)])
    return _klik(c, x + .2, bool(akt), .9) if akt or p.get('akcia') in ('lajk', 'zmaze') else c


@kulisa('Mobil na kábli, zásuvka a percentá batérie. Nabíjačka je v zásuvke, alebo leží vedľa nej. Na vybitý mobil a nabíjanie, ktoré sa nekonalo.',
        dict(percent=3, stav='mimo', cas='7:00'),
        dict(percent=cele(0, 100, 'koľko je v batérii'), stav=vyber({'v_zasuvke': 'nabíja sa', 'mimo': 'nabíjačka leží vedľa zásuvky'}), cas=txt(5, 'čas na mobile, napríklad 7:00')),
        ['percent', 'stav'], kiks={'vytiahne': 'vytiahne nabíjačku zo zásuvky'})
def nabijacka(p, akt):
    if akt:
        return Cas(2.0, {}, dict(kiks=.65, hotovo=1.15, deje=1.15), [(.65, 'skrt', .5), (1.15, 'pop', .5)])
    return Cas(1.8, {}, dict(deje=.4), [(0, 'whoosh', .2)])


def _miesto(popis, **navyse):
    return dict(type='object', properties=dict(text=txt(12, 'nápis nad miestom'), ikona=ikona('čo tam stojí'), **navyse), required=['text'], description=popis)


@kulisa('Vec ide sama po podlahe z miesta na miesto. Vľavo je cieľ, kam má dôjsť, vpravo druhé miesto za otvorenými dverami. Na robotický vysávač, hračku, psa, auto, čokoľvek, čo odíde inam, než malo.',
        dict(ikona='vysavac', kam=dict(text='Obývačka', ikona='gauc'), inam=dict(text='Chodba'), kiks='otoci'),
        dict(ikona=ikona('čo ide'), kam=_miesto('cieľ vľavo, kam to má dôjsť'), inam=_miesto('druhé miesto vpravo; bez ikony tam vidno len otvorené dvere', schody=ano('za dverami vidno schody domu, vec teda odíde von z bytu'))),
        ['ikona', 'kam'], kiks={'otoci': 'otočí vec rukou a tá odíde na druhé miesto'}, treba={'otoci': ['inam']})
def cesta(p, akt):
    if akt:
        return Cas(2.75, dict(od=.1), dict(kiks=.75, hotovo=1.75, deje=1.75), [(.1, 'motor', .16), (.75, 'skrt', .7), (1.2, 'skrt', .5), (1.75, 'motor', .2), (2.45, 'whoosh', .3)])
    return Cas(1.9, dict(od=.2, do=1.4), dict(deje=1.4), [(.2, 'motor', .16), (1.4, 'tuk', .4)])


@kulisa('Posuvné dvere so senzorom nad nimi: niekto alebo niečo k nim príde a dvere sa otvoria, alebo ostanú zatvorené. Na obchod, úrad, garáž, bránu.',
        dict(typ='ja', akcia='mava', napis='Obchod', kiks='zakryje'),
        dict(typ=kto('kto príde k dverám; spolu s ikonou stojí bokom a len sa pozerá'), ikona=ikona('čo príde namiesto človeka, napríklad holub'), akcia=vyber({'stoji': 'čaká', 'mava': 'máva na senzor'}), napis=txt(10, 'nápis vedľa senzora'),
             stav=vyber({'otvoria_sa': 'senzor ho zbadá, dvere sa otvoria a vojde', 'zatvorene': 'ostanú zatvorené'})),
        [], kiks={'zakryje': 'zakryje senzor rukou, dvere ostanú zatvorené', 'pusti': 'senzor už zakrýva, stiahne ruku a dvere sa otvoria'})
def posuvne_dvere(p, akt):
    kto_pride = p.get('typ') or p.get('ikona')
    if akt == 'pusti':
        return Cas(2.7, dict(od=.05, do=.8), dict(kiks=-.05, stiahne=.95, hotovo=1.45, otvor=1.45, vojde=1.8, deje=1.45),
                   [(.15 + i * .18, 'tuk', .2) for i in range(4)] + [(.95, 'whoosh', .25), (1.45, 'motor', .2), (1.5, 'ding', .25)])
    if akt:
        return Cas(2.3, dict(od=.05, do=.45), dict(kiks=.6, hotovo=1.2, deje=1.2), [(.6, 'pop', .4), (.65, 'buch', .4)] + [(1.1 + i * .3, 'whoosh', .12) for i in range(3)])
    if p.get('stav') == 'zatvorene' or not kto_pride:
        return Cas(1.8, dict(od=.05, do=.5), dict(deje=.6), [(.1, 'tuk', .2)])
    return Cas(2.1, dict(od=.05, do=.6), dict(otvor=.75, vojde=1.1, deje=.75), [(.75, 'motor', .2), (.8, 'ding', .25)])


@kulisa('Tma a kužeľ svetla, ktorý niečo hľadá. Jasne vidno to, na čo svetlo dopadne, okolie je v šere, a čo hovorí človek, ktorý ním svieti. Keď hovorí, vidno v jeho ruke, čím svieti, pri pointe aj jeho. Na hľadanie pod gaučom, výpadok prúdu, tajnú návštevu chladničky.',
        dict(ikona='gauc', text='Kde mám okuliare?', svieti=dict(ikona='mobil')),
        dict(ikona=ikona('na čo svetlo svieti'), text=txt(40, 'čo hovorí človek so svetlom; v úvode to nevidno'),
             svieti=dict(type='object', properties=dict(ikona=ikona('vec, ktorou svieti')), required=['ikona'], description='čím svieti; na začiatku kužeľa je jeho ruka s touto vecou, len keď je vyplnený aj text')),
        ['ikona'])
def tma(p, akt):
    if p.get('text'):
        return Cas(.3 + cit(p['text']) + .3, dict(text=.2), dict(deje=.4), [(.2, 'pop', .3)])
    return Cas(1.5, {}, dict(deje=.4), [(.1, 'whoosh', .2), (.8, 'whoosh', .15)])


@kulisa('Dom v reze: vľavo je vonku počasie, v strede múr so zatvorenými dverami, vpravo dnu vec, ktorá mala ísť von a ostala doma. Vonku môže stáť človek, ktorému teraz chýba, v daždi zmokne. Na dáždnik, kľúče, tašku.',
        dict(stav='dazd', ikona='dazdnik_zlozeny', typ='ja', kiks='drzi'),
        dict(stav=vyber(POCASIE, 'aké je vonku počasie: '), ikona=ikona('čo ostalo doma'), typ=kto('kto stojí vonku'), predpoved=ano('kto stojí vonku, drží mobil a na ňom predpoveď s veľkým slnkom')),
        ['stav', 'ikona'], kiks={'drzi': 'drží vec, aby ostala doma'})
def predsien(p, akt):
    if akt:
        return Cas(2.1, {}, dict(kiks=.5, hotovo=1.2, deje=1.2), [(.5, 'skrt', .5), (1.2, 'whoosh', .3)])
    return Cas(1.7, {}, dict(deje=.7), [(.7, 'whoosh', .3)])


@kulisa('Panel s veľkými tlačidlami, najviac dvanásť. Jedno môže svietiť od začiatku. Na výťah, diaľkový ovládač, bankomat, kávovar.',
        dict(tlacidla=['1', '2', '3', '4', '5', '6', '7', '8'], svieti=8, nadpis='Výťah', kiks='stlaci_vsetky'),
        dict(tlacidla=dict(type='array', minItems=2, maxItems=12, items=txt(3, 'číslo alebo znak'), description='tlačidlá v poradí, ako sa čítajú'), nadpis=txt(14, 'nápis nad nimi'),
             svieti=cele(1, 12, 'ktoré v poradí svieti od začiatku'), klik=cele(1, 12, 'ktoré v poradí človek stlačí')),
        ['tlacidla'], kiks={'stlaci_vsetky': 'postláča všetky ostatné, rozsvietia sa ružovo'})
def tlacidla(p, akt):
    n = len(p['tlacidla'])
    if akt:
        k = max(1.0, .155 * (n - bool(p.get('svieti'))))
        return Cas(.5 + k + .4, {}, dict(kiks=.5, hotovo=.5 + k, deje=.5 + k), [(round(.5 + k * (i + .5) / n, 2), 'klik', .6) for i in range(n)])
    c = Cas(1.4, {}, dict(deje=.4), [(0, 'whoosh', .2)])
    return _klik(c, .8, False, .6) if p.get('klik') else c


@kulisa('Pohľad z výťahu, vlaku alebo autobusu, v popredí stojí chrbtom oslovený človek: zastaví sa, dvere sa otvoria, za nimi je ten istý človek, dvere sa zavrú a ide sa ďalej. Po schodoch kráča hore a na každej zastávke je o kúsok ďalej. Každá zastávka je kratšia, na poslednej dvere ostanú otvorené.',
        dict(zastavky=[dict(text='2'), dict(text='3'), dict(text='4', ikona='kava')], typ='pan', stav='schody'),
        dict(zastavky=zoznam(2, 4, dict(text=txt(8, 'číslo poschodia alebo krátky názov'), ikona=ikona('čo má človek za dverami od tejto zastávky navyše; čo už mal, to mu ostane, spolu najviac dve veci')), ['text'], 'zastávky v poradí'),
             typ=kto('kto stojí za dverami'), stav=vyber({'schody': 'kráča popri tebe hore po schodoch', 'chodba': 'stojí na chodbe'})),
        ['zastavky', 'typ'], kde='vec scena')
def vytah(p, akt):
    c, x = Cas(0, {}, {}, []), .15
    for i in range(len(p['zastavky'])):
        c.akcie[f'o{i}'] = round(x, 2)
        c.zvuky += [(round(x, 2), 'ding', .3), (round(x, 2), 'motor', .12)]
        if i < len(p['zastavky']) - 1:
            x += .18 + (.55, .34, .28)[i]
            c.akcie[f'c{i}'] = round(x, 2)
            c.zvuky.append((round(x + .1, 2), 'tuk', .35))
            x += .3
    c.akcie['deje'] = x
    c.d = x + 1.0
    return c


@kulisa('Samoobslužná pokladňa: na obrazovke tovar a cena, vedľa leží tovar. Po stlačení tlačidla ukáže hlášku, bliká jej svetielko a rad za človekom sa pozerá. Na obchod, automat, výdaj balíkov.',
        dict(ikona='rozok', nazov='Rožok', cena='0,15 €', tlacidlo='Overiť vek', hlaska='Čakajte na obsluhu', rad=True, kiks='stlaci'),
        dict(ikona=ikona('tovar vedľa obrazovky'), nazov=txt(14, 'názov tovaru'), cena=txt(10, 'cena'), tlacidlo=txt(14, 'nápis na tlačidle; v úvode ho nevidno'), hlaska=txt(36, 'čo obrazovka ukáže po stlačení'),
             rad=ano('za človekom je rad a všetci sa pozrú')),
        ['ikona', 'nazov'], kiks={'stlaci': 'stlačí tlačidlo za človeka'}, treba={'stlaci': ['tlacidlo', 'hlaska']})
def pokladna(p, akt):
    x = .25 + cit(p['nazov'], p.get('cena'), slovo=.12)
    c = Cas(x + .7, {}, dict(deje=.3), [(0, 'whoosh', .2), (.2, 'ding', .2)])
    if akt or p.get('tlacidlo'):
        k = .7 if akt else x + .2
        c.akcie = dict(poslane=k + .1, deje=k + (.75 if akt else .3), **(dict(kiks=k, hotovo=k + .75) if akt else dict(klik=k)))
        c.zvuky.append((k, 'klik', .8))
        c.d = k + .9
        if p.get('hlaska'):
            h = c.akcie['deje']
            c.akcie['hlaska'] = h
            c.zvuky += [(h + i * .38, 'chyba', .22) for i in range(3)]
            c.d = h + cit(p['hlaska'], slovo=.22) + .35
    return c


@kulisa('Svetlo v byte, dva pohľady. Izba: oslovený človek veľký pod svietiacou lampou hovorí mobilu povel. Domy: v noci dva domy zvonka vedľa seba, na každom jedno veľké svietiace okno, menovky Ty a Sused, jedno okno zhasne. Najprv izba, v ďalšej scéne domy. Na svetlo, ovládanie na diaľku, suseda.',
        dict(stav='domy', typ='sused', ikona='noviny', kiks='zhasne_oproti'),
        dict(stav=vyber({'izba': 'ty doma pod lampou, povieš povel', 'domy': 'tvoj dom a dom suseda zvonka, bez Kiksa zhasne u teba'}), povel=txt(14, 'len v izbe: čo mobilu povieš, napríklad Vypni sa.; s výkričníkom sa trasie'),
             typ=kto('len pri domoch: kto býva vo vedľajšom dome'), ikona=ikona('len pri domoch: čo má ten vedľa v rukách, napríklad knihu; pri pointe ju drží tiež')),
        ['stav'], kde='vec scena', kiks={'zhasne_oproti': 'len pri domoch: siahne susedovi do okna a zhasne mu lampu, u teba svieti ďalej'})
def svetla(p, akt):
    if p['stav'] == 'izba' and not akt:
        return Cas(max(1.5, .5 + cit(p.get('povel') or 'Zhasni.')), {}, dict(povel=.25, deje=.4), [(.25, 'pop', .35)])
    z = 1.35 if akt else .8
    ak, zv = dict(zhasne=z, deje=z), [(0, 'whoosh', .2), (z, 'cvak', .8)]
    if akt:
        ak.update(kiks=.7, hotovo=z)
        zv.append((.7, 'skrt', .5))
    return Cas(z + .85, {}, ak, zv)
