"""Kulisy z mobilu a počítača: popis pre AI, časy a zvuky. Kresba je v skladac_mobil.js."""
from skladac_katalog import POCASIE, Cas, ano, cele, cit, ikona, kto, kulisa, pisanie, txt, vyber, zoznam


def _klik(c: Cas, kedy: float, kiks: bool, po=.55, zvuk='klik', citat=0.0) -> Cas:
    """Doplní stlačenie tlačidla: ťukne človek (klik) alebo Kiks (kiks až hotovo). Vec sa stane v čase poslane.
    citat = čas, dokedy treba čítať. Ak text ostane vidno aj po kliknutí, klikne sa skôr a dočíta sa potom, aby sa v reeli hneď niečo dialo."""
    kedy = min(kedy, 1.05) if citat else kedy
    c.akcie.update(dict(kiks=kedy, hotovo=kedy + .22, poslane=kedy + .04, deje=kedy + .04) if kiks else dict(klik=kedy, poslane=kedy, deje=kedy))
    c.zvuky.append((kedy, zvuk, .7))
    c.d = max(kedy + po + (.3 if kiks else 0), citat)
    return c


@kulisa('Rozpísaná správa, ktorá sa píše po písmenách a potom odíde. Na všetko, čo sa pokazí písaním: zlý príjemca, preklep, oprava textu.',
        dict(komu='Šéf', text='Prídem hneď.', kiks='prepise', novy_text='Prídem hnedý.'),
        dict(text=txt(60, 'text správy; hviezdička pred slovom ho po dopísaní zvýrazní, napríklad zle napísaný deň, ktorý by divák prehliadol'), komu=txt(16, 'komu píšeš; vynechaj, ak by to prezradilo pointu'), tlacidlo=txt(12, 'nápis na tlačidle, inak Odoslať'),
             akcia=vyber({'odosle': 'človek ju po dopísaní odošle', 'pise': 'len píše, neodošle'}), novy_text=txt(60, 'na čo Kiks správu prepíše')),
        ['text'], kiks={'prepise': 'prepíše správu na novy_text', 'odosle': 'odošle ju za človeka'}, treba={'prepise': ['novy_text']})
def sprava(p, akt):
    vstup, zv, k = pisanie(p['text'].replace('*', ''))
    c = Cas(k + .6, vstup, {}, zv)
    if akt == 'prepise':
        a = k + .3
        c.akcie = dict(kiks=a, hotovo=a + .5, deje=a + .5)
        c.zvuky += [(a, 'skrt', .6), (a + .5, 'tuk', .8)]
        k = a + .5 + cit(p['novy_text'], slovo=.18)
        c.d = k + .3
    if akt == 'odosle' or p.get('akcia', 'odosle') == 'odosle':
        d = dict(c.akcie)
        _klik(c, k + .4, akt == 'odosle')
        c.akcie.update({x: y for x, y in d.items() if x != 'deje'})
        c.zvuky.append((c.akcie['poslane'] + .08, 'whoosh', .3))
    return c


@kulisa('Chat s jednou až tromi bublinami, ktoré prichádzajú postupne. Na krátky rozhovor alebo na to, čo komu prišlo. Pointu sem nepíš, tá má svoje miesto.',
        dict(s_kym='Kamarát', bubliny=[dict(kto_pise='oni', text='Kúpiš cestou chlieb?')]),
        dict(s_kym=txt(16, 'meno hore; pri skupine názov skupiny'), clenov=cele(3, 9999, 'počet členov, len pri skupine'),
             bubliny=zoznam(1, 3, dict(kto_pise=vyber({'ja': 'oslovený človek (vpravo)', 'oni': 'druhá strana (vľavo)'}), text=txt(32, 'text; pri hlasovke jej dĺžka, napríklad 6 min'),
                                       typ=vyber({'text': 'správa', 'hlasovka': 'hlasová správa'}), meno=txt(12, 'kto píše, len v skupine')),
                            ['kto_pise', 'text'], 'správy v poradí, ako prídu'),
             pod_bublinou=txt(28, 'malý popis pod poslednou bublinou, napríklad kto alebo čo ju naozaj poslalo; len keď sú bubliny najviac dve'),
             pise=ano('na konci sa ukážu tri bodky, druhá strana odpisuje'),
             stav=vyber({'nic': 'nič', **POCASIE}, 'okno za človekom, ktorý hovorí pointu, a počasie v ňom: ')),
        ['bubliny'], kiks={'napise': 'poslednú tvoju bublinu napíše on'})
