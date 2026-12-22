"""Pomer hlasu, zvukov a hudby v pásme telefónu (250 až 4000 Hz), keď Kiks hovorí."""
import sys,numpy as np
from scipy.signal import butter,sosfilt
S=butter(4,[250,4000],'band',fs=44100,output='sos'); db=lambda x:10*np.log10(np.mean(x**2)+1e-12)
for n in sys.argv[1:]:
    v,z,h=[sosfilt(S,(lambda a:a.mean(1) if a.ndim>1 else a)(np.load(f'{n}_{k}.npy').astype(float))) for k in('hlas','zvuky','hudba')]
    m=min(map(len,(v,z,h))); v,z,h=v[:m],z[:m],h[:m]; e=np.convolve(np.abs(v),np.ones(2205)/2205,'same')>.02
    # najhorší okamih: hlas proti zvukom v 100 ms oknách reči
    w=4410; q=[(db(v[i:i+w])-db(z[i:i+w]),i/44100) for i in range(0,m-w,w) if e[i:i+w].mean()>.8 and db(z[i:i+w])>-60]
    print(f"{n:9} hlas {db(v[e]):6.1f}  hudba pri reči {db(h[e]):6.1f}  bez reči {db(h[~e]):6.1f}  | najtesnejšie so zvukmi: {sorted(q)[0] if q else '-'}")
