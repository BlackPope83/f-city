"""Via Lisbona: attività vere (bar, centro direzionale, centro logistico, Flodraulik…) e le 3 missioni della via.
Uso: python3 tests/lisbona_test.py  (screenshot in shots/lisbona_*.png, stampa [] se non ci sono errori JS)"""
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
        print('attività:', await pg.evaluate("JSON.stringify({biz:__g.LIS.biz.map(b=>b.k),bar:!!__g.LIS.barP,baie:__g.LIS.bays.length,len:Math.round(__g.LIS.len)})"))
        for k in ['cine', 'osteo', 'cd28', 'flo']:
            await pg.evaluate("(()=>{const g=__g,b=g.LIS.biz.find(b=>b.k==='%s'),e=b.e,d=%s;const [x,z]=[e.a[0]+e.t[0]*e.L/2+e.n[0]*d,e.a[1]+e.t[1]*e.L/2+e.n[1]*d];g.player.pos.set(x,0,z);g.setYaw(Math.atan2(-e.n[0],-e.n[1]));g.setPitch(%s);g.setDist(7);%s})()" % (k, 40 if k == 'cd28' else 22, .3 if k == 'cd28' else .12, HIDE))
            await pg.wait_for_timeout(1300); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'lisbona_%s.png' % k))
        res = {}
        # 1) Giro del caffè: vassoio al bar, un salto rovescia una tazzina, poi 4 uffici
        res['caffe'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='caffe');g.player.pos.set(d.pos[0],0,d.pos[1]);await fr(5);
          const Q=g.getMission();if(!Q||Q.def.id!=='caffe')return 'non partita';const m0=g.state.money;const nav0=g.navTarget()[1];
          const it=g.interact.find(i=>Math.hypot(i.x-g.LIS.barP[0],i.z-g.LIS.barP[1])<.1);g.player.pos.set(it.x,0,it.z);await fr(2);it.act();const vassoio=!!g.VRV.carry;
          g.enterExit();const salito=!!g.player.car;g.player.vy=7.2;g.player.ground=false;await fr(40);const dopoSalto=Q.cups;
          for(const c of Q.todo){g.player.pos.set(c.p[0],0,c.p[1]);await fr(4);}
          return {nav0,vassoio,salitoSulMezzo:salito,dopoSalto,fatta:d.done,premio:g.state.money-m0,maniLibere:!g.VRV.carry};})()""" % FRAMES)
        # 2) Manovra in baia: prima di muso (avviso), poi in retromarcia nelle 3 baie
        res['baia'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='baia'),V=g.LIS.van;
          V.pos.set(d.pos[0],0,d.pos[1]);V.vel.set(0,0,0);g.player.pos.copy(V.pos);g.enterExit();if(g.player.car!==V)return 'non salito';const t1=performance.now();while(!g.getMission()&&performance.now()-t1<4000)await fr(1);
          const Q=g.getMission();if(!Q||Q.def.id!=='baia')return 'non partita: '+JSON.stringify({m:Q&&Q.def.id,ex:g.exec.phase,me:g.MENSA.phase,vis:d.mk.visible,dist:Math.hypot(V.pos.x-d.pos[0],V.pos.z-d.pos[1])});const m0=g.state.money;const wait=ms=>new Promise(r=>setTimeout(r,ms));
          const B0=Q.order[0];V.pos.set(B0.p[0],0,B0.p[1]);V.a=B0.a+Math.PI;V.vel.set(0,0,0);await wait(2600);const diMuso=Q.bi;
          for(const B of [...Q.order]){V.pos.set(B.p[0],0,B.p[1]);V.a=B.a;V.vel.set(0,0,0);const t0=performance.now();while(Q.bi<=Q.order.indexOf(B)&&g.getMission()&&performance.now()-t0<8000){V.pos.set(B.p[0],0,B.p[1]);V.a=B.a;V.vel.set(0,0,0);await fr(1);}}
          await fr(3);g.enterExit();return {diMusoNonConta:diMuso===0,fatta:d.done,premio:g.state.money-m0};})()""" % FRAMES)
        # 3) Perdite idrauliche: 5 getti da chiudere a piedi
        res['perdite'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='perdite');g.player.pos.set(d.pos[0],0,d.pos[1]);await fr(5);
          const Q=g.getMission();if(!Q||Q.def.id!=='perdite')return 'non partita';const m0=g.state.money,n=Q.leaks.length,getti=Q.leaks.filter(L=>L.f.t>0).length;
          for(const L of [...Q.leaks]){g.player.pos.set(L.p[0],0,L.p[1]);await fr(2);L.it.act();}
          return {perdite:n,gettiAttivi:getti,fatta:d.done,premio:g.state.money-m0,interazioniRimaste:g.interact.some(i=>Q.leaks.some(L=>L.it===i))};})()""" % FRAMES)
        print(json.dumps(res, ensure_ascii=False))
        await pg.evaluate("(()=>{const g=__g,d=g.missions.find(m=>m.id==='perdite');d.done=false;g.startMission(d);const L=g.getMission().leaks[1];g.player.pos.set(L.p[0]-6,0,L.p[1]-6);g.setYaw(Math.atan2(6,6));g.setPitch(.15);g.setDist(7);%s})()" % HIDE)
        await pg.wait_for_timeout(1500); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'lisbona_perdita.png'))
        print(errs); await b.close()
asyncio.run(main())
