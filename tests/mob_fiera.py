"""Mobile (verticale e orizzontale), Allestimento Fiera: vicino a una scatola si legge il prodotto (etichetta sopra la
scatola), il pulsante dice Prendi/Carica e la riga in alto mostra la scatola in mano. Screenshot in shots/mob_fiera_*.png."""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
BTN = "[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&/^(Prendi|Carica|Posa|Usa)$/.test(b.textContent.trim())).map(b=>b.textContent.trim())"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        for name, vp in [('verticale', {'width': 390, 'height': 844}), ('orizzontale', {'width': 844, 'height': 390})]:
            ctx = await b.new_context(viewport=vp, is_mobile=True, has_touch=True); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
            await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
            await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
            await pg.evaluate("(()=>{document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();})()")
            await pg.wait_for_timeout(1200)
            await pg.evaluate("""(()=>{const g=__g,d=g.missions.find(d=>d.id==='fiera');g.player.pos.set(d.pos[0],0,d.pos[1]);})()""")
            await pg.wait_for_timeout(1500)
            # salta la fase del furgone: furgone nella baia e scatole sui pallet
            await pg.evaluate("""(()=>{const g=__g,V=g.VAN,F=g.FIERA;if(g.player.car)g.enterExit();V.pos.set(F.bayP[0],0,F.bayP[1]);V.a=F.bayA;V.vel.set(0,0,0);g.enterExit&&0;
              const m=g.getMission();g.player.pos.set(F.bayP[0]+8,0,F.bayP[1]);})()""")
            await pg.evaluate("""(()=>{const g=__g;const V=g.VAN;g.player.pos.copy(V.pos);g.player.pos.x+=1.5;g.enterExit();})()""")
            await pg.wait_for_timeout(1500)
            await pg.evaluate("(()=>{const g=__g;if(g.player.car)g.enterExit();})()")
            await pg.wait_for_timeout(500)
            r = await pg.evaluate("(()=>{const g=__g,m=g.getMission();return m?m.phase+' '+g.FIERA.boxes.length:'no mission'})()")
            print(name, 'fase:', r)
            await pg.evaluate("""(()=>{const g=__g,b=g.FIERA.boxes[0];const x=b.mesh.position.x,z=b.mesh.position.z;g.player.pos.set(x-.9,0,z);g.player.yaw=Math.PI/2;g.setYaw(-Math.PI/2+.5);g.setPitch(.25);
              for (const id of ['help','big']) document.getElementById(id).classList.remove('on');})()""")
            await pg.wait_for_timeout(1200)
            st = await pg.evaluate("(()=>{const g=__g,F=g.FIERA;return {vicino:F.near&&F.near.name,etichetta:F.tagName,pulsanti:" + BTN + ",riga:document.getElementById('count').textContent}})()")
            print(name, 'vicino:', st); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'mob_fiera_' + name + '.png'))
            await pg.evaluate("(()=>{const g=__g;g.fieraPick(g.FIERA.near);})()"); await pg.wait_for_timeout(700)
            st = await pg.evaluate("(()=>{const g=__g,F=g.FIERA;return {inMano:F.carry&&F.carry.name,etichetta:F.tagName,pulsanti:" + BTN + ",riga:document.getElementById('count').textContent}})()")
            print(name, 'in mano:', st); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'mob_fiera_' + name + '_mano.png')); await ctx.close()
        print(errs); await b.close()
asyncio.run(main())
