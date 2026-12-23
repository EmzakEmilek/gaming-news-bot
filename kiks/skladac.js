// Skladač: javisko, na ktorom sa hrá hotový scenár (TL.scenar pripraví skladac.py). Kulisy sú v skladac_mobil.js a skladac_svet.js.
// Kulisa je funkcia KUL.meno(p, u, t, o) → {h, k, prst}. Kreslí okolo bodu 0,0 do plochy 860 x 710 (x -430..430, y -355..355):
//   p = polia zo scenára, u = čas scény v prirodzenom tempe, t = čas reelu, o = {z: značky časov, kde, akt: čo robí Kiks rukou, nal: jeho nálada}
//   h = SVG, k = kam Kiks siahne {x, y, ruka: past|prst|dlan, dx, dy: kam to potiahne, ods, vys: kde od ruky má hlavu, drzi: 1 = už to nepustí}, prst = kam ťukne človek {x, y}. Značky: z.klik, z.kiks (začne), z.hotovo (dokončí), z.deje.
const KUL={},HAK={},OBR=DARK?GR:INK,TMAVE=DARK?'#5A525D':INK,STENA=DARK?TM:'#E4DFE7';
const esc=s=>String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
{const T0=T;T=(x,y,s,txt,...r)=>T0(x,y,s,esc(txt),...r)}
const nast=(u,x=0,d=.22)=>back((u-x)/d,1.25),post=(u,a,b)=>cl((u-a)/Math.max(.001,b-a)),seq=(u,a,b)=>io(post(u,a,b));

// ---- TEXT, KTORÝ SA VŽDY ZMESTÍ
const _mem=new Map();let _pismo=false;
document.fonts.addEventListener('loadingdone',()=>{_mem.clear()});
const _sir=(s,w)=>tw(s,100,w)/97; // trojpercentná rezerva: mäkčene a kurzíva presahujú nameranú šírku
// najrovnomernejšie rozdelenie slov na k riadkov podľa skutočnej šírky; veta = 1 radšej láme po čiarke a bodke
const _lam=(sl,k,w,veta)=>{const S=sl.map(x=>_sir(x,w)),m=_sir('a a',w)-2*_sir('a',w);let best=null;
 const go=(i,k,a,mx)=>{if(best&&mx*.8>=best[0])return;if(k===1){const v=Math.max(mx,S.slice(i).reduce((x,y)=>x+y,0)+m*(sl.length-i-1))*(veta&&a.length?1-.2*a.filter(r=>/[.,!?:…]$/.test(r)).length/a.length:1);if(!best||v<best[0])best=[v,[...a,sl.slice(i).join(' ')]];return}
  let s=-m;for(let j=i+1;j<=sl.length-k+1;j++){s+=S[j-1]+m;go(j,k-1,[...a,sl.slice(i,j).join(' ')],Math.max(mx,s))}};go(0,k,[],0);return best[1]};
// text → {fs, l}: najväčšie písmo do max, s ktorým sa zmestí do w x h; dlhé slovo radšej rozdelí, než by zmenšilo celý text
const rozloz=(txt,w,h,max=120,{lh=1.12,n=6,wt=900,min=56}={})=>{txt=String(txt??'').trim().replace(/\s+/g,' ');const key=[txt,w|0,h|0,max|0,lh,n,wt].join('|');if(_mem.has(key))return _mem.get(key);
 const skus=sl=>{let b=null;for(let k=1;k<=Math.min(n,sl.length);k++){const F=l=>Math.min(max,w/Math.max(...l.map(x=>_sir(x,wt)),.01),h/(k*lh));let l=_lam(sl,k,wt),fs=F(l);if(k>1){const v=_lam(sl,k,wt,1);if(F(v)>=fs*.92){l=v;fs=F(v)}}if(!b||fs>b.fs*1.05)b={fs,l}}return b};
 // predložka s ďalším slovom a číslo s jednotkou ostanú spolu
 let sl=txt.replace(/(^| )([aikosuvz]|\d+) (?=\S{1,9}( |$))/gi,(m,a,x,...r)=>/\d/.test(x)&&!/^(%|€|[a-z]{1,3}\b)/i.test(txt.slice(r[1]+m.length))?m:a+x+'\u00a0').split(' '),b=skus(sl);
 for(let i=0;i<4&&b.fs<Math.min(min,max);i++){const d=Math.max(...sl.map(x=>x.length));if(d<13)break;sl=sl.flatMap(x=>x.length===d?[x.slice(0,Math.ceil(d/2))+'-',x.slice(Math.ceil(d/2))]:[x]);const c=skus(sl);if(c.fs>b.fs*1.1)b=c;else break}
 b.l=b.l.map(x=>x.replace(/\u00a0/g,' '));if(document.fonts.check('900 20px Rubik'))_mem.set(key,b);return b};
