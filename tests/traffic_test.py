"""Traffico: tutte le auto si possono catturare (ti metti davanti, si fermano, te le prestano), anche le decappottabili;
alla guida delle decappottabili bionde, biondi, mori e more. Screenshot in shots/traffic_*.png; stampa [] se non ci sono errori JS."""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
SHOT = lambda n: os.path.join(ROOT, 'shots', 'traffic_' + n + '.png')
HIDE = "for (const id of ['help','sub','big']) document.getElementById(id).classList.remove('on');"
# mette il giocatore davanti all'auto (sulla sua traiettoria), aspetta che si fermi, poi si sposta di lato e preme E
STOP = """(sel=>{const g=__g;const t=g.traffic.filter(t=>!t.brand&&(sel==='cab'?t.cabrio:!t.cabrio)).sort((a,b)=>a.pos.distanceTo(g.player.pos)-b.pos.distanceTo(g.player.pos))[0];window.__t=t;
  const f=[Math.sin(t.a),Math.cos(t.a)];g.player.pos.set(t.pos.x+f[0]*8,0,t.pos.z+f[1]*8);return t.kind+(t.cabrio?' cabrio':'')})"""
async def main():
    os.makedirs(os.path.join(ROOT, 'shots'), exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("(()=>{document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();})()")
        print('guidatori decappottabili:', await pg.evaluate("""(()=>{const c=__g.traffic.filter(t=>t.cabrio);const k=c.map(t=>{let hair=null,long=false;t.driver.traverse(o=>{if(o.isMesh&&o.geometry&&o.geometry.type==='SphereGeometry'){}});return t.driver.userData.head.children.length});return c.length+' decappottabili'})()"""))
        for sel in ['cab', 'car']:
            print('auto scelta:', await pg.evaluate(STOP + "('" + sel + "')"))
            for k in range(30):
                await pg.wait_for_timeout(500)
                cur = await pg.evaluate("(()=>{const t=window.__t,g=__g;const f=[Math.sin(t.a),Math.cos(t.a)];const d=Math.hypot(g.player.pos.x-t.pos.x,g.player.pos.z-t.pos.z);if(d>10)g.player.pos.set(t.pos.x+f[0]*8,0,t.pos.z+f[1]*8);return t.cur||0})()")
                if cur < .5: break
            await pg.evaluate("(()=>{const t=window.__t,g=__g;const f=[Math.sin(t.a),Math.cos(t.a)];g.player.pos.set(t.pos.x+f[0]*3.8,0,t.pos.z+f[1]*3.8);g.setYaw(t.a+Math.PI*.8);g.setDist(6);g.setPitch(.25);})()")
            await pg.wait_for_timeout(300)
            prompt = await pg.evaluate("document.getElementById('prompt').innerText")
            await pg.keyboard.press('KeyE'); await pg.wait_for_timeout(1200)
            print(sel, {'velocità': round(cur, 2), 'prompt': prompt, **await pg.evaluate("(()=>{const g=__g,v=g.player.car;return {aBordo:v?v.name:null,personaggioVisibile:g.player.mesh.visible&&g.player.mesh.parent===(v&&v.mesh),guidatoreASpasso:g.WALKERS.length}})()")})
            await pg.evaluate(HIDE); await pg.screenshot(path=SHOT(sel))
            await pg.keyboard.down('KeyW'); await pg.wait_for_timeout(1500); await pg.keyboard.up('KeyW')
            print('  guida:', await pg.evaluate("(()=>{const v=__g.player.car;return v?+Math.hypot(v.pos.x-v.home[0],v.pos.z-v.home[1]).toFixed(1):0})()"))
            await pg.evaluate("(()=>{const v=__g.player.car;if(v){v.vel.set(0,0,0);__g.enterExit();}})()")
        # varietà dei guidatori: primo piano su 4 decappottabili affiancate
        await pg.evaluate("""(()=>{const g=__g;const c=g.traffic.filter(t=>t.cabrio).slice(0,4);for(const t of c)g.traffic.splice(g.traffic.indexOf(t),1);
          c.forEach((t,i)=>{t.mesh.position.set(408+i*3.2,0,31);t.mesh.rotation.set(0,Math.PI,0);});
          g.player.pos.set(412.8,0,24);g.player.yaw=0;g.setYaw(0);g.setDist(3);g.setPitch(.2);})()""")
        await pg.wait_for_timeout(1500); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('guidatori'))
        print(errs); await b.close()
asyncio.run(main())
