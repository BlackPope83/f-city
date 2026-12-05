"""Viale della Regione Veneto: attività vere (Rarì, Fop, B&M, F.lli Rigatto, 4Pi) e le 3 missioni della via.
Uso: python3 tests/viale_test.py  (screenshot in shots/viale_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip','veh']) document.getElementById(id).classList.remove('on');"
FRAMES = "const fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f);});"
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
        print('attività:', await pg.evaluate("JSON.stringify(__g.VRV.biz.map(b=>[b.k,b.front.map(Math.round)]))"))
        for k in ['riri', 'fop', 'bm', 'rig', '4pi']:
            await pg.evaluate("(()=>{const g=__g,b=g.VRV.biz.find(b=>b.k==='%s'),e=b.e,d=%s;const [x,z]=[e.a[0]+e.t[0]*e.L/2+e.n[0]*d,e.a[1]+e.t[1]*e.L/2+e.n[1]*d];g.player.pos.set(x,0,z);g.setYaw(Math.atan2(-e.n[0],-e.n[1]));g.setPitch(.12);g.setDist(7);%s})()" % (k, 30 if k == 'rig' else 22, HIDE))
            await pg.wait_for_timeout(1300); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'viale_%s.png' % k))
        res = {}
        # 1) Gran Premio del Viale: a bordo di un'auto, passaggio sotto le 8 porte in ordine
        res['viale'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='viale'),v=g.vehicles.find(v=>v.type==='sedan')||g.vehicles[0];
          v.pos.set(d.pos[0],0,d.pos[1]);v.vel.set(0,0,0);g.player.pos.copy(v.pos);g.enterExit();if(g.player.car!==v)return 'non salito';await fr(5);
          const m0=g.state.money;if(!g.getMission()||g.getMission().def.id!=='viale')return 'non partita';const nav=g.navTarget();
          for(const a of g.VRV_GATES){v.pos.set(a.x,0,a.z);v.vel.set(0,0,0);await fr(4);}
          await fr(3);g.enterExit();return {nav:nav&&nav[1],fatta:d.done,premio:g.state.money-m0};})()""" % FRAMES)
        # 2) Ricambi per il Rigatto: a piedi, 3 scatole da Fop all'officina
        res['ricambi'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='ricambi');g.player.pos.set(d.pos[0],0,d.pos[1]);await fr(5);
          const M=g.getMission();if(!M||M.def.id!=='ricambi')return 'non partita';const [pick,drop]=M.its;const m0=g.state.money;const log=[];
          g.player.pos.set(pick.x,0,pick.z);await fr(2);g.enterExit();log.push(g.player.car?'salito con la scatola!':'niente mezzi con la scatola');
          for(let k=0;k<3;k++){g.player.pos.set(pick.x,0,pick.z);pick.act();log.push(g.navTarget()[1]);g.player.pos.set(drop.x,0,drop.z);drop.act();await fr(2);}
          return {log,fatta:d.done,premio:g.state.money-m0,interazioniRimaste:g.interact.includes(pick)};})()""" % FRAMES)
        await pg.evaluate("(()=>{const g=__g,b=g.VRV.biz.find(b=>b.k==='rig');g.player.pos.set(b.bay[0],0,b.bay[1]);g.setYaw(Math.atan2(b.e.n[0],b.e.n[1]));g.setPitch(.25);g.setDist(9);%s})()" % HIDE)
        await pg.wait_for_timeout(1200); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'viale_camion.png'))
        # 3) Giro clienti: fermarsi davanti alle 6 attività
        res['clienti'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='clienti');g.player.pos.set(d.pos[0],0,d.pos[1]);await fr(5);
          const M=g.getMission();if(!M||M.def.id!=='clienti')return 'non partita';const m0=g.state.money,n=M.todo.length;
          for(const c of M.todo){g.player.pos.set(c.p[0],0,c.p[1]);await fr(4);}
          return {tappe:n,fatta:d.done,premio:g.state.money-m0};})()""" % FRAMES)
        print(json.dumps(res, ensure_ascii=False))
        # porta del GP vista dalla strada
        await pg.evaluate("(()=>{const g=__g,d=g.missions.find(m=>m.id==='viale');d.done=false;g.startMission(d);const a=g.VRV_GATES[0];g.player.pos.set(a.x-a.t[0]*14,0,a.z-a.t[1]*14);g.setYaw(Math.atan2(a.t[0],a.t[1]));g.setPitch(.2);g.setDist(7);%s})()" % HIDE)
        await pg.wait_for_timeout(1300); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'viale_gp.png'))
        print(errs); await b.close()
asyncio.run(main())
