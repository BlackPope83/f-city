"""Padovaland: steccato, rampe, trampolini, micromobilità e decappottabili davanti al parco.
Uso: python3 tests/pado_test.py   (screenshot in shots/pado_*.png, stampa i controlli e [] se non ci sono errori JS)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
SHOT = lambda n: os.path.join(ROOT, 'shots', 'pado_' + n + '.png')
HIDE = "for (const id of ['help','sub','big']) document.getElementById(id).classList.remove('on');"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
        os.makedirs(os.path.join(ROOT, 'shots'), exist_ok=True)
        print(await pg.evaluate("""(()=>{const g=__g;document.getElementById('nick').value='Tester';g.start();document.activeElement.blur();g.padoUnlock();
          const mic=g.vehicles.filter(v=>v.micro);const cab=g.traffic.filter(t=>t.cabrio);
          return {micro:mic.length,perTipo:['scooter','bike','skate','skates'].map(k=>k+':'+mic.filter(v=>v.type===k).length).join(' '),
            steccato:g.STECC.pts.length+' punti, '+g.STECC.runs.length+' tratti',rampe:g.ramps.length,trampolini:g.tramps.length,
            stradePadovaland:g.PADO_ROADS.length,auto_extra:g.traffic.filter(t=>t.pref).length,decappottabili:cab.length,guidatrici:cab.filter(t=>t.driver).length}})()"""))
        await pg.wait_for_timeout(1500)
        # 1. vista dall'alto
        await pg.evaluate("(()=>{const g=__g;g.player.pos.set(590,0,-60);g.setYaw(Math.PI);g.setDist(95);g.setPitch(1.05);})()" )
        await pg.wait_for_timeout(1500); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('alto'))
        # 2. noleggio all'ingresso
        await pg.evaluate("(()=>{const g=__g;const r=g.vehicles.filter(v=>v.micro)[0];g.player.pos.set(r.pos.x-9,0,r.pos.z+8);g.player.yaw=0;g.setYaw(Math.atan2(r.pos.x-g.player.pos.x,r.pos.z-g.player.pos.z)+.25);g.setDist(7);g.setPitch(.3);})()")
        await pg.wait_for_timeout(1200); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('noleggio'))
        # 3-6. in sella a ogni mezzo
        for k in ['scooter', 'bike', 'skate', 'skates']:
            await pg.evaluate("(k=>{const g=__g;if(g.player.car)g.enterExit();const v=g.vehicles.filter(v=>v.type===k)[2];v.pos.set(600,0,-150);v.a=0;v.vel.set(0,0,0);g.player.pos.set(600.9,0,-150);g.enterExit();g.setDist(4.2);g.setPitch(.18);g.setYaw(Math.PI*1.25);})('" + k + "')")
            await pg.keyboard.down('KeyW'); await pg.wait_for_timeout(1600); await pg.keyboard.up('KeyW')
            await pg.evaluate("__g.setYaw(__g.player.car.a+Math.PI*.7)"); await pg.wait_for_timeout(150)
            await pg.evaluate(HIDE); await pg.screenshot(path=SHOT(k))
        print('in sella:', await pg.evaluate("(()=>{const g=__g;return [g.player.car&&g.player.car.name, g.player.mesh.parent===g.player.car.mesh, g.player.mesh.visible, +Math.hypot(g.player.car.vel.x,g.player.car.vel.z).toFixed(1)]})()"))
        # 7. salto dello steccato con il monopattino dalla rampa sud-ovest
        await pg.evaluate("""(()=>{const g=__g;g.enterExit();const v=g.vehicles.filter(v=>v.type==='scooter')[1];const r=g.ramps.find(r=>Math.abs(r.x-449.3)<.1);
          const fx=Math.sin(r.a),fz=Math.cos(r.a);v.pos.set(r.x-fx*14,0,r.z-fz*14);v.a=r.a;v.vel.set(fx*13,0,fz*13);g.player.pos.copy(v.pos);g.enterExit();
          window.__jump={maxY:0,start:[v.pos.x,v.pos.z]};const tick=()=>{if(!g.player.car)return;window.__jump.maxY=Math.max(window.__jump.maxY,g.player.car.pos.y);window.__jump.end=[g.player.car.pos.x,g.player.car.pos.z];requestAnimationFrame(tick)};tick();
          g.setDist(6);g.setPitch(.15);g.setYaw(r.a+1.9);})()""")
        await pg.keyboard.down('KeyW'); await pg.wait_for_timeout(1250); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('salto')); await pg.wait_for_timeout(4000); await pg.keyboard.up('KeyW')
        print('salto:', await pg.evaluate("(()=>{const g=__g,j=window.__jump;const inside=p=>{let c=false;const P=g.STECC.pts;for(let i=0,k=P.length-1;i<P.length;k=i++)if((P[i][1]>p[1])!==(P[k][1]>p[1])&&p[0]<(P[k][0]-P[i][0])*(p[1]-P[i][1])/(P[k][1]-P[i][1])+P[i][0])c=!c;return c};return {altezzaMax:+j.maxY.toFixed(2),partenza:inside(j.start)?'dentro':'fuori',arrivo:inside(j.end)?'dentro':'fuori'}})()"))
        # 8. decappottabile con guidatrice bionda
        await pg.evaluate("""(()=>{const g=__g;if(g.player.car)g.enterExit();const t=g.traffic.find(t=>t.cabrio);t.spd=0;t.cur=0;const s=Math.sin(t.a),c=Math.cos(t.a);
          g.player.pos.set(t.pos.x+c*5.5+s*3,0,t.pos.z-s*5.5+c*3);g.setYaw(Math.atan2(t.pos.x-g.player.pos.x,t.pos.z-g.player.pos.z)+.15);g.setDist(3.2);g.setPitch(.12);})()""")
        await pg.wait_for_timeout(1600); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('cabrio'))
        # 9. trampolino oltre lo steccato
        await pg.evaluate("(()=>{const g=__g;const t=g.tramps.find(t=>Math.abs(t.x-431.7)<.1);g.player.pos.set(t.x,0,t.z);g.player.yaw=-1.92;g.setYaw(-1.92);g.setDist(8);g.setPitch(.2);})()")
        await pg.keyboard.down('KeyW'); await pg.wait_for_timeout(700); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('trampolino')); await pg.wait_for_timeout(2500); await pg.keyboard.up('KeyW')
        print('trampolino:', await pg.evaluate("(()=>{const g=__g,P=g.STECC.pts,x=g.player.pos.x,z=g.player.pos.z;let c=false;for(let i=0,k=P.length-1;i<P.length;k=i++)if((P[i][1]>z)!==(P[k][1]>z)&&x<(P[k][0]-P[i][0])*(z-P[i][1])/(P[k][1]-P[i][1])+P[i][0])c=!c;return 'partito dentro, ora '+(c?'dentro':'fuori')})()"))
        print(errs); await b.close()
asyncio.run(main())
