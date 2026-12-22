# Kiks, prototyp v3

Digitálny bug: zaoblený štvorec s jedným posunutým rezom. Levituje, nemá nohy, ruka sa objaví, len keď ju potrebuje (najviac dve).
Ukážky na posúdenie. Živý bot tento priečinok nepoužíva.

- `kiks3.js`: postavička. Nálada mení oči, ústa a to, ako veľmi sa rozpadne.
- `hlas.py`: hlas z 12 vymyslených slabík. Text určuje len dĺžku a melódiu, nie hlásky. Štýly `kiks`, `drobcek`, `textovka`.
- `make3.py`: scenáre videí. Spustenie: `python3 make3.py v1 v2 hl`.
- `make5.py` + `reel5.html`: aktuálne dva druhy obsahu, Záznam (`rz`, hook „Hej, susedka.“) a Priznanie (`rp`, hook „Hej, Adam.“). Každý má stály hook a stály podklad. Hooky kreslia `hookZ` a `hookP` v `kiks3.js`.
- `posts5.html?n=z,p`: statický Záznam (ružový) a Priznanie (čierne).
- Staršie pokusy: `make4.py` + `reel4.html`: formát Záznam (`r1`) a ukážka hookov so zvukovým podpisom (`hk`).
- `vyrazy.html`: 16 výrazov. Kreslí ich funkcia `E(meno, t)` v `kiks3.js`, jeden zdroj pre reely aj posty.
- `posts4.html?n=z1,z2,m`: statický Záznam (celý obrázok je Kiksovo telo), nočná verzia, Story k meninám.
- `posts3.html?n=w1..w4,g,z,n,q,a`: statické posty, `mock3.html`: náhľad profilu (obrázky najprv vyrobí `shot.py`).

Pravidlá: jeden výraz má najviac jeden znak, ružový a s rovnakým rezom ako telo. Pozadie papier alebo atrament, jediná farba je ružová a patrí Kiksovi a jeho replikám. Čierny text = fakt alebo divák.
Hlas je vlastný kód podľa pravidiel z verejných projektov ut-voice, r-babble a sfx-skill (všetky MIT), ich kód tu nie je.
Font Rubik (OFL, licencia v `fonts/`).
