"""Spoločný stroj: časová os z replík, zvuková stopa a render frame(t) do mp4."""
import json, asyncio, os, pathlib, subprocess, tempfile, shutil, wave, sys, numpy as np
from scipy.signal import butter, sosfilt
from hlas import talk, SR
rng = np.random.default_rng(5)
def chrome(): return os.environ.get('CHROME') or next((c for c in ('/usr/bin/google-chrome', '/opt/pw-browsers/chromium') if os.path.exists(c)), None)  # None = prehliadač, ktorý si nájde Playwright
def tone(f, d, k=6, h=(1, .4, .15)): x = np.arange(int(d * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * (j + 1) * x) for j, a in enumerate(h)) * np.exp(-k * x) * np.minimum(1, x * 400)
def noise(d, lo, hi, k): x = np.arange(int(d * SR)) / SR; return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.normal(size=len(x))) * np.exp(-k * x)
def slide(f1, f2, d, k=3): x = np.arange(int(d * SR)) / SR; f = f1 * (f2 / f1) ** (x / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * x)
def add(*ys):
    z = np.zeros(max(map(len, ys)))
    for q in ys: z[:len(q)] += q
    return z
def timeline(S, style='kiks'):
    """Každá scéna: say = text, ktorý je na obrazovke; ostatné kľúče idú do obrazu. Text drží aspoň 0,5 s + 0,3 s na slovo."""
    t, segs, lines, snd = 0.0, [], [], []
    for i, s in enumerate(S):
        st = t; lead = s.get('lead', .1)
        if s.get('say'):
            y, vis, wt, d = talk(s['say'].replace('*', ''), s['mood'], s.get('style', style), 11 + i); ws = s['say'].split()
            lines.append(dict(seg=i, t0=st + lead, dur=d, vis=[] if s.get('ticho') else vis, wt=wt, words=[dict(t=w.lstrip('*').replace('_', '\u00a0'), hl=w[0] == '*') for w in ws])); snd.append((st + lead, y * (0 if s.get('ticho') else 1)))
            s['said'] = lead + d; s['w'] = [lead + a for a in wt]; t = st + max(lead + d + s.get('tail', .4), s.get('min', .5 + .3 * len(ws)))
        else: t = st + s['tail']
        segs.append({**{k: v for k, v in s.items()}, 'start': st, 'end': t})
    return dict(segs=segs, lines=lines, total=t), snd
def music(b, total, put, mute=(9e9, 9e9), bpm=104, g=1):
    b8 = 60 / bpm / 2; bass = [131, 0, 0, 0, 175, 0, 0, 0, 110, 0, 0, 0, 98, 0, 147, 0]; mel = [523, 0, 659, 0, 0, 587, 0, 0, 523, 0, 440, 0, 0, 392, 0, 0]
    for k in range(int(total / b8)):
        at = k * b8
        if mute[0] - .05 < at < mute[1]: continue
        if bass[k % 16]: put(b, at, tone(bass[k % 16], .45, 6, (1, .3)), .5 * g)
        if mel[k % 16]: put(b, at, tone(mel[k % 16], .3, 13, (1, .05, 0, .12)), .22 * g)
        if k % 2: put(b, at, noise(.03, 5000, 10000, 110), .06 * g)
def build(name, html, tl, snd, fx=(), mute=(9e9, 9e9), bpm=104, render=True, mus=1, song=None):
    total = tl['total']; N = int(total * SR) + SR // 2; V, X, M = np.zeros(N), np.zeros(N), np.zeros(N)
    def put(b, at, y, g=1.0): a = max(0, int(at * SR)); e = min(len(b), a + len(y)); b[a:e] += y[:e - a] * g
    for at, y in snd: put(V, at, y, .8)
    for at, y, g in fx: put(X, at, y, g)
    if mus: (mus if callable(mus) else music)(M, total, put, mute, bpm)
    duck = 1 - .5 * np.clip(np.convolve(np.abs(V), np.ones(4410) / 4410, 'same') / .1, 0, 1); y = np.tanh((V + X + M * .3 * duck) * 1.1)[:int(total * SR)] * .85
    af = 'loudnorm=I=-15:TP=-1.5:LRA=9'
    if song is not None:  # hotová skladba v stereu: pod hlasom stíšená, celok zosilnený rovnomerne, aby ticho ostalo tichom
        n = int(total * SR); env = np.convolve(np.abs(V[:n]), np.ones(3528) / 3528, 'same'); dk = 1 - .42 * np.clip(env / .06, 0, 1); vx = (V + X)[:n, None]; mm = song[:n] * dk[:, None]; y = vx + mm
        for nm, a in (('hlas', V[:n, None]), ('zvuky', X[:n, None]), ('hudba', mm)): np.save(f'{name}_{nm}.npy', a.astype('f4'))
        raw = (np.clip(y / 4, -1, 1) * 32767).astype('<i2').tobytes(); o = subprocess.run(['ffmpeg', '-hide_banner', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=raw, capture_output=True).stderr.decode(); I = float(o[o.rindex('I:') + 2:].split()[0]) + 12.04
        k = 10 ** ((-15 - I) / 20); y = y * k; af = 'alimiter=limit=0.82:attack=2:release=60:level=disabled'; y = np.clip(y / 2, -1, 1); af = 'volume=2,' + af; print(name, 'hlasitosť pred úpravou', round(I, 1), 'zisk', round(20 * np.log10(k), 1), 'dB')
    with wave.open(name + '.wav', 'wb') as w: w.setparams((1 if song is None else 2, 2, SR, 0, 'NONE', '')); w.writeframes((y * 32767).astype('<i2').tobytes())
    pathlib.Path(name + '.tl.js').write_text('const TL=' + json.dumps(tl, ensure_ascii=False)); print(name, round(total, 2), 's', [(s['id'], round(s['start'], 2)) for s in tl['segs']], flush=True)
    if not render: return
    from playwright.async_api import async_playwright
    F = int(total * 30); d = pathlib.Path(tempfile.mkdtemp(dir='.'))
    async def go():
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path=chrome(), args=['--allow-file-access-from-files'])
            async def w(k, n):
                pg = await b.new_page(viewport=dict(width=1080, height=1920)); pg.on('pageerror', lambda e: print('CHYBA', e)); await pg.goto('file://' + str(pathlib.Path(html.split('?')[0]).resolve()) + '?' + html.split('?')[1]); await pg.evaluate('document.fonts.ready'); await pg.evaluate('frame(0.5)'); await pg.wait_for_timeout(150)
                for f in range(k, F, n): await pg.evaluate(f'frame({f / 30})'); await pg.screenshot(path=str(d / f'{f:04d}.jpg'), type='jpeg', quality=90)
            await asyncio.gather(*[w(k, 4) for k in range(4)]); await b.close()
    asyncio.run(go())
    subprocess.run(f'ffmpeg -loglevel error -y -framerate 30 -i {d}/%04d.jpg -i {name}.wav -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af {af} -ar 44100 -c:a aac -b:a 160k -shortest -movflags +faststart {name}.mp4', shell=True, check=True); shutil.rmtree(d)
