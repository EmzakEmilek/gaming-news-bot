"""Poskladá časovú os, zvuk (hlas + hudba + ruchy, všetko syntéza) a vyrenderuje video."""
import json, sys, asyncio, pathlib, subprocess, numpy as np
from voice import say, save, SR
from scipy.signal import butter, sosfilt
BG = {'v': '#7A4DFF', 'k': '#FF6B57', 'y': '#FFD93D', 'c': '#3DE0FF', 'p': '#FF8AC4', 'l': '#B9F227'}
S = [  # id, farba, nálada, hlas (hatlanina), text na obrazovke (* = zvýraznené slovo), voľné GB
    dict(id='crate', bg='y', mood='obsessed', say='Novi fajnal fentezi cce dvesto pedesiat gigov', txt='Nový Final Fantasy chce *250_GB.', free=12, tail=.55, sub='Final Fantasy VII Revelation, PC verzia', subY=398),
    dict(id='poor', bg='k', mood='nervous', say='Ja mam dvanast.', txt='Ja mám *12.', free=12, tail=.5),
    dict(id='photo', bg='c', mood='happy', say='Zmazal som fotki z dovolenki', txt='Zmazal som fotky z dovolenky.', free=12, freeTo=40, freeAt=1.35, tail=.45),
    dict(id='blue', bg='v', mood='smug', say='Zmazal som vindous', txt='Zmazal som Windows.', free=40, freeTo=96, freeAt=.6, tail=.75),
    dict(id='missing', bg='p', mood='nervous', say='Chiba uz len sto pedesiat stiri', txt='Chýba už len *154_GB...', free=96, tail=1.25),
    dict(id='del', bg='p', mood='nervous', say='', txt='', free=96, freeTo=250, freeAt=1.35, tail=1.75),
    dict(id='end', bg='l', mood='happy', say='Kiks!', txt='*Kiks.', free=250, tail=.95, lead=.95, popAt=.85),
]
t, segs, lines, voice = 0.0, [], [], []
for i, s in enumerate(S):
    st = t; lead = s.get('lead', .12 if i else .02)
    if s['say']:
        y, vis, wt, dur = say(s['say'], pitch=300 if s['mood'] != 'nervous' else 335, speed=1.12, seed=11 + i)
        disp = [w for w in s['txt'].split()]; n = len(disp); wts = [wt[min(len(wt) - 1, round(k * (len(wt) - 1) / max(1, n - 1)))] for k in range(n)]
        lines.append(dict(seg=i, t0=round(st + lead, 3), dur=round(dur, 3), vis=[[round(a, 3), round(float(b), 2)] for a, b in vis], words=[dict(t=w.lstrip('*').replace('_', '\u00a0'), hl=w.startswith('*')) for w in disp], wt=[round(float(a), 3) for a in wts])); voice.append((st + lead, y)); t = st + lead + dur + s['tail']
        if s['id'] == 'crate': s['dropAt'] = round(lead + wts[-1], 3)
        if s['id'] == 'missing': s['tagAt'] = round(lead + dur + .3, 3)
    else: t = st + s['tail']
    segs.append({**{k: v for k, v in s.items() if k not in ('say', 'txt', 'bg')}, 'bg': BG[s['bg']], 'start': round(st, 3), 'end': round(t, 3)})
total = t; pathlib.Path('timeline.js').write_text('const TL=' + json.dumps(dict(segs=segs, lines=lines, total=total), ensure_ascii=False))
# ── zvuk
N = int(total * SR) + SR // 4; mixv = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N); rng = np.random.default_rng(5)
def put(b, at, y, g=1.0):
    a = int(at * SR); e = min(len(b), a + len(y)); b[a:e] += y[:e - a] * g
