"""Trenino, muletto e monster truck: modelli dettagliati con il personaggio visibile alla guida.
Uso: python3 tests/veh_test.py  (screenshot in shots/veh_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip','veh']) document.getElementById(id).classList.remove('on');"
SEL = {'tug': "g.TUG", 'fork': "g.FORK", 'monster': "(()=>{const v=g.GOM.truck;if(!g.vehicles.includes(v)){for(const w of v.mesh.userData.wheels)w.m.visible=true;for(const s of g.GOM.stands)s.visible=false;g.vehicles.push(v);}v.pos.set(600,0,-60);v.mesh.position.copy(v.pos);return v})()"}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("(()=>{document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();__g.padoUnlock&&__g.padoUnlock();})()")
        await pg.wait_for_timeout(1000)
        for k, sel in SEL.items():
            r = await pg.evaluate("(()=>{const g=__g;if(g.player.car)g.enterExit();const v=" + sel + ";g.player.pos.set(v.pos.x+Math.cos(v.a)*1.5,0,v.pos.z-Math.sin(v.a)*1.5);g.enterExit();return {aBordo:g.player.car===v,tipo:v.type}})()")
            await pg.wait_for_timeout(900)
            vis = await pg.evaluate("(()=>{const g=__g;return {pilota:g.player.mesh.visible&&g.player.mesh.parent===g.player.car.mesh,mesh:(()=>{let n=0;g.player.car.mesh.traverse(c=>{if(c.isMesh)n++});return n})()}})()")
            print(k, r, vis)
            for i, (yaw, pitch) in enumerate([(2.3, .18), (-2.4, .3)]):
                await pg.evaluate(f"(()=>{{const g=__g,v=g.player.car;g.setYaw(v.a+{yaw});g.setPitch({pitch});g.setDist(4.5);{HIDE}}})()")
                await pg.wait_for_timeout(600); await pg.screenshot(path=os.path.join(ROOT, 'shots', f'veh_{k}{i}.png'))
        await pg.evaluate("(()=>{const g=__g;if(g.player.car)g.enterExit();})()")
        print(errs); await b.close()
asyncio.run(main())
