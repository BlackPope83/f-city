"""Mezzi parcheggiati guidabili: furgoni del distributore Eni, trattori stradali del F.lli Rigatto, auto degli ospiti
del Tulipan Inn. Per ciascuno: sali (E), accelera, controlla che si muova; screenshot del camion in movimento.
Poi un trattore aggancia un semirimorchio in retromarcia, lo traina in curva e lo sgancia con G.
Uso: python3 tests/parked_test.py  (screenshot in shots/parked_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip']) document.getElementById(id).classList.remove('on');"
DRIVE = """(async(list,i)=>{const g=__g,p=g.player,v=g[list][i];if(!v)return null;const fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});
  if(p.car){p.car.vel.set(0,0,0);g.enterExit();}await fr(3);const s=Math.sin(v.a),c=Math.cos(v.a);p.pos.set(v.pos.x+c*(v.wid/2+.8),0,v.pos.z-s*(v.wid/2+.8));await fr(3);g.enterExit();await fr(3);
  const dentro=p.car===v,x0=v.pos.clone();g.keys.KeyW=true;await fr(60);g.keys.KeyW=false;const dist=v.pos.distanceTo(x0);
  return {nome:v.name,tipo:v.type,dentro,spostamento:+dist.toFixed(1),ruote:v.mesh.userData.wheels.length}})"""

TRAILER = """(async(i,road)=>{const g=__g,p=g.player,fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});
  if(p.car){p.car.vel.set(0,0,0);g.enterExit();}await fr(3);const t=g.TRAILERS[i],v=g.RIG_TRUCKS[0],T=g.TRL,s=Math.sin(t.a),c=Math.cos(t.a);
  const K=[t.pos.x+s*T.KP,t.pos.z+c*T.KP];v.pos.set(K[0]+s*(3-T.FW),0,K[1]+c*(3-T.FW));v.a=t.a;v.vel.set(0,0,0);v.mesh.position.copy(v.pos);
  p.pos.set(v.pos.x+Math.cos(v.a)*2.2,0,v.pos.z-Math.sin(v.a)*2.2);await fr(2);g.enterExit();if(p.car!==v)return 'non salito: '+(p.car&&p.car.name)+' '+JSON.stringify([v.pos,t.pos,t.a,p.pos]);
  g.keys.KeyS=true;const t0=performance.now();while(!v.trailer&&performance.now()-t0<6000)await fr(1);g.keys.KeyS=false;const agganciato=v.trailer===t;
  let r0=0;if(road){const G=g.VRV_GATES[2];v.a=Math.atan2(G.t[0],G.t[1]);v.pos.set(G.x,0,G.z);v.vel.set(0,0,0);t.a=v.a;t.pos.set(G.x+Math.sin(v.a)*(T.FW-T.KP),0,G.z+Math.cos(v.a)*(T.FW-T.KP));await fr(3);}const a0=t.a,x0=t.pos.clone();g.keys.KeyW=true;await fr(90);g.keys.KeyD=true;await fr(35);g.keys.KeyD=false;g.keys.KeyW=false;r0=+Math.hypot(v.vel.x,v.vel.z).toFixed(1);
  const F=[v.pos.x+Math.sin(v.a)*T.FW,v.pos.z+Math.cos(v.a)*T.FW],K2=[t.pos.x+Math.sin(t.a)*T.KP,t.pos.z+Math.cos(t.a)*T.KP];
  const r={velocita:r0,nome:t.name,agganciato,trainato:+t.pos.distanceTo(x0).toFixed(1),giroRimorchio:+Math.abs(t.a-a0).toFixed(2),pernoSullaRalla:+Math.hypot(F[0]-K2[0],F[1]-K2[1]).toFixed(2),angoloTrattoreRimorchio:+Math.abs(Math.atan2(Math.sin(v.a-t.a),Math.cos(v.a-t.a))).toFixed(2)};
  return r})"""
BRAKE = """(async()=>{const g=__g,fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});g.keys.Space=true;await fr(60);g.keys.Space=false;window.__t=g.player.car.trailer;window.__tp=__t.pos.clone()})()"""
UNHOOK = """(async()=>{const g=__g,v=g.player.car,t=__t,fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});const sganciato=!v.trailer&&!t.hooked;const tp=t.pos.clone();
  g.keys.KeyW=true;await fr(40);g.keys.KeyW=false;return {sganciato,rimorchioFermo:+t.pos.distanceTo(tp).toFixed(2),collisione:!!t.poly,camionVia:+v.pos.distanceTo(tp).toFixed(1)}})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        ctx = await b.new_context(viewport={'width': 1100, 'height': 650}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_function('window.__g', timeout=30000)
        await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();" + HIDE)
        await pg.wait_for_timeout(1500)
        res = {'conteggi': await pg.evaluate("({eni:__g.ENI_VANS.length,rigatto:__g.RIG_TRUCKS.length,tulip:__g.TULIP_CARS.length})")}
        for lst in ['ENI_VANS', 'TULIP_CARS', 'RIG_TRUCKS']:
            res[lst] = await pg.evaluate(DRIVE + f"('{lst}',0)")
            if lst == 'RIG_TRUCKS':
                await pg.evaluate("__g.keys.KeyW=true"); await pg.wait_for_timeout(500); await pg.evaluate(HIDE)
                await pg.screenshot(path=os.path.join(ROOT, 'shots', 'parked_truck.png')); await pg.evaluate("__g.keys.KeyW=false")
        res['rimorchi'] = await pg.evaluate("__g.TRAILERS.map(t=>t.name)")
        res['aggancio'] = await pg.evaluate(TRAILER + "(__g.TRAILERS.findIndex(t=>t.name.includes('Rigatto')),true)")
        await pg.evaluate("(()=>{const g=__g;if(g.player.car)g.setYaw(g.player.car.a+Math.PI-1.3);g.setDist(16)})()"); await pg.wait_for_timeout(400); await pg.evaluate(HIDE)
        await pg.screenshot(path=os.path.join(ROOT, 'shots', 'parked_trailer.png'))
        await pg.evaluate(BRAKE); print(await pg.evaluate("[__g.player.car.type, !!__g.player.car.trailer, Math.hypot(__g.player.car.vel.x,__g.player.car.vel.z), document.activeElement.tagName]")); await pg.keyboard.press('KeyG'); await pg.wait_for_timeout(300); print(await pg.evaluate("document.getElementById('sub').textContent"))
        res['sgancio'] = await pg.evaluate(UNHOOK)
        res['agganciofiscer'] = await pg.evaluate(TRAILER + "(__g.TRAILERS.findIndex(t=>t.name.includes('Fiscer')))")
        await ctx.close()
        # mobile verticale: pulsante Aggancia vicino al rimorchio, Sgancia una volta agganciato
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_function('window.__g', timeout=30000)
        await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();" + HIDE); await pg.wait_for_timeout(1500)
        BTNS = "[...document.querySelectorAll('#btns button')].filter(b=>b.style.display!=='none').map(b=>b.textContent)"
        near = await pg.evaluate("""(async()=>{const g=__g,p=g.player,fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});const t=g.TRAILERS.find(t=>t.name.includes('Rigatto')),v=g.RIG_TRUCKS[0],T=g.TRL,s=Math.sin(t.a),c=Math.cos(t.a);
          v.pos.set(t.pos.x+s*(T.KP-T.FW+1.8),0,t.pos.z+c*(T.KP-T.FW+1.8));v.a=t.a;v.mesh.position.copy(v.pos);p.pos.set(v.pos.x+Math.cos(v.a)*2.2,0,v.pos.z-Math.sin(v.a)*2.2);await fr(2);g.enterExit();await fr(5);return %s})()""" % BTNS)
        await pg.evaluate("(()=>{const b=[...document.querySelectorAll('#btns button')].find(b=>b.textContent==='Aggancia');b.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,cancelable:true}));b.dispatchEvent(new TouchEvent('touchend',{bubbles:true}))})()")
        await pg.wait_for_timeout(500); await pg.evaluate(HIDE)
        res['mobile'] = {'vicino': near, 'agganciato': await pg.evaluate("!!__g.player.car.trailer"), 'pulsanti': await pg.evaluate(BTNS)}
        await pg.screenshot(path=os.path.join(ROOT, 'shots', 'parked_mobile.png'))
        print(json.dumps(res, ensure_ascii=False)); print(errs[:5])
        await b.close()
asyncio.run(main())
