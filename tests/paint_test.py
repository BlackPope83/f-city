"""Dipingi di rosso il Rosso: palazzo rosso sbiadito, zaino + pistolone a spruzzo, vernice dove miri,
multa lavanderia se spruzzi un collega, missione compiuta al 90% di pareti dipinte.
Uso: python3 tests/paint_test.py  (screenshot in shots/paint_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
SHOT = lambda n: os.path.join(ROOT, 'shots', 'paint_' + n + '.png')
HIDE = "for (const id of ['help','sub','big','tip']) document.getElementById(id).classList.remove('on');"
STATE = "(()=>{const g=__g,P=g.PAINT;return {missione:g.mission?g.mission.def.id:null,on:P.on,zaino:g.paintPack.visible,pistola:g.paintGun.visible,copertura:+P.cov.toFixed(3),multe:P.fines,soldi:Math.round(g.state.money),count:document.getElementById('count').textContent}})()"
async def main():
    os.makedirs(os.path.join(ROOT, 'shots'), exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("(()=>{document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();__g.state.money=500;})()")
        await pg.wait_for_timeout(800)
        # entra nel cerchio della missione
        await pg.evaluate("(()=>{const g=__g,d=g.missions.find(d=>d.id==='paint');g.player.pos.set(d.pos[0],0,d.pos[1]);})()")
        await pg.wait_for_timeout(1500)
        print('avvio:', await pg.evaluate(STATE))
        print('trapano bloccato:', await pg.evaluate("(()=>{__g.toggleDrill(true);return !__g.player.drillOut})()"))
        # davanti alla parete sud a 9 m, guarda la parete un po' in alto e spruzza tenendo premuto V
        await pg.evaluate("""(()=>{const g=__g,w=g.PAINT.walls.slice().sort((a,b)=>b.e.L-a.e.L).find(w=>w.e.n[1]>0)||g.PAINT.walls[0];const e=w.e;
          const x=e.a[0]+e.t[0]*e.L/2+e.n[0]*9,z=e.a[1]+e.t[1]*e.L/2+e.n[1]*9;g.player.pos.set(x,0,z);const a=Math.atan2(-e.n[0],-e.n[1]);g.setYaw(a);g.player.yaw=a;g.setPitch(-.2);window.__w=w;})()""")
        await pg.wait_for_timeout(700); await pg.keyboard.down('KeyV')
        for k in range(16):
            await pg.evaluate("(k=>{const g=__g;g.setYaw(Math.atan2(-__w.e.n[0],-__w.e.n[1])+Math.sin(k*.7)*.5);g.setPitch(-.45+(k%4)*.15);})(" + str(k) + ")")
            await pg.wait_for_timeout(180)
        await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('spruzzo'))
        await pg.keyboard.up('KeyV')
        st = await pg.evaluate(STATE); print('dopo lo spruzzo:', st, 'parete:', await pg.evaluate("__w.n+'/'+(__w.nx*__w.ny)"))
        # un collega davanti al pistolone: lavanderia
        r = await pg.evaluate("""(async()=>{const g=__g,n=g.NPCS.find(n=>n.mesh.visible&&n.mode!=='gone');if(!n)return 'nessun NPC';const m0=g.state.money;
          const a=g.player.yaw;for(let k=0;k<30;k++){n.pos.set(g.player.pos.x+Math.sin(a)*4,0,g.player.pos.z+Math.cos(a)*4);n.target&&n.target.copy?n.target.copy(n.pos):0;g.setPitch(.32);await new Promise(r=>requestAnimationFrame(r));if(k===3)window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyV'}));}
          window.dispatchEvent(new KeyboardEvent('keyup',{code:'KeyV'}));return {multe:g.PAINT.fines,persi:m0-g.state.money,fumetto:!!n.bubble,macchia:!!n.splat}})()""")
        print('collega spruzzato:', r)
        await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('collega'))
        # completa: vernice su tutte le pareti (come se avessi spruzzato ovunque)
        await pg.evaluate("""(()=>{const g=__g;for(const w of g.PAINT.walls)for(let v=.5;v<15.5;v+=1.2)for(let u=.5;u<w.e.L;u+=1.2)g.paintAt(w,{x:u/w.e.L,y:v/15.5});})()""")
        await pg.wait_for_timeout(800)
        print('fine:', await pg.evaluate(STATE), 'missione compiuta:', await pg.evaluate("__g.missions.find(d=>d.id==='paint').done"))
        await pg.evaluate("(()=>{const g=__g,w=__w,e=w.e;g.player.pos.set(e.a[0]+e.t[0]*e.L/2+e.n[0]*30,0,e.a[1]+e.t[1]*e.L/2+e.n[1]*30);g.setYaw(Math.atan2(-e.n[0],-e.n[1]));g.setPitch(.15);})()")
        await pg.wait_for_timeout(1500); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('dipinto'))
        print(errs)
        await b.close()
asyncio.run(main())
