import asyncio
from playwright.async_api import async_playwright
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')  # optional offline copy of three@0.160
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
async def run(p,w,h,tag):
    b=await p.chromium.launch(**CHROME,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    ctx=await b.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True)
    pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    (await pg.route('**/three.module.js',lambda r:r.fulfill(path=THREE_LOCAL,content_type='application/javascript'))) if os.path.exists(THREE_LOCAL) else None
    await pg.route('https://fonts.**',lambda r:r.abort())
    await pg.goto(GAME+'#debug'); await pg.wait_for_timeout(4000)
    await pg.evaluate("document.getElementById('nick').value='Tester';window.__g.start()"); await pg.wait_for_timeout(1500)
    await pg.evaluate("""(()=>{const g=__g;document.getElementById('help').style.display='none';g.mensaStart();const d=g.MENSA.door,n=g.MENSA.e.n;g.NPCS.forEach((m,i)=>{m.pos.set(d[0]+n[0]*(2+i%4),0,d[1]+n[1]*(2+i%4)+(i/4|0)-1.5)});g.player.pos.set(d[0]+n[0]*8,0,d[1]+n[1]*8);g.setYaw(Math.atan2(-n[0],-n[1]));})()"""); await pg.wait_for_timeout(2500)
    await pg.screenshot(path=os.path.join(ROOT,'shots',f'mm_{tag}.png')); print(tag,errs[:3]); await b.close()
async def main():
    async with async_playwright() as p:
        await run(p,844,390,'land'); await run(p,390,844,'port')
asyncio.run(main())
