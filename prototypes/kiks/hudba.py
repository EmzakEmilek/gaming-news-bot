"""Tri smery Kiksovej hudby. Každý má jednu melódiu v dvoch podobách: z = Záznam (pokojná), p = Priznanie (pokazená).
Spoločné pre všetky: na konci frázy príde vždy ten istý zlý tón (kiks), krátke ticho a potichu ten správny."""
import numpy as np
from scipy.signal import butter, sosfilt
from hlas import SR
R=np.random.default_rng(9); N=lambda m: 440*2**((m-69)/12)
X=lambda d: np.arange(int(d*SR))/SR
def bp(y,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),y)
def lp(y,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),y)
def hp(y,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),y)
def sum_(d,lo,hi,k): x=X(d); return bp(R.normal(size=len(x)),lo,hi)*np.exp(-k*x)
def put(b,at,y,g=1.):
    a=max(0,int(at*SR)); e=min(len(b),a+len(y))
    if e>a: b[a:e]+=y[:e-a]*g
# nástroje
def lamela(m,d=.9):                      # malá kovová lamela, suchá a tichá
    x=X(d); f=N(m); return (np.sin(2*np.pi*f*x)*np.exp(-5.5*x)+.28*np.sin(2*np.pi*f*2.756*x)*np.exp(-22*x)+.1*np.sin(2*np.pi*f*5.4*x)*np.exp(-45*x))*np.minimum(1,x*900)
def basa(m,d=.5,k=5): x=X(d); f=N(m); return (np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)*np.exp(-6*x)+.12*np.sin(6*np.pi*f*x)*np.exp(-12*x))*np.exp(-k*x)*np.minimum(1,x*300)
def epiano(m,d=1.2,k=2.6): x=X(d); f=N(m); return np.sin(2*np.pi*f*x+1.1*np.exp(-5*x)*np.sin(2*np.pi*f*x)+.35*np.exp(-16*x)*np.sin(2*np.pi*f*7*x))*np.exp(-k*x)*np.minimum(1,x*350)*np.minimum(1,(d-x)*30)
def flauta(m,d=.5): x=X(d); f=N(m)*(1+.0045*np.sin(2*np.pi*5.2*x)*np.minimum(1,x*4)); p=2*np.pi*np.cumsum(f)/SR; return (np.sin(p)+.22*np.sin(2*p)+.06*np.sin(3*p))*np.minimum(1,x*28)*np.minimum(1,(d-x)*16)
def zly(nastroj,m,d=.34):                # kiks: tón o poltón vedľa, na začiatku praskne
    y=nastroj(m,d); x=np.arange(len(y))/SR; pr=np.sign(np.sin(2*np.pi*N(m+19)*x))*np.exp(-38*x)*.22; return y+lp(pr,3600)
FR=lambda bpm: 60/bpm/2                  # osmina

# A: Takmer správne. Jedna lamela a basa, veľa ticha.
MA=[(0,76),(2,79),(4,81),(6,79),(8,76),(10,74)]                       # e g a g e d ... (c je správne)
def A(kind,total,bpm):
    e=FR(bpm); b=np.zeros(int(total*SR)+SR); L=16*e; k=0
    while k*L<total:
        o=k*L
        for i,m in MA: put(b,o+i*e,lamela(m),.5)
        put(b,o+12*e,zly(lamela,72.8,.5),.62); put(b,o+14.5*e,lamela(72,1.0),.34)
        if kind=='z':
            for i,m in ((0,48),(6,43),(8,45),(14.5,48)): put(b,o+i*e,basa(m,.6),.55)
        else:                           # Priznanie: rovnaká melódia, ale basa tlačí a chyba sa opakuje bez hanby
            for i,m in ((0,48),(1.5,48),(3,43),(4,48),(6,45),(8,45),(9.5,45),(11,43)): put(b,o+i*e,basa(m,.3,8),.6)
            for i in (12.5,13,13.5): put(b,o+i*e,zly(lamela,73,.16),.5)
            for i in (2,6,10): put(b,o+i*e,sum_(.05,900,4200,75),.34)
            put(b,o+14.5*e,basa(48,.5),.6)
        k+=1
    return b[:int(total*SR)]

# B: Zvuky z mobilu. Nijaká melódia, len ťuknutia, vibrovanie a pípnutie, ktoré príde neskoro.
def tuk(m,k=60): x=X(.09); return np.sin(2*np.pi*N(m)*x*(1+.5*np.exp(-90*x)))*np.exp(-k*x)+sum_(.09,1500,6500,150)*.35
def vib(d,f=158): x=X(d); return lp(np.sign(np.sin(2*np.pi*f*x))*(.65+.35*np.sin(2*np.pi*27*x)),620)*np.minimum(1,x*60)*np.minimum(1,(d-x)*60)
def pip(m,d=.09): x=X(d); return lp(np.sign(np.sin(2*np.pi*N(m)*x)),2600)*np.minimum(1,x*400)*np.minimum(1,(d-x)*120)
def B(kind,total,bpm):
    e=FR(bpm); b=np.zeros(int(total*SR)+SR); L=16*e; k=0
    while k*L<total:
        o=k*L
        if kind=='z':                   # počíta: ťuk, ťuk, ťuk, ťuk a jedno škrtnutie
            for i,m in ((0,69),(4,69),(8,69),(12,69)): put(b,o+i*e,tuk(m),.55); put(b,o+(i+2)*e,tuk(62,80),.4)
            for i in (3,7,11): put(b,o+i*e,tuk(81,110),.16)
            put(b,o,vib(.13,98),.4); put(b,o+8*e,vib(.13,87),.4); put(b,o+13*e,sum_(.13,1900,6000,14),.55); put(b,o+14.6*e,pip(85),.2)
        else:                           # vibruje, zasekne sa a pípne chybu
            for i,d,f in ((0,.2,98),(3,.1,98),(4,.2,117),(8,.2,98),(11,.1,98)): put(b,o+i*e,vib(d,f),.55)
            for i in (2,6,10): put(b,o+i*e,tuk(74,55),.55)
            for i in range(0,12): put(b,o+i*e+(e*.5 if i%4==3 else 0),tuk(86,130),.15)
            for q in range(5): put(b,o+(12+q*.5)*e,tuk(74,90),.5)
            put(b,o+14.6*e,pip(61,.11),.3); put(b,o+15.2*e,pip(60,.16),.3)
        k+=1
    return b[:int(total*SR)]

