"""Distanza visibile: da fuori città gli oggetti piccoli lontani non si disegnano (meno draw call), il mezzo del giocatore e
gli oggetti vicini restano visibili. Uso: python3 tests/cull_test.py"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 650}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_function('window.__g', timeout=30000)
        await pg.evaluate("document.getElementById('nick').value='Tester';__g.start()"); await pg.wait_for_timeout(2000)
        res = await pg.evaluate("""(async()=>{const g=__g,R=g.renderer,c=g.camera;R.info.autoReset=false;const fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});
          const out={unita:g.CULL.units.length};const cx=g.player.pos.x,cz=g.player.pos.z;
          const meas=(x,z)=>{c.position.set(x,6,z);c.lookAt(cx,3,cz);c.updateMatrixWorld();g.CULL.t=0;g.cullUpdate(.1);R.info.reset();R.render(g.scene,c);return R.info.render.calls};
          for(const [k,dx,dz] of [['ovest',-600,0],['nord',0,-600],['est',700,0]]){g.CULL.off=1;const a=meas(cx+dx,cz+dz);g.CULL.off=0;const b=meas(cx+dx,cz+dz);out[k]={prima:a,dopo:b}}
          const v=g.MX.motos[0];g.player.pos.copy(v.pos);g.enterExit();await fr(20);g.CULL.t=0;g.cullUpdate(.1);
          let hidden=0;v.mesh.traverse(o=>{if(o.isMesh&&!o.layers.test(c.layers))hidden++});out.motoNascosta=hidden;
          let near=0,nearHid=0;for(const u of g.CULL.units){const p=u.c.clone().applyMatrix4(u.o.matrixWorld);if(Math.hypot(p.x-c.position.x,p.z-c.position.z)<100){near++;if(u.hid)nearHid++}}out.vicini=near;out.viciniNascosti=nearHid;return out})()""")
        print(json.dumps(res)); print(errs[:5]); await b.close()
asyncio.run(main())
