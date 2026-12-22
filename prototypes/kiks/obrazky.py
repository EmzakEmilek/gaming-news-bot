"""Štyri statické posty: python3 obrazky.py -> posty/*.png"""
import asyncio,pathlib
from playwright.async_api import async_playwright
async def go():
    pathlib.Path('posty').mkdir(exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
        for n,o in (('wifi','05-martin-wifi'),('z','08-sused-na-ceste'),('p','17-lucia-stahovanie'),('podm','20-susedka-podmienky')):
            pg=await b.new_page(viewport=dict(width=1080,height=1350)); pg.on('pageerror',lambda e:print(n,e)); await pg.goto('file://'+str(pathlib.Path('posts6.html').resolve())+'?n='+n); await pg.wait_for_timeout(500); await pg.screenshot(path=f'posty/{o}.png'); await pg.close()
        await b.close()
asyncio.run(go())
