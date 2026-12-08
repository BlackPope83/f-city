"""Salti con i mezzi sopra gli edifici: chi arriva dall'alto resta sul tetto e può correre finché non cade dal bordo;
chi colpisce un muro in volo rimbalza e fa una capriola (atterra dritto); un mezzo finito dentro un edificio torna fuori;
scendendo dall'auto sul tetto si resta sul tetto.
Uso: python3 tests/roof_test.py  (screenshot in shots/roof_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip']) document.getElementById(id).classList.remove('on');"
PRE = """const g=__g,p=g.player,fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});
  const B=g.polys.find(q=>q.h>7&&q.h<10&&q.pts.length===4&&Math.abs(q.pts[0][0]-44)<3&&Math.abs(q.pts[0][1]-226)<3);
  const C=B.pts.reduce((a,q)=>[a[0]+q[0]/4,a[1]+q[1]/4],[0,0]);const inB=(x,z)=>g.roofsAt(x,z).includes(B);
  const v=g.vehicles.find(o=>o.type==='sedan'&&!o.micro);if(p.car){p.car.vel.set(0,0,0);g.enterExit();await fr(2);}
  p.pos.set(v.pos.x,0,v.pos.z);g.enterExit();await fr(2);if(p.car!==v)throw new Error('non salito sul mezzo');
  const put=(x,y,z,a,sp)=>{v.pos.set(x,y,z);v.a=a;v.vel.set(Math.sin(a)*sp,0,Math.cos(a)*sp);v.vy=0;v.rollV=v.rollA=0;v.mesh.position.copy(v.pos)};
  const e0=B.pts[0],e1=B.pts[1],ex=e1[0]-e0[0],ez=e1[1]-e0[1],L=Math.hypot(ex,ez),mx=(e0[0]+e1[0])/2,mz=(e0[1]+e1[1])/2;
  let nx=-ez/L,nz=ex/L;if((C[0]-mx)*nx+(C[1]-mz)*nz<0){nx=-nx;nz=-nz}  // normale verso l'interno dal lato 0-1
"""
ROOF = """(async()=>{%s
  put(C[0],B.h+3,C[1],Math.atan2(-nx,-nz),6);const t0=performance.now();while(v.pos.y>B.h+.06&&performance.now()-t0<5000)await fr(1);
  const sulTetto=+v.pos.y.toFixed(2),dentro=inB(v.pos.x,v.pos.z);await fr(10);
  // giù dall'auto: si resta sul tetto
  v.vel.set(0,0,0);await fr(2);g.enterExit();await fr(20);const piediTetto=+p.pos.y.toFixed(2);
  window.__shotRoof=[p.pos.x,p.pos.z];return {altezzaTetto:+B.h.toFixed(2),sulTetto,dentroIlPerimetro:dentro,aPiediSulTetto:piediTetto}})()""" % PRE
RUN = """(async()=>{%s
  
  put(C[0],B.h,C[1],Math.atan2(-nx,-nz),3);g.keys.KeyW=true;let maxOut=0,fuori=false,yMin=99;const t0=performance.now();
  while(performance.now()-t0<20000){await fr(1);if(!inB(v.pos.x,v.pos.z)){fuori=true;if(v.pos.y<B.h-1&&v.pos.y-g.groundH(v.pos.x,v.pos.z,v.pos.y)<.05)break;}}
  g.keys.KeyW=false;return {cadutoDalBordo:fuori,sopraIlTerreno:+(v.pos.y-g.groundH(v.pos.x,v.pos.z,v.pos.y)).toFixed(2),dbg:[performance.now()-t0,v.pos.x,v.pos.y,v.pos.z,v.vy,Math.hypot(v.vel.x,v.vel.z),g.groundH(v.pos.x,v.pos.z,v.pos.y),g.groundH(v.pos.x,v.pos.z),g.ramps.filter(r=>Math.hypot(r.x-v.pos.x,r.z-v.pos.z)<15).length,g.roofsAt?g.roofsAt(v.pos.x,v.pos.z).length:-1]}})()""" % PRE
WALL = """(async()=>{%s
  // in volo, sotto il tetto, contro il muro del lato 0-1: rimbalza, capriola, atterra dritto fuori
  put(mx-nx*14,B.h-3.5,mz-nz*14,Math.atan2(nx,nz),20);v.vy=2;let maxRoll=0,dentro=false;const t0=performance.now();
  while(performance.now()-t0<6000){await fr(1);maxRoll=Math.max(maxRoll,Math.abs(v.rollA||0));if(inB(v.pos.x,v.pos.z)&&v.pos.y<B.h-.6)dentro=true;if(v.pos.y<.02&&!v.rollA&&performance.now()-t0>800)break;}
  const fuori=!inB(v.pos.x,v.pos.z);
  // mezzo messo a forza dentro l'edificio, a terra: torna fuori
  put(C[0],0,C[1],0,1);await fr(6);const espulso=!inB(v.pos.x,v.pos.z);
  return {capriola:+maxRoll.toFixed(2),maiDentro:!dentro,fuori,dritto:+(v.mesh.rotation.z).toFixed(2),espulso}})()""" % PRE
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        ctx = await b.new_context(viewport={'width': 1100, 'height': 650}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_function('window.__g', timeout=30000)
        await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();" + HIDE)
        await pg.wait_for_timeout(1500)
        res = {'tetto': await pg.evaluate(ROOF)}
        await pg.evaluate("(()=>{const g=__g;g.setPitch(.55);g.setDist(9);" + HIDE + "})()"); await pg.wait_for_timeout(500)
        await pg.screenshot(path=os.path.join(ROOT, 'shots', 'roof_piedi.png'))
        res['corsa'] = await pg.evaluate(RUN)
        res['muro'] = await pg.evaluate(WALL)
        print(json.dumps(res, ensure_ascii=False)); print(errs[:5])
        await b.close()
asyncio.run(main())