// odsek v obdĺžniku x, y (horný kraj), w, h. zar: start (x = ľavý kraj) | middle (x = stred) | end. kolko = koľko znakov je už napísaných, zvyr = poradie slov s ružovým podkladom
const odst=(x,y,w,h,txt,{max=120,zar='start',c=INK,lh=1.12,n=6,wt=900,va=.5,kolko=1e9,kurzor=0,zvyr=null,zf=PINK}={})=>{const {fs,l}=rozloz(txt,w,h,max,{lh,n,wt}),H=l.length*fs*lh,y0=y+(h-H)*va;let z=kolko,s='',W=0,ku='';
 l.forEach((r,i)=>{let bi='';const v=r.slice(0,Math.max(0,z)),by=y0+fs*.86+i*fs*lh;if(zvyr&&zar==='start'){const sl=r.split(' ');let k=0;sl.forEach(a=>{const xa=x+(k?tw(sl.slice(0,k).join(' ')+' ',fs,wt):0);if(zvyr.has(W++)){s+=`<path d="${RR(xa-fs*.09,by-fs*.8,tw(a,fs,wt)+fs*.18,fs*1.04,fs*.18)}" fill="${zf}"/>`;}if(zf===INK)bi+=T(xa,by,fs,a,zvyr.has(W-1)?'#fff':c,'start',wt);k++})}
  if(v)s+=bi||T(x,by,fs,v,c,zar,wt);if(kurzor&&z>=0&&(z<=r.length||i===l.length-1)&&!ku)ku=`<rect x="${(x+(v?tw(v,fs,wt):0)+fs*.06).toFixed(1)}" y="${(by-fs*.8).toFixed(1)}" width="${(fs*.08).toFixed(1)}" height="${(fs*.98).toFixed(1)}" fill="${c}"/>`;z-=r.length+1});
 return `<g class="txt" data-b="${[zar==='start'?x:zar==='middle'?x-w/2:x-w,y,w,h].map(v=>v.toFixed(0))}">${s}${ku}</g>`};
const riadok=(x,y,w,fs,txt,c=INK,zar='start',wt=900)=>T(x,y,vojde(txt,w,fs,wt),txt,c,zar,wt); // jeden riadok, y = účiarie