def chat(p, akt):
    b, vstup, zv, x = p['bubliny'], {}, [], .1
    moje = [i for i, a in enumerate(b) if a['kto_pise'] == 'ja']
    c = Cas(0, vstup, {}, zv)
    for i, a in enumerate(b):
        if akt == 'napise' and moje and i == moje[-1]:
            x = max(x, .6)
            c.akcie = dict(kiks=x - .05, hotovo=x + .25, deje=x)
        vstup[f'b{i}'] = x
        zv.append((x, 'pop' if a['kto_pise'] == 'ja' else 'ding', .28))
        x += .9 if a.get('typ') == 'hlasovka' else cit(a['text'], slovo=.23) + .1
    if p.get('pise'):
        vstup['pise'] = x
        x += .7
    c.akcie.setdefault('deje', vstup[f'b{len(b) - 1}'])
    c.d = max(1.4, x + .2)
    return c


@kulisa('Veľká hlasová správa s obrovským počtom minút. Nahráva sa (minúty pribúdajú až po celú dĺžku) alebo sa prehráva. Na dlhé hlasovky.',
        dict(minut=9, akcia='nahrava'),
        dict(minut=cele(1, 99, 'koľko minút trvá, slovo minút sa doplní samo'), akcia=vyber({'nahrava': 'minúty pribúdajú a hlasovka odíde', 'prehrava': 'niekto ju počúva'}), meno=txt(18, 'nápis pod ňou, napríklad od koho je')),
        ['minut'], kiks={'posle': 'odošle ju za človeka'})
def hlasovka(p, akt):
    if p.get('akcia') == 'prehrava':
        return Cas(1.7, dict(od=0, do=1.6), {}, [(0, 'pop', .3)])
    c = Cas(0, dict(od=.2, do=1.35), {}, [(.05, 'pop', .3)] + [(round(.25 + i * .1, 2), 'klaves', .1) for i in range(11)])
    _klik(c, 1.65, akt == 'posle', .6)
    c.zvuky.append((1.72, 'whoosh', .3))
    return c


@kulisa('Hovor na celý displej: komu voláš alebo kto volá, a potom kto to naozaj zdvihol (nakreslený človek). Na omyly s číslom, hovor z vrecka, nečakaného volajúceho.',
        dict(meno='Mama', akcia='vola', typ='sef', text='Kedy prídeš domov?'),
        dict(meno=txt(14, 'meno na displeji'), akcia=vyber({'vola': 'voláš ty', 'zvoni': 'niekto volá tebe'}), typ=kto('kto je na druhej strane; bez toho sa len vyzváňa'),
             text=txt(44, 'čo do telefónu povieš ty'), cas=txt(5, 'dĺžka hovoru, napríklad 14:02')),
        ['meno'], kiks={'vytoci': 'zavolá za človeka', 'zdvihne': 'zdvihne za človeka'})
def hovor(p, akt):
    zv = [(x, 'zvon' if p.get('akcia') == 'zvoni' else 'ton', .16) for x in (.1, .7)]
    c = Cas(1.6, {}, dict(deje=.1), zv)
    if akt in ('vytoci', 'zdvihne'):
        c.akcie = dict(kiks=.6, hotovo=.8, deje=.8)
        c.d, x = 1.9, 1.32
        zv.append((.6, 'klik', .8))
    elif p.get('akcia') == 'zvoni' and p.get('typ'):
        c.akcie, x = dict(klik=.8, deje=.95), .95
        zv.append((.8, 'klik', .8))
    else:
        x = .6
    if p.get('typ'):
        c.akcie['zdvihne'] = x
        c.akcie['deje'] = x
        zv.append((x, 'pop', .4))
        c.d = x + 1.0
        if p.get('text'):
            c.akcie['text'] = x + .4
            zv.append((x + .4, 'pop', .25))
            c.d = x + .4 + cit(p['text'])
    return c


