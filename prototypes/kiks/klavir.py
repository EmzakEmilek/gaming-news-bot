"""Hudba „sused hrá na starom pianíne“: pôvodné tóny z make9 zahrané nahraným klavírom (MuseScore General, MIT, klavír voľné dielo),
s nepresnosťami ruky, dozvukom izby a Kiksovým pohmkávaním. Skladba sa píše na dej, nie do slučky. Keď hovorí Kiks, klavír mlčí."""
import struct,subprocess,wave,tempfile,os,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
import hlas
from hlas import SR,critter,crush
SF='/usr/share/sounds/sf3/default-GM.sf3'
N=dict(G2=43,Gis2=44,A2=45,Ais2=46,C3=48,D3=50,E3=52,G3=55,Gis3=56,A3=57,G4=67,Gis4=68,A4=69,Ais4=70,B4=71,C5=72,D5=74,G5=79,Ais5=82,C6=84)
hz=lambda n:440*2**((N[n]-69)/12)
def midi(noty,cesta,ppq=960):
    """noty: (čas s, dĺžka s, výška, sila). Dva kanály = dve struny, druhá o chlp rozladená ako na starom pianíne"""
    ev=[]
    for t,d,p,v in noty:
        for ch,g in ((0,1),(1,.62)): ev+=[(t,1,bytes([0x90|ch,p,max(1,min(127,int(v*g)))])),(t+d,0,bytes([0x80|ch,p,40]))]
    tr=b''; T=0; k=ppq*2                                   # 120 BPM: 1 s = 2 doby
    def vlq(n):
        o=[n&127]; n>>=7
        while n: o.append(n&127|128); n>>=7
        return bytes(o[::-1])
    b=8192+int(8192*.09/2)                                 # +9 centov
    for m in (b'\xc0\x00',b'\xc1\x00',bytes([0xe1,b&127,b>>7])): tr+=b'\x00'+m
    for t,_,m in sorted(ev,key=lambda e:(e[0],e[1])): q=int(t*k); tr+=vlq(max(0,q-T))+m; T=max(T,q)
    tr+=b'\x00\xff\x2f\x00'; open(cesta,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,ppq)+b'MTrk'+struct.pack('>I',len(tr))+tr)
def ruka(noty,seme=3):
    """ruka človeka: spodok príde o chlp skôr, vrch dýcha, silné tóny sú presnejšie než slabé"""
    r=np.random.default_rng(seme); o=[]
    for t,d,n,v in noty: p=N[n]; o.append((max(0,t+r.normal(0,.007)+(.012 if p>60 else -.004)+(80-v)*.00022),d*r.uniform(.9,1.08),p,v+r.normal(0,3.5)))
    return o
_iz=np.random.default_rng(7); _x=np.arange(int(.55*SR))/SR
IZBA=np.stack([sosfilt(butter(2,[180,3200],'band',fs=SR,output='sos'),_iz.normal(size=len(_x)))*np.exp(-_x*11)*(_x>.009) for _ in (0,1)],1); IZBA/=np.sqrt((IZBA**2).sum(0))
def zahraj(noty,total,seme=3):
    noty=ruka(noty,seme)
    with tempfile.TemporaryDirectory(dir='.') as d:
        midi(noty,d+'/a.mid'); subprocess.run(['fluidsynth','-ni','-R','0','-C','0','-g','0.9','-r',str(SR),'-F',d+'/a.wav',SF,d+'/a.mid'],check=True,capture_output=True)
        with wave.open(d+'/a.wav') as w: y=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32767
    n=int(total*SR)+SR; z=np.zeros((n,2)); z[:min(n,len(y))]=y[:n]
    # pianíno v byte: menej lesku, viac dreva, kúsok izby, slabé klopnutie klávesov
    telo=sosfilt(butter(1,2600,'low',fs=SR,output='sos'),z,axis=0)+.5*sosfilt(butter(1,[240,620],'band',fs=SR,output='sos'),z,axis=0)
    r=np.random.default_rng(9); mech=np.zeros(n)
    for t,_,p,v in noty:
        c=sosfilt(butter(2,[120,900],'band',fs=SR,output='sos'),r.normal(size=int(.05*SR)))*np.exp(-np.arange(int(.05*SR))/SR*70); a=int(max(0,t-.006)*SR); mech[a:a+len(c)]+=c*v/127*.03
    y=telo+mech[:,None]; y=y+.34*np.stack([fftconvolve(y[:,k],IZBA[:,k])[:n] for k in (0,1)],1); return y/np.abs(y).max()
def stlm(y,okna,f=.05):                                    # ruka položená na struny: v oknách ticho aj bez dozvuku
    g=np.ones(len(y)); m=int(f*SR)
    for a,b in okna: i,j=int(a*SR),int(b*SR); g[i:j]=0; k=max(0,i-m); g[k:i]=np.minimum(g[k:i],np.linspace(1,0,i-k)); 
    return y*g[:,None]
hlas.V['m']=(250,950,2150)                                 # zatvorené ústa
def hmka(tony,seme=1):
    """tony: (čas, dĺžka, nota). Ten istý hlas ako reč, len so zatvorenými ústami"""
    t0=tony[0][0]; ev=[(t-t0,d,'mm',hz(n)*2**(-25/1200)) for t,d,n in tony]; dur=ev[-1][0]+ev[-1][1]; y=.8*crush(critter(ev,dur,.56,seed=seme),3,7)+.2*critter(ev,dur,.56,robot=True,seed=seme)
    y=sosfilt(butter(2,1500,'low',fs=SR,output='sos'),y); return t0,y/np.abs(y).max()
def klop(v=1.,hlboko=0,s=0):
    """hánka na sklo mobilu; hlboko=1 klopanie zvnútra prístroja"""
    r=np.random.default_rng(40+s); x=np.arange(int(.14*SR))/SR; m=((128,34,1),(244,42,.8),(392,60,.35)) if hlboko else ((196,42,1),(318,55,.7),(655,85,.35),(1480,140,.16)); y=sum(a*np.sin(2*np.pi*f*(1+r.normal(0,.012))*x)*np.exp(-k*x) for f,k,a in m)
    c=r.normal(size=len(x))*np.exp(-x*(260 if not hlboko else 190)); y=y+sosfilt(butter(2,[900,5200] if not hlboko else [250,1400],'band',fs=SR,output='sos'),c)*.5; return y/np.abs(y).max()*v*np.minimum(1,x*3000)
Q=.17; RYT=[0,1,1.5,2,3]; SILA=[.95,.62,.7,.85,1.]        # ťuk, ťuťuk ťuk ťuk
KLOP=[round(.03+k*Q,3) for k in RYT]
