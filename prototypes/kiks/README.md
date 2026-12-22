# Kiks, prototyp v3

Digitálny bug: zaoblený štvorec s jedným posunutým rezom. Levituje, nemá nohy, ruka sa objaví, len keď ju potrebuje (najviac dve).
Ukážky na posúdenie. Živý bot tento priečinok nepoužíva.

- `kiks3.js`: postavička. Nálada mení oči, ústa a to, ako veľmi sa rozpadne.
- `hlas.py`: hlas z 12 vymyslených slabík. Text určuje len dĺžku a melódiu, nie hlásky. Štýly `kiks`, `drobcek`, `textovka`.
- `make3.py`: scenáre videí. Spustenie: `python3 make3.py v1 v2 hl`.
- `slucka.py` + `make14.py`: schválená hudba. Slučka zo Suna (Lazy Loop, 105 BPM) pod celý reel. Reely sa začínajú na tej istej fráze, slučka sa predĺži strihom na dobe tam, kde sa skladba opakuje, a záverečný úder padne 0,72 s po začiatku „Zapisujem si.“ Skladbu ani ukážky s ňou do verejného repa nedávame, `make14.py` ju čaká v `suno/lazy.mp3`.
- `vyroba.py`: výroba ďalších 14 schválených reelov (`python3 vyroba.py [norender] meno ...`). Scény sú v `scenare.js`, spoločné kulisy v `kulisy.js` a `pomocky.js`, stránka je `reely.html`. Hudbu ku každej dĺžke poskladá sama a zvyšok do najbližšej polovice taktu rozloží do scén. Celá obrazovka nesmie blikať, blesk je vždy len jeden.
- `obrazky.py` + `posts6.html`: štyri statické posty 1080 × 1350.
- Kontrola: `hark.py` spraví hárok snímok pred renderom, `over.py` zmeria hotové videá, `hlasitost.py` pomer hlasu, zvukov a hudby.
- `znama.py` + `make13.py`: záloha, prednosť dostala Lazy Loop. Známe voľné melódie zahrané elektronicky pod celý reel, Záznam kankán (Offenbach, 1858), Priznanie V sieni kráľa hôr (Grieg, 1875). Hudba nemá prestávky, tempo sa počíta tak, aby posledný tón padol na „Zapisujem si.“, a v pásme Kiksovho hlasu uhne vždy, keď hovorí. Ukážky `ukazky/27-*`.
- `klavir.py` + `make12.py` + `reel10.html`: zamietnuté 22. 12. 2026. Pôvodné tóny z `make9.py` hrá nahrané staré pianíno, Kiks si k nemu pohmkáva a klavír vždy zmĺkne, keď Kiks hovorí. Party sú písané na dej. Reel sa začína susedským klopaním (päť úderov) a končí dvoma, ktoré ho dopovedia; v Priznaní je posledný tón najprv vedľa. Treba `fluidsynth` a `musescore-general-soundfont` (licencia MIT). `python3 make12.py z p`, voľba `bez` vypne pohmkávanie. Ukážky `ukazky/26-*`.
- `skladba.py` + `make11.py`: reely so skladbou zo Suna („Silence Then Drop“, 108 BPM, b mol), zamietnuté 22. 12. 2026: melódia skladby sa bije s Kiksovým hlasom. Mapa častí je v `skladba.py`: háčik od začiatku, napätie 16,2 s, vrchol 18,4 s, suchý akord 0,92 s na záverečný zlý a správny tón. Záznam hrá čisto, Priznanie sa zasekáva, pláva a pri chybe sa zastaví ako páska. Skladba nie je v repe, cestu k nej udáva premenná `SKLADBA`. `python3 make11.py z p`, potom `python3 kontrola_zvuku.py` zmeria hlas voči hudbe, tichá a strihy.
- `strih.py`: strihač hudby. Skladbu raz rozreže na päť častí (háčik, dej, napätie, vrchol, bodka) a pri každom reeli ich poskladá podľa dĺžky scén. Všetky strihy sú na celých dobách, pri pointe je ticho, vrchol začína na „Zapisujem si.“ `python3 strih.py` spustí skúšku na umelej skladbe. Tempo nájde sám, začiatok prvej doby len pri rovnej base, preto ho treba raz potvrdiť ručne.
- `suno.md`: aktuálne prompty do Suna.
- `hudba.py`: tri náčrty Kiksovej hudby (A Takmer správne, B Zvuky mobilu, C Čakacia linka), každý v čistej podobe pre Záznam a pokazenej pre Priznanie, a záverečný podpis zlý tón, ticho, správny tón. `python3 make10.py C z p` ich primieša do reelov z `make9.py`. Nahradí ich skladba zo Suna. Ukážky: `ukazky/25-hudba-1.mp4` (C), `-2` (A), `-3` (B).
- `make9.py` + `reel9.html`: aktuálne reely, Záznam (`z`, hook „Hej, susedka.“, príloha zabudnutá dvakrát, Marek odpíše „Kde?“) a Priznanie (`p`, hook „Hej, Adam.“, tlačiareň). Spustenie: `python3 make9.py z p`. Hooky kreslia `hookZ` a `hookP` v `kiks3.js`, vec v hooku sa pridáva v scéne `a`, koniec kreslí `zaver` v `reel9.html` a časuje `koniec` v `make9.py`.
- `posty.py`: texty prvých 20 postov (druh, formát, oslovenie, vec v hooku, dej, pointa, nadpis v zápisníku). Schválené 22. 12. 2026.
- `make8.py` + `reel8.html`: predošlá verzia bez Marekovej odpovede.
- `make7.py` + `reel7.html`: predošlá verzia s dlhou pauzou pred pointou.
- `make6.py` + `reel6.html`: predošlá verzia s iným koncom.
- `make5.py` + `reel5.html`: predošlá verzia tých istých reelov. Pointu v nej nebolo vidno, nepoužívať.
- `posts5.html?n=z,p`: statický Záznam (ružový) a Priznanie (čierne).
- Staršie pokusy: `make4.py` + `reel4.html`: formát Záznam (`r1`) a ukážka hookov so zvukovým podpisom (`hk`).
- `vyrazy.html`: 16 výrazov. Kreslí ich funkcia `E(meno, t)` v `kiks3.js`, jeden zdroj pre reely aj posty.
- `posts4.html?n=z1,z2,m`: statický Záznam (celý obrázok je Kiksovo telo), nočná verzia, Story k meninám.
- `posts3.html?n=w1..w4,g,z,n,q,a`: statické posty, `mock3.html`: náhľad profilu (obrázky najprv vyrobí `shot.py`).

