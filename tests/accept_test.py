"""Mensa e lavaggio dirigenti: al via del timer NON c'è la freccia; compare solo dopo "Accetta" (pulsante o Invio).
Controlla anche mobile verticale/orizzontale (pulsante Accetta visibile, personaggio non coperto).
Uso: python3 tests/accept_test.py  (screenshot in shots/acc_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
NAV = "(()=>{const n=__g.navTarget();return n?n[1]:null})()"
async def page(b, vp, mob):
    ctx = await b.new_context(viewport=vp, is_mobile=mob, has_touch=mob); pg = await ctx.new_page()
    if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
    await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
    await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
    await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();for (const id of ['help','sub','big']) document.getElementById(id).classList.remove('on');")
    await pg.wait_for_timeout(800); return ctx, pg
async def main():
    os.makedirs(os.path.join(ROOT, 'shots'), exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); errs = []
        ctx, pg = await page(b, {'width': 1100, 'height': 650}, False); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.evaluate("__g.mensaStart()"); await pg.wait_for_timeout(500)
        before = await pg.evaluate(NAV); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'acc_mensa.png'))
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(400)
        print('mensa: prima', before, '· dopo Invio', await pg.evaluate(NAV))
        await pg.evaluate("__g.MENSA.t=0"); await pg.wait_for_function("__g.MENSA.phase===0", timeout=20000); await pg.wait_for_timeout(300)
        await pg.evaluate("__g.execStart()"); await pg.wait_for_timeout(500)
        before = await pg.evaluate(NAV)
        await pg.click('#alert .aok'); await pg.wait_for_timeout(400)
        print('lavaggio: prima', before, '· dopo click', await pg.evaluate(NAV))
        await ctx.close()
        for name, vp in [('verticale', {'width': 390, 'height': 844}), ('orizzontale', {'width': 844, 'height': 390})]:
            ctx, pg = await page(b, vp, True); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.evaluate("__g.mensaStart()"); await pg.wait_for_timeout(600)
            r = await pg.evaluate("""(()=>{const g=__g,c=g.camera,v=new g.THREE.Vector3();const box=new g.THREE.Box3().setFromObject(g.player.mesh);const pts=[];for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z]){v.set(x,y,z).project(c);pts.push([(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight])}
              const P={x0:Math.min(...pts.map(p=>p[0])),x1:Math.max(...pts.map(p=>p[0])),y0:Math.min(...pts.map(p=>p[1])),y1:Math.max(...pts.map(p=>p[1]))};const R=document.getElementById('alert').getBoundingClientRect();
              const ov=Math.max(0,Math.min(R.right,P.x1)-Math.max(R.left,P.x0))*Math.max(0,Math.min(R.bottom,P.y1)-Math.max(R.top,P.y0));const k=document.querySelector('#alert .aok').getBoundingClientRect();
              return {pulsante:[k.left,k.top,k.width,k.height].map(Math.round),coperturaPersonaggio:Math.round(ov/((P.x1-P.x0)*(P.y1-P.y0))*100)+'%'}})()""")
            await pg.screenshot(path=os.path.join(ROOT, 'shots', 'acc_mob_' + name + '.png'))
            await pg.tap('#alert .aok'); await pg.wait_for_timeout(400)
            print(name, r, '· freccia dopo tap:', await pg.evaluate(NAV), '· popup ridotto:', await pg.evaluate("document.getElementById('alert').classList.contains('min')"))
            await ctx.close()
        print(errs); await b.close()
asyncio.run(main())
