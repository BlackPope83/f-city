import asyncio
from playwright.async_api import async_playwright
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')  # optional offline copy of three@0.160
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
async def run(p,w,h,tag):
    b=await p.chromium.launch(**CHROME,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    ctx=await b.new_context(viewport={'width':w,'height':h},is_mobile=w<900,has_touch=w<900)
    pg=await ctx.new_page()
    (await pg.route('**/three.module.js',lambda r:r.fulfill(path=THREE_LOCAL,content_type='application/javascript'))) if os.path.exists(THREE_LOCAL) else None
    await pg.route('https://fonts.**',lambda r:r.abort())
    await pg.goto(GAME+'#debug'); await pg.wait_for_timeout(4000)
    await pg.evaluate("document.getElementById('nick').value='Tester';window.__g.start()"); await pg.wait_for_timeout(1500)
    await pg.evaluate("(()=>{document.getElementById('help').style.display='none';__g.mensaStart();})()"); await pg.wait_for_timeout(1200)
    await pg.screenshot(path=os.path.join(ROOT,'shots',f'al_{tag}1.png'))
    await pg.evaluate("alertToggle(true)" if False else "document.getElementById('alert').classList.add('min')"); await pg.wait_for_timeout(700)
    await pg.screenshot(path=os.path.join(ROOT,'shots',f'al_{tag}2.png')); await b.close()
async def main():
    async with async_playwright() as p:
        await run(p,390,844,'port'); await run(p,844,390,'land'); await run(p,1280,720,'desk')
asyncio.run(main())
