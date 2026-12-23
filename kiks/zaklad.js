// Spoločný základ po výčitkách divákov: úvod, ľudia, bubliny so štítkom, zápisník s číslom, krátky koniec.
// Bezpečná plocha pre dôležité veci: x 60 až 930, y 250 až 1500 (inde ich zakryje rozhranie Instagramu).
const WS=.07; // širšie medzery medzi slovami, v tučnom písme splývali
T=(x,y,s,txt,c=INK,a='start',w=900)=>`<text x="${x}" y="${y}" font-size="${s}" font-weight="${w}" fill="${c}" text-anchor="${a}" letter-spacing="${(-s*.025).toFixed(1)}" word-spacing="${(s*WS).toFixed(1)}">${txt}</text>`;
tw=(s,fs,w=900)=>{s=String(s);_cx.font=`${w} 100px Rubik`;return(_cx.measureText(s).width/100-.025*s.length+WS*(s.split(' ').length-1))*fs};
const vojde=(txt,sirka,max,w=900)=>Math.min(max,max*sirka/tw(txt,max,w)); // najväčšie písmo, ktoré sa zmestí
// rozdelí vetu na riadky tak, aby boli čo najrovnomernejšie
const lam=(txt,n)=>{const s=txt.split(' ');if(n<2||s.length<2)return[txt];let best=null;const go=(i,k,a)=>{if(k===1){const r=[...a,s.slice(i).join(' ')],m=Math.max(...r.map(x=>x.length));if(!best||m<best[0])best=[m,r];return}for(let j=i+1;j<=s.length-k+1;j++)go(j,k-1,[...a,s.slice(i,j).join(' ')])};go(0,Math.min(n,s.length),[]);return best[1]};

// ---- ÚVOD: vždy rovnaký. Hore „Hej, meno.“, v strede od prvej snímky veľká vec, dole Kiks. vec = SVG okolo bodu 0,0 v ploche 860 x 680.
const uvod=(meno,u,t,vec)=>{const txt=`Hej, ${meno}.`,s=vojde(txt,900,210),y=430,g=DARK&&u>.12&&u<.42,q=Math.floor(u*16),h=s*.74,e=[y-h-40,y-h*.66,y-h*.3,y+90];
 const nm=g?[0,1,2].map(i=>`<clipPath id="uv${++_u}"><rect x="-300" y="${e[i]}" width="1700" height="${e[i+1]-e[i]+.8}"/></clipPath><g transform="translate(${((rnd(q*5+i*11)-.5)*170).toFixed(1)} 0)"><g clip-path="url(#uv${_u})">${T(76,y,s,txt,i===1?PINK:'#fff')}</g></g>`).join(''):T(76,y,s,txt,FG);
 const kl=DARK?0:pulz(u,.06,.13)+pulz(u,.3,.13),p=DARK?back((u-.18)/.26,1.6):1,ky=DARK?lerp(2300,1400,p):1400;
 return `<rect width="1080" height="1920" fill="${BG}"/>${nm}${GG(500,850,1+kl*.035,kl*.8,vec)}`+K(t,u>.16&&u<.42&&DARK?u-.16:9,{mood:'podfuk',x:DARK?500:430,y:ky,s:1.75,look:u<.7?[0,-1]:[0,0]})+(DARK?'':hand(810,1500-kl*70,{k:'prst',s:1.9+kl*.35,r:-14}))};

