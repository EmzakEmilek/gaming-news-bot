# Kiks, prototyp v3

Digitálny bug: zaoblený štvorec s jedným posunutým rezom. Levituje, nemá nohy, ruka sa objaví, len keď ju potrebuje (najviac dve).
Ukážky na posúdenie. Živý bot tento priečinok nepoužíva.

- `kiks3.js`: postavička. Nálada mení oči, ústa a to, ako veľmi sa rozpadne.
- `hlas.py`: hlas z 12 vymyslených slabík. Text určuje len dĺžku a melódiu, nie hlásky. Štýly `kiks`, `drobcek`, `textovka`.
- `make3.py`: scenáre videí. Spustenie: `python3 make3.py v1 v2 hl`.
- `posts3.html?n=w1..w4,g,z,n,q,a`: statické posty, `mock3.html`: náhľad profilu (obrázky najprv vyrobí `shot.py`).

Pravidlá: pozadie papier alebo atrament, jediná farba je ružová a patrí Kiksovi a jeho replikám. Čierny text = fakt alebo divák.
Hlas je vlastný kód podľa pravidiel z verejných projektov ut-voice, r-babble a sfx-skill (všetky MIT), ich kód tu nie je.
Font Rubik (OFL, licencia v `fonts/`).