# C: Čakacia linka. Zdvorilá hudba z telefónu, bossa nova cez slúchadlo. Pri Priznaní je tá istá nahrávka pokazená.
CH=[(48,[64,67,71,74]),(45,[60,64,67,72]),(50,[60,65,69,72]),(43,[59,62,65,69])]
MC=[(0,76,2.6),(3,79,2.6),(6,81,1.7),(8,79,1.7),(10,76,1.5),(16,77,2.6),(19,81,2.6),(22,79,1.7),(24,77,1.7),(26,74,1.5)]
def linka(total,bpm):
    e=FR(bpm); b=np.zeros(int(total*SR)+2*SR); L=32*e; k=0
    while k*L<total:
        o=k*L
        for t,(r,ch) in enumerate(CH):
            q=o+t*8*e
            for i,m in ((0,r),(3,r+7),(4,r+7),(7,r)): put(b,q+i*e,basa(m,.42,5),.5)
            for i,d in ((0,1.6),(3,1.2),(6,1.4)) if t%2==0 else ((1,1.2),(4,1.6),(6,1.2)):
                if t%2 and i>=4: continue
                for m in ch: put(b,q+i*e,epiano(m,d*e+.12),.085)
            for i in range(8): put(b,q+i*e,sum_(.045,5000,9500,70),.09 if i%2 else .05)
            for i in ((0,3,6) if t%2==0 else (2,5)): put(b,q+i*e,tuk(84,120),.1)
        for i,m,d in MC: put(b,o+i*e,flauta(m,d*e),.24)
        
        for i,z,ok in ((12,72.7,72),(28,72.6,71)): put(b,o+i*e,zly(flauta,z,1.2*e),.34); put(b,o+(i+2.5)*e,flauta(ok,1.2*e),.17)
        k+=1
    return b[:int(total*SR)]
def telefon(y): y=hp(lp(y,3500,4),260,2); return np.tanh(y*2.1)/1.6
def C(kind,total,bpm):
    y=linka(total+4,bpm); e=FR(bpm); n=int(e*SR/2)
    if kind=='p':
        out=[]; c=0; plan={0:5,14:4,27:6,41:4,54:5,68:4,83:5}; i=0          # šestnástina, na ktorej sa nahrávka zasekne
        while sum(map(len,out))<(total+1)*SR:
            s=y[c:c+n]; out.append(s); c+=n
            if i in plan:
                w=s[:n//2]*np.minimum(1,np.linspace(0,30,n//2))*np.minimum(1,np.linspace(30,0,n//2)); out+= [w]*plan[i]
            i+=1
        y=np.concatenate(out); x=np.arange(len(y))/SR                     # pokazený prehrávač: výška pláva a občas spadne
        sp=1+.012*np.sin(2*np.pi*.9*x); 
        for a in (3.1,7.4,11.6): sp-=.42*np.exp(-((x-a)/.16)**2)
        y=np.interp(np.cumsum(sp),np.arange(len(y)),y)
        y=np.round(telefon(y)*22)/22; y=lp(y,3900)
    else: y=telefon(y)
    return y[:int(total*SR)]

def podpis(s):                           # koniec reelu: zlý tón, ticho, správny tón
    b=np.zeros(int(1.1*SR)); 
    if s=='A': put(b,0,zly(lamela,73,.4),.8); put(b,.34,lamela(72,.75),.62); put(b,.34,basa(48,.6),.5)
    if s=='B': put(b,0,pip(61,.09),.5); put(b,.3,tuk(69),.9); put(b,.3,vib(.16,98),.5)
    if s=='C': put(b,0,telefon(zly(flauta,73,.24)*.5),.8); put(b,.34,telefon(sum(epiano(m,.75) for m in (60,64,67,71))*.2+np.pad(basa(48,.6),(0,int(.75*SR)-int(.6*SR)))*.4),.9)
    return b
SMER=dict(A=A,B=B,C=C)
def rms(y): return np.sqrt(np.mean(y**2)+1e-12)
def podklad(s,kind,bpm):
    """vráti funkciu pre build(): hudba sa v tichých oknách pozastaví a potom pokračuje tam, kde prestala"""
    def f(M,total,put_,okna):
        y=SMER[s](kind,total,bpm); y=y*(.2/rms(y)); src=0; t=0.; kon=sorted(okna)+[(total,total)]; r=int(.012*SR)
        for a,z in kon:
            n=max(0,int((a-t)*SR))
            if n>2*r: c=y[src:src+n].copy(); c[:r if t else 1]*=np.linspace(0,1,r if t else 1); c[-r:]*=np.linspace(1,0,r); put_(M,t,c); src+=n
            t=z
    return f
if __name__=='__main__':
    import wave,sys
    for s in 'ABC':
        for k,bpm in (('z',92),('p',108)):
            y=SMER[s](k,16,bpm); y=y/np.abs(y).max()*.8; w=wave.open(f'hud_{s}_{k}.wav','wb'); w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes()); w.close(); print(s,k,round(len(y)/SR,1),'rms',round(float(rms(y)),3))