// ---- ĽUDIA: každý má znak, podľa ktorého ho spoznáš. m = otvorené ústa 0..1, oci: ok | zle | velke | dole | smiech
// typ: ja, sef, revizor, predavacka, babka, teta, pan, kurier, ochrankar, kamaratka, kamarat, manzelka, sused, klient, doktor
const VLASY={ples:'M-116 34Q-150 24 -140 -30Q-134 -62 -108 -66Q-96 -40 -100 -8Q-100 20 -116 34ZM116 34Q150 24 140 -30Q134 -62 108 -66Q96 -40 100 -8Q100 20 116 34Z',kucery:'M-160 -4a38 38 0 1 0 76 0a38 38 0 1 0 -76 0ZM-158 -62a42 42 0 1 0 84 0a42 42 0 1 0 -84 0ZM-122 -112a46 46 0 1 0 92 0a46 46 0 1 0 -92 0ZM-68 -136a46 46 0 1 0 92 0a46 46 0 1 0 -92 0ZM-10 -134a46 46 0 1 0 92 0a46 46 0 1 0 -92 0ZM40 -104a46 46 0 1 0 92 0a46 46 0 1 0 -92 0ZM76 -54a42 42 0 1 0 84 0a42 42 0 1 0 -84 0ZM84 4a38 38 0 1 0 76 0a38 38 0 1 0 -76 0Z',kratke:'M-118 -40Q-128 -150 0 -152Q128 -150 118 -40Q96 -92 40 -98Q-40 -84 -118 -40Z',ofina:'M-120 -20Q-134 -156 0 -156Q134 -156 120 -20Q104 -70 72 -92Q-20 -62 -120 -20Z',dlhe:'M-126 128Q-164 -156 0 -158Q164 -156 126 128L84 128Q112 -40 62 -92Q-30 -60 -84 -40Q-104 30 -84 128Z',drdol:'M-118 -34Q-126 -146 0 -148Q126 -146 118 -34Q70 -96 0 -96Q-70 -96 -118 -34ZM-46 -140a48 48 0 1 1 92 0Z'};
const LUDIA={ja:{v:'ofina'},sef:{v:'ples',x:'kravata obocie'},revizor:{x:'ciapka'},predavacka:{v:'kucery',x:'zastera'},babka:{x:'satka okuliare'},teta:{v:'drdol',x:'natacky'},pan:{x:'fuzy okuliare'},kurier:{x:'siltovka'},ochrankar:{x:'ciapka vysielacka'},kamaratka:{v:'dlhe'},jana:{v:'drdol'},kamarat:{v:'kratke',x:'brada'},manzelka:{v:'dlhe',x:'nahrdelnik'},sused:{x:'pasik fuzy'},klient:{v:'ofina',x:'okuliare sako'},doktor:{v:'kratke',x:'okuliare'}};
const clovek=(x,y,s,typ='ja',{m=0,oci='ok',look=[0,0],r=0,telo=1,dole=330}={})=>{const L=LUDIA[typ]||LUDIA.ja,X=(L.x||'').split(' '),h=k=>X.includes(k),ob=DARK?GR:INK,tl=DARK?'#5A525D':INK,sw=12,lx=look[0]*12,ly=look[1]*10;
 let b='';if(telo){b+=`<path d="M-210 ${dole}V330Q-210 132 0 132Q210 132 210 330V${dole}Z" fill="${tl}"/>`;
  if(h('kravata'))b+=`<path d="M-58 136L0 214L58 136Z" fill="#fff"/><path d="M-20 160H20L30 190L16 206L34 330H-34L-16 206L-30 190Z" fill="${SD}" stroke="${tl}" stroke-width="7"/>`;
  if(h('sako'))b+=`<path d="M-64 136L0 250L64 136Z" fill="#fff"/>`;
  if(h('zastera'))b+=`<path d="M-92 330V214Q-92 196 -70 196H70Q92 196 92 214V330Z" fill="#fff"/><path d="M-84 200L-52 140M84 200L52 140" stroke="#fff" stroke-width="18"/>`;
  if(h('pasik'))b+=`<path d="M-196 236H196M-208 290H208" stroke="#fff" stroke-width="20"/>`;
  if(h('nahrdelnik'))b+=[-52,-28,0,28,52].map((a,i)=>`<circle cx="${a}" cy="${[162,178,184,178,162][i]}" r="11" fill="#fff"/>`).join('');
  if(h('vysielacka'))b+=`<rect x="96" y="196" width="46" height="84" rx="10" fill="#fff"/><path d="M108 196V160" stroke="#fff" stroke-width="10"/>`}
 b+=`<path d="${RR(-34,90,68,70,20)}" fill="#fff" stroke="${ob}" stroke-width="${sw}"/><circle r="122" cy="0" fill="#fff" stroke="${ob}" stroke-width="${sw}"/>`;
 const ey=-6+ly,E=a=>oci==='zle'?`<path d="M${a-18+lx} ${ey-6}H${a+18+lx}V${ey+2}a18 18 0 0 1 -36 0Z" fill="${INK}"/><path d="M${a-26+lx} ${ey-8+(a<0?-10:4)}L${a+26+lx} ${ey-8+(a<0?4:-10)}" stroke="${INK}" stroke-width="11" stroke-linecap="round"/>`:oci==='velke'?`<circle cx="${a+lx}" cy="${ey}" r="25" fill="#fff" stroke="${INK}" stroke-width="10"/><circle cx="${a+lx}" cy="${ey}" r="9" fill="${INK}"/>`:oci==='dole'?`<path d="M${a-18+lx} ${ey+4}q18 16 36 0" stroke="${INK}" stroke-width="11" fill="none" stroke-linecap="round"/>`:oci==='smiech'?`<path d="M${a-18+lx} ${ey+8}q18 -22 36 0" stroke="${INK}" stroke-width="11" fill="none" stroke-linecap="round"/>`:`<circle cx="${a+lx}" cy="${ey}" r="14" fill="${INK}"/>`;
 b+=E(-42)+E(42);
 b+=m>.08?`<ellipse cx="${lx*.6}" cy="${58+ly*.4}" rx="${20+m*7}" ry="${6+m*20}" fill="${INK}"/>`:oci==='smiech'?`<path d="M-30 48q30 32 60 0" stroke="${INK}" stroke-width="11" fill="none" stroke-linecap="round"/>`:`<path d="M${-24+lx*.6} 58H${24+lx*.6}" stroke="${INK}" stroke-width="11" stroke-linecap="round"/>`;
 if(h('brada'))b+=`<path d="M-112 34Q-104 128 0 130Q104 128 112 34Q92 62 52 34H-52Q-92 62 -112 34Z" fill="${INK}"${DARK?` stroke="${GR}" stroke-width="6" stroke-linejoin="round"`:''}/>`+(m>.08?`<ellipse cy="62" rx="${20+m*7}" ry="${6+m*16}" fill="#fff"/>`:`<path d="M-22 62H22" stroke="#fff" stroke-width="10" stroke-linecap="round"/>`);
 if(h('fuzy'))b+=`<path d="M0 26Q-34 14 -62 44Q-26 50 0 36Q26 50 62 44Q34 14 0 26Z" fill="${INK}"/>`;
 if(L.v)b+=`<path d="${VLASY[L.v]}" fill="${INK}" ${DARK?(L.v==='kucery'?`stroke="${GR}" stroke-width="14" paint-order="stroke"`:`stroke="${GR}" stroke-width="7"`):''}/>`;
 if(h('obocie')&&oci!=='zle')b+=`<path d="M${-66+lx} ${ey-(oci==='velke'?46:34)}q24 -16 48 0M${18+lx} ${ey-(oci==='velke'?46:34)}q24 -16 48 0" stroke="${INK}" stroke-width="15" fill="none" stroke-linecap="round"/>`;
 if(h('natacky'))b+=[-84,-30,30,84].map((a,i)=>`<path d="${RR(a-28,i%3?-168:-140,56,40,18)}" fill="${GR}" stroke="${INK}" stroke-width="8"/>`).join('');
 if(h('okuliare'))b+=`<circle cx="${-46+lx*.5}" cy="${-6+ly*.5}" r="37" fill="none" stroke="${INK}" stroke-width="10"/><circle cx="${46+lx*.5}" cy="${-6+ly*.5}" r="37" fill="none" stroke="${INK}" stroke-width="10"/><path d="M${-10+lx*.5} -8H${10+lx*.5}" stroke="${INK}" stroke-width="10"/>`;
 if(h('ciapka'))b+=`<path d="M-134 -58Q-150 -176 0 -178Q150 -176 134 -58Z" fill="${INK}" ${DARK?`stroke="${GR}" stroke-width="8"`:''}/><path d="M-138 -56Q0 -104 138 -56Q124 -26 84 -34Q0 -56 -84 -34Q-124 -26 -138 -56Z" fill="${SD}" stroke="${INK}" stroke-width="8"/><circle cy="-128" r="20" fill="#fff"/>`;
 if(h('siltovka'))b+=`<path d="M-124 -46Q-134 -164 0 -164Q134 -164 124 -46Z" fill="${INK}" ${DARK?`stroke="${GR}" stroke-width="8"`:''}/><path d="M20 -72H196Q204 -40 168 -42H-20Z" fill="${SD}" stroke="${INK}" stroke-width="8"/>`;
 if(h('satka'))b+=`<path d="M-104 72Q-160 -160 0 -162Q160 -160 104 72Q124 -96 0 -104Q-124 -96 -104 72Z" fill="${SD}" stroke="${INK}" stroke-width="10" stroke-linejoin="round"/>${[[-70,-118],[0,-134],[70,-118],[-112,-46],[112,-46]].map(([a,c])=>`<circle cx="${a}" cy="${c}" r="9" fill="#fff"/>`).join('')}<path d="M-46 122L0 138L46 122L30 178L0 146L-30 178Z" fill="${SD}" stroke="${INK}" stroke-width="8" stroke-linejoin="round"/>`;
 return GG(x,y,s,r,b)};

