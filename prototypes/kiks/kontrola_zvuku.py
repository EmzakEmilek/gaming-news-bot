import numpy as np,json,wave
from scipy.signal import butter,sosfilt
SR=44100; db=lambda c:round(20*np.log10(np.sqrt((np.asarray(c)**2).mean())+1e-6),1); bp=butter(2,[250,4000],'band',fs=SR,output='sos')
for n in 'zp':
    V,X,M=[np.load(f'{n}_{k}.npy') for k in ('hlas','zvuky','hudba')]; m=M.mean(1); v=V[:,0]; x=X[:,0]; t=json.loads(open(n+'.tl.js').read()[len('const TL='):]); w=wave.open(n+'.wav'); y=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32767; g={s['id']:s for s in t['segs']}; print('==',n,round(t['total'],2))
    e=np.convolve(np.abs(v),np.ones(882)/882,'same')>.02; k=0; fv,fm=sosfilt(bp,v),sosfilt(bp,m)
    while k<len(e):
        if e[k]:
            j=k; q=k
            while j<len(e) and j-q<int(.18*SR):
                if e[j]: q=j
                j+=1
            if q-k>SR*.08: print(f'  hlas {k/SR:5.2f}-{q/SR:5.2f}: hlas {db(fv[k:q])} hudba {db(fm[k:q])} dB, hlas nad hudbou {db(fv[k:q])-db(fm[k:q]):+.1f}')
            k=q+1
        else: k+=1
    a=np.abs(m)>1e-4; k=0; o=[]
    while k<len(a):
        if not a[k]:
            j=k
            while j<len(a) and not a[j]: j+=1
            if j-k>.15*SR: o.append((round(k/SR,2),round(j/SR,2)))
            k=j
        else: k+=1
    print('  ticho v hudbe',o); f=g['f']['start']; print('  hudba samotná (dB):',[ (round(s,1),db(m[int(s*SR):int((s+.5)*SR)])) for s in np.arange(0,t['total']-.5,1)])
    d=np.abs(np.diff(m)); i=np.argsort(-d)[:4]; print('  najväčšie skoky v hudbe',[(round(int(q)/SR,3),round(float(d[q]),2)) for q in i],'| vrchol skladby',round(float(np.abs(m).max()),2))
    for nm,s in (('zlý tón',f+3*60/108),('správny',f+4.5*60/108)):
        c=m[int((s+.01)*SR):int((s+.15)*SR)]; S=np.abs(np.fft.rfft(c*np.hanning(len(c)),1<<17)); q=np.fft.rfftfreq(1<<17,1/SR); r=(q>200)&(q<260); print('  ',nm,round(float(q[r][S[r].argmax()]),1),'Hz',db(c),'dB')
