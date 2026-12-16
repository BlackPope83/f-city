"""Modalità caos (easter egg cartoon): si sblocca solo lanciando la palla del BauBot contro la macchinetta Fiscer (peperoncino
gigante → il BauBot lo mangia e sputa fuoco), colleghi che volano come pupazzi e si rialzano, auto che li centra, BauBot che
scoppia e si rimonta, ketchup e senape, Radio Kaboom; rifacendo il lancio (bottiglia d'acqua) si spegne. Mobile: il contatore
non copre il personaggio. Uso: python3 tests/caos_test.py (screenshot in shots/caos_*.png)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip']) document.getElementById(id).classList.remove('on');"
FR = "const fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});"
# lancia la palla contro la macchinetta da 5 m e simula finché la sequenza finisce
THROW = """const g=__g,p=g.player,B=g.BB,b=B.ball,V=g.VEND_M,fx=Math.cos(20.6*Math.PI/180),fz=Math.sin(20.6*Math.PI/180);if(p.car){p.car.vel.set(0,0,0);g.enterExit()}
  p.pos.set(V.x+fx*5,0,V.z+fz*5);p.yaw=Math.atan2(-fx,-fz);g.setYaw(p.yaw);g.setPitch(.15);b.st='hand';await fr(3);p.pos.set(V.x+fx*5,0,V.z+fz*5);p.yaw=Math.atan2(-fx,-fz);await fr(1);g.bbUpdate(1/30);const prima=g.CAOS.on;g.bbThrow();const fasi=[];let t=0;
  for(;t<3000;t++){g.bbUpdate(1/30);g.caosUpdate(1/30);const f=g.CAOS.unl&&g.CAOS.unl.ph;if(f&&fasi[fasi.length-1]!==f)fasi.push(f);if(!g.CAOS.unl&&fasi.length&&g.CAOS.on!==prima)break;if(!fasi.length&&t>200)break}"""
async def page(b, vp, mobile=False):
    ctx = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile); pg = await ctx.new_page()
    if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
    await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
    await pg.goto(GAME + '#debug'); await pg.wait_for_function('window.__g', timeout=30000)
    await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur()"); await pg.wait_for_function('__g.state.started'); await pg.wait_for_timeout(1500)
    return ctx, pg
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []; ctx, pg = await page(b, {'width': 1100, 'height': 650}); pg.on('pageerror', lambda e: errs.append(str(e)))
        res = {}
        # spenta all'inizio e nessun indizio a schermo; il vecchio codice da tastiera non fa niente
        res['inizio'] = await pg.evaluate("""(async()=>{%s for(const k of 'kaboom')document.dispatchEvent(new KeyboardEvent('keydown',{key:k,code:'Key'+k.toUpperCase(),bubbles:true}));for(const k of 'kaboom')document.dispatchEvent(new KeyboardEvent('keyup',{key:k,code:'Key'+k.toUpperCase(),bubbles:true}));await fr(5);
          return {caos:__g.CAOS.on,contatoreVisibile:getComputedStyle(document.getElementById('caos')).display!=='none',testoCaosNellaPagina:document.body.innerText.toLowerCase().includes('caos')}})()""" % FR)
        res['sblocco'] = await pg.evaluate("(async()=>{%s %s return {fasi,secondi:+(t/30).toFixed(1),caos:g.CAOS.on,radio:document.getElementById('radio').textContent,contatore:document.getElementById('caos').textContent,palla:b.st}})()" % (FR, THROW))
        await pg.evaluate("(async()=>{%s const g=__g,B=g.BB,p=g.player;B.st='sit';B.t=99;p.pos.set(B.pos.x+Math.sin(B.yaw)*5+2,0,B.pos.z+Math.cos(B.yaw)*5);g.setYaw(Math.atan2(B.pos.x-p.pos.x,B.pos.z-p.pos.z)+.25);g.setDist(6);B.ball.st='held';g.CAOS.unl={ph:'fx',t:2,water:false};await fr(12)})()" % FR)
        await pg.evaluate(HIDE); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'caos_fuoco.png'))
        await pg.evaluate("(async()=>{%s const g=__g;for(let i=0;i<80;i++){g.bbUpdate(1/30);g.caosUpdate(1/30)}g.BB.ball.st='mouth';if(!g.CAOS.on)g.caosToggle()})()" % FR)
        # calcio volante a un collega: vola, rimbalza, sta giù con le stelline, si rialza e protesta
        res['calcio'] = await pg.evaluate("""(async()=>{%s const g=__g,p=g.player;const n=g.NPCS.find(n=>n.mode==='wander'&&!n.fly);p.pos.set(n.pos.x,0,n.pos.z-1.2);p.yaw=0;g.setYaw(0);n.dodge.set(0,0,0);n0=g.CAOS.n;
          const ok=g.caosKick(p);const fasi=[];let maxY=0,t=0;for(;t<400;t++){await fr(1);if(n.fly){if(fasi[fasi.length-1]!==n.fly.ph)fasi.push(n.fly.ph);maxY=Math.max(maxY,n.fly.y)}else if(fasi.length)break;if(t===14){g.setYaw(1.2);g.setDist(7)}if(t===14){}}
          const splat=g.CAOS.splats.filter(s=>s.m.visible).length;return {colpito:ok,fasi,altezzaMax:+maxY.toFixed(1),rialzato:!n.fly,fumetto:!!n.bubble,macchie:splat,distruzioni:g.CAOS.n}})()""".replace('n0=', 'window.n0=') % FR)
        # screenshot di un collega in volo
        await pg.evaluate("(async()=>{%s const g=__g,p=g.player;const n=g.NPCS.find(n=>!n.fly&&n.mode==='wander');p.pos.set(n.pos.x-4,0,n.pos.z-4);g.setYaw(Math.atan2(n.pos.x-p.pos.x,n.pos.z-p.pos.z));g.setDist(6);g.setPitch(.2);g.caosLaunch(n,1.5,1.5,9);await fr(8)})()" % FR)
        await pg.evaluate(HIDE); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'caos_volo.png'))
        # in auto contro un collega: niente schivata, vola via
        res['auto'] = await pg.evaluate("""(async()=>{%s const g=__g,p=g.player;await fr(60);const n=g.NPCS.find(n=>n.mode==='wander'&&!n.fly);const v=g.vehicles.find(o=>!o.micro&&o.type==='sedan'&&o!==g.CSU.car);
          const a=0;v.pos.set(n.pos.x,0,n.pos.z-9);v.a=a;v.mesh.position.copy(v.pos);p.pos.copy(v.pos);g.enterExit();if(p.car!==v)return 'non salito';v.vel.set(0,0,11);let volato=false;
          for(let i=0;i<60&&!volato;i++){v.vel.set(Math.sin(v.a)*11,0,Math.cos(v.a)*11);n.pos.set(v.pos.x,0,v.pos.z+2.2);await fr(1);if(n.fly)volato=true}v.vel.set(0,0,0);g.enterExit();return {volato}})()""" % FR)
        # BauBot: tassello esplosivo → si gonfia, scoppia, sparisce e si rimonta
        res['baubot'] = await pg.evaluate("""(async()=>{%s const g=__g,B=g.BB,p=g.player;await fr(5);p.pos.set(B.pos.x+Math.sin(B.yaw)*1.8,0,B.pos.z+Math.cos(B.yaw)*1.8);p.yaw=B.yaw+Math.PI;B.st='sit';B.t=5;
          g.bbFeed();const fasi=[];let maxS=1;for(let i=0;i<300;i++){g.bbUpdate(1/30);g.caosUpdate(1/30);if(B.boom&&fasi[fasi.length-1]!==B.boom.ph)fasi.push(B.boom.ph);maxS=Math.max(maxS,B.m.scale.x);if(!B.boom&&fasi.length)break}
          return {fasi,gonfiato:+maxS.toFixed(2),visibile:B.m.visible,scala:+B.m.scale.x.toFixed(2)}})()""" % FR)
        # spegnimento: di nuovo la palla sulla macchinetta → bottiglia d'acqua
        res['spegni'] = await pg.evaluate("(async()=>{%s %s return {fasi,acqua:true,caos:g.CAOS.on,radio:document.getElementById('radio').textContent,contatoreVisibile:getComputedStyle(document.getElementById('caos')).display!=='none'}})()" % (FR, THROW))
        # a caos spento i colleghi tornano a schivare e il calcio non li lancia
        res['spento'] = await pg.evaluate("(()=>{const g=__g,p=g.player;const n=g.NPCS.find(n=>n.mode==='wander'&&!n.fly);p.pos.set(n.pos.x,0,n.pos.z-1.2);p.yaw=0;const r=g.CAOS.on?g.caosKick(p):false;return {lanciato:!!n.fly||r}})()")
        await ctx.close()
        for name, vp in [('verticale', {'width': 390, 'height': 844}), ('orizzontale', {'width': 844, 'height': 390})]:
            ctx, pg = await page(b, vp, True); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.evaluate("(async()=>{%s __g.caosToggle();await fr(20)})()" % FR); await pg.evaluate(HIDE); await pg.wait_for_timeout(300)
            res['mobile_' + name] = await pg.evaluate("""(()=>{const g=__g,c=g.camera,v=new g.THREE.Vector3(),box=new g.THREE.Box3().setFromObject(g.player.mesh),pts=[];for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z]){v.set(x,y,z).project(c);pts.push([(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight])}
              const P=[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1])),Math.max(...pts.map(p=>p[0])),Math.max(...pts.map(p=>p[1]))];const R=document.getElementById('caos').getBoundingClientRect();
              const hit=id=>{const Q=document.getElementById(id).getBoundingClientRect();return Q.width>0&&Q.right>R.left&&Q.left<R.right&&Q.bottom>R.top&&Q.top<R.bottom};
              return {contatore:[R.left,R.top,R.right,R.bottom].map(Math.round),copreIlPersonaggio:R.right>P[0]&&R.left<P[2]&&R.bottom>P[1]&&R.top<P[3],sovrapposto:['radar','lbBtn','energy','stars','money'].filter(id=>document.getElementById(id)&&hit(id))}})()""")
            await pg.screenshot(path=os.path.join(ROOT, 'shots', 'caos_mob_' + name + '.png')); await ctx.close()
        print(json.dumps(res, ensure_ascii=False, indent=1)); print(errs[:5]); await b.close()
asyncio.run(main())