// ---- BUBLINA: kto hovorí je veľký štítok na hornom okraji (nie sivý drobný text). x = ľavý kraj (ja: pravý kraj), y = horný okraj
bh=(n,fs,kto)=>(kto?44:0)+n*fs*1.12+66;
bub=(x,y,l,{kto='',ja=0,fs=92,q=1,r=0,dk=DARK,dash=0,ch=70}={})=>{if(q<=0)return'';l=[].concat(l);const kf=60,w=Math.max(kto?tw(kto,kf,800)+120:0,...l.map(a=>tw(a,fs)+108)),h=bh(l.length,fs,kto),f=ja?(dk?GR:'#fff'):dk?'#fff':INK,c=dash?SD:ja||dk?INK:'#fff',sg=ja?-1:1,ox=ch*sg,X=ja?-w:0,st=ja&&!dk?`stroke="${INK}" stroke-width="12"`:'';
 const box=dash?`<path d="${RR(X,0,w,h,56)}" fill="none" stroke="${SD}" stroke-width="10" stroke-dasharray="28 22"/>`:`<path d="M${ox-10*sg} ${h-20}L${ox-36*sg} ${h+68}L${ox+100*sg} ${h-20}Z" fill="${f}" ${st} stroke-linejoin="round"/><path d="${RR(X,0,w,h,60)}" fill="${f}" ${st}/>${st?`<path d="M${ox+4*sg} ${h-26}h${sg*76}v24h${-sg*76}Z" fill="${f}"/>`:''}`;
 const tg=kto?`<path d="${RR(X+34,-52,tw(kto,kf,800)+64,92,46)}" fill="${dk?INK:'#fff'}" stroke="${dk?'#fff':INK}" stroke-width="9"/>${T(X+66,15,kf,kto,dk?'#fff':INK,'start',800)}`:'';
 return `<g transform="translate(${x} ${y}) translate(${ox} ${h+50}) rotate(${r}) scale(${q.toFixed(3)}) translate(${-ox} ${-h-50})">${box}${tg}${l.map((a,i)=>T(X+54,(kto?44:0)+33+fs*.86+i*fs*1.12,fs,a,c)).join('')}</g>`};
