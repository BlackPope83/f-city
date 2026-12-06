"""Mezzi parcheggiati guidabili: furgoni del distributore Eni, trattori stradali del F.lli Rigatto, auto degli ospiti
del Tulipan Inn. Per ciascuno: sali (E), accelera, controlla che si muova; screenshot del camion in movimento.
Uso: python3 tests/parked_test.py  (screenshot in shots/parked_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip']) document.getElementById(id).classList.remove('on');"
DRIVE = """(async(list,i)=>{const g=__g,p=g.player,v=g[list][i];if(!v)return null;const fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});
  if(p.car)g.enterExit();await fr(3);const s=Math.sin(v.a),c=Math.cos(v.a);p.pos.set(v.pos.x+c*(v.wid/2+.8),0,v.pos.z-s*(v.wid/2+.8));await fr(3);g.enterExit();await fr(3);
  const dentro=p.car===v,x0=v.pos.clone();g.keys.KeyW=true;await fr(60);g.keys.KeyW=false;const dist=v.pos.distanceTo(x0);
  return {nome:v.name,tipo:v.type,dentro,spostamento:+dist.toFixed(1),ruote:v.mesh.userData.wheels.length}})"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        ctx = await b.new_context(viewport={'width': 1100, 'height': 650}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();" + HIDE)
        await pg.wait_for_timeout(1500)
        res = {'conteggi': await pg.evaluate("({eni:__g.ENI_VANS.length,rigatto:__g.RIG_TRUCKS.length,tulip:__g.TULIP_CARS.length})")}
        for lst in ['ENI_VANS', 'TULIP_CARS', 'RIG_TRUCKS']:
            res[lst] = await pg.evaluate(DRIVE + f"('{lst}',0)")
            if lst == 'RIG_TRUCKS':
                await pg.evaluate("__g.keys.KeyW=true"); await pg.wait_for_timeout(500); await pg.evaluate(HIDE)
                await pg.screenshot(path=os.path.join(ROOT, 'shots', 'parked_truck.png')); await pg.evaluate("__g.keys.KeyW=false")
        print(json.dumps(res, ensure_ascii=False)); print(errs[:5])
        await b.close()
asyncio.run(main())
