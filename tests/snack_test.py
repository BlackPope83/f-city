"""Macchinetta rossa Fiscer: scelta tra caffè (veloce), peperoncino (sputi fuoco) e fagioli (scoregge che spingono).
PC (tasti 1-2-3) e mobile verticale/orizzontale (pulsanti, il pannello non copre il personaggio).
Uso: python3 tests/snack_test.py  (screenshot in shots/snack_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip']) document.getElementById(id).classList.remove('on');"
AT = "(()=>{const g=__g,it=g.interact.find(i=>typeof i.label==='string'&&i.label.includes('macchinetta Fiscer'));g.player.pos.set(it.x,0,it.z);g.player.yaw=g.camYaw+Math.PI;it.act();return document.getElementById('vend').classList.contains('on')})()"
COVER = """(()=>{const g=__g,c=g.camera,v=new g.THREE.Vector3();const box=new g.THREE.Box3().setFromObject(g.player.mesh);const pts=[];for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z]){v.set(x,y,z).project(c);pts.push([(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight])}
  const P={x0:Math.min(...pts.map(p=>p[0])),x1:Math.max(...pts.map(p=>p[0])),y0:Math.min(...pts.map(p=>p[1])),y1:Math.max(...pts.map(p=>p[1]))};const R=document.getElementById('vend').getBoundingClientRect();
  const ov=Math.max(0,Math.min(R.right,P.x1)-Math.max(R.left,P.x0))*Math.max(0,Math.min(R.bottom,P.y1)-Math.max(R.top,P.y0));return {pannello:[R.left,R.top,R.right,R.bottom].map(Math.round),personaggio:[P.x0,P.y0,P.x1,P.y1].map(Math.round),copertura:Math.round(ov/((P.x1-P.x0)*(P.y1-P.y0))*100)+'%'}})()"""
async def page(b, vp, mobile, errs):
    ctx = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
    await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
    await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
    await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();" + HIDE)
    await pg.wait_for_timeout(1200); return ctx, pg
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        ctx, pg = await page(b, {'width': 1100, 'height': 650}, False, errs)
        res = {'pannello': await pg.evaluate(AT), 'scelte': await pg.evaluate("[...document.querySelectorAll('#vendB button')].map(b=>b.textContent)")}
        await pg.evaluate(HIDE); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'snack_menu.png'))
        await pg.keyboard.press('Digit2'); await pg.wait_for_timeout(600)
        res['peperoncino'] = await pg.evaluate("({chiuso:!__g.VEND.open,fuoco:+__g.player.fire.toFixed(1),fiamme:__g.PUFFS.filter(q=>q.life>0&&q.fire).length})")
        await pg.evaluate(HIDE); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'snack_fuoco.png'))
        await pg.evaluate("__g.player.fire=0"); await pg.wait_for_timeout(300)
        await pg.evaluate(AT); await pg.keyboard.press('Digit3'); await pg.wait_for_timeout(200)
        # a piedi: con le scoregge si va più veloci
        sp = await pg.evaluate("""(async()=>{const g=__g,p=g.player,fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});
          const run=async(gas)=>{p.pos.set(600,0,-60);p.fartT=99;p.gas=gas;g.keys.KeyW=true;const t0=performance.now(),x0=p.pos.clone();await fr(20);g.keys.KeyW=false;return p.pos.distanceTo(x0)/((performance.now()-t0)/1000)};
          const lento=await run(0),veloce=await run(5);p.fartT=0;await fr(5);return {lento:+lento.toFixed(2),conScoreggia:+veloce.toFixed(2),nuvolette:g.PUFFS.filter(q=>q.life>0&&!q.fire).length,fagioli:+p.beans.toFixed(1)}})()""")
        res['fagioli'] = sp
        await pg.evaluate("(()=>{const g=__g;g.setYaw(g.player.yaw+2.2);" + HIDE + "})()"); await pg.wait_for_timeout(250); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'snack_fagioli.png'))
        await pg.evaluate(AT); await pg.keyboard.press('Digit1'); await pg.wait_for_timeout(200)
        res['caffe'] = await pg.evaluate("({boost:+__g.player.boost.toFixed(1)})")
        await pg.evaluate(AT); await pg.keyboard.press('Escape'); res['escChiude'] = await pg.evaluate("!__g.VEND.open")
        print('PC', json.dumps(res, ensure_ascii=False)); await ctx.close()
        for name, vp in [('verticale', {'width': 390, 'height': 844}), ('orizzontale', {'width': 844, 'height': 390})]:
            ctx, pg = await page(b, vp, True, errs)
            await pg.evaluate(AT); await pg.wait_for_timeout(900); await pg.evaluate(HIDE)
            r = await pg.evaluate(COVER); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'snack_mob_' + name + '.png'))
            await pg.tap('#vendB button:nth-child(2)'); await pg.wait_for_timeout(300)
            r['tapPeperoncino'] = await pg.evaluate("__g.player.fire>0&&!__g.VEND.open")
            print(name, r); await ctx.close()
        print(errs); await b.close()
asyncio.run(main())
