"""Noleggio su pedane, Gommista Brumasarello con monster truck da finire e campi di Spazio 21 (padel e beach volley).
Uso: python3 tests/spazio21_test.py   (screenshot in shots/s21_*.png, stampa i controlli e [] se non ci sono errori JS)"""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
SHOT = lambda n: os.path.join(ROOT, 'shots', 's21_' + n + '.png')
HIDE = "for (const id of ['help','sub','big']) document.getElementById(id).classList.remove('on');"
# giocatore automatico: va verso la palla e colpisce quando è a portata
AUTO = """(()=>{const g=__g,S=g.SPORT;window.__rally={hits:0,npcHits:0,max:0,cur:0};let last=S.last;
  const tick=()=>{if(!S.on){window.__rally.done=true;return;}const b=S.ball.p,p=g.player.pos,c=S.c;
    if(S.last!==last){if(S.last===0)window.__rally.hits++;else window.__rally.npcHits++;window.__rally.cur++;window.__rally.max=Math.max(window.__rally.max,window.__rally.cur);last=S.last;}
    if(S.state==='point')window.__rally.cur=0;
    if(S.state==='serve'&&S.server===0)g.sportSwing();
    else if(S.state==='play'&&S.last===1&&b.z>c.z){const tx=b.x,tz=Math.max(b.z,c.z+.6);const d=Math.hypot(tx-p.x,tz-p.z);if(d>.3&&Math.random()<.9){p.x+=(tx-p.x)/d*Math.min(d,.18);p.z+=(tz-p.z)/d*Math.min(d,.18);}
      if(Math.hypot(b.x-p.x,b.z-p.z)<1.5&&b.y<2.2&&(c.kind==='volley'||S.bounces===1))g.sportSwing();}
    requestAnimationFrame(tick)};tick();})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
        os.makedirs(os.path.join(ROOT, 'shots'), exist_ok=True)
        await pg.evaluate("(()=>{document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();})()")
        print('noleggio:', await pg.evaluate("(()=>{const g=__g;const m=g.vehicles.filter(v=>v.padY);return {pedane:g.PADS.length,mezziSullePedane:m.length,tipi:[...new Set(m.map(v=>v.type))].join(','),altezza:m.map(v=>v.pos.y).join(',').slice(0,20)}})()"))
        # 1. noleggio: pedane e cartelloni
        await pg.evaluate("(()=>{const g=__g;g.player.pos.set(417,0,27);g.player.yaw=0;g.setYaw(0);g.setDist(9);g.setPitch(.22);})()")
        await pg.wait_for_timeout(1500); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('noleggio'))
        # salire su un mezzo dalla pedana e riportarlo a casa: resta sulla pedana
        print('pedana:', await pg.evaluate("(()=>{const g=__g;const v=g.vehicles.find(v=>v.padY);g.player.pos.set(v.pos.x,0,v.pos.z-1.5);g.enterExit();const ok=g.player.car===v;g.enterExit();v.pos.set(500,0,0);g.resetVehicle(v);return {salito:ok,yDopoReset:v.pos.y}})()"))
        # 2. officina gommista
        await pg.evaluate("(()=>{const g=__g;const q=g.GW(334,24);g.player.pos.set(q[0],0,q[1]);g.player.yaw=-Math.PI/2-.2639;g.setYaw(-Math.PI/2-.35-.2639);g.setDist(10);g.setPitch(.25);})()")
        await pg.wait_for_timeout(1500); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('gommista'))
        print('monster prima:', await pg.evaluate("(()=>{const g=__g;return {inVeicoli:g.vehicles.includes(g.GOM.truck),ruoteVisibili:g.GOM.truck.mesh.userData.wheels.filter(w=>w.m.visible).length}})()"))
        # prova a salirci senza ruote: niente
        print('salire senza ruote:', await pg.evaluate("(()=>{const g=__g,t=g.GOM.truck;g.player.pos.set(t.pos.x,0,t.pos.z-2.6);g.enterExit();const r=g.player.car&&g.player.car.type;if(g.player.car)g.enterExit();return r||'no'})()"))
        # prende le gomme dallo scaffale con E e le monta sui 4 mozzi
        for i in range(4):
            await pg.evaluate("(()=>{const g=__g;const q=g.GW(g.GOM.x0+2.6,g.GOM.z0+2.4);g.player.pos.set(q[0],0,q[1]);})()"); await pg.wait_for_timeout(200)
            await pg.keyboard.press('KeyE'); await pg.wait_for_timeout(400)
            if i == 0:
                await pg.evaluate("(()=>{const g=__g,h=g.GOM.hubs[0];g.player.pos.set(h.x+.6,0,h.z-.8);g.player.yaw=0;g.setYaw(Math.PI*.8);g.setDist(5);g.setPitch(.25);})()")
                await pg.wait_for_timeout(900); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('gomma'))
            await pg.evaluate("(i=>{const g=__g,h=g.GOM.hubs[i];g.player.pos.set(h.x,0,h.z);})(" + str(i) + ")"); await pg.wait_for_timeout(200)
            await pg.keyboard.press('KeyE'); await pg.wait_for_timeout(400)
        print('monster dopo:', await pg.evaluate("(()=>{const g=__g;return {montate:g.GOM.n,pronto:g.GOM.done,inVeicoli:g.vehicles.includes(g.GOM.truck),ruoteVisibili:g.GOM.truck.mesh.userData.wheels.filter(w=>w.m.visible).length}})()"))
        await pg.evaluate("(()=>{const g=__g,t=g.GOM.truck;g.player.pos.set(t.pos.x,0,t.pos.z-2.8);g.enterExit();g.setYaw(t.a+.6);g.setPitch(.2);})()")
        await pg.keyboard.down('KeyW'); await pg.wait_for_timeout(2500); await pg.keyboard.up('KeyW')
        await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('monster'))
        print('guida monster:', await pg.evaluate("(()=>{const g=__g,v=g.player.car;return v?{mezzo:v.name,spostato:+Math.hypot(v.pos.x-v.home[0],v.pos.z-v.home[1]).toFixed(1)}:'non a bordo'})()"))
        await pg.evaluate("(()=>{const v=__g.player.car;if(v){v.vel.set(0,0,0);__g.enterExit();}})()")
        # 3. Spazio 21: vista dall'alto
        await pg.evaluate("(()=>{const g=__g;g.player.pos.set(472,0,104);g.player.yaw=Math.PI;g.setYaw(Math.PI);g.setDist(30);g.setPitch(.75);})()")
        await pg.wait_for_timeout(1500); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('campi'))
        # 4. partita di padel (giocatore automatico)
        for ci, name, secs in [(0, 'padel', 70), (2, 'volley', 60)]:
            await pg.evaluate("(i=>{const g=__g,c=g.COURTS[i];g.player.pos.set(c.x+3,0,c.z+c.L+3);g.player.yaw=0;g.setYaw(0);})(" + str(ci) + ")"); await pg.wait_for_timeout(200)
            away = await pg.evaluate("(i=>__g.sportLook(__g.COURTS[i]))(" + str(ci) + ")")
            await pg.evaluate("(i=>{const g=__g,c=g.COURTS[i],n=c.npc.pos;const a=Math.atan2(n.x-g.player.pos.x,n.z-g.player.pos.z);g.player.yaw=a;g.setYaw(a);})(" + str(ci) + ")"); await pg.wait_for_timeout(300)
            print(name, 'guardando altrove:', away, '· guardando ' + await pg.evaluate("__g.COURTS[" + str(ci) + "].rival") + ':', await pg.evaluate("document.getElementById('prompt').innerText"))
            await pg.keyboard.press('KeyE'); await pg.wait_for_timeout(300)
            on = await pg.evaluate("__g.SPORT.on")
            if not on: print('non avviata:', await pg.evaluate("(()=>({sub:document.getElementById('sub').textContent,pos:[__g.player.pos.x,__g.player.pos.z],car:!!__g.player.car,mission:__g.getMission()&&__g.getMission().def.id}))()"))
            await pg.evaluate("__g.setDist(7);__g.setPitch(.3)")
            await pg.evaluate(AUTO)
            shot = False
            for t in range(secs):
                await pg.wait_for_timeout(1000)
                st = await pg.evaluate("(()=>{const S=__g.SPORT;return {on:S.on,state:S.state,score:S.score.join('-'),...window.__rally}})()")
                if not shot and st['state'] == 'play' and st['cur'] >= 1:
                    await pg.evaluate(HIDE); await pg.screenshot(path=SHOT(name)); shot = True
                if not st['on']: break
            if not shot: await pg.evaluate(HIDE); await pg.screenshot(path=SHOT(name))
            print(name + ':', {'avviata': on, **st, 'soldi': await pg.evaluate("__g.state.money")})
            await pg.evaluate("__g.SPORT.on&&__g.sportEnd(null)")
        # Q per uscire
        await pg.evaluate("(()=>{const g=__g,c=g.COURTS[1];g.sportStart(c);})()"); await pg.wait_for_timeout(300)
        await pg.keyboard.press('KeyQ'); await pg.wait_for_timeout(400)
        print('Q esce:', await pg.evaluate("!__g.SPORT.on"))
        print(errs); await b.close()
asyncio.run(main())
