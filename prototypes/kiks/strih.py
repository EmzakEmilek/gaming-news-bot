"""Strihač hudby. Skladba sa raz rozreže na päť častí a potom sa pri každom reeli poskladá podľa dĺžky scén.
uvod: prvý takt, chytľavý motív | dej: slučka, opakuje sa podľa potreby | napatie: takt pred pointou
(pointa: ticho) | vrchol: motív naplno na „Zapisujem si.“ | koniec: posledný úder"""
import numpy as np
from scipy.signal import butter,sosfilt
SR=44100
def tempo(y,lo=80,hi=150):
    """tempo z nábehov celého zvuku, začiatok dôb z nábehov basy (do 160 Hz)"""
    h=441; w=2048; n=(len(y)-w)//h; F=np.abs(np.fft.rfft(np.stack([y[i*h:i*h+w]*np.hanning(w) for i in range(n)]),axis=1))
    def nab(G): o=np.maximum(0,np.diff(np.log1p(20*G),axis=0)).sum(1); return np.maximum(o-np.convolve(o,np.ones(60)/60,'same'),0)
    def sito(o,T,ph): k=np.arange(int((len(o)-T)//T)); return np.array([o[np.minimum(len(o)-1,np.round(p+k*T).astype(int))].mean() for p in ph])
    o=nab(F); best=(-1,0)
    for b in np.arange(lo,hi,.1): v=sito(o,6000/b,np.arange(0,6000/b)).max(); best=max(best,(v,b))
    T=6000/best[1]; ph=np.arange(0,T,.5); p=ph[int(np.argmax(sito(nab(F[:,:8]),T,ph)))]/100+.012
    # doladenie: priemerná obálka basy okolo doby, začiatok je tam, kde prvýkrát prekročí pätinu maxima
    e=np.abs(sosfilt(butter(2,200,'low',fs=SR,output='sos'),y)); u=int(.09*SR); d=60/best[1]; ks=[int((p+k*d)*SR) for k in range(1,int((len(y)/SR-p)/d)-1)]; m=np.mean([e[a-u:a+u] for a in ks if a>u],axis=0); m=np.convolve(m,np.ones(88)/88,'same'); g=m-m[:u//3].min(); x=int(np.argmax(g>.2*g.max()))
    return round(float(best[1]),1),float((p+(x-u)/SR)%d)
def cast(y,a,z,f=.004):
    c=y[int(a*SR):int(z*SR)].copy(); n=int(f*SR); c[:n]*=np.linspace(0,1,n); c[-n:]*=np.linspace(1,0,n); return c
def rozrez(y,bpm,zac,takty):
    """takty: názov -> (od taktu, do taktu), rez vždy na prvej dobe"""
    T=240/bpm; return {k:cast(y,zac+a*T,zac+b*T) for k,(a,b) in takty.items()}
def plan(pointa,zapis,bpm,D=4):
    """vstup v dobách: kedy dopadne pointa a kedy zaznie „Zapisujem si.“ Výstup: (čas v s, časť, dĺžka v s)"""
    d=60/bpm; nap=max(D,pointa-D) if pointa>=2*D else max(D,pointa-2); out=[(0,'uvod',D)]; t=D
    while t<nap: L=min(2*D,nap-t); out.append((t,'dej',L)); t+=L
    out+=[(nap,'napatie',pointa-nap),(zapis,'vrchol',D),(zapis+D,'koniec',2)]
    return [(a*d,k,L*d) for a,k,L in out if L>0],(zapis+D+2)*d
def na_doby(t,bpm): return max(1,round(t*bpm/60))         # čas scény v celých dobách
def poskladaj(C,P,total):
    b=np.zeros(int(total*SR)+SR); n=int(.006*SR)
    for at,k,L in P:
        c=C[k]; m=int(L*SR); c=np.tile(c,m//len(c)+1)[:m] if k=='dej' else (c[-m:] if k=='napatie' else c[:m]); c=c.copy(); c[-n:]*=np.linspace(1,0,n); c[:n]*=np.linspace(0,1,n); a=int(at*SR); b[a:a+len(c)]+=c
    return b[:int(total*SR)]
if __name__=='__main__':
    # skúška na umelej skladbe so známym tempom a predbehnutým začiatkom
    from hudba import tuk,basa,lamela,sum_
    from hlas import SR as S0
    from scipy.signal import resample_poly
    R=np.random.default_rng(3); ok=0
    for bpm,off in ((108,.37),(112,.05),(104.3,.81)):
        T=240/bpm; y=np.zeros(int((12*T+2)*S0))
        for t in range(12):
            for i in range(8):
                at=int((off+t*T+i*T/8)*S0); c=(basa(40 if t<8 else 45,.3,9)*.8 if i%4==0 else sum_(.05,2500,9000,70)*.3); y[at:at+len(c)]+=c
        y=resample_poly(y,SR,S0) if S0!=SR else y; y+=R.normal(size=len(y))*.002; b,z=tempo(y); d=60/b; f=min((z-off)%d,d-(z-off)%d); print('tempo',bpm,'->',b,'| posun mriežky',round(f*1000),'ms'); ok+=abs(b-bpm)<.25 and f<.025
        C=rozrez(y,b,z,dict(uvod=(0,1),dej=(1,3),napatie=(3,4),vrchol=(8,9),koniec=(9,10)))
    d=60/b
    for name,poi,zap in (('mail',10.07,12.83),('tlačiareň',4.65,9.23),('krátky',3.4,5.6)):
        p,z=na_doby(poi,b),na_doby(zap,b); P,tot=plan(p,z,b); o=poskladaj(C,P,tot); gap=o[int((p*d+.01)*SR):int((z*d-.01)*SR)]; cele=all(abs(a/d-round(a/d))<1e-6 and abs(L/d-round(L/d))<1e-6 for a,_,L in P); st=max(np.abs(o[int(a*SR)-3:int(a*SR)+3]).max() for a,_,_ in P[1:]); ticho=float(np.abs(gap).max())==0
        print(name,'posun pointy',round(p*d-poi,2),'s, zápisu',round(z*d-zap,2),'s, dĺžka',round(tot,1),[(round(a/d),k,round(L/d)) for a,k,L in P],'na doby:',cele,'ticho:',ticho,'lupnutie v spoji:',round(float(st),3)); ok+=cele and ticho and st<.02
    print('V PORIADKU' if ok==6 else 'CHYBA',ok,'/ 6')