for at, y in voice: put(mixv, at, y, .95)
def tone(f, d, k=6, h=(1, .4, .15)): x = np.arange(int(d * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * (j + 1) * x) for j, a in enumerate(h)) * np.exp(-k * x) * np.minimum(1, x * 400)
def noise(d, lo, hi, k): x = np.arange(int(d * SR)) / SR; return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.normal(size=len(x))) * np.exp(-k * x)
def slide(f1, f2, d, k=3): x = np.arange(int(d * SR)) / SR; f = f1 * (f2 / f1) ** (x / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * x)
G = {s['id']: s for s in segs}
def add(*ys): z = np.zeros(max(map(len, ys)));  [z.__setitem__(slice(0, len(q)), z[:len(q)] + q) for q in ys]; return z
thud = add(tone(62, .5, 9) * 1.3, slide(170, 45, .3, 9), noise(.25, 200, 2500, 16) * .7)
put(fx, G['crate']['start'] + G['crate']['dropAt'] - .02, thud, .8)
put(fx, G['photo']['start'] + .35, slide(500, 1500, .35, 4), .16); put(fx, G['photo']['start'] + 1.33, add(noise(.18, 400, 5000, 18), tone(140, .2, 16)), .5)
put(fx, G['blue']['start'], sum(tone(f, .7, 4) for f in (220, 233, 311)), .22)
put(fx, G['missing']['start'] + G['missing']['tagAt'], add(tone(880, .25, 12), slide(700, 1300, .12, 5)), .25)
put(fx, G['del']['start'] + .97, add(noise(.03, 1500, 9000, 90), tone(1900, .04, 70)), .8)
x = np.arange(int(.62 * SR)) / SR; g = np.sign(np.sin(2 * np.pi * np.cumsum(900 * np.exp(-3.2 * x) * (1 + .6 * np.sign(np.sin(2 * np.pi * 27 * x)))) / SR)) * np.exp(-2.6 * x); put(fx, G['del']['start'] + 1.04, sosfilt(butter(2, 5000, 'low', fs=SR, output='sos'), g), .22)
for j, f in enumerate((523, 659, 784, 1047)): put(fx, G['end']['start'] + .12 + j * .085, tone(f, .5, 7), .2)
bpm = 118; b8 = 60 / bpm / 2; bass = [131, 0, 0, 131, 0, 156, 0, 175, 131, 0, 0, 131, 0, 117, 0, 98]; mel = [0, 523, 0, 622, 0, 0, 587, 0, 0, 523, 0, 466, 0, 0, 392, 0]
stop = (G['del']['start'], G['end']['start'])
for k in range(int(total / b8)):
    at = k * b8
    if stop[0] - .05 < at < stop[1]: continue
    if bass[k % 16]: put(mus, at, tone(bass[k % 16], .3, 8, (1, .5, .3)), .5)
    if mel[k % 16]: put(mus, at, tone(mel[k % 16], .22, 15, (1, .1, .3)), .2)
    if k % 2: put(mus, at, noise(.04, 6000, 12000, 80), .12)
    if k % 4 == 2: put(mus, at, noise(.09, 900, 5000, 30), .2)
env = np.convolve(np.abs(mixv), np.ones(4410) / 4410, 'same'); duck = 1 - .55 * np.clip(env / .12, 0, 1)
y = mixv + fx + mus * .34 * duck; y = np.tanh(y * 1.15) * .85; save('reel.wav', y[:int(total * SR)])
print('dĺžka', round(total, 2), 's', [(s['id'], s['start']) for s in segs])
# ── obraz
if 'norender' not in sys.argv:
    from playwright.async_api import async_playwright
    FPS = 30; F = int(total * FPS); d = pathlib.Path('frames'); d.mkdir(exist_ok=True); [f.unlink() for f in d.glob('*')]
    async def go():
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
            async def w(k, n):
                pg = await b.new_page(viewport=dict(width=1080, height=1920)); await pg.goto('file://' + str(pathlib.Path('reel.html').resolve())); await pg.evaluate('document.fonts.ready'); await pg.evaluate('frame(0.5)'); await pg.wait_for_timeout(200)
                for f in range(k, F, n): await pg.evaluate(f'frame({f / FPS})'); await pg.screenshot(path=f'frames/{f:04d}.jpg', type='jpeg', quality=90)
            await asyncio.gather(*[w(k, 4) for k in range(4)]); await b.close()
    asyncio.run(go())
    subprocess.run('ffmpeg -loglevel error -y -framerate 30 -i frames/%04d.jpg -i reel.wav -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 44100 -c:a aac -b:a 160k -shortest -movflags +faststart reel.mp4', shell=True, check=True)
