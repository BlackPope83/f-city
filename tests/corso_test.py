"""Corso Stati Uniti: attività vere (Tulipan Inn, uffici del n. 56, Serenissimo Service, armadietto InPosta) e le 3 missioni.
Uso: python3 tests/corso_test.py  (screenshot in shots/corso_*.png, stampa [] se non ci sono errori JS)"""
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
        print('attività:', await pg.evaluate("JSON.stringify({biz:__g.CSU.biz.map(b=>b.k),hotel:!!__g.CSU.hotelP,armadietto:!!__g.CSU.lockerP,auto:!!__g.CSU.car,len:Math.round(__g.CSU.len)})"))
        for k in ['tulip', 'u56', 'seren']:
            await pg.evaluate("(()=>{const g=__g,b=g.CSU.byK('%s'),e=b.e,d=28;const [x,z]=[e.a[0]+e.t[0]*e.L/2+e.n[0]*d,e.a[1]+e.t[1]*e.L/2+e.n[1]*d];g.player.pos.set(x,0,z);g.setYaw(Math.atan2(-e.n[0],-e.n[1]));g.setPitch(.2);g.setDist(10);%s})()" % (k, HIDE))
            await pg.wait_for_timeout(1300); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'corso_%s.png' % k))
        res = {}
        # 1) Navetta del Tulipan: in auto dai 3 ospiti, poi alla reception
        res['navetta'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='navetta'),V=g.CSU.shuttle,A=g.vehicles.find(v=>v.type==='sedan'&&v!==g.CSU.car&&!v.micro);
          A.pos.set(d.pos[0],0,d.pos[1]);A.vel.set(0,0,0);g.player.pos.copy(A.pos);g.enterExit();let conAuto='salito?';if(g.player.car===A){await fr(30);conAuto=g.getMission()?'partita (errore)':'non parte';g.enterExit();}A.pos.set(A.home[0],0,A.home[1]);
          {const T=g.TULIP_CARS[0]||{pos:{x:V.pos.x-1,z:V.pos.z}},dx=V.pos.x-T.pos.x,dz=V.pos.z-T.pos.z,l=Math.hypot(dx,dz)||1;g.player.pos.set(V.pos.x+dx/l*2.5,0,V.pos.z+dz/l*2.5);}g.enterExit();if(g.player.car!==V)return 'non salito';const distParch=Math.round(Math.hypot(V.pos.x-g.CSU.hotelP[0],V.pos.z-g.CSU.hotelP[1]));V.pos.set(d.pos[0],0,d.pos[1]);const t1=performance.now();while(!g.getMission()&&performance.now()-t1<4000)await fr(1);
          const Q=g.getMission();if(!Q||Q.def.id!=='navetta')return 'non partita';const m0=g.state.money,nav0=g.navTarget()[1];
          for(const c of Q.todo){V.pos.set(c.p[0]+2,0,c.p[1]);V.vel.set(0,0,0);await fr(4);}const aBordo=Q.on,nav1=g.navTarget()[1];
          V.pos.set(Q.destP[0]+2,0,Q.destP[1]);V.vel.set(0,0,0);await fr(4);g.enterExit();return {conAuto,tipo:V.type,distParch,nav0,aBordo,nav1,fatta:d.done,premio:g.state.money-m0};})()""" % FRAMES)
        # 2) Pacchi InPosta: niente mezzi, ritiro all'armadietto, 4 consegne a piedi
        res['pacchi'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='pacchi');g.player.pos.set(d.pos[0],0,d.pos[1]);await fr(5);
          const Q=g.getMission();if(!Q||Q.def.id!=='pacchi')return 'non partita';const m0=g.state.money,nav0=g.navTarget()[1];
          const it=g.interact.find(i=>Math.hypot(i.x-g.CSU.lockerP[0],i.z-g.CSU.lockerP[1])<.1);g.player.pos.set(it.x,0,it.z);await fr(2);it.act();const inMano=g.VRV.carryWhat;
          g.enterExit();const salito=!!g.player.car;
          for(const c of Q.todo){g.player.pos.set(c.p[0],0,c.p[1]);await fr(4);}
          return {nav0,inMano,salitoSulMezzo:salito,fatta:d.done,premio:g.state.money-m0,maniLibere:!g.VRV.carry};})()""" % FRAMES)
        # 3) A secco fino all'Eni: a tavoletta finisce la benzina, piano si arriva alle pompe
        res['secco'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='secco'),V=g.CSU.car;
          g.player.pos.set(d.pos[0],0,d.pos[1]);g.enterExit();if(g.player.car!==V)return 'non salito';const t1=performance.now();while(!g.getMission()&&performance.now()-t1<4000)await fr(1);
          let Q=g.getMission();if(!Q||Q.def.id!=='secco')return 'non partita';const f0=V.fuel,nav=g.navTarget()[1];
          V.fuel=0;V.vel.set(0,0,0);const t2=performance.now();while(g.getMission()&&performance.now()-t2<6000)await fr(1);const fallita=!g.getMission()&&!d.done;
          g.enterExit();await fr(3);V.pos.set(d.pos[0],0,d.pos[1]);g.player.pos.copy(V.pos);g.enterExit();const t3=performance.now();while(!g.getMission()&&performance.now()-t3<4000)await fr(1);
          Q=g.getMission();if(!Q)return {f0,nav,fallita,ripartita:false};const m0=g.state.money,P=g.pumps[0];V.pos.set(P.x+1.5,0,P.z);V.vel.set(0,0,0);await fr(5);
          g.enterExit();return {benzinaIniziale:f0,nav,aSeccoFallisce:fallita,fatta:d.done,premio:g.state.money-m0,benzinaDopo:+V.fuel.toFixed(2)};})()""" % FRAMES)
        print(json.dumps(res, ensure_ascii=False))
        print(errs); await b.close()
asyncio.run(main())
