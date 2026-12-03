import asyncio
from playwright.async_api import async_playwright
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')  # optional offline copy of three@0.160
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        ctx=await b.new_context(viewport={'width':844,'height':390},is_mobile=True,has_touch=True)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        (await pg.route('**/three.module.js',lambda r:r.fulfill(path=THREE_LOCAL,content_type='application/javascript'))) if os.path.exists(THREE_LOCAL) else None
        await pg.route('https://fonts.**',lambda r:r.abort())
        await pg.goto(GAME+'#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("window.__g.start(); window.__g.openLab(); window.__g.labAct('go')"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path='lm1.png')
        btn=await pg.query_selector('#lTools button[data-tool="drill"]'); bb=await btn.bounding_box()
        await pg.touchscreen.tap(bb['x']+bb['width']/2, bb['y']+bb['height']/2); await pg.wait_for_timeout(600)
        async def holeXY(i):
            return await pg.evaluate(f"(()=>{{const L=window.__g.LAB;const h=L.holes[{i}];const v=new window.__g.THREE.Vector3(h.x,h.y,0).project(L.cam);return [(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]}})()")
        for i in range(2):
            x,y=await holeXY(i); await pg.touchscreen.tap(x+12,y-10); await pg.wait_for_timeout(2500)
        print('drilled',await pg.evaluate("window.__g.LAB.holes.map(h=>h.drilled)"), await pg.evaluate("document.getElementById('lWall').textContent"))
        await pg.screenshot(path='lm2.png')
        btn=await pg.query_selector('#lTools button[data-tool="sx"]'); bb=await btn.bounding_box(); await pg.touchscreen.tap(bb['x']+bb['width']/2, bb['y']+bb['height']/2); await pg.wait_for_timeout(300)
        for i in range(2):
            x,y=await holeXY(i); await pg.touchscreen.tap(x-10,y+8); await pg.wait_for_timeout(500)
        print('plugs',await pg.evaluate("window.__g.LAB.holes.map(h=>h.plug)"))
        btn=await pg.query_selector('#lTools button[data-act="fix"]'); bb=await btn.bounding_box(); await pg.touchscreen.tap(bb['x']+bb['width']/2, bb['y']+bb['height']/2); await pg.wait_for_timeout(3500)
        print('phase',await pg.evaluate("window.__g.LAB.phase"), (await pg.evaluate("document.getElementById('lCard').innerText"))[:40])
        await pg.screenshot(path='lm3.png'); print(errs[:3]); await b.close()
asyncio.run(main())