// ---- SPOLOČNÉ KÚSKY
const panel=(x,y,w,h,vn='',{f='#fff',c=OBR,rx=56,r=0,s=1}={})=>GG(x,y,s,r,`<path d="${RR(-w/2,-h/2,w,h,rx)}" fill="${f}" stroke="${c}" stroke-width="12"/>${vn}`);
// tlačidlo so stredom v x, y; text sa zmestí do šírky w. plne = tmavé na bielej karte
const tlac=(x,y,txt,{w=780,h=124,max=66,q=1,f=INK,c='#fff',sir=0}={})=>{if(q<=0)return'';const fs=vojde(txt,w-90,max),W=sir||Math.min(w,tw(txt,fs)+110);return GG(x,y,q,0,`<path d="${RR(-W/2,-h/2,W,h,h/2)}" fill="${f}" ${f===c||f==='#fff'?`stroke="${INK}" stroke-width="10"`:''}/>${T(0,fs*.35,fs,txt,c,'middle')}`)};
const sirTlac=(txt,w=780,max=66)=>Math.min(w,tw(txt,vojde(txt,w-90,max))+110);
// výrez v zaoblenom okne: pozadie + obsah orezaný na x, y (stred), w, h
const vyrez=(x,y,w,h,vn,{f=STENA,rx=48,c=OBR,sw=12}={})=>{const i='v'+(++_u);return GG(x,y,1,0,`<clipPath id="${i}"><path d="${RR(-w/2,-h/2,w,h,rx)}"/></clipPath><path d="${RR(-w/2,-h/2,w,h,rx)}" fill="${f}"/><g clip-path="url(#${i})">${vn}</g><path d="${RR(-w/2,-h/2,w,h,rx)}" fill="none" stroke="${c}" stroke-width="${sw}"/>`)};
// človek v okienku (videohovor, volaný, fotka)
const okienko=(x,y,w,h,typ,o={})=>vyrez(x,y,w,h,clovek(0,h*.06,Math.min(w/480,h/440),typ,{dole:900,...o}),{f:o.f||STENA});
const hlavicka=(x,y,r,typ)=>{const i='v'+(++_u);return GG(x,y,1,0,`<clipPath id="${i}"><circle r="${r}"/></clipPath><circle r="${r}" fill="${STENA}"/><g clip-path="url(#${i})">${clovek(0,r*.12,r/190,typ,{dole:900})}</g><circle r="${r}" fill="none" stroke="${OBR}" stroke-width="8"/>`)};
const usta=(t,u,od,txt)=>u>od+.05&&u<od+.35+String(txt).length*.045?Math.abs(Math.sin(t*17)*Math.sin(t*6.1)):0;
// čo niekto povie: bublina so spodným krajom v yb, x = ľavý kraj (ja: pravý), w x h = najviac miesta na celú bublinu. Štítok s menom sa tiež zmestí.
const povie=(x,yb,w,h,txt,{kto='',ja=0,q=1,max=150,ch=120,dk=DARK,n=5}={})=>{if(q<=0)return'';const {fs,l}=rozloz(txt,w-108,h-66-(kto?100:0),max,{n}),kf=kto?vojde(kto,w-150,60,800):0,kw=kto?tw(kto,kf,800)+64:0,W=Math.min(w,Math.max(kto?kw+68:0,...l.map(a=>tw(a,fs)+108))),H=(kto?48:0)+l.length*fs*1.12+66,f=ja?(dk?GR:'#fff'):dk?'#fff':INK,c=ja||dk?INK:'#fff',sg=ja?-1:1,X=ja?-W:0,cx=Math.min(ch,W-90)*sg,st=ja&&!dk?`stroke="${INK}" stroke-width="12"`:'';
 return `<g transform="translate(${x} ${yb}) translate(${cx} 60) scale(${q.toFixed(3)}) translate(${-cx} -60)"><path d="M${cx-10*sg} -20L${cx-34*sg} 62L${cx+92*sg} -20Z" fill="${f}" ${st} stroke-linejoin="round"/><path d="${RR(X,-H,W,H,Math.min(60,H/2))}" fill="${f}" ${st}/>${st?`<path d="M${cx+4*sg} -26h${sg*68}v24h${-sg*68}Z" fill="${f}"/>`:''}${kto?`<path d="${RR(X+34,-H-52,kw,92,46)}" fill="${dk?INK:'#fff'}" stroke="${dk?'#fff':INK}" stroke-width="9"/>${T(X+66,-H-6+kf*.35,kf,kto,dk?'#fff':INK,'start',800)}`:''}<g class="txt" data-b="${[X+30,-H,W-60,H].map(v=>v.toFixed(0))}">${l.map((a,i)=>T(X+54,-H+(kto?48:0)+33+fs*.86+i*fs*1.12,fs,a,c)).join('')}</g></g>`};
const hviezda=(x,y,n=3)=>Array.from({length:n},(_,i)=>`<path d="M${x+i*46-26} ${y-i*20}q${30} ${44+i*14} 0 ${88+i*28}" transform="translate(0 ${-i*4})" stroke="${FG}" stroke-width="16" fill="none" stroke-linecap="round"/>`).join('');
const prepinac=(x,y,q,s=1)=>GG(x,y,s,0,`<path d="${RR(-92,-52,184,104,52)}" fill="${q>.5?INK:'#fff'}" stroke="${q>.5?INK:SD}" stroke-width="10"/><circle cx="${lerp(-40,40,q)}" r="${q>.5?38:34}" fill="${q>.5?'#fff':SD}"/>`);

