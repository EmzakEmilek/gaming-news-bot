# d: druh (z = Záznam, p = Priznanie), f: formát, h: oslovenie, v: vec v hooku, s: dej, r: pointa, n: nadpis v zápisníku
P=[
('p','reel','Hej, Mária.','slúchadlá','V tichej čakárni Kiks odpojí slúchadlá a mobil hrá nahlas. Na obrazovke svieti: Zvuky veľrýb, 4. časť.','Pán oproti: „Trojka bola lepšia.“','Slúchadlá'),
('z','reel','Hej, sused.','mobil so správou','Kamarátovi píšeš „Šéf ma dnes ničí.“ Pošleš to šéfovi. Rýchlo správu vymažeš a chvíľu je ticho.','Šéf: „A to je ešte len utorok.“','Zlý príjemca'),
('p','reel','Hej, Adam.','pokazená tlačiareň','Skúšobnú stranu tlačiareň vytlačí bez problémov. Zmluvu pokrčí a na displeji svieti CHYBA.','Dvierka sa otvoria a papier vnútri ťahá Kiks.','Tlačiareň'),
('z','reel','Hej, susedka.','mail','Pošleš mail bez prílohy. Marek sa pýta „A príloha?“ Odpíšeš „Prepáč, tu je.“ a zabudneš ju znova.','Marek: „Kde?“','Bez prílohy'),
('p','obrázok','Hej, Martin.','','Wi-Fi má plný signál a nič sa nenačíta.','Poslednú čiarku som dokreslil.','Wi-Fi'),
('z','reel','Hej, sused.','budík 6:00','Budíky 6:00, 6:05 a 6:10 sa volajú Vstávaj, Naozaj vstávaj a Posledný. Ruka vypne všetky tri. Je 7:40.','Na zajtra pridáš štvrtý. Volá sa Teraz už fakt.','Budík'),
('p','reel','Hej, Peter.','klávesnica mobilu','Šéfovi píšeš „Prídem hneď.“ Kiks ti správu opraví a šéfovi príde „Prídem hnedý.“','Šéf: „Dovolenku som ti neschválil.“','Oprava textu'),
('z','obrázok','Hej, sused.','','Píšeš, že si na ceste. Polohu máš zapnutú.','Pozdrav gauč.','Na ceste'),
('p','reel','Hej, Jozef.','šípka navigácie','Ideš na svadbu. Kiks visí na šípke navigácie a otočí ju doprava. Auto zastane uprostred poľa, pred ním stojí býk.','Navigácia: „Ženích je pred vami.“','Navigácia'),
('z','reel','Hej, susedka.','prečiarknutý mikrofón','Na videohovore rozprávaš tri minúty s vypnutým mikrofónom. Keď skončíš, klikneš naň, aby si ho vypla. Tým ho zapneš a zašomreš: „Kto zvolal túto poradu?“','Šéf: „Ja.“','Mikrofón'),
('p','reel','Hej, Anna.','štvorce so semaformi','Stránka chce, aby si označila všetky semafory. Kiks jeden posunie, aby kúsok trčal do vedľajšieho štvorca. Tretíkrát ti napíše, že nie si človek.','Kiks klikne na „Nie som robot“ a prejde na prvý pokus.','Semafory'),
('z','reel','Hej, susedka.','mesiac a mobil','O 22:00 napíšeš Jane „Idem spať.“ O 1:15 jej omylom dáš srdiečko na starú fotku.','Jana: „Tá je z roku 2019.“','Idem spať'),
('p','reel','Hej, Nina.','okno s aktualizáciou','Na plátne ukazuješ snímku Rast firmy: 40 %. Kiks zo všetkých síl drží okno s aktualizáciou. Bojí sa jej, lebo ho vymaže. Neudrží ho a cez snímku svieti „Aktualizujem, 1 %“.','Šéf: „Konečne reálne číslo.“','Aktualizácia'),
('z','reel','Hej, sused.','mobil s nápisom Úložisko plné','V galérii máš 38 rovnakých fotiek jednej mačky. Po dlhom váhaní zmažeš jednu.','Mačka sa pohne a ty odfotíš ďalších desať.','Mačka'),
('p','reel','Hej, Zuzana.','mobil vo vrecku','Ideš na prechádzku a mobil máš vo vrecku. Kiks v ňom vytočí tvojho bývalého. Hovor trvá 14 minút.','Bývalý: „Pekná prechádzka.“','Hovor z vrecka'),
('z','reel','Hej, susedka.','notebook so 46 kartami','V notebooku máš otvorených 46 kariet a z jednej hrá hudba. Hľadáš ju a nakoniec zavrieš všetky.','Hudba hrá ďalej. Kiks ti podá tvoj mobil.','46 kariet'),
('p','obrázok','Hej, Lucia.','','Stiahnuté na 99 %.','Posledné percento som si nechal.','Sťahovanie'),
('z','reel','Hej, sused.','SMS s kódom','Pozrieš si kód z SMS, vrátiš sa na stránku a zabudneš ho. Trikrát. Kód vyprší a príde nový.','Konečne si jeden zapamätáš. Ten starý.','Kód z SMS'),
('p','reel','Hej, Ján.','mobil s 20 % batérie','Doma ti 20 % batérie vydrží celý večer. V autobuse ukazuješ lístok revízorovi a obrazovka zhasne. Kiks vnútri práve vytiahol batériu.','Revízor: „Aj batéria ide načierno?“','Batéria'),
('z','obrázok','Hej, susedka.','','Podmienky majú 31 strán. Súhlasila si za sekundu.','Na strane 12 píšu o mne.','Podmienky'),
]
if __name__=='__main__':
    print('\n'.join(f'{i}. [{"what a human messed up" if d=="z" else "what the gremlin messed up"}, {"video" if f=="reel" else "still image"}] {h} {s} >>> {r}' for i,(d,f,h,v,s,r,n) in enumerate(P,1)))
