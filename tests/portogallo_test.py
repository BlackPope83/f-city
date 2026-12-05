"""Via Portogallo: centro all'ingrosso del civico 11 (negozi, snack bar, capannoni ricalcati dalla foto aerea) e le 3 missioni.
Uso: python3 tests/portogallo_test.py  (screenshot in shots/portogallo_*.png, stampa [] se non ci sono errori JS)"""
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
        print('attività:', await pg.evaluate("JSON.stringify({biz:__g.VPO.biz.map(b=>b.k),capannoniAggiunti:__g.MAP_BX,albero:!!__g.VPO.treeP,bar:!!__g.VPO.barP,furgone:!!__g.VPO.van,len:Math.round(__g.VPO.len)})"))
        for k in ['brevis', 'pavone', 'bar', 'moda']:
            await pg.evaluate("(()=>{const g=__g,b=g.VPO.byK('%s'),e=b.e,d=%s,u=b.at?e.L/2:e.L*(b.u||.5);const [x,z]=[e.a[0]+e.t[0]*u+e.n[0]*d,e.a[1]+e.t[1]*u+e.n[1]*d];g.player.pos.set(x,0,z);g.setYaw(Math.atan2(-e.n[0],-e.n[1]));g.setPitch(.2);g.setDist(9);%s})()" % (k, 16 if k == 'bar' else 24, HIDE))
            await pg.wait_for_timeout(1300); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'portogallo_%s.png' % k))
        res = {}
        # 1) La lista dei grossisti: 5 negozi a piedi, un salto con 3 scatole ne fa cadere una, poi la cassa
        res['spesa'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='spesa');g.player.pos.set(d.pos[0],0,d.pos[1]);await fr(5);
          const Q=g.getMission();if(!Q||Q.def.id!=='spesa')return 'non partita';const m0=g.state.money,nav0=g.navTarget()[1];
          g.enterExit();const salito=!!g.player.car;
          for(const c of Q.list.slice(0,3)){g.player.pos.set(c.p[0],0,c.p[1]);await fr(4);}
          g.player.pos.set(Q.cassa[0]+30,0,Q.cassa[1]+30);g.player.vy=7.2;g.player.ground=false;await fr(40);const dopoSalto=Q.list.filter(c=>c.got).length;
          for(const c of Q.list){if(c.got)continue;g.player.pos.set(c.p[0],0,c.p[1]);await fr(4);}
          const nav1=g.navTarget()[1];g.player.pos.set(Q.cassa[0],0,Q.cassa[1]);await fr(4);
          return {lista:Q.list.map(c=>c.item),nav0,salitoSulMezzo:salito,dopoSalto,nav1,fatta:d.done,premio:g.state.money-m0,maniLibere:!g.VRV.carry};})()""" % FRAMES)
        # 2) Addobbi in fuga: le palline rotolano, si prendono, poi E all'albero
        res['addobbi'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='addobbi');g.player.pos.set(d.pos[0],0,d.pos[1]);await fr(5);
          const Q=g.getMission();if(!Q||Q.def.id!=='addobbi')return 'non partita';const m0=g.state.money,p0=Q.balls.map(B=>[B.x,B.z]);
          g.player.pos.set(d.pos[0]+200,0,d.pos[1]+200);await fr(30);const rotolano=Q.balls.filter((B,k)=>Math.hypot(B.x-p0[k][0],B.z-p0[k][1])>.5).length;
          const it=g.interact.find(i=>Math.hypot(i.x-g.VPO.treeP[0],i.z-g.VPO.treeP[1])<.1);it.act();const presto=Q===g.getMission();
          for(const B of Q.balls){g.player.pos.set(B.x,0,B.z);await fr(2);}const prese=Q.caught,nav=g.navTarget()[1];
          g.player.pos.set(it.x+3,0,it.z+3);await fr(2);it.act();await fr(2);
          return {rotolano,primaDiPrenderleNonFinisce:presto,prese,nav,fatta:d.done,premio:g.state.money-m0,alberoAcceso:!!g.VPO.lit};})()""" % FRAMES)
        # 3) Fiori freschi: un urto toglie freschezza, poi le 3 consegne col furgone
        res['fiori'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='fiori'),V=g.VPO.van;
          g.player.pos.set(d.pos[0],0,d.pos[1]);g.enterExit();if(g.player.car!==V)return 'non salito';const t1=performance.now();while(!g.getMission()&&performance.now()-t1<4000)await fr(1);
          const Q=g.getMission();if(!Q||Q.def.id!=='fiori')return 'non partita';const m0=g.state.money,nav=g.navTarget()[1];
          V.bumps=(V.bumps||0)+1;await fr(3);const dopoUrto=Math.round(Q.fresh);
          for(const c of Q.todo){V.pos.set(c.p[0]+1,0,c.p[1]);V.vel.set(0,0,0);await fr(4);}
          g.enterExit();return {nav,dopoUrto,fatta:d.done,premio:g.state.money-m0};})()""" % FRAMES)
        print(json.dumps(res, ensure_ascii=False))
        print(errs); await b.close()
asyncio.run(main())