V hooku je od prvej snímky vec, o ktorej reel je (mail, tlačiareň). Drží sa nad y = 1750, nižšie je popis Instagramu.

Stály koniec oboch druhov: „Toto som spôsobil ja.“ / „Toto si spôsobil ty.“ / „Toto si spôsobila ty.“, potom 0,6 s od konca vety (z toho 0,5 s úplné ticho), potom „Zapisujem si.“, čiarka v zápisníku a úškrn (výraz `podfuk`). Posledný záber je vždy rovnaký, mení sa farba pozadia a nadpis v zápisníku.

Pravidlá pre pointu (skilly joke-engineering a short-form-video, overené slepým testom):
1. Jeden reel má jednu situáciu, jednu chybu a jednu pointu.
2. Čo hovorí text, to v tej chvíli vidno na obrázku.
3. Najprv vidno, ako sa to malo stať, potom ako sa to pokazilo.
4. Celá veta je na obrazovke naraz a ostane aspoň 1 s + 1/3 s na slovo (okrem hooku a stáleho konca).
5. Vtip, ktorý sa nedá nakresliť, ide do statického postu alebo do koša.

Slepý test: snímky po 0,5 s dostane AI, ktorá Kiksa nepozná, a povie, čo sa stalo a kde je vtip. Keď pointu nepovie sama, reel sa prerába. Zrozumiteľnosť z 10, stará a nová verzia: tlačiareň 6 až 7 a 8, mail 7 až 8 a 8. Vtipnosť: tlačiareň 5 a 6, mail 5 až 6 a 6. Hodnotiteľ dostane len snímky a otázky, preto sa test púšťa v prázdnom priečinku cez `claude -p` bez nastavení a histórie. Agent spustený z rozhovoru vidí aj zadanie a na test sa nehodí.

Po chybe musí prísť reakcia, na ktorej vtip dopadne, najlepšie suchá veta od niekoho tretieho. Zápisník sa ukáže až v závere.

Pravidlá pre vzhľad: jeden výraz má najviac jeden znak, ružový a s rovnakým rezom ako telo. Pozadie papier alebo atrament, jediná farba je ružová a patrí Kiksovi a jeho replikám. Čierny text = fakt alebo divák.
Hlas je vlastný kód podľa pravidiel z verejných projektov ut-voice, r-babble a sfx-skill (všetky MIT), ich kód tu nie je.
Font Rubik (OFL, licencia v `fonts/`).
