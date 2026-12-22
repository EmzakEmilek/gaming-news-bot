import sys, asyncio, pathlib
from playwright.async_api import async_playwright
async def main(jobs):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        async def one(src, out, w, h):
            pg = await b.new_page(viewport={"width": w, "height": h}); pg.on("console", lambda m: print("LOG", m.text)); pg.on("pageerror", lambda e: print("ERR", e))
            await pg.goto("file://" + str(pathlib.Path(src.split('?')[0]).resolve()) + ('?' + src.split('?')[1] if '?' in src else '')); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(150)
            await pg.screenshot(path=out, clip={"x": 0, "y": 0, "width": w, "height": h}); await pg.close()
        await asyncio.gather(*[one(*j) for j in jobs]); await b.close()
a = sys.argv[1:]; asyncio.run(main([(a[i], a[i+1], int(a[i+2]), int(a[i+3])) for i in range(0, len(a), 4)]))
