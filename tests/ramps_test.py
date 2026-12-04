"""Rampe: salto della rotonda del Corso (rampa esterna + rampa sull'isola) e rampe lungo le strade.
Uso: python3 tests/ramps_test.py  (screenshot in shots/ramps_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip','veh']) document.getElementById(id).classList.remove('on');"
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
        print('rampe:', await pg.evaluate("__g.RAMP_SPOTS.length"), 'rotonde:', await pg.evaluate("JSON.stringify(__g.RB_JUMPS.map(r=>[Math.round(r.x),Math.round(r.z),+r.R.toFixed(1)]))"))
        # vista della rotonda del Corso dall'alto
        await pg.evaluate("(()=>{const g=__g,r=g.RB_JUMPS.reduce((a,b)=>a.R>b.R?a:b),o=r.outer;g.player.pos.set(o[0]+Math.sin(o[2])*-14,0,o[1]+Math.cos(o[2])*-14);g.setYaw(o[2]+Math.PI);g.setPitch(.55);g.setDist(16);window.__rb=r;" + HIDE + "})()")
        await pg.wait_for_timeout(1200); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'ramps_rotonda.png'))
        # salto: auto sportiva lanciata verso la rampa esterna, poi la rampa sull'isola
        r = await pg.evaluate("""(async()=>{const g=__g,r=__rb,o=r.outer,v=g.vehicles.find(v=>v.type==='sports')||g.vehicles.find(v=>v.type==='sedan');const sx=Math.sin(o[2]),sz=Math.cos(o[2]);
          v.pos.set(o[0]-sx*22,0,o[1]-sz*22);v.a=o[2];v.vel.set(0,0,0);v.mesh.position.copy(v.pos);g.player.pos.copy(v.pos);g.enterExit();if(g.player.car!==v)return 'non salito';
          g.setYaw(o[2]+Math.PI);g.setPitch(.3);g.setDist(9);window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW'}));v.fs=34;
          let maxY=0,air=0,samples=[];const t0=performance.now();while(performance.now()-t0<25000){await new Promise(q=>requestAnimationFrame(q));v.a=o[2];if(v.fs<34)v.fs=34;maxY=Math.max(maxY,v.pos.y);if(v.pos.y>.3)air++;const d=Math.hypot(v.pos.x-r.x,v.pos.z-r.z);samples.push([+d.toFixed(1),+v.pos.y.toFixed(1)]);if(samples.length>8&&d>r.R+14&&Math.sign((v.pos.x-r.x)*sx+(v.pos.z-r.z)*sz)>0&&v.pos.y<.1)break;}
          window.dispatchEvent(new KeyboardEvent('keyup',{code:'KeyW'}));const side=(v.pos.x-r.x)*sx+(v.pos.z-r.z)*sz;return {altezzaMax:+maxY.toFixed(1),fotogrammiInVolo:air,oltreLaRotonda:side>r.R+8,distanza:+Math.hypot(v.pos.x-r.x,v.pos.z-r.z).toFixed(1),voli:samples.filter((s,i)=>i%6===0).slice(0,24)}})()""")
        print('salto rotonda:', r)
        await pg.evaluate(HIDE); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'ramps_dopo.png'))
        # una rampa lungo la strada
        await pg.evaluate("(()=>{const g=__g;if(g.player.car)g.enterExit();const q=g.RAMP_SPOTS[g.RAMP_SPOTS.length-12];g.player.pos.set(q[0]-Math.sin(q[2])*16,0,q[1]-Math.cos(q[2])*16);g.setYaw(q[2]+Math.PI+.5);g.setPitch(.3);g.setDist(8);" + HIDE + "})()")
        await pg.wait_for_timeout(1200); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'ramps_strada.png'))
        print(errs); await b.close()
asyncio.run(main())