// ---- POINTA: človek stojí vľavo dole a hovorí. od = kedy (s od začiatku scény) začne, text sa sám zalomí a zväčší. Kiks je vpravo.
const pointa=(t,u,typ,kto,text,{od=.15,y=1290,s=1.35,x=265,n=0,oci='ok',kiks:k=1,max=150}={})=>{const w=text.length,n1=n||(w<9?1:w<24?2:3),l=lam(text,n1),fs=Math.min(max,...l.map(a=>vojde(a,760,max))),h=bh(l.length,fs,kto),q=nast(u,od),hov=u>od+.05&&u<od+.35+w*.045?Math.abs(Math.sin(t*17)*Math.sin(t*6.1)):0;
 return clovek(x,y,s,typ,{m:hov,oci,look:[.5,-.4],dole:700})+bub(80,y-175*s-70-h,l,{kto,fs,q,ch:170})+(k?K(t,9,{mood:'podfuk',x:800,y:y+170,s:1.15,look:[-1,-.6]}):'')};

// ---- KONIEC: Kiks si vedie skóre. Riadok Ja (chyby Kiksa a elektroniky) a riadok Ty (chyby ľudí), čiarka pribudne tomu, kto to spôsobil.
// _skX a _skCiar kreslia spočítateľné čiarky v predstavovacom reeli
const _skX=i=>-52+(i%5)*35+Math.floor(i/5)*172,_skY=d=>d==='p'?-196:34;
const _skCiar=(n,P,Y,c)=>{let r='';for(let i=0;i<n;i++){const k=i%5,q=P(i),X=_skX(i),h=128;if(q<=0)continue;r+=k<4?`<path d="M${X} ${Y}v${h*q}" stroke="${c}" stroke-width="16" stroke-linecap="round"/>`:`<path d="M${X-162} ${Y+h*.86}L${lerp(X-162,X-14,q)} ${lerp(Y+h*.86,Y+h*.14,q)}" stroke="${c}" stroke-width="16" stroke-linecap="round"/>`}return r};
// Zápisník sa vedie dlho: staršie čiarky miznú vľavo, preto sa z neho nedá odčítať presný počet a skóre medzi reelmi si neprotirečí.
// _zN = koľko čiarok má posledná skupina riadku (1 až 4, z názvu chyby stále rovnako), _zX = miesto čiarky v nej
const _zN=(n,nazov,k)=>1+([...nazov].reduce((a,c)=>a+c.codePointAt(0),0)*k+n)%4,_zX=i=>120+i*28;
const _zRiadok=(g,P,Y,c)=>{const C1=(X,q,o)=>q>0?`<path d="M${X} ${Y}v${128*q}" stroke="${c}" stroke-width="15" stroke-linecap="round" opacity="${o}"/>`:'';let r=C1(-90,1,.1)+C1(-62,1,.22)+[.36,.5,.68,.86].map((o,i)=>C1(-14+i*28,1,o)).join('')+`<path d="M-30 ${Y+110}L86 ${Y+18}" stroke="${c}" stroke-width="15" stroke-linecap="round" opacity=".6"/>`;for(let i=0;i<g;i++)r+=C1(_zX(i),P(i),1);return r};
blok=(x,y,n,P,s,nazov,m=1)=>{const d=DARK?'p':'z',R=(r,txt)=>T(-234,_skY(r)+100,104,txt,r==='p'?PINK:'#fff')+(r===d?_zRiadok(Math.max(m,_zN(n,nazov,1)),P,_skY(r),'#fff'):_zRiadok(_zN(n,nazov,3),()=>1,_skY(r),SD));
 return GG(x,y,s,0,`<path d="${RR(-270,-250,540,500,62)}" fill="${INK}" stroke="${DARK?GR:PAPER}" stroke-width="11"/>${R('p','Ja')}<path d="M-222 -16H222" stroke="${SD}" stroke-width="7" stroke-linecap="round"/>${R('z','Ty')}`)};
pisem=(x,y,s,n,u,nazov,m=1)=>{const g=Math.max(m,_zN(n,nazov,1)),TT=i=>.24+(i-(g-m))*.17,P=i=>i<g-m?1:cl((u-TT(i))/.15),a=Math.max(g-m,Math.min(g-1,g-m+Math.floor((u-.24)/.17))),Y=_skY(DARK?'p':'z'),od=io((u-TT(g-1)-.24)/.22),r=back(u/.18,1.1),Y0=lerp(2300,y,r),x0=x+_zX(a)*s+16,y0=Y0+(Y+128*P(a))*s+26;return blok(x,Y0,n,P,s,nazov,m)+hand(lerp(x0,x+215*s,od),lerp(y0,Y0+250*s,od),{k:'past',s:1.05*s,r:-10,bg:INK})};
zaver=(t,u,n,nazov,m=1)=>K(t,9,{mood:'podfuk',x:400,y:790,s:lerp(1.75,1.95,back(u/.18,1.3)),look:[0,0]})+pisem(620,1335,1.06,n,u,nazov,m);
