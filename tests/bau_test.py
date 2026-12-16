"""BauBot, il robot da cantiere che fa il cagnolino: viene dal giocatore, coccole, tasselli, pipì di tasselli, riporto della palla,
mai fuori dal recinto. Uso: python3 tests/bau_test.py  (screenshot in shots/bau_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
SIM = """(()=>{const g=__g,B=g.BAU,L=g.BALL,out={};const run=n=>{for(let i=0;i<n;i++)g.bauUpdate(.05)};
g.player.pos.set(B.pos.x+3,0,B.pos.z+1);run(40);out.viene=B.state;
g.bauCuddle();out.coccole=B.state;run(60);
L.state='player';g.setCam(Math.atan2(B.pos.x-g.player.pos.x,B.pos.z-g.player.pos.z)+2.2);g.bauThrow();out.lancio=L.state;run(130);out.riporto=B.state+'/'+L.state;run(200);out.palla=L.state;
g.player.pos.set(B.pos.x+1.5,0,B.pos.z);for(let i=0;i<3;i++){B.state='beg';g.bauFeed();run(40)}out.mangiati=B.eaten;run(420);out.tasselliPipi=g.TPILE.length;
let fuori=0;for(let i=0;i<1200;i++){g.bauUpdate(.05);if(!g.inPoly(B.pos.x,B.pos.z,g.BOUND))fuori++}out.fuoriRecinto=fuori;return JSON.stringify(out)})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 720}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(3500)
        await pg.evaluate("document.getElementById('nick').value='Tester';__g.start()"); await pg.wait_for_timeout(1500)
        r = json.loads(await pg.evaluate(SIM)); print(json.dumps(r, ensure_ascii=False))
        assert r['viene'] == 'beg' and r['coccole'] == 'cuddle' and r['lancio'] == 'air', r
        assert r['palla'] == 'player' and r['mangiati'] == 3 and r['tasselliPipi'] > 5 and r['fuoriRecinto'] == 0, r
        await pg.evaluate("(()=>{const g=__g,B=g.BAU;g.player.pos.set(B.pos.x+2.2,0,B.pos.z+1.2);g.setCam(Math.atan2(B.pos.x-g.player.pos.x,B.pos.z-g.player.pos.z)+.4);g.setPitch(.2);g.setDist(5);g.bauCuddle()})()")
        await pg.wait_for_timeout(1500); os.makedirs(os.path.join(ROOT, 'shots'), exist_ok=True)
        await pg.screenshot(path=os.path.join(ROOT, 'shots', 'bau_coccole.png'))
        print(errs[:3]); await b.close()
asyncio.run(main())
