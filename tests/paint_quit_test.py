"""Dipingi di rosso il Rosso: abbandono della missione. Q (o il pulsante "Abbandona" su mobile) due volte entro 3 secondi:
missione chiusa, zaino e pistolone tolti, vernice azzerata, cerchio di nuovo disponibile; un solo Q chiede conferma.
Uso: python3 tests/paint_quit_test.py  (screenshot in shots/paint_quit_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
SHOT = lambda n: os.path.join(ROOT, 'shots', 'paint_quit_' + n + '.png')
STATE = "(()=>{const g=__g,P=g.PAINT,m=g.getMission();return {missione:m?m.def.id:null,on:P.on,zaino:g.paintPack.visible,copertura:+P.cov.toFixed(3),cerchio:g.missions.find(d=>d.id==='paint').mk.visible,sub:document.getElementById('sub').textContent,big:document.getElementById('big').textContent}})()"
ENTER = "(()=>{const g=__g,d=g.missions.find(d=>d.id==='paint');g.player.pos.set(d.pos[0],0,d.pos[1]);})()"
async def run(b, mobile):
    ctx = await b.new_context(**({'viewport': {'width': 412, 'height': 860}, 'is_mobile': True, 'has_touch': True, 'device_scale_factor': 1} if mobile else {'viewport': {'width': 1100, 'height': 650}}))
    pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
    await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
    await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
    await pg.evaluate("(()=>{document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();})()")
    await pg.wait_for_timeout(800)
    await pg.evaluate(ENTER); await pg.wait_for_timeout(1500)
    await pg.evaluate("(()=>{const g=__g;const w=g.PAINT.walls[0];for(let u=.5;u<w.e.L;u+=1.5)g.paintAt(w,{x:u/w.e.L,y:.2});})()")
    tag = 'mobile' if mobile else 'pc'
    print(tag, 'avvio:', await pg.evaluate(STATE))
    async def q():
        if mobile:
            btn = pg.locator('#btns button[data-k="KeyQ"]:visible')
            print(tag, '  pulsante:', await btn.text_content())
            await btn.tap()
        else: await pg.keyboard.press('KeyQ')
        await pg.wait_for_timeout(400)
    await q(); print(tag, 'un solo Q:', await pg.evaluate(STATE))
    if mobile: await pg.screenshot(path=SHOT('conferma'))
    await pg.wait_for_timeout(3300)
    await q(); print(tag, 'dopo 3 s, di nuovo un Q:', (await pg.evaluate(STATE))['on'])
    await q(); st = await pg.evaluate(STATE); print(tag, 'confermato:', st)
    await pg.screenshot(path=SHOT(tag))
    # lontano e di nuovo nel cerchio: la missione riparte
    await pg.evaluate("__g.player.pos.x+=30"); await pg.wait_for_timeout(800)
    await pg.evaluate(ENTER); await pg.wait_for_timeout(1500)
    print(tag, 'riparte:', (await pg.evaluate(STATE))['missione'])
    print(errs); await ctx.close()
async def main():
    os.makedirs(os.path.join(ROOT, 'shots'), exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        await run(b, False); await run(b, True)
        await b.close()
asyncio.run(main())
