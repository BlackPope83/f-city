"""Edifici: se il personaggio finisce per sbaglio dentro un edificio (sotto il tetto) i muri lo lasciano uscire camminando,
mentre da fuori continuano a bloccarlo. Uso: python3 tests/stuck_test.py"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
FR = "const fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});"
# trova un edificio pieno (con tetto) con centro dentro: dal centro cammina verso il lato più vicino
SETUP = """const g=__g,p=g.player;let B=null;for(const q of g.polys){if(q.h<4)continue;let cx=0,cz=0;for(const a of q.pts){cx+=a[0];cz+=a[1]}cx/=q.pts.length;cz/=q.pts.length;
  if(Math.hypot(cx-p.pos.x,cz-p.pos.z)>250||!g.roofsAt(cx,cz).length)continue;let md=1e9;for(let i=0;i<q.pts.length;i++){const a=q.pts[i],b=q.pts[(i+1)%q.pts.length],ex=b[0]-a[0],ez=b[1]-a[1],l2=ex*ex+ez*ez,t=Math.max(0,Math.min(1,((cx-a[0])*ex+(cz-a[1])*ez)/l2));md=Math.min(md,Math.hypot(cx-a[0]-ex*t,cz-a[1]-ez*t))}
  if(md>4&&md<14){B={cx,cz,md};break}}"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []; pg = await b.new_page(viewport={'width': 1000, 'height': 600}); pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_function('window.__g', timeout=30000)
        await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur()"); await pg.wait_for_function('__g.state.started'); await pg.wait_for_timeout(1500)
        res = {}
        for dirn in [0, 1.6, 3.1]:
            res['dentro_%.1f' % dirn] = await pg.evaluate("""(async()=>{%s %s if(!B)return 'nessun edificio';p.pos.set(B.cx,0,B.cz);p.vy=0;g.setYaw(%f);g.keys.KeyW=true;let fuori=false,t=0;
              for(let i=0;i<600&&!fuori;i++){await fr(1);if(!g.roofsAt(p.pos.x,p.pos.z).some(q=>p.pos.y<q.h-.6))fuori=true;t=i}g.keys.KeyW=false;await fr(5);
              return {uscito:fuori,fotogrammi:t,messaggio:document.getElementById('sub').textContent.slice(0,40)}})()""" % (FR, SETUP, dirn))
        # da fuori il muro blocca ancora: si cammina contro il lato più vicino senza entrare
        res['fuori'] = await pg.evaluate("""(async()=>{%s %s const q=g.roofsAt(B.cx,B.cz)[0];let bx=0,bz=0,bd=1e9;for(let i=0;i<q.pts.length;i++){const a=q.pts[i],c=q.pts[(i+1)%%q.pts.length],ex=c[0]-a[0],ez=c[1]-a[1],l2=ex*ex+ez*ez,t=Math.max(0,Math.min(1,((B.cx-a[0])*ex+(B.cz-a[1])*ez)/l2)),x=a[0]+ex*t,z=a[1]+ez*t,d=Math.hypot(B.cx-x,B.cz-z);if(d<bd){bd=d;bx=x;bz=z}}
          const ux=(bx-B.cx)/bd,uz=(bz-B.cz)/bd;p.pos.set(bx+ux*3,0,bz+uz*3);g.setYaw(Math.atan2(-ux,-uz));g.keys.KeyW=true;let entrato=0;for(let i=0;i<150;i++){await fr(1);if(g.roofsAt(p.pos.x,p.pos.z).some(q=>p.pos.y<q.h-.6))entrato++}g.keys.KeyW=false;
          return {fotogrammiDentro:entrato,distanzaDalMuro:+Math.hypot(p.pos.x-bx,p.pos.z-bz).toFixed(2)}})()""" % (FR, SETUP))
        print(json.dumps(res, ensure_ascii=False)); print(errs[:5]); await b.close()
asyncio.run(main())