// ---- KTO HOVORÍ POINTU: z mena postavy sa vyberie figúrka alebo vec
const bezD=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const KTO=[[/mail|odpoved|schrank/,'#obalka'],[/navigac|mapa|gps/,'#auto'],[/pokladna|bankomat|automat/,'#pokladna'],[/vysavac/,'#vysavac'],[/televiz|\btelk/,'#televizor'],[/stranka|web|internet|pocitac|notebook|obchod$|formular|vyhladavac/,'#notebook'],[/mobil|telefon|aplik|asistent\b|\bhlas|budik|hodinky/,'#mobil'],[/\bmacka|macur|kocur/,'#macka'],[/\bpes\b|havo|stena/,'#pes'],[/holub|vtak/,'#holub'],
 [/revizor/,'revizor'],[/\bsef|riadite|veduc|\bboss|starost/,'sef'],[/predavac|pokladnic|casnic/,'predavacka'],[/babk|babicka|stark|stara mam/,'babka'],[/kurier|postar|rozvoz|donask/,'kurier'],[/ochrank|strazni|policaj|vratnik|sbs/,'ochrankar'],[/doktor|lekar|zubar|veterinar/,'doktor'],[/manzelk|priatelk|frajerk|\bzena/,'manzelka'],[/kamaratk|kolegyn|sestra|sestern|dcera|spoluziack/,'kamaratka'],[/kamarat|kolega|\bbrat|\bsyn|manzel|priatel|frajer|spoluziak|spolubyv/,'kamarat'],[/klient|zakaznik|profesor|prednas|ucitel$|casnik|urad/,'klient'],[/najomni|\bsused\b|\bsuseda\b/,'sused'],[/\btet|\bmam|svokr|susedk|\bpani|ucitelk|krstn/,'teta'],[/\bpan\b|\bded|\botec|\btat(?!ian)|\bocko|svokor|stryk|\bujo/,'pan'],[/^(ty|ja)$/,'ja']];