@kulisa('Správa spadne do skupiny: veľký názov, veľký počet členov a päť veľkých hláv, ktoré si ju prečítajú. Na správy, ktoré odišli všetkým.',
        dict(nazov='Rodina', clenov=24, text='Na oslavu nejdem.'),
        dict(nazov=txt(16, 'názov skupiny'), clenov=cele(3, 9999, 'počet členov'), text=txt(48, 'správa, ktorá do nej prišla')),
        ['nazov', 'clenov'], kde='vec scena', kiks={'posle': 'pošle ju tam on'})
def skupina(p, akt):
    x = .1 + (.5 if akt else 0)
    h = x + (cit(p.get('text'), zac=.2, slovo=.13) if p.get('text') else 0) + .1
    c = Cas(h + 1.5, dict(sprava=x, hlavy=h), dict(precitane=h + .65, deje=h + .65), [(x, 'pop', .35)] + [(h + i * .07, 'tuk', .2) for i in range(8)])
    if akt:
        c.akcie.update(kiks=x - .05, hotovo=x + .2)
    return c


@kulisa('Videohovor s jedným až štyrmi ľuďmi a tlačidlom, na ktoré sa ťukne. Na zdieľanie obrazovky, zabudnutú kameru, poradu z domu.',
        dict(ludia=[dict(typ='sef'), dict(typ='kamaratka'), dict(typ='klient')], tlacidlo='Zdieľať obrazovku'),
        dict(ludia=zoznam(1, 4, dict(typ=kto()), ['typ'], 'kto je v hovore; kto povie pointu, nech je prvý'), tlacidlo=txt(20, 'nápis na tlačidle pod hovorom')),
        ['ludia'], kiks={'klikne': 'ťukne na tlačidlo za človeka'}, treba={'klikne': ['tlacidlo']})
def videohovor(p, akt):
    c = Cas(1.7, {}, dict(deje=.3), [(0, 'pop', .25)])
    return _klik(c, .7 + cit(p['tlacidlo'], zac=.1), akt == 'klikne') if p.get('tlacidlo') else c


@kulisa('Vyhľadávač cez celú šírku s veľkým hľadaným textom, prípadne s výsledkami. S divaci = true ho naraz vidia aj ľudia z videohovoru pod ním.',
        dict(text='ako uvariť vajce', vysledky=['Vajce na tvrdo', 'Koľko minút', 'Objednaj si'], navstiveny=2, divaci=True),
        dict(text=txt(44, 'čo hľadáš'), vysledky=dict(type='array', minItems=1, maxItems=3, items=txt(30, 'výsledok'), description='nájdené výsledky, na obraze sú očíslované'),
             navstiveny=cele(1, 3, 'ktorý výsledok v poradí už človek otváral, je sivý s fajkou'),
             divaci=ano('text je tam hneď celý a pozerajú sa naň cudzí ľudia'), novy_text=txt(44, 'na čo Kiks hľadanie prepíše')),
        ['text'], kiks={'prepise': 'prepíše hľadaný text na novy_text'}, treba={'prepise': ['novy_text']})
def vyhladavac(p, akt):
    vstup, zv, k = pisanie(p['text'])
    if p.get('divaci'):
        zv, k = [(0, 'whoosh', .35), (.12, 'buch', .35)], cit(p['text'], slovo=.28) + .1
    c = Cas(k + .5, vstup, dict(deje=.3 if p.get('divaci') else k), zv)
    if akt == 'prepise':
        c.akcie = dict(kiks=k + .3, hotovo=k + .8, deje=k + .8)
        c.zvuky += [(k + .3, 'skrt', .6), (k + .8, 'tuk', .8)]
        k += .8 + cit(p['novy_text'], slovo=.18)
        c.d = k + .3
    if p.get('vysledky'):
        v = .45 if p.get('divaci') and akt != 'prepise' else k + .2
        c.akcie['vysledky'] = v
        c.zvuky.append((v, 'pop', .3))
        c.d = k + .2 + cit(*p['vysledky'], zac=.2, slovo=.17)
    return c


