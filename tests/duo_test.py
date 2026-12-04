"""Cattura di un'auto: chi la prestava viene sommerso da una doccia di scatoline DuoPower, esulta e ringrazia.
Uso: python3 tests/duo_test.py  (screenshot in shots/duo_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip']) document.getElementById(id).classList.remove('on');"
STATE = """(()=>{const g=__g,w=g.WALKERS[0],sh=g.DUO_BOX.showers[0];if(!w)return 'nessuno';const P=w.m.position,v=new g.THREE.Vector3();
  let near=0,rest=0;if(sh)for(const b of sh.B){if(Math.hypot(b.p.x-P.x,b.p.z-P.z)<1.6)near++;if(b.rest)rest++;}
  return {t:+w.t.toFixed(2),esulta:w.cheer===true,salto:+P.y.toFixed(2),fumetto:!!w.bubble,scatole:sh?sh.B.length:0,vicine:near,a_terra:rest}})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("(()=>{document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();})()")
        await pg.wait_for_timeout(1000)
        await pg.evaluate("""(()=>{const g=__g,t=g.traffic.find(t=>!t.brand);g.player.pos.copy(t.pos);g.borrowCar(t);const w=g.WALKERS[0];
          g.setYaw(Math.atan2(w.m.position.x-g.player.car.pos.x,w.m.position.z-g.player.car.pos.z)+2.4);g.setPitch(.05);g.setDist(7);})()""")
        for k, ms in enumerate([700, 1300, 1800]):
            await pg.wait_for_timeout(ms); await pg.evaluate(HIDE)
            print('fase', k, await pg.evaluate(STATE)); await pg.screenshot(path=os.path.join(ROOT, 'shots', f'duo_{k}.png'))
        for _ in range(40):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!__g.WALKERS.length && !__g.DUO_BOX.showers.length"): break
        print('alla fine: walkers', await pg.evaluate("__g.WALKERS.length"), 'docce', await pg.evaluate("__g.DUO_BOX.showers.length"))
        print(errs); await b.close()
asyncio.run(main())