const typOd=kto=>{const s=bezD(kto);if(!s)return'';for(const [r,t] of KTO)if(r.test(s))return t;return /a$/.test(s.split(' ')[0])?'kamaratka':'kamarat'};
// kto hovorí pointu: figúrka zo scenára, oslovený človek pod vlastným menom, inak podľa mena
const typPointy=P=>P.typ||(P.kto&&bezD(P.kto)===bezD(TL.meno)?'ja':typOd(P.kto));
// okienko s oslovenou osobou pri pointe: vidno, komu sa to stalo. ob = čo má na sebe navyše (župan, pyžamo). Stred x, y, veľkosť 230 x 270, v Priznaní má štítok s menom
const svedok=(x,y,q,k=1,ob='')=>{if(q<=0)return'';const m=DARK?TL.meno:'';return `<g id="svedok">${GG(x,y,q*k,0,vyrez(0,0,230,270,clovek(0,m?-20:4,m?.7:.76,'ja',{oci:'velke',m:.55,look:[-.6,-.7],dole:700})+GG(0,m?-20:4,m?.7:.76,0,ob)+(m?`<rect x="-115" y="72" width="230" height="64" fill="#fff"/>${T(0,120,vojde(m,196,48),m,INK,'middle')}`:''),{f:DARK?SD:STENA,c:DARK?'#fff':INK,rx:50}))}</g>`};
// pointa: postava vľavo dole, veľká bublina nad ňou, vpravo okienko s osloveným a pod ním Kiks. b = hák poslednej kulisy {pozadie, ruky, vedla}: vec vedla ostáva vpravo hore, okienko je potom pod ňou.
// kr (kratší koniec, len TL.kratky): 0 = nie, 1 = pointa, 2 = pointa ostáva a Kiks si ju zapisuje. Skladá sa vyššie (VYSSIE) a malý Kiks na konci zmizne, dole je tak miesto pre veľkého aj so zápisníkom.
// Okienko chýba, keď pointu hovorí sám oslovený (je v zábere celý) alebo keď hák vráti bez: 1 (okienko by zakrylo vec, na ktorej vtip stojí), vtedy smie dať aj kiks: [x, y, veľkosť].
const VYSSIE=105;
// kratší koniec: vec v ruke hovoriaceho, ktorá siaha doprava, by zakryl zápisník. Vtedy je hovoriaci aj s ňou menší (male). Dvere a rám hovoru končia po posunutí nad spodným krajom, preto sa ich zvislé strany predĺžia (dlhe).
const _miesto=new WeakMap(),miesto=(l,typ)=>{if(!_miesto.has(l)){const h=HAK[l.kulisa],b=h&&h(l,9,0,typ)||{},r=b.ruky&&!b.bez?okraje(b.ruky):[0,0,0,0];_miesto.set(l,{male:r[2]>470&&r[3]<1900,dlhe:!!b.pozadie&&okraje(b.pozadie)[3]>1900})}return _miesto.get(l)};
const predlz=h=>{const i='d'+(++_u);return `<clipPath id="${i}"><path d="M-900 -900H2000V1800H-900Z"/></clipPath><clipPath id="${i}d"><path d="M-900 1800H2000V2600H-900Z"/></clipPath><g clip-path="url(#${i})">${h}</g><g clip-path="url(#${i}d)"><g transform="translate(0 300)">${h}</g></g>`};
const vyrok=(t,u,p,b={},kr=0)=>{const od=.12,sv=(x,y,q,k=1)=>svedok(x,y,q,k,b.oblek),q=nast(u,od),q2=nast(u,od+.06),typ=typPointy(p),m=usta(t,u,od,p.text),ok=typ!=='ja'&&!b.bez,Kk=(x,y,s,look=[-1,-.6])=>kr===2?'':`<g id="kiks">${K(t,9,{mood:DARK?'podfuk':'kamen',x,y,s,look})}</g>`;
 if(!typ&&kr)return povieSam(p.text,q)+(ok?sv(280,1330,q2,1.2)+Kk(720,1420,1.45,[0,-1]):Kk(500,1400,1.5,[0,-1]));
 if(!typ)return povieSam(p.text,q)+(ok?sv(745,1385,q2,1.3)+Kk(330,1420,1.45,[0,-1]):Kk(500,1400,1.5,[0,-1]));
 const fig=typ[0]==='#'?GG(265,1400,1.05,wob(t,m?2.5:0,30),PRED[typ.slice(1)](t)):clovek(265,1370,1.3,typ,{m,look:[.5,-.4],dole:700});
 const hovori=(kr&&b.dlhe?predlz(b.pozadie):b.pozadie||'')+fig+(b.ruky||'');
 return (kr?`<g id="hovori" transform="${b.male?'translate(60 1080) scale(.8) translate(-60 -1080)':''}">${hovori}</g>`:hovori)+povie(80,1080,850,kr?495:505,p.text,{kto:p.kto,q,max:200,ch:170,n:4})+(b.vedla?`<g id="vedla">${b.vedla}</g>`:'')+(ok?b.vedla?(kr?sv(562,1235,q2,.9):sv(553,1475,q2))+Kk(828,1540,.95):sv(800,1266,q2)+Kk(800,1560,1):b.kiks?Kk(...b.kiks):Kk(800,b.vedla?1530:1480,b.vedla?1:1.15))};
// hák poslednej kulisy. Vec vedla sa pri okienku zmestí do okna 260 x 300 so stredom 812, 1243, väčšia sa zmenší
const _hak=new WeakMap(),hak=(l,u,t,typ)=>{const h=HAK[l.kulisa],b=h?h(l,u,t,typ)||{}:{};if(!b.vedla||b.bez||typ==='ja'||!typ)return b;
 if(!_hak.has(l)){const [x,y,X,Y]=okraje(h(l,9,0,typ).vedla),s=Math.min(1,260/(X-x),300/(Y-y)),w=(X-x)/2*s,v=(Y-y)/2*s;_hak.set(l,`translate(${cl((x+X)/2,682+w,942-w).toFixed(1)} ${cl((y+Y)/2,1093+v,1393-v).toFixed(1)}) scale(${s.toFixed(3)}) translate(${(-(x+X)/2).toFixed(1)} ${(-(y+Y)/2).toFixed(1)})`)}
 return{...b,vedla:`<g transform="${_hak.get(l)}">${b.vedla}</g>`}};