@kulisa('Okno s hláškou, ktoré vyskočí cez displej, s jedným alebo dvoma tlačidlami. Na aktualizácie, súhlasy, upozornenia a otázky typu „Naozaj?“.',
        dict(nadpis='Aktualizácia', text='Aktualizovať teraz?', tlacidla=['Áno', 'Neskôr'], klik=1, kiks='klikne', po_kliku='Aktualizujem, 1 %'),
        dict(nadpis=txt(18, 'nadpis v lište okna'), text=txt(60, 'hláška'), tlacidla=dict(type='array', minItems=1, maxItems=2, items=txt(12, 'nápis'), description='tlačidlá, prvé je hlavné'),
             klik=cele(1, 2, 'na ktoré tlačidlo sa ťukne; bez poľa na nič'), po_kliku=txt(36, 'čo sa v okne ukáže po ťuknutí')),
        ['text'], kiks={'klikne': 'ťukne na tlačidlo za človeka'}, treba={'klikne': ['tlacidla']})
def okno(p, akt):
    x = .25 + cit(p['text'], slovo=.2)
    c = Cas(x + .5, {}, dict(deje=.1), [(0, 'ding', .3)])
    if p.get('tlacidla') and (p.get('klik') or akt == 'klikne'):
        _klik(c, x + .3, akt == 'klikne', .3 + cit(p['po_kliku']) if p.get('po_kliku') else .55)
    return c


@kulisa('Formulár s jedným políčkom, tlačidlom a odpoveďou stránky. Na heslá, kódy, prihlásenie, nahlásenie spotreby, objednanie k lekárovi.',
        dict(nadpis='Nové heslo', hodnota='Repa2020', tlacidlo='Potvrdiť', hlaska='Heslo je príliš krátke.', stav='chyba'),
        dict(nadpis=txt(26, 'čo stránka chce'), hodnota=txt(20, 'čo do políčka napíšeš'), typ=vyber({'text': 'vidno, čo píšeš', 'heslo': 'vidno len bodky'}), tlacidlo=txt(16, 'nápis na tlačidle, inak Potvrdiť'),
             hlaska=txt(40, 'čo stránka odpovie'), stav=vyber({'ok': 'v poriadku', 'chyba': 'odmietnuté, políčko sa zatrasie'}), novy_text=txt(20, 'na čo Kiks políčko prepíše'),
             notebook=ano('pointu hovorí človek, ktorý má tvoj notebook v rukách'),
             pokusy=dict(type='array', minItems=1, maxItems=3, items=txt(20, 'pokus'), description='čo človek skúsil ešte predtým, stránka každý pokus odmietne krížikom bez slov; hodnota je posledný pokus')),
        ['nadpis'], kiks={'prepise': 'prepíše políčko na novy_text', 'klikne': 'potvrdí to za človeka'}, treba={'prepise': ['novy_text', 'hodnota']})
def formular(p, akt):
    if not p.get('hodnota') and not p.get('hlaska') and not akt:
        return Cas(1.4, dict(pis0=0, pis1=.1))
    x, skusane, zv0, po = .12, {}, [], ''
    for i, a in enumerate(p.get('pokusy') or []):
        d = max(.14, .05 * (len(a) - (len(po) if a.startswith(po) else 0)))
        skusane.update({f's{i}': round(x, 2), f'e{i}': round(x + d, 2)})
        zv0 += [(round(x, 2), 'klaves', .3), (round(x + d + .1, 2), 'chyba', .3)]
        x, po = x + d + .4, a
    h = p.get('hodnota') or ''
    vstup, zv, k = pisanie(h[len(po):] if po and h.startswith(po) else h, od=x if skusane else .2, znak=.07, najmenej=.2 if skusane else .3, najviac=.9)
    c = Cas(k + .5, {**vstup, **skusane}, {}, zv0 + zv)
    d = {}
    if akt == 'prepise':
        d = dict(kiks=k + .15, hotovo=k + 1.25)
        c.zvuky += [(k + .15, 'skrt', .6), (k + .7, 'skrt', .4), (k + 1.25, 'tuk', .8)]
        k += 1.25 + cit(p['novy_text'], zac=.1, slovo=.18)
    _klik(c, k + (.3 if skusane or akt == 'prepise' else .4), akt == 'klikne', .35 if akt == 'prepise' else .5)
    c.akcie.update(d)
    c.akcie['hlaska'] = c.akcie['poslane'] + .22
    if p.get('hlaska'):
        c.zvuky.append((c.akcie['hlaska'], 'chyba' if p.get('stav') == 'chyba' else 'ding', .4))
        c.d = c.akcie['hlaska'] + cit(p['hlaska'], slovo=.22) + .15
    return c


