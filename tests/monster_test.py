"""Monster truck: sospensioni vere (ponti e molle che seguono il terreno), sale sui tetti delle auto, più potente.
Uso: python3 tests/monster_test.py  (screenshot in shots/monster_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip','veh']) document.getElementById(id).classList.remove('on');"
GET = "(()=>{const g=__g,v=g.GOM.truck;if(!g.vehicles.includes(v)){for(const w of v.mesh.userData.wheels)w.m.visible=true;for(const s of g.GOM.stands)s.visible=false;g.vehicles.push(v);}return v})()"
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
        for kind in ['sedan', 'van']:
            # monster truck in un piazzale libero, un mezzo parcheggiato di traverso 10 m più avanti
            info = await pg.evaluate("(()=>{const g=__g,v=" + GET + ";if(g.player.car)g.enterExit();const X=600,Z=-75;v.a=0;v.pos.set(X,0,Z);v.vel.set(0,0,0);v.mesh.position.copy(v.pos);v.mesh.rotation.y=0;"
                "const c=g.vehicles.find(o=>o.type==='" + kind + "'&&o!==g.CSU.car&&!o.micro);c.pos.set(X,0,Z+10);c.a=Math.PI/2;c.vel.set(0,0,0);c.mesh.position.copy(c.pos);c.mesh.rotation.y=c.a;window.__car=c;"
                "g.player.pos.set(X+2,0,Z);g.enterExit();window.__log=[];clearInterval(window.__iv);window.__iv=setInterval(()=>{const v=g.player.car;if(!v)return;const U=v.mesh.userData;window.__log.push([+v.pos.y.toFixed(2),+(v.sb||0).toFixed(3),+U.axles[1].position.y.toFixed(2),+U.axles[0].position.y.toFixed(2),+v.pos.z.toFixed(1)])},50);"
                "return {aBordo:g.player.car===v,max:v.max,acc:v.acc}})()")
            print('monster', kind, info)
            await pg.evaluate(f"(()=>{{const g=__g;g.setYaw(Math.PI/2+.5);g.setPitch(.15);g.setDist(5);{HIDE}}})()")
            await pg.keyboard.down('KeyW'); shot = 0
            for i in range(50):
                await pg.wait_for_timeout(150)
                st = await pg.evaluate("(()=>{const v=__g.player.car;return [v.pos.y,v.mesh.userData.axles[1].position.y,v.pos.z-__car.pos.z]})()")
                if shot < 1 and st[0] > (.5 if kind == 'sedan' else .9): await pg.evaluate(HIDE); await pg.screenshot(path=os.path.join(ROOT, 'shots', f'monster_{kind}.png')); shot += 1
                if st[2] > 12: break
            await pg.keyboard.up('KeyW'); await pg.wait_for_timeout(1500)
            log = await pg.evaluate("window.__log")
            ys = [l[0] for l in log]; ax = [l[2] for l in log]; sb = [l[1] for l in log]
            res = {'altezzaMax': max(ys), 'oltreIlMezzo': log[-1][4] - (-65) > 5, 'corsaPonteAnteriore': round(max(ax) - min(ax), 2), 'molleCassa': round(max(sb) - min(sb), 3), 'mezzoFermo': await pg.evaluate("Math.hypot(__car.pos.x-600,__car.pos.z+65)<.5")}
            print(kind, json.dumps(res))
        # salto da una rampa: atterraggio morbido (le molle si comprimono)
        await pg.evaluate("(()=>{const v=__g.player.car;window.__log=[];v.pos.y=4;v.vy=-2;v.air=1;})()"); await pg.wait_for_timeout(2500)
        log = await pg.evaluate("window.__log"); sb = [l[1] for l in log]
        print(json.dumps({'atterraggio_compressione': min(sb), 'rimbalzo': max(sb)}))
        await pg.evaluate("(()=>{const g=__g;if(g.player.car)g.enterExit();})()")
        print(errs); await b.close()
asyncio.run(main())
