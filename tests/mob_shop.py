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
    await pg.evaluate("document.getElementById('nick').value='Tester';window.__g.start()"); await pg.wait_for_timeout(1200)
    await pg.evaluate("(()=>{const g=__g,S=g.SHOP;g.state.money=500;g.player.pos.set(S.x,0,S.z);document.getElementById('help').style.display='none'})()"); await pg.wait_for_timeout(800)
    # tap the contextual main button (E)
    btns=await pg.evaluate("[...document.querySelectorAll('#mob button, .mbtn, button')].filter(b=>b.offsetParent&&/Store|negozio|Entra|vestiario/i.test(b.textContent)).map(b=>b.textContent)")
    print(tag,'buttons',btns)
    el=await pg.query_selector("xpath=//button[contains(., 'Store') or contains(., 'vestiario')]")
    if el:
        bb=await el.bounding_box(); await pg.touchscreen.tap(bb['x']+bb['width']/2,bb['y']+bb['height']/2)
    else:
        await pg.evaluate("__g.shopToggle(true)")
    await pg.wait_for_timeout(800); await pg.screenshot(path=os.path.join(ROOT,'shots',f'm_{tag}1.png'))
    el=await pg.query_selector('#shop .sh-b.buy'); bb=await el.bounding_box(); await pg.touchscreen.tap(bb['x']+bb['width']/2,bb['y']+bb['height']/2); await pg.wait_for_timeout(700)
    print(tag,'after buy',await pg.evaluate("__g.state.money+' '+JSON.stringify(__g.WARD.wear)"))
    await pg.screenshot(path=os.path.join(ROOT,'shots',f'm_{tag}2.png'))
    el=await pg.query_selector('#shopClose'); bb=await el.bounding_box(); await pg.touchscreen.tap(bb['x']+bb['width']/2,bb['y']+bb['height']/2); await pg.wait_for_timeout(400)
    print(tag,'closed',await pg.evaluate("document.getElementById('shop').style.display"),errs[:3]); await b.close()
async def main():
    async with async_playwright() as p:
        await run(p,844,390,'land'); await run(p,390,844,'port')
asyncio.run(main())
