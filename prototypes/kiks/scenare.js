// 14 reelov: VEC = vec v hooku, SCN = scény. t = čas reelu, u = čas scény. Scéna v = Kiksova veta, kto to spôsobil.
const kam=(t,x,y,s,o={})=>K(t,9,{mood:'kamen',x,y,s,look:[0,0],...o}),nast=(u,x=.0,d=.22)=>back((u-x)/d,1.25);
const zav=['v'];
const VEC={
 maria:(b,u,t)=>sluch(835,1600,.86,8+wob(u,3*Math.exp(-u*1.5),40)),
 zly:(b,u,t)=>GG(238,1590-b*26,.62,-5-b*3,karta(0,0,560,470,T(-220,-120,60,'Komu:',SD,'start',700)+T(-220,-14,104,'Šéf',INK)+`<path d="${RR(-220,60,440,116,58)}" fill="${INK}"/>`+T(0,138,58,'Odoslať','#fff','middle'))),
 budik:(b,u,t)=>budik(238,1590-b*26,.78,-4+wob(u,5*Math.exp(-u*.6),62),'6:00'),
 peter:(b,u,t)=>klav(800,1620,.62,4+wob(u,3*Math.exp(-u*1.5),40)),
 jozef:(b,u,t)=>sipka(840,1590,1.25,30+wob(u,16*Math.exp(-u*1.2),16)),
 mikrofon:(b,u,t)=>mik(238,1590-b*26,1.55,1),
 anna:(b,u,t)=>karta(835,1590,330,360,semafor(0,-14,1.12),{r:5+wob(u,3*Math.exp(-u*1.5),40),f:'#fff',c:GR}),
 spat:(b,u,t)=>tel(238,1610-b*26,.42,mesiac(-10,-120,1.5,'#fff')+T(0,250,150,'1:15','#fff','middle'),{r:-6-b*3,sc:INK}),
 nina:(b,u,t)=>okA(820,1600,.62,1,4+wob(u,3*Math.exp(-u*1.5),40)),
 macka:(b,u,t)=>tel(238,1610-b*26,.44,macka(0,-170,1.35)+`<rect x="-276" y="150" width="552" height="386" fill="${INK}"/>`+T(0,300,104,'Úložisko','#fff','middle')+T(0,416,104,'plné','#fff','middle'),{r:-6-b*3}),
 zuzana:(b,u,t)=>vrecko(835,1640,.56,t,{r:3+wob(u,4*Math.exp(-u*1.2),30)}),
 karty:(b,u,t)=>ntb(250,1600-b*26,.44,46,'46 kariet',t,-4-b*3),
 kod:(b,u,t)=>GG(238,1590-b*26,.62,-5-b*3,karta(0,0,600,400,T(-240,-90,60,'SMS',SD,'start',700)+T(-240,10,62,'Tvoj kód:',INK,'start',800)+T(-240,132,118,'482 913',INK))),
 jan:(b,u,t)=>tel(840,1610,.42,bateria(0,-90,1.3,.2)+T(0,230,190,'20 %',INK,'middle'),{r:6+wob(u,3*Math.exp(-u*1.5),40)})
};
const klav=(x,y,s,r)=>GG(x,y,s,r,`<path d="${RR(-400,-190,800,380,60)}" fill="${GR}"/>${['QWERTZUI','ASDFGHJ','YXCVBN'].map((l,j)=>[...l].map((c,i)=>{const X=(i-(l.length-1)/2)*92,Y=-116+j*112;return `<path d="${RR(X-40,Y-46,80,92,18)}" fill="#fff"/>${T(X,Y+20,54,c,INK,'middle',800)}`}).join('')).join('')}`);
// okno s aktualizáciou
const okA=(x,y,s,p,r=0)=>GG(x,y,s,r,`<path d="${RR(-330,-220,660,440,54)}" fill="#fff" stroke="${INK}" stroke-width="14"/><path d="M-330 -112V-166a54 54 0 0 1 54 -54H276a54 54 0 0 1 54 54V-112Z" fill="${INK}"/>${T(-284,-144,56,'Aktualizácia','#fff','start',800)}${T(0,66,178,p+' %',INK,'middle')}<path d="${RR(-270,124,540,48,24)}" fill="${GR}"/><path d="${RR(-270,124,48,48,24)}" fill="${INK}"/>`);
// vrecko: mob = obsah mobilu, sk = 0..1 priesvitné
const vrecko=(x,y,s,t,{r=0,sk=0,mob='',my=-250}={})=>GG(x,y,s,r,(sk>0?`<path d="M-370 -160H370V300Q370 480 190 500H-190Q-370 480 -370 300Z" fill="none" stroke="${GR}" stroke-width="14" stroke-dasharray="34 26" opacity="${sk}"/>`:'')+tel(0,lerp(my,-40,sk),.82,mob||T(0,-330,110,'10:24',INK,'middle'))+(sk<1?`<g opacity="${1-sk}"><path d="M-370 -160H370V300Q370 480 190 500H-190Q-370 480 -370 300Z" fill="${SD}"/><path d="M-336 -92H336M-336 -92V290Q-336 446 -180 464H180Q336 446 336 290V-92" fill="none" stroke="${GR}" stroke-width="9" stroke-dasharray="30 22"/></g>`:''));
// notebook s kartami: n = koľko ich ešte je
const ntb=(x,y,s,n,txt,t,r=0,vn='')=>GG(x,y,s,r,`<path d="${RR(-450,-330,900,600,50)}" fill="${INK}"/><path d="${RR(-420,-300,840,540,28)}" fill="#fff"/>${Array.from({length:23},(_,i)=>[0,1].map(j=>j*23+i<n?`<path d="${RR(-404+i*35.3,-284+j*56,30,46,9)}" fill="${(j*23+i)%5===2?SD:INK}"/>`:'').join('')).join('')}${T(0,40,120,txt,INK,'middle')}${vn}<path d="M-560 280H560L520 340a30 30 0 0 1 -28 20H-492a30 30 0 0 1 -28 -20Z" fill="${SD}"/>`);
const mapa=(r,cesta)=>{const i='m'+(++_u);return `<clipPath id="${i}"><path d="${RR(80,520,920,960,80)}"/></clipPath><g clip-path="url(#${i})"><rect x="80" y="520" width="920" height="960" fill="${TM}"/><path d="M-20 1010H360M360 520V1500" stroke="#4A424C" stroke-width="84" fill="none"/><path d="M360 1500V640" stroke="${GR}" stroke-width="30" stroke-dasharray="2 56" stroke-linecap="round"/>${[[640,760],[820,900],[700,1290],[880,1200],[560,1420],[880,640]].map(([a,b])=>`<path d="M${a-26} ${b}l10 -40M${a} ${b}v-50M${a+26} ${b}l-10 -40" stroke="#4A424C" stroke-width="12" stroke-linecap="round"/>`).join('')}${cesta}</g>`};
const auta=(x,y,s,t)=>auto(x,y,s,t);
const okV=(h,cas,o={})=>karta(540,o.y??900,880,o.h??720,h+(cas?`<path d="${RR(186,-324,216,96,48)}" fill="${INK}"/>`+T(294,-256,60,cas,'#fff','middle'):''),{f:'#fff'});
const foto=(x,y,s,h=0)=>GG(x,y,s,0,`<path d="${RR(-240,-250,480,500,44)}" fill="${GR}"/><path d="M-240 110L-90 -40L20 80L110 -10L240 120V206a44 44 0 0 1 -44 44H-196a44 44 0 0 1 -44 -44Z" fill="${SD}"/><circle cx="130" cy="-150" r="42" fill="#fff"/>${GG(0,60,.62,0,osoba(0,0,1,.7))}`);
const kodp=(x,y,v,o={})=>[0,1,2,3,4,5].map(i=>{const X=x+(i-2.5)*142+(i>2?14:-14);return `<path d="${RR(X-62,y-84,124,168,30)}" fill="#fff" stroke="${INK}" stroke-width="${i===v.length?16:10}"/>${v[i]?T(X,y+44,124,v[i],v[i]==='?'?SD:INK,'middle'):''}`}).join('');
const SCN={
 maria(id,t,u){const c=id==='c',d=id==='d'||id==='v',p=c?back((u-.45)/.2,1.1):d?1:0,hl=c&&u>.7||d,j=721+p*150,tr=hl?wob(t,5,58):0,px=430+tr,py=1130,mob=velryba(-10,-240,1.45)+T(0,60,92,'Zvuky','#141114','middle')+T(0,156,92,'veľrýb',INK,'middle')+T(0,244,60,'4. časť',SD,'middle',700)+`<path d="${RR(-210,320,420,26,13)}" fill="${GR}"/><path d="${RR(-210,320,120+t*14,26,13)}" fill="${INK}"/><path d="M-26 398V470M26 398V470" stroke="${INK}" stroke-width="26" stroke-linecap="round"/>`;
  let h='';if(hl)for(let i=0;i<3;i++){const q=(t*1.1+i/3)%1;h+=`<ellipse cx="${px}" cy="${py}" rx="${330+q*330}" ry="${560+q*300}" fill="none" stroke="#fff" stroke-width="${18*(1-q)}" opacity="${(1-q).toFixed(2)}"/>`}
  h+=`<path d="M${j+70} 1260C${j+190} 1260 960 1120 900 900" fill="none" stroke="${GR}" stroke-width="18" stroke-linecap="round"/>`+sluch(850,760,.72,10+(c?wob(u,4*Math.exp(-u*3),30):0))+tel(px,py,.94,mob,{r:hl?wob(t,.8,47):0})+`<path d="M${j-24} 1260H${j+8}" stroke="${GR}" stroke-width="20"/><path d="${RR(j,1228,86,64,20)}" fill="${GR}"/>`;
  if(c||d)h+=K(t,u,{mood:c&&u<.65?'namaha':d&&id==='v'?'kamen':'podfuk',x:c?lerp(1300,900,nast(u)):900,y:1450,s:1.12,look:c?[-.8,-.6]:[0,0]})+(c&&u<1.2?hand(c?lerp(1300,j+96,nast(u)):0,1262,{k:'past',s:1.15,bg:INK}):'');
  if(c&&u>.7){const q=nast(u,.7);h+=GG(540+wob(t,8,50),470,q,-3,T(0,60,250,'HÚÚÚ','#fff','middle'))}
  if(id==='d')h+=bub(90,320,'Trojka bola lepšia.',{kto:'Pán oproti',fs:88,q:nast(u,.25)});
  return h},
 zly(id,t,u){let h='';const m='Šéf ma dnes ničí.';
  if(id==='b'){const n=Math.floor(m.length*cl((u-.35)/1.0)),kl=1.95;h+=karta(540,980,920,300,T(-400,-40,60,'Správa',SD,'start',700)+T(-400,64,98,m.slice(0,n)+(Math.floor(u*3)%2?'':'|'),INK))+pill(790,1200,'Odoslať',{fs:60,q:1-pulz(u,kl)*.12});if(u>1.5)h+=prst(lerp(1000,800,io((u-1.5)/.4)),lerp(1600,1215,io((u-1.5)/.4)),1.7,pulz(u,kl));h+=K(t,9,{mood:'ok',x:260,y:1440,s:1.25,look:[.6,-1]})}
  if('cdev'.includes(id)){const c=id==='c',q=c?back(u/.24,1):1,z=c?1+pulz(u,.3,.5)*.12:1;h+=`<path d="M0 0H1080V${430*q}H0Z" fill="${INK}"/>`+GG(540,300*q,z,0,`<circle cx="-190" r="86" fill="#fff"/>${GG(-190,6,.42,0,osoba(0,0,1,0))}`+T(-70,56,170,'Šéf','#fff'));if(id==='v')h=`<rect width="1080" height="470" fill="${INK}"/>`;
   const zm=id==='d'?u>.75:!c;h+=zm?bub(1000,560,'Správa vymazaná',{ja:1,fs:72,dash:1}):bub(1000,560,m,{ja:1,fs:96,q:c?back(u/.2,1.1):1});
   if(id==='d'&&u>.2&&u<1)h+=prst(700,700,1.7,pulz(u,.6,.3));
   if(id==='d')h+=bodky(80,800,t,nast(u,1.15));
   if(id==='e'||id==='v')h+=bub(80,790,['A to je ešte','len utorok.'],{fs:118,q:id==='e'?nast(u,.1):1});
   h+=K(t,c?u:9,{mood:c?'sok':'kamen',x:c?300:280,y:1420,s:1.4,look:c?[.4,-1]:id==='d'?[.3,-1]:[0,0]});if(c)h+=rec(700,1330,'Ehm, to je šéf.',nast(u,.6),62)}
  return h},
 budik(id,t,u){let h='';const A=[['6:00','Vstávaj'],['6:05','Naozaj vstávaj'],['6:10','Posledný']],Z=[.5,1.45,2.4];
  if(id==='b'){A.forEach((a,i)=>{const z=u>Z[i]&&u<Z[i]+.62;h+=alarm(540,650+i*240,a[0],a[1],u<Z[i]+.62,t,z,nast(u,i*.05))});const k=Math.min(2,Math.max(0,Math.floor((u-.35)/.95))),y0=k?650+(k-1)*240:1500,y=lerp(y0,650+k*240,io((u-.35-k*.95)/.35));if(u>.3)h+=prst(890,y,1.6,pulz(u,Z[k]+.54,.2));h+=K(t,9,{mood:'ok',x:230,y:1440,s:1.2,look:[.5,-1]})}
  if(id==='c'){const q=back(u/.24,1.4);h+=GG(540,900,q,0,T(0,130,400,'7:40',INK,'middle'))+K(t,u,{mood:'sok',x:540,y:1350,s:1.45,look:[0,-1]})}
  if(id==='d'||id==='v'){A.forEach((a,i)=>{h+=alarm(540,570+i*218,a[0],a[1],1,t,0,.92)});const q=id==='d'?back((u-.75)/.26,1.6):1;h+=alarm(540,570+3*218,'6:15','Teraz už fakt',1,t,id==='d'&&u>1&&u<1.5,q*.92);if(id==='d'&&u<1.05)h+=prst(540,lerp(1700,1230,io(u/.55)),1.7,pulz(u,.66,.2));h+=kam(t,240,1530,1.1,{look:id==='v'?[0,0]:[.5,-1]})}
  return h},
 peter(id,t,u){let h='';const m='Prídem hneď.';
  if(id==='b'||id==='c'){const c=id==='c',n=c?12:Math.floor(m.length*cl((u-.35)/.8)),x0=540-430+40,s=108,wP=tw('Prídem hne',s),op=c&&u>.95,dx=c?cl((u-.5)/.4):0,wx=x0+wP;
   h+=karta(540,960,920,330,(c?T(x0-540,48,s,'Prídem hne',INK)+(op?`<path d="${RR(wx-540-6,-58,tw('dý.',s)+22,140,24)}" fill="${PINK}"/>`+T(wx-540,48,s,'dý.',INK):GG(wx-540+dx*dx*60,48+dx*dx*520,1,dx*70,T(0,0,s,'ď.',INK))):T(x0-540,48,s,m.slice(0,n)+(Math.floor(u*3)%2?'':'|'),INK)),{c:GR});
   const kx=c?lerp(860,wx+70,nast(u,0,.3)):860;h+=K(t,9,{mood:c&&!op?'namaha':'podfuk',x:kx,y:c?lerp(1500,op?1240:1200,nast(u,0,.3)):1500,s:1.25,look:[-.4,-1]});
   if(c)h+=hand(wx+36+(op?0:dx*40),op?1090:1066+dx*dx*160,{k:'past',s:1.05,bg:INK,p:cl(u/.15)});if(op)h+=pill(300,1200,'Opravené',{fs:56,q:nast(u,1.1)})}
  if(id==='d'||id==='v'){const d=id==='d';h+=(d?bub(1000,430,'Prídem hnedý.',{ja:1,fs:104,q:back(u/.2,1.1)}):'')+(d&&u<.95?bodky(80,720,t,nast(u,.4)):bub(80,690,['Dovolenku som ti','neschválil.'],{kto:'Šéf',fs:98,q:d?nast(u,.95):1}))+kam(t,540,1380,1.55,d?{mood:'podfuk',look:[0,-1]}:{})}
  return h},
 jozef(id,t,u){let h='';const cil=`<path d="M360 520V640" stroke="${GR}" stroke-width="30" stroke-dasharray="2 56" stroke-linecap="round"/>`+GG(360,640,1,0,`<path d="M0 74Q-74 -16 -74 -62a74 74 0 0 1 148 0Q74 -16 0 74Z" fill="#fff"/><circle cy="-62" r="28" fill="${INK}"/>`)+pill(630,590,'Svadba',{fs:64,f:'#fff',c:INK});
  if(id==='b'){const y=lerp(1400,1060,io(u/2));h+=mapa(0,cil+sipka(360,y,.92,0))+(u>1.1?K(t,9,{mood:'podfuk',x:lerp(1300,860,nast(u,1.1,.3)),y:1540,s:1,look:[-.9,-1]}):'')}
  if(id==='c'){const n=nast(u,.05,.3),r=lerp(0,90,back((u-.5)/.28,1.2)),dx=io((u-.75)/1.0)*430,x=360+dx,y=1060;h+=mapa(0,cil+(dx>2?`<path d="M360 1060H${x-60}" stroke="${PINK}" stroke-width="24" stroke-dasharray="4 44" stroke-linecap="round"/>`:'')+sipka(x,y,.92,r))+K(t,9,{mood:u<.8?'namaha':'podfuk',x:lerp(1200,x+(r>45?40:120),n),y:y+190,s:.95,look:[0,-1]})+hand(lerp(1200,x+(r>45?20:72),n),y+62,{k:'past',s:.95,bg:TM})}
  if('dev'.includes(id)){const d=id==='d',pr=d?out(u/.7):1,z=id==='e'||id==='v'?1.06:1;h+=GG(540,1200,z,0,GG(-540,-1200,1,0,`<path d="M0 1330H1080V1920H0Z" fill="${TM}"/>`+[[90,1400],[300,1500],[520,1420],[930,1560],[640,1590]].map(([a,b])=>`<path d="M${a-26} ${b}l10 -44M${a} ${b}v-56M${a+26} ${b}l-10 -44" stroke="${SD}" stroke-width="12" stroke-linecap="round"/>`).join('')+auto(lerp(-260,270,pr),1290+(d&&u<.7?wob(t,6,40):0),1.12,t)+byk(790,1010,d?1:1,t,id==='e'?nast(u,.9):id==='v'?1:0)));
   if(d)h+=u>.85?sym('vykricnik',300,900,nast(u,.85)*1.5,10,'#fff'):'';if(id==='e')h+=bub(80,300,['Ženích je','pred vami.'],{kto:'Navigácia',fs:118,q:nast(u,.1)});
   if(id!=='d')h+=kam(t,240,1560,1.05,{mood:id==='e'?'podfuk':'kamen',look:id==='e'?[.6,-1]:[0,0]})}
  return h},
 mikrofon(id,t,u){let h='';const b=id==='b',c=id==='c',on=c?u>.95:id!=='b',ho=b||c&&u<.35,m=ho?Math.abs(Math.sin(t*11)*Math.sin(t*4.1)):0,s=b?Math.min(180,Math.floor(cl((u-.2)/2.1)*180)):180,cas=Math.floor(s/60)+':'+String(s%60).padStart(2,'0');
  if(b||c){h+=okV(osoba(0,-10,1.15,m)+(ho?[0,1,2].map(i=>`<path d="M${170+i*52} ${-70-i*22}q${34+i*6} ${50+i*18} 0 ${100+i*40}" stroke="${GR}" stroke-width="18" fill="none" stroke-linecap="round" opacity="${Math.max(0,Math.sin(t*8-i)).toFixed(2)}"/>`).join(''):''),cas)+mik(230,1160,.92*(1+(b&&u>1.0?Math.sin(u*10)*.07:0)+pulz(u,c?.9:99,.2)*.15),!on,on?'#fff':INK,on?INK:'#fff');if(on&&c)h+=`<circle cx="230" cy="1160" r="92" fill="none" stroke="${INK}" stroke-width="12"/>`}
  if(b)h+=K(t,9,{mood:u>1?'sok':'ok',x:800,y:1470,s:1.2,look:[-1,-1]})+rec(385,1470,'Ehm, mikrofón?',nast(u,1.0),58);
  if(c){if(u<1.35)h+=prst(lerp(700,240,io((u-.3)/.45)),lerp(1700,1170,io((u-.3)/.45)),1.7,pulz(u,.9,.2));h+=pill(660,1165,'Mikrofón zapnutý',{fs:52,q:nast(u,1.05)})+bub(1000,1290,['Kto zvolal','túto poradu?'],{ja:1,fs:100,q:nast(u,1.55)})}
  if(id==='d'||id==='v'){const d=id==='d';h+=karta(540,880,760,620,osoba(0,0,1.15,d&&u>.45&&u<.8?.9:0)+T(-330,-216,64,'Šéf',INK))+bub(250,1215,'Ja.',{fs:190,q:d?nast(u,.45):1})+kam(t,850,1500,1.15,{look:d?[-.6,-1]:[0,0]})}
  return h},
 anna(id,t,u){let h='';const X=i=>540+(i%3-1)*284,Y=i=>1010+(Math.floor(i/3)-1)*284,b=id==='b',c=id==='c';
  if(b||c||id==='d'){const vy=c?back((u-.5)/.3,1.1):id==='d'?1:0,sx=X(4)-vy*112,vb=b?u>1.2:true;
   h+=`<path d="${RR(80,550,920,920,56)}" fill="${GR}"/>`;for(let i=0;i<9;i++)h+=`<path d="${RR(X(i)-134,Y(i)-134,268,268,26)}" fill="#fff"/>`+(i===2||i===6?semafor(X(i),Y(i)-16,.86):i===0||i===8?`<path d="M${X(i)-90} ${Y(i)+100}V${Y(i)-40}h70v-60h110v200Z" fill="${GR}"/>`:i===1?`<circle cx="${X(i)}" cy="${Y(i)}" r="60" fill="${GR}"/>`:'');
   h+=semafor(sx,Y(4)-16,1.0,vy?-4:0);[2,4,6].forEach((i,k)=>{const q=b?back((u-.7-k*.25)/.16,1.4):1;h+=q>0?`<path d="${RR(X(i)-134,Y(i)-134,268,268,26)}" fill="none" stroke="${INK}" stroke-width="16"/>`+GG(X(i)+92,Y(i)-92,q,0,`<circle r="36" fill="${INK}"/><path d="M-15 1L-4 13L17 -12" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`):''});
   if(b&&u>.5){const k=Math.min(2,Math.max(0,Math.floor((u-.5)/.25))),i=[2,4,6][k];h+=prst(X(i)+30,Y(i)+30,1.6,.5)}
   if(c){const kx=c?lerp(1350,sx+270,nast(u,0,.3)):id==='d'?900:0,ky=c?Y(4)+30:1500;h+=K(t,9,{mood:c&&u<.85?'namaha':'podfuk',x:kx,y:ky,s:1.05,look:[-1,c?0:-1]});if(c&&u<1.3)h+=hand(sx+88,Y(4)+6,{k:'dlan',s:1,sd:-1,bg:'#fff',p:cl((u-.1)/.15)})}
   if(c&&u>1.05)h+=`<path d="${RR(X(3)-134,Y(3)-134,268,268,26)}" fill="none" stroke="#FF5A4F" stroke-width="18"/>`+GG(540,400,nast(u,1.05),-2,`<path d="${RR(-400,-100,800,200,70)}" fill="#fff"/>`+T(0,36,104,u<1.75?'Skús to znova.':'Ešte raz.',INK,'middle'));
   if(id==='d')h+=`<path d="${RR(80,550,920,920,56)}" fill="${INK}" opacity=".72"/>`+GG(540,930,nast(u,.05),-2,`<path d="${RR(-440,-210,880,420,80)}" fill="#fff"/>`+T(0,-60,76,'Tretí pokus',SD,'middle',700)+T(0,90,116,'Nie si človek.',INK,'middle'))+K(t,9,{mood:'podfuk',x:880,y:1500,s:1.05,look:[-1,-1]})}
  if(id==='e'||id==='v'){const e=id==='e',ok=e?u>.95:true;h+=karta(540,860,900,300,`<path d="${RR(-390,-75,150,150,32)}" fill="#fff" stroke="${INK}" stroke-width="14"/>${ok?`<path d="M-354 4L-324 38L-270 -34" stroke="${INK}" stroke-width="24" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`:''}`+T(-195,32,80,'Nie som robot',INK),{c:GR});h+=K(t,9,{mood:ok&&e?'podfuk':id==='v'?'kamen':'ok',x:540,y:1390,s:1.5,look:e?[-.6,-1]:[0,0]});if(e&&u<1.3)h+=hand(lerp(420,240,io((u-.3)/.45)),lerp(1300,950,io((u-.3)/.45))+pulz(u,.88,.18)*-24,{k:'prst',s:1.4,bg:'#fff',p:cl((u-.15)/.15)});if(e)h+=pill(540,1110,'Overené. Si človek.',{fs:66,q:nast(u,1.15),f:'#fff',c:INK});if(id==='v')h+=pill(540,1110,'Overené. Si človek.',{fs:66,f:'#fff',c:INK})}
  return h},
 spat(id,t,u){let h='';
  if(id==='b')h+=GG(540,660,1,0,T(0,60,250,'22:00',INK,'middle'))+bub(1000,820,'Idem spať.',{ja:1,fs:124,q:nast(u,.45)})+bub(1000,1090,'Dobrú noc!',{ja:1,fs:124,q:nast(u,1.0)})+K(t,9,{mood:u>1.4?'spi':'ok',x:250,y:1500,s:1.15,look:[.5,-1]});
  if('cdv'.includes(id)){const c=id==='c',s=c&&u>1.45;h+=plocha()+mesiac(880,360,.8,'#fff')+T(90,420,240,'1:15','#fff');
   if(c){const pr=lerp(520,0,out((u-.2)/.5)),kl=1.4;h+=tel(560,1080,.98,T(-230,-420,72,'Jana',INK)+T(-230,-348,50,'12. 7. 2019',SD,'start',700)+foto(0,-20+pr,.98)+(s?GG(0,0,nast(u,1.45,.22)*2.5,-8,SY.srdce('#FF5A4F')):'')+GG(-190,330+pr,.62,0,SY.srdce(s?'#FF5A4F':GR)),{sc:'#fff',r:s?wob(t,.8,50)*Math.exp(-(u-1.45)*2):0});
    if(u<2.1)h+=hand(lerp(900,600,io((u-.7)/.5)),lerp(1800,1220,io((u-.7)/.5))-pulz(u,kl,.16)*20,{k:'prst',s:1.7,c:GR,bg:INK});h+=K(t,s?u-1.45:9,{mood:s?'sok':'kamen',x:200,y:1530,s:1.1,look:[.7,-1]});if(s)h+=rec(560,1640,'Ehm!',nast(u,1.7),70)}
   else h+=bub(80,640,['Tá je z roku','2019.'],{kto:'Jana',fs:150,q:id==='d'?nast(u,.2):1,dk:true})+kam(t,540,1370,1.5,id==='d'?{look:[0,-1]}:{})}
  return h},
 nina(id,t,u){let h='';const g=q=>[.3,.45,.62,.85].map((v,i)=>`<path d="${RR(60+i*88,220-v*380*q,66,v*380*q,16)}" fill="${i===3?INK:GR}"/>`).join(''),pl=(y,s,x='')=>GG(540,y,s,0,`<path d="${RR(-460,-360,920,720,44)}" fill="#fff"/><rect x="-500" y="-396" width="1000" height="40" rx="20" fill="${GR}"/>`+T(-400,-230,92,'Rast firmy',INK)+T(-410,60,200,'40 %',INK)+g(1)+x);
  if(id==='b'||id==='c'){const c=id==='c',tl=c?Math.sin(u*46)*7:0,px=c?lerp(1130,1000,io(u/1.6))+tl:lerp(1330,1130,out((u-.6)/.7));h+=pl(940,1)+okA(px+40,1180,.86,1,c?-3+wob(t,1,40):0)+K(t,9,{mood:c||u>.9?'namaha':'ok',x:px-480,y:1300,s:1.1,look:[1,0],rot:12})+hand(px-262,1230,{k:'dlan',s:1.15,bg:'#fff'})+hand(px-262,1360,{k:'dlan',s:1.15,bg:INK});if(c&&u>.25)h+=[0,1].map(i=>{const p=(t*1.3+i*.5)%1;return `<path d="M0 -17Q15 3 15 12a15 15 0 0 1 -30 0Q-15 3 0 -17Z" fill="#fff" transform="translate(${px-480-130-p*50} ${1190+i*60+p*70}) rotate(30)" opacity="${1-p}"/>`}).join('')}
  if('dev'.includes(id)){const d=id==='d',q=d?back(u/.26,1.3):1,Y=d?940:lerp(940,1090,id==='e'?io(u/.4):1),s=d?1:lerp(1,.86,id==='e'?io(u/.4):1);h+=pl(Y,s,d||1?okA(lerp(500,40,q),lerp(240,75,q),lerp(.86,1.18,q),1,lerp(8,-2,q)):'');h+=K(t,d?u:9,{mood:d?'strach':'kamen',x:d?860:540,y:1560,s:d?1:1.05,look:d?[-.6,-1]:id==='e'?[0,-1]:[0,0]});if(id==='e')h+=bub(80,280,['Konečne reálne','číslo.'],{kto:'Šéf',fs:108,q:id==='e'?nast(u,.35):1})}
  return h},
 macka(id,t,u){let h='';const N=9,gx=i=>540+(i%3-1)*250,gy=i=>990+(Math.floor(i/3)-1)*262,dl=(i,s=1,n=0)=>GG(gx(i),gy(i),s,0,`<path d="${RR(-116,-120,232,240,36)}" fill="${GR}"/>`+macka(0,-4,.62,{nak:n}));
  const hl=(n,z=1)=>`<path d="${RR(80,z?450:300,920,130,65)}" fill="${INK}"/>`+T(130,z?536:386,68,'Úložisko plné','#fff')+T(950,z?536:386,68,n+' fotiek','#fff','end');
  if(id==='b'){h+=hl(38);for(let i=0;i<N;i++)h+=dl(i,nast(u,.1+i*.05));h+=K(t,9,{mood:'kamen',x:250,y:1520,s:1.05,look:[.5,-1]});}
  if(id==='c'){const kl=1.6,del=u>kl,c=[4,1,5,3,7],k=Math.min(4,Math.floor(u/.32)),f=u<1.5?io((u-k*.32)/.24):1,A=c[Math.max(0,k-1)],B=c[k],x=lerp(gx(A),gx(B),f),y=lerp(gy(A),gy(B),f);h+=hl(del?37:38);for(let i=0;i<N;i++)if(!(i===7&&u>kl+.25))h+=dl(i,i===7&&del?1-cl((u-kl)/.25):1);h+=prst(x,y+30,1.7,pulz(u,kl-.1,.2))+K(t,9,{mood:'kamen',x:250,y:1520,s:1.05,look:[.5,-1]});if(u>kl+.3)h+=pill(gx(7),gy(7),'1 zmazaná',{fs:44,q:nast(u,kl+.3)})}
  if(id==='d'||id==='v'){const d=id==='d',mv=d?back((u-.6)/.25,1.5):1,f0=1.05,n=d?Math.min(10,Math.max(0,Math.floor((u-f0)/.13)+1)):10,fl=d&&u>f0&&u<f0+.45?1-(u-f0)/.45:0,cv=d&&u>f0&&u<f0+1.3?Math.sin(((u-f0)%.13)/.13*Math.PI)*.035:0;h+=(d?hl(37+n,0):'')+macka(540,930,2.1,{nak:mv*14,lab:mv});if(d&&u<f0+1.5&&u>.25)h+=GG(540,975,1-cv,0,GG(-540,-975,1,0,`<path d="M190 590V500H280M890 590V500H800M190 1360V1450H280M890 1360V1450H800" stroke="${INK}" stroke-width="20" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`));if(fl>0)h+=`<rect width="1080" height="1920" fill="#fff" opacity="${(fl*.6).toFixed(2)}"/>`;if(n>0)h+=pill(790,1520,'+ '+n,{fs:92,q:d?nast(u,f0):1});h+=kam(t,250,1540,1.05,{look:d?[.5,-1]:[0,0]})}
  return h},
 zuzana(id,t,u){let h='';const kr=Math.abs(Math.sin(t*5.2)),by=-kr*26,nk=Math.sin(t*5.2)*2.2,kon=(x='')=>`<circle cy="-335" r="118" fill="${GR}"/>`+GG(0,-335,.55,0,osoba(0,0,1,0))+T(0,-66,104,'Bývalý',INK,'middle')+x;
  if(id==='b')h+=vrecko(540,1215+by,1,t,{r:nk,my:-200});
  if(id==='c'){const sk=io(u/.4),kl=1.15,vo=u>kl+.08;h+=vrecko(540,1130+by,1.12,t,{r:nk,sk,my:-200,mob:kon(vo?T(0,0,64,'Volám…',SD,'middle',700):'')+GG(0,360,1+pulz(u,kl,.2)*-.12,0,`<circle r="86" fill="${vo?INK:'#3DCB7A'}"/><path d="M-36 -20q0 56 56 56l14 -22l-28 -18l-12 10q-14 -8 -20 -22l12 -10l-14 -28Z" fill="#fff"/>`)});if(u>.35){const q=nast(u,.35);h+=K(t,9,{mood:vo?'podfuk':'ok',x:540+150,y:lerp(1700,1240,q)+by,s:.92,look:vo?[0,0]:[-.7,.7]});if(u<1.5)h+=hand(610,1465+by+30-pulz(u,kl,.2)*26,{k:'prst',s:1,bg:'#fff',r:-12,p:cl((u-.5)/.15)})}}
  if(id==='d'){const s=Math.floor(14*60*Math.pow(cl((u-.15)/1.9),2.2)),cas=String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');h+=vrecko(540,1130+by,1.12,t,{r:nk,sk:1,mob:kon()+T(0,110,150,cas,INK,'middle')+T(0,190,54,'trvanie hovoru',SD,'middle',700)})+K(t,9,{mood:'podfuk',x:560,y:1500+by,s:.78,look:[0,-1]})}
  if(id==='e'||id==='v')h+=(id==='e'?bub(80,420,['Pekná','prechádzka.'],{kto:'Bývalý',fs:130,q:nast(u,.15)}):'')+kam(t,540,1300,1.65,id==='e'?{mood:'podfuk',look:[0,-1]}:{});
  return h},
 karty(id,t,u){let h='';const b=id==='b',c=id==='c';
  if(b||c||id==='d'){const n=b?46:c?Math.max(0,46-Math.floor(Math.pow(cl((u-.3)/1.9),1.5)*46)):0;h+=ntb(540,1010,.9,n,n+(n===1?' karta':n>1&&n<5?' karty':' kariet'),t)+noty(540,820,t,b?SD:SD,3,1);if(c&&u<2.3){const p=cl((u-.1)/2.1);h+=kurzor(lerp(860,190,(p*2.02)%1),p<.5?822:772,1.05-Math.abs(Math.sin(u*19))*.12)}
   if(b)h+=kurzor(lerp(760,880,io((u-.8)/.8)),lerp(1240,822,io((u-.8)/.8)));h+=K(t,9,{mood:id==='d'?'podfuk':'kamen',x:250,y:1540,s:1.05,look:id==='d'?[0,0]:[.5,-1]})}
  if(id==='e'||id==='v'){const q=id==='e'?nast(u,.1,.3):1;h+=ntb(540,770,.6,0,'0 kariet',t)+K(t,9,{mood:id==='e'?'podfuk':'kamen',x:330,y:1330,s:1.4,look:[0,0]})+GG(lerp(1300,770,q),1290,1,6+wob(t,1.2,30),tel(0,0,.62,`<circle cy="-120" r="150" fill="${INK}"/><path d="M-44 -200V-40L88 -120Z" fill="#fff" stroke="#fff" stroke-width="18" stroke-linejoin="round"/>`+T(0,190,112,'Hrá','#141114','middle')+`<path d="${RR(-200,270,400,28,14)}" fill="${GR}"/><path d="${RR(-200,270,150+t*8,28,14)}" fill="${INK}"/>`))+hand(lerp(1200,592,q),1420,{k:'past',s:1.3})+noty(800,960,t,INK,3,.9)}
  return h},
 kod(id,t,u){let h='';const sms=(y,l,q,kto='SMS')=>bub(80,y,l,{kto,fs:120,q});
  if(id==='b')h+=sms(620,['Tvoj kód:','482 913'],nast(u,.2))+K(t,9,{mood:'ok',x:300,y:1420,s:1.35,look:[.3,-1]});
  if(id==='c'){const k=Math.min(2,Math.floor(u/.95)),w=u-k*.95,v=['48','4?','?'][k],n=Math.min(v.length,Math.floor(w/.16));h+=karta(540,900,980,560,T(0,-140,92,'Zadaj kód',INK,'middle')+kodp(0,60,w>.7?'??????'.slice(0,Math.floor((w-.7)/.04)):v.slice(0,n)))+pill(540,1290,(k+1)+'. pokus',{fs:74,q:back(w/.16,1.4)})+K(t,9,{mood:'kamen',x:250,y:1500,s:1.1,look:[.4,-1]})}
  if(id==='d')h+=sms(400,'Kód vypršal.',nast(u,.1))+sms(790,['Nový kód:','705 264'],nast(u,.9),'SMS')+K(t,9,{mood:u>.9?'sok':'kamen',x:820,y:1450,s:1.2,look:[-.4,-1]});
  if(id==='e'||id==='v'){const e=id==='e',n=e?Math.floor((u-.35)/.15):6,z=e?u>1.75:true;h+=karta(540,900,980,560,T(0,-140,92,'Zadaj kód',INK,'middle')+kodp(0,60,'482913'.slice(0,Math.max(0,n))),{r:e&&z?wob(t,1.2*Math.exp(-(u-1.75)*4),60):0})+(z?pill(540,1270,'To je ten starý.',{fs:84,q:e?nast(u,1.75):1}):'')+kam(t,250,1520,1.15,{look:e?[.4,-1]:[0,0]})}
  return h},
 jan(id,t,u){let h='';
  if(id==='b'){const c=18+Math.floor(cl((u-.3)/1.5)*5);h+=tel(540,1120,.98,T(0,-250,150,c+':00',INK,'middle')+bateria(0,0,1.25,.2)+T(0,270,170,'20 %',INK,'middle'))+K(t,9,{mood:'spi',x:880,y:1560,s:.95})}
  if(id==='c'||id==='d'||id==='v'){const c=id==='c',zh=c?u>1.35:true,lx=c?lerp(540,470,back((u-1.35)/.25)):470;
   const list=`<path d="${RR(-220,-430,440,120,40)}" fill="${INK}"/>`+T(0,-346,74,'LÍSTOK','#fff','middle')+Array.from({length:49},(_,i)=>rnd(i+3)>.45||[0,6,42].includes(i)?`<rect x="${-161+(i%7)*46}" y="${-250+Math.floor(i/7)*46}" width="47" height="47" fill="${INK}"/>`:'').join('')+T(0,196,64,'Platí',INK,'middle')+bateria(-100,330,.56,.2)+T(112,354,70,'20 %',INK,'middle');
   const y=c?1080:1270,s=c?1:.8;h+=tel(lx,y,s,zh?T(0,30,60,'',INK):list,{sc:zh?'#0B090B':'#fff',r:c&&zh?wob(t,3*Math.exp(-(u-1.35)*5),50):0});
   if(zh){const q=c?nast(u,1.4,.28):1,kx=lerp(500,840,q);h+=K(t,9,{mood:c?'podfuk':id==='d'?'podfuk':'kamen',x:kx,y:c?1330:1470,s:1.25,look:id==='d'?[-.3,-1]:[0,0]})+bateria(kx-10,(c?1090:1230)-lerp(0,26,q),.92,.2,-8,INK,'#fff')+hand(kx+60,(c?1160:1300),{k:'past',s:1.1,bg:INK})}
   if(id==='d')h+=bub(80,310,['Aj batéria','ide načierno?'],{kto:'Revízor',fs:122,q:nast(u,.2)})}
  return h}
};
function kresli(t,g,u){const id=g.id,b=DARK?0:Math.max(0,1-Math.abs(u-.06)/.09,1-Math.abs(u-.3)/.09);
 if(id==='a')return DARK?hookP(TL.meno,u,t,mouthAt(t))+VEC[NAME](0,u,t):hookZ(TL.meno,u,t,mouthAt(t))+VEC[NAME](b,u,t);
 if(id==='f')return zaver(t,u,TL.n,TL.nazov,TL.m||1);
 return SCN[NAME](id,t,u)}