@kulisa('Lišta priebehu s obrovskými percentami. Na sťahovanie, aktualizáciu, nahrávanie, čokoľvek, čo sa zasekne tesne pred koncom.',
        dict(nadpis='Sťahujem film', od=60, do=100, kiks='ukradne'),
        {'nadpis': txt(26, 'čo sa deje'), 'od': cele(0, 100, 'percentá na začiatku'), 'do': cele(0, 100, 'percentá na konci')},
        ['nadpis', 'do'], kiks={'ukradne': 'odlomí posledné percento', 'vrati': 'potlačí lištu späť na začiatok'})
def priebeh(p, akt):
    c = Cas(1.9, dict(od=.15, do=1.25), dict(deje=1.25), [(.15, 'motor', .12)])
    if akt:
        c.akcie = dict(kiks=1.45, hotovo=2.0, deje=2.0)
        c.zvuky += [(1.45, 'skrt', .7), (2.0, 'pop', .4)]
        c.d = 2.65
    return c


@kulisa('Zoznam s dvoma až štyrmi riadkami: kontakty, nastavenia s prepínačmi, nákupný zoznam, výber z možností. Čím menej riadkov, tým sú väčšie.',
        dict(nadpis='Kontakty', polozky=[dict(text='Mama', typ='teta'), dict(text='Šéf', typ='sef')], kiks='vymeni'),
        dict(nadpis=txt(18, 'nadpis'), polozky=zoznam(2, 4, dict(text=txt(18, 'nápis'), stav=vyber({'zapnute': 'prepínač zapnutý', 'vypnute': 'prepínač vypnutý'}), typ=kto('tvár pri riadku'), ikona=ikona('predmet pri riadku')), ['text'], 'riadky'),
             klik=cele(1, 4, 'na ktorý riadok sa ťukne (prepne sa alebo označí)')),
        ['polozky'], kiks={'vymeni': 'prehodí nápisy prvých dvoch riadkov, tváre ostanú', 'prepne': 'ťukne na riadok klik za človeka'}, treba={'prepne': ['klik']})
def zoznam_(p, akt):
    x = .3 + cit(*[a['text'] for a in p['polozky']], slovo=.2)
    c = Cas(x + .5, dict(r=0), dict(deje=.3), [(0, 'whoosh', .2)])
    if akt == 'vymeni':
        c.akcie = dict(kiks=max(.7, x - .1), hotovo=max(.7, x - .1) + .7, deje=max(.7, x - .1) + .7)
        c.zvuky += [(c.akcie['kiks'], 'skrt', .7), (c.akcie['hotovo'], 'tuk', .8)]
        c.d = c.akcie['hotovo'] + .75
    elif p.get('klik'):
        _klik(c, x + .3, akt == 'prepne', citat=x + .5)
    return c


@kulisa('Mail s nadpisom, veľkým textom, prípadne kresbou a prepínačom. Na automatickú odpoveď, pozvánku, oznam, potvrdenie objednávky.',
        dict(nadpis='Automatická odpoveď', text='Som do piatka preč.', ikona='slnecnik', prepinac=True),
        dict(nadpis=txt(24, 'predmet mailu alebo čo sa nastavuje'), text=txt(60, 'text mailu'), ikona=ikona('kresba v maile'), prepinac=ano('dole je prepínač a človek ho zapne; nápis Zapnutá, Zapnutý alebo Zapnuté sa riadi prvým slovom nadpisu'), novy_text=txt(60, 'na čo Kiks mail prepíše')),
        ['nadpis', 'text'], kiks={'prepise': 'prepíše mail na novy_text', 'zapne': 'zapne prepínač za človeka'}, treba={'prepise': ['novy_text'], 'zapne': ['prepinac']})
def mail(p, akt):
    x = .2 + cit(p['nadpis'], p['text'], slovo=.22)
    c = Cas(x + .4, {}, dict(deje=.2), [(0, 'whoosh', .25)])
    if akt == 'prepise':
        c.akcie = dict(kiks=x + .2, hotovo=x + .7, deje=x + .7)
        c.zvuky += [(x + .2, 'skrt', .6), (x + .7, 'tuk', .8)]
        c.d = x + 1.0 + cit(p['novy_text'], slovo=.2)
    elif p.get('prepinac'):
        _klik(c, x + .1, akt == 'zapne', citat=x + .5)
    return c


