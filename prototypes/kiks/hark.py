"""Kontrolný hárok: python3 hark.py vystup.jpg meno ... ; pre každý reel riadok snímok (začiatok, dve z každej scény, koniec)."""
import asyncio,sys,json,subprocess,pathlib
from playwright.async_api import async_playwright
out,N=sys.argv[1],sys.argv[2:]; pathlib.Path('hk').mkdir(exist_ok=True)
async def go():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
        async def one(n):
            s=json.loads(open(n+'.tl.js').read()[len('const TL='):])['segs']; ts=[.7]
            for g in s[1:-2]: d=g['end']-g['start']; ts+=[g['start']+d*f for f in ((.22,.5,.94) if len(s)<=6 else (.3,.94))]
            ts=(ts+[s[-2]['end']-.4,s[-1]['end']-.9])[:12]; ts+=[ts[-1]]*(12-len(ts))
            pg=await b.new_page(viewport=dict(width=1080,height=1920),device_scale_factor=.2); pg.on('pageerror',lambda e:print(n,'CHYBA',e)); await pg.goto('file://'+str(pathlib.Path('reely.html').resolve())+'?n='+n); await pg.evaluate('document.fonts.ready'); await pg.evaluate('frame(0.5)'); await pg.wait_for_timeout(150)
            for i,t in enumerate(ts): await pg.evaluate(f'frame({t})'); await pg.screenshot(path=f'hk/{n}_{i:02d}.png')
            await pg.close()
        await asyncio.gather(*[one(n) for n in N]); await b.close()
asyncio.run(go())
for n in N: subprocess.run(f'ffmpeg -loglevel error -y -i hk/{n}_%02d.png -vf tile=12x1:padding=6:color=gray -frames:v 1 hk/r_{n}.png',shell=True,check=True)
a=''.join(f'-i hk/r_{n}.png ' for n in N); subprocess.run(f'ffmpeg -loglevel error -y {a} '+(f'-filter_complex vstack=inputs={len(N)} ' if len(N)>1 else '')+f'-frames:v 1 -q:v 3 {out}',shell=True,check=True)