const povieSam=(txt,q)=>GG(500,880,q,0,`<path d="${RR(-430,-270,860,540,70)}" fill="${DARK?'#fff':INK}"/>`+odst(0,-220,760,440,txt,{max:210,zar:'middle',c:DARK?INK:'#fff'}));

// ---- KIKS V SCÉNE: pozerá, alebo priletí k veci, niečo s ňou rukou urobí a vráti sa
const NAL={pozera:DARK?'podfuk':'kamen',zlakne_sa:'sok',cuduje_sa:'zmatok',spi:'spi'};
const kiksVScene=(t,u,o,k,P,x0,y0)=>{if(o.nal==='nie_je')return'';const z=o.z,D=z.deje??0,s=1.15;
 if(!k){const po=u>=D,n=o.nal,md=n==='spi'?'spi':po||n==='pozera'?NAL[n]:'ok';return K(t,n==='zlakne_sa'&&po?u-D:9,{mood:md,x:x0,y:y0,s,look:n==='spi'?[0,0]:[x0<500?.5:-.5,-1]})}
 const q=seq(u,z.kiks,z.hotovo),i=io((u-z.kiks+.42)/.34),v=k.drzi?0:io((u-z.hotovo-.12)/.36),[X0,Y0]=P(k.x,k.y),[X1,Y1]=P(k.x+(k.dx||0),k.y+(k.dy||0)),X=lerp(X0,X1,q),Y=lerp(Y0,Y1,q),sd=k.sd||(X0<=740?1:-1),r=k.ruka||'past';
 const kx=cl(X+sd*(k.ods??158),150,905),ky=Math.min(1570,Y+(k.vys??(r==='prst'?250:150))),a=i*(1-v),robi=u>z.kiks-.08&&u<z.hotovo+.05;
 return K(t,9,{mood:robi&&r==='past'?'namaha':'podfuk',x:lerp(x0,kx,a),y:lerp(y0,ky,a),s:lerp(s,1.05,a),look:[-sd*.8*a-.4*(1-a),-1]})+(a>.6?hand(X,Y+(r==='prst'?74:0)-(r==='prst'?pulz(u,z.kiks-.06,.2)*22:0),{k:r,s:1.2,bg:k.bg||BG,p:cl((a-.6)/.3)}):'')};
// prst človeka: priletí sprava zdola, ťukne v čase z.klik a odíde
const ukaz=(u,z,x,y)=>{const a=io((u-z+.5)/.36),b=io((u-z-.16)/.4);return u<z-.5||b>=1?'':prst(lerp(lerp(1000,x,a),1060,b),lerp(lerp(1760,y,a),1900,b),1.7,pulz(u,z-.08,.2))};

// ---- SCÉNA zo scenára. s = {kulisa, z, d0, …polia}
const VSTUP=-9,NIKDY=9e9;
const opts=(s,kde)=>{const Z=s.z||{vstup:{},akcie:{}},z={};for(const k in Z.vstup)z[k]=kde==='scena'?Z.vstup[k]:VSTUP;for(const k in Z.akcie)z[k]=kde==='scena'?Z.akcie[k]:kde==='vec'?NIKDY:VSTUP;const n=s.kiks||'pozera';return{z,kde,akt:n in NAL||n==='nie_je'?'':n,nal:n in NAL||n==='nie_je'?n:'pozera'}};
const kulisa=(s,u,t,kde)=>{const o=opts(s,kde),r=KUL[s.kulisa](s,u,t,o);return typeof r==='string'?{h:r,o}:{...r,o}};
const scena=(s,u,t)=>{const r=kulisa(s,u,t,'scena'),tit=!!s.titulok,cy=tit?918:862,m=tit?1:1.05,P=(x,y)=>[500+x*m,cy+y*m],z=r.o.z;
 return `<g id="kul">${GG(500,cy,m,0,r.h)}</g>`+kiksVScene(t,u,r.o,r.o.akt?r.k:null,P,z.klik!=null&&r.prst?240:r.kx||(DARK?800:240),1480)+(r.prst&&z.klik!=null?ukaz(u,z.klik,...P(r.prst.x,r.prst.y)):'')};

