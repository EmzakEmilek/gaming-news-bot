"""Kiksova skladba zo Suna („Silence Then Drop“, 108 BPM, b mol) rozdelená na časti. Zvuk nie je v repe, cesta je v SKLADBA.
Hudba sa v reeli prehráva v úsekoch medzi tichami. Každý úsek má vlastnú mriežku, takže po tichu netreba čakať na dobu."""
import os,wave,subprocess,numpy as np
SR=44100; SKLADBA=os.environ.get('SKLADBA','suno/skladba.m4a'); BPM=108; D=60/BPM; T=4*D
ZAC=.060; D0=.643                      # prvý zvuk v súbore a prvá ťažká doba
takt=lambda n:D0+n*T
HACIK=ZAC; NAPATIE=takt(7); VRCHOL=takt(8); TON=D0+D/2   # háčik od začiatku, prestávka bez basy, návrat háčika, suchý akord b mol
def nacitaj():
    b=subprocess.run(['ffmpeg','-loglevel','error','-i',SKLADBA,'-ac','2','-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout; return np.frombuffer(b,'<i2').reshape(-1,2)/32767
Y=nacitaj()
def okraj(c,a=.003,z=.012): c=c.copy(); n,m=int(a*SR),int(z*SR); c[:n]*=np.linspace(0,1,n)[:,None]; c[-m:]*=np.linspace(1,0,m)[:,None]; return c
def kus(od,dl): return Y[int(round(od*SR)):int(round((od+dl)*SR))].copy()
def citaj(pos): i=np.arange(len(Y)); lo=int(max(0,pos.min()-9)); hi=int(min(len(Y),pos.max()+9)); return np.stack([np.interp(pos,i[lo:hi],Y[lo:hi,k]) for k in (0,1)],1)
def pokaz(od,dl,zaseky=(),vlna=.0045):
    """pokazená podoba: plávajúca výška (páska) a zaseknutia. zaseky = (čas v úseku, dĺžka zrnka, počet)"""
    t=np.arange(int(round(dl*SR)))/SR; src=od+t+vlna*np.sin(2*np.pi*.85*t); 
    for a,g,n in zaseky: m=(t>=a)&(t<a+g*n); src[m]=od+a+(t[m]-a)%g
    c=citaj(src*SR)
    for a,g,n in zaseky:               # krátke stlmenie na hrane každého zrnka, nech nelupne
        for j in range(n+1): i=int((a+j*g)*SR); w=int(.002*SR); s=slice(max(0,i-w),min(len(c),i+w)); c[s]*=np.abs(np.linspace(-1,1,s.stop-s.start))[:,None]
    return c
def dojazd(od,dl=.34):                 # páska sa zastaví: rýchlosť z 1 na 0
    x=np.arange(int(dl*SR))/SR; c=citaj((od+x-x**2/(2*dl))*SR)*np.linspace(1,.0,len(x))[:,None]**.5; n=int(.005*SR); c[:n]*=np.linspace(0,1,n)[:,None]; return c
def ton(poltony=0,dl=.17): r=2**(poltony/12); x=np.arange(int(dl*SR)); return okraj(citaj(TON*SR+x*r),.002,.05)
def stopa(kind,total,G):
    """G: časy v reeli – stop1, start2, stop2 (len Záznam), vrchol"""
    M=np.zeros((int(total*SR)+SR,2))
    def daj(at,c,g=1.): i=int(round(at*SR)); M[i:i+len(c)]+=c*g
    if kind=='z':
        daj(0,okraj(kus(HACIK,G['stop1']))); daj(G['start2'],okraj(kus(NAPATIE,G['stop2']-G['start2']))); daj(G['vrchol'],okraj(kus(VRCHOL,3*D)))
    else:
        s=G['stop1']; d0=D0-ZAC; daj(0,okraj(pokaz(HACIK,s,[(d0+D*1.5,D/4,2),(d0+D*3.5,D/6,3),(d0+D*6.5,D/8,4)]),.003,.002)); daj(s,dojazd(HACIK+s))
        daj(G['vrchol'],okraj(pokaz(VRCHOL,3*D,[(0,D/3,3),(D*2.5,D/8,4)])))
    v=G['vrchol']; daj(v+3*D,ton(1),2.6); daj(v+4.5*D,ton(0),1.7); return M[:int(total*SR)]