@kulisa('Upozornenia, ktoré jedno po druhom padajú na displej, na konci môže naskočiť ich počet. Na záplavu správ, pripomienky, zmeškané hovory.',
        dict(polozky=[dict(meno='Mama', text='Už si jedol?'), dict(meno='Mama', text='Haló?'), dict(meno='Mama', text='Volám otcovi.')], pocet=17),
        dict(polozky=zoznam(1, 4, dict(meno=txt(16, 'od koho alebo z čoho'), text=txt(28, 'text'), ikona=ikona('kresba namiesto písmena')), ['meno', 'text'], 'upozornenia v poradí'), pocet=cele(0, 9999, 'počet, ktorý naskočí na konci')),
        ['polozky'])
def notifikacie(p, akt):
    vstup, zv, x = {}, [], .1
    for i, a in enumerate(p['polozky']):
        vstup[f'b{i}'] = x
        zv.append((x, 'ding', .28))
        x += .2 + .14 * len((a['meno'] + ' ' + a['text']).split())
    c = Cas(x + .55, vstup, dict(deje=x), zv)
    if p.get('pocet'):
        c.akcie['pocet'] = x
        c.zvuky.append((x, 'buch', .4))
        c.d = x + 1.1
    return c


@kulisa('Súbory, ktoré jeden po druhom prídu cez celú šírku a odídu. Veľké je to, čím sa líšia, názov je nad tým. Na verzie toho istého súboru, prílohy, zmenený termín.',
        dict(subory=[dict(nazov='rozpocet_maj', popis='Piatok'), dict(nazov='rozpocet_jun', popis='Sobota')]),
        dict(subory=zoznam(1, 4, dict(nazov=txt(22, 'názov súboru'), popis=txt(16, 'čo je v ňom iné, jedno alebo dve slová')), ['nazov', 'popis'], 'súbory v poradí, ako odchádzajú'), ikona=ikona('malá kresba v súbore')),
        ['subory'])
def subory(p, akt):
    c, x = Cas(0, {}, {}, []), 0
    for i, a in enumerate(p['subory']):
        c.akcie[f'b{i}'] = round(x, 2)
        c.zvuky.append((round(x, 2), 'whoosh', .3))
        x += .4 + cit(a['nazov'], a['popis'], zac=.25, slovo=.15)
    c.akcie['deje'] = c.akcie[f'b{len(p["subory"]) - 1}']
    c.d = x + .1
    return c


@kulisa('Reklama cez celý displej s tovarom, cenou, tlačidlom a krížikom v rohu. Človek ju chce zavrieť. Na reklamy, omylom kúpené veci, krížik, ktorý sa nedá trafiť.',
        dict(ikona='panvica', nazov='Panvica', cena='19 €', kiks='posunie'),
        dict(ikona=ikona('čo reklama ponúka'), nazov=txt(16, 'názov tovaru'), cena=txt(10, 'cena'), tlacidlo=txt(14, 'nápis, inak Kúpiť; v reeli sa po ťuknutí zmení na Objednané'),
             akcia=vyber({'zavrie': 'človek trafí krížik a reklama zmizne', 'kupi': 'človek ťukne na tlačidlo', 'pozera': 'reklama len svieti'})),
        ['ikona', 'nazov'], kiks={'posunie': 'presunie krížik na tlačidlo, človek naň ťukne a tovar si objedná'})
def reklama(p, akt):
    c = Cas(1.5, {}, dict(deje=.1), [(0, 'ding', .3)])
    if akt:
        c.akcie = dict(kiks=.7, hotovo=1.45, klik=1.75, poslane=1.8, deje=1.8)
        c.zvuky += [(.7, 'skrt', .7), (1.2, 'whoosh', .3), (1.75, 'klik', .7), (1.9, 'ding', .35)]
        c.d = 2.7
    elif p.get('akcia', 'zavrie') != 'pozera':
        _klik(c, .95, False, .6)
    return c