// kratší koniec: veľký Kiks vyskočí vpravo dole a zapíše si vtip, ktorý ostáva na obraze. Zápisník je vedľa hovoriaceho a pod okienkom, nezakryje ani jedno. nizko = hovoriaci drží vec vpravo pred sebou, Kiks je menší a pod ňou.
const zapise=(t,u,nizko)=>{const [x,y,s,X,Y,S]=nizko?[860,1545,1.2,630,1535,.5]:[850,1500,1.35,622,1510,.54];return `<g id="kiks">${K(t,9,{mood:'podfuk',x,y:lerp(2300,y,back(u/.2,.8)),s,look:[-.3,.2]})}</g><g id="zapisnik">${pisem(X,Y,S,TL.n,u,TL.nazov,TL.m||1)}</g>`};

// ---- ÚVOD: hore „Hej, meno.“ a veta o situácii, pod nimi vec z úvodu a oslovený človek, ktorý na ňu pozerá, vpravo dole Kiks.
// Keď je oslovený v kulise už nakreslený, druhýkrát sa nekreslí a kulisa je väčšia.
const jaVnutri=s=>JSON.stringify(s).includes('"ja"')||(['clovek','izba'].includes(s.kulisa)&&!s.typ&&s.akcia!=='prazdna'&&(s.kulisa!=='izba'||!!s.akcia))||['svetla','vytah'].includes(s.kulisa);
const uvodS=(u,t,vec)=>{const osl=`Hej, ${TL.meno}.`,s=vojde(osl,880,158),y=372,g=DARK&&u>.1&&u<.38,q=Math.floor(u*16),h=s*.74,e=[y-h-40,y-h*.66,y-h*.3,y+60],{fs,l}=rozloz(TL.uvod,870,250,78,{lh:1.16,n:3,wt:700}),dol=y+22+l.length*fs*1.16;
 const nm=g?[0,1,2].map(i=>`<clipPath id="uv${++_u}"><rect x="-300" y="${e[i]}" width="1700" height="${e[i+1]-e[i]+.8}"/></clipPath><g transform="translate(${((rnd(q*5+i*11)-.5)*150).toFixed(1)} 0)"><g clip-path="url(#uv${_u})">${T(76,y,s,osl,i===1?PINK:'#fff')}</g></g>`).join(''):T(76,y,s,osl,FG);
 const kl=DARK?0:pulz(u,.06,.13)+pulz(u,.3,.13),p=DARK?back((u-.16)/.26,1.4):1,sam=jaVnutri(vec),m=sam?.98:.85,cy=dol+50+355*m;
 return `<rect width="1080" height="1920" fill="${BG}"/>${GG(sam?500:560,cy,m,0,`<g id="kul">${kulisa(vec,.6+u,t,'vec').h}</g>`)}`+(sam?'':`<g id="tvar">${clovek(265,1500,1.25,'ja',{dole:700,look:[.5,-.8]})}</g>`)+nm+l.map((a,i)=>T(80,y+100+i*fs*1.16,fs,a,FG,'start',700)).join('')
  +K(t,u>.14&&u<.4&&DARK?u-.14:9,{mood:'podfuk',x:850,y:lerp(2250,1585,p),s:1.12,look:[-.5,-.7]})+(DARK?'':hand(985,1770+cl((u-.5)/.2)*400-kl*70,{k:'prst',s:1.2+kl*.25,r:-14}))};

function kresli(t,g,u){const S=TL.scenar;if(g.id==='a')return uvodS(u,t,S.vec);
 const kr=TL.kratky?g.id==='f'?2:1:0;
 if(g.id==='f'&&!kr)return zaver(t,u,TL.n,TL.nazov,TL.m||1);
 const p=g.id==='p'||g.id==='v'||kr===2;
 if(p){const P=S.pointa,zac=TL.segs.find(x=>x.id==='p').start,l=S.sceny[S.sceny.length-1],un=t-zac,ty=typPointy(P),b=kr?{...hak(l,un,t,ty),...miesto(l,ty)}:hak(l,un,t,ty),v=vyrok(t,un,P,b,kr);
  return kr?`<g transform="translate(0 ${-VYSSIE})">${v}</g>`+(kr===2?zapise(t,u,b.bez&&!b.vedla):''):v}
 const s=S.sceny[+g.id.slice(1)];return scena(s,u*s.d0/(g.end-g.start),t)}
