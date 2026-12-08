"""Pista da motocross nel campo tra l'Eni e il Centro Porsche: tracciato tutto dentro il campo, terreno modellato
(whoops, tabletop, doppio salto, curve paraboliche), moto da cross, monster truck e auto che saltano, pozzanghere che
frenano e sporcano, schizzi di fango, giro cronometrato. Uso: python3 tests/mx_test.py (screenshot in shots/mx_*.png)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip']) document.getElementById(id).classList.remove('on');"
FR = "const fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});"
GET = {'moto': "g.MX.motos[0]", 'sedan': "g.vehicles.find(o=>o.type==='sedan'&&o!==g.CSU.car&&!o.micro)",
       'monster': "(()=>{const v=g.GOM.truck;if(!g.vehicles.includes(v)){for(const w of v.mesh.userData.wheels)w.m.visible=true;for(const s of g.GOM.stands)s.visible=false;g.vehicles.push(v);}return v})()"}
RIDE = """(async(kind,shot)=>{const g=__g,p=g.player;%s
  if(p.car){p.car.vel.set(0,0,0);g.enterExit();await fr(2);}const v=%%s,M=g.MX,s0=M.tab-14,q=M.S[s0];
  v.pos.set(q.x,0,q.z);v.a=Math.atan2(q.tx,q.tz);v.vel.set(q.tx*13,0,q.tz*13);v.vy=0;v.mesh.position.copy(v.pos);p.pos.copy(v.pos);g.enterExit();if(p.car!==v)return 'non salito';
  g.keys.KeyW=true;let maxY=0,air=0,maxAir=0,tab=0;const t0=performance.now();
  while(performance.now()-t0<9000){await fr(1);const w=M.where(v.pos.x,v.pos.z);if(!w)break;const gy=g.groundH(v.pos.x,v.pos.z);maxY=Math.max(maxY,v.pos.y);if(v.pos.y>gy+.4){air++;maxAir=Math.max(maxAir,v.pos.y-gy)}
    if(w.s>M.tab+5&&w.s<M.tab+20)tab=Math.max(tab,v.pos.y);if(shot&&!window.__sh&&v.pos.y>gy+1){window.__sh=1;g.keys.KeyW=false;return {shotNow:true}}if(w.s>M.tab+32)break;}
  g.keys.KeyW=false;return {kind,altezzaMax:+maxY.toFixed(2),fotogrammiInVolo:air,staccoMax:+maxAir.toFixed(2),sulTabletop:+tab.toFixed(2),sPercorsa:Math.round(M.where(v.pos.x,v.pos.z)?M.where(v.pos.x,v.pos.z).s:-1)}})""" % FR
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
        res = {'pista': await pg.evaluate("""(()=>{const g=__g,M=g.MX;let fuori=0;for(const p of M.S)for(const l of [-M.R,M.R])if(!g.inPoly(p.x-p.tz*l,p.z+p.tx*l,M.F))fuori++;
          let hMax=0;for(let s=0;s<M.L;s++)hMax=Math.max(hMax,M.hAt(s,0));let berm=0;for(let s=0;s<M.L;s++)for(const l of [-M.HW,M.HW])berm=Math.max(berm,M.hAt(s,l)-M.hAt(s,0));
          return {lunghezza:M.L,puntiFuoriDalCampo:fuori,saltoPiuAlto:+hMax.toFixed(2),bermMax:+berm.toFixed(2),pozzanghere:M.PUD.length,balle:M.bales.length,moto:M.motos.length,palmeSullaPista:g.palmsOk.filter(p=>M.near(p[0],p[1],0)).length,rampeSullaPista:g.ramps.filter(r=>M.near(r.x,r.z,3)).length}})()""")}
        for kind in ['moto', 'monster', 'sedan']:
            res[kind] = await pg.evaluate((RIDE % GET[kind]) + "('%s',false)" % kind)
        # giro intero a tutta velocità seguendo la pista: nessun lancio in cielo (prima un gradino del terreno diventava un salto enorme)
        for kind in ['moto', 'monster']:
            res['giroVeloce_' + kind] = await pg.evaluate("""(async()=>{const g=__g,p=g.player,M=g.MX;%s if(p.car){p.car.vel.set(0,0,0);g.enterExit();await fr(2)}const v=%s,q=M.S[2];
              v.pos.set(q.x,M.hAt(2,0),q.z);v.a=Math.atan2(q.tx,q.tz);v.vel.set(0,0,0);v.vy=0;v.mesh.position.copy(v.pos);p.pos.copy(v.pos);g.enterExit();if(p.car!==v)return 'non salito';
              let maxH=0,maxVy=0,prog=0,last=2;const t0=performance.now();g.keys.KeyW=true;
              while(performance.now()-t0<40000&&prog<M.L*.98){await fr(1);const w=M.where(v.pos.x,v.pos.z);if(w){let ds=w.s-last;if(ds<-M.L/2)ds+=M.L;if(ds>0&&ds<30){prog+=ds;last=w.s}}
                const t=M.S[Math.round(last+7)%%M.L],want=Math.atan2(t.x-v.pos.x,t.z-v.pos.z);let da=want-v.a;while(da>Math.PI)da-=2*Math.PI;while(da<-Math.PI)da+=2*Math.PI;v.a+=da*.35;
                maxH=Math.max(maxH,v.pos.y-g.groundH(v.pos.x,v.pos.z,v.pos.y));maxVy=Math.max(maxVy,v.vy||0)}
              g.keys.KeyW=false;return {percorsa:Math.round(prog),altezzaMaxSulTerreno:+maxH.toFixed(2),vyMax:+maxVy.toFixed(1)}})()""" % (FR, GET[kind]))
        # Marmittassello: si raccoglie passandoci sopra con la moto, poi sgommata (accelerazione) e salti doppi, resta montato
        res['marmittassello'] = await pg.evaluate("""(async()=>{const g=__g,p=g.player,M=g.MX;%s if(p.car){p.car.vel.set(0,0,0);g.enterExit();await fr(2)}
          const v=M.motos[1],q=M.S[2];v.pos.set(q.x,M.hAt(2,0),q.z);v.a=Math.atan2(q.tx,q.tz);v.vel.set(0,0,0);v.mesh.position.copy(v.pos);p.pos.copy(v.pos);g.enterExit();if(p.car!==v)return 'non salito';
          const acc=async()=>{v.vel.set(0,0,0);v.fs=0;const s0=(M.tab-60+M.L)%%M.L,q=M.S[s0];v.pos.set(q.x,M.hAt(s0,0),q.z);v.a=Math.atan2(q.tx,q.tz);await fr(2);g.keys.KeyW=true;const t0=performance.now();let n=0;while(Math.abs(v.fs)<15&&n<400){await fr(1);n++}g.keys.KeyW=false;return n};
          const jump=async()=>{const s0=M.tab-14,q=M.S[s0];v.pos.set(q.x,M.hAt(s0,0),q.z);v.a=Math.atan2(q.tx,q.tz);v.vel.set(q.tx*20,0,q.tz*20);v.fs=20;v.vy=0;await fr(1);let st=0;g.keys.KeyW=true;for(let i=0;i<160;i++){await fr(1);st=Math.max(st,v.pos.y-g.groundH(v.pos.x,v.pos.z,v.pos.y));}g.keys.KeyW=false;return +st.toFixed(2)};
          const f0=await acc(),j0=await jump();
          const P=g.MARM.p;v.vel.set(0,0,0);v.pos.set(P[0],M.h(P[0],P[2]),P[2]);await fr(6);const preso=!!v.marm,sparito=!g.MARM.mesh.visible,marmitta=!!v.mesh.userData.marm;
          const f1=await acc(),j1=await jump();g.keys.KeyW=true;await fr(20);g.keys.KeyW=false;const fiamme=g.PUFFS.filter(q=>q.life>0).length;
          return {preso,sparito,marmitta,salvato:localStorage.getItem('fc_marm'),fotogrammiPer15msPrima:f0,dopo:f1,staccoPrima:j0,staccoDopo:j1,nuvole:fiamme}})()""" % FR)
        await pg.evaluate("(()=>{const g=__g;g.setYaw(g.player.car.a+1.9);g.setPitch(.2);g.setDist(4);" + HIDE + "})()"); await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(ROOT, 'shots', 'mx_marmittassello.png'))
        # screenshot: moto in volo sul tabletop
        await pg.evaluate("window.__sh=0"); r = await pg.evaluate((RIDE % GET['moto']) + "('moto',true)")
        if r and r.get('shotNow'):
            await pg.evaluate("(()=>{const g=__g;g.setYaw(g.player.car.a+1.9);g.setPitch(.25);g.setDist(9);" + HIDE + "})()"); await pg.wait_for_timeout(60)
            await pg.screenshot(path=os.path.join(ROOT, 'shots', 'mx_salto.png'))
        # pozzanghera: frena, sporca, schizzi di fango
        res['pozzanghera'] = await pg.evaluate("""(async()=>{const g=__g,p=g.player,M=g.MX;%s const v=p.car;const [s0,l]=M.PUD[0],q=M.S[s0+2];v.dirt=0;
          v.pos.set(q.x,0,q.z);v.a=Math.atan2(q.tx,q.tz);v.vel.set(q.tx*12,0,q.tz*12);v.mesh.position.copy(v.pos);let sp0=12;await fr(12);
          const sp=Math.hypot(v.vel.x,v.vel.z);return {velocitaPrima:sp0,velocitaDopo:+sp.toFixed(1),sporco:+v.dirt.toFixed(2),schizzi:g.PUFFS.filter(q=>q.life>0&&q.mud).length}})()""" % FR)
        await pg.evaluate("(()=>{const g=__g;g.setYaw(g.player.car.a+2.6);g.setPitch(.3);g.setDist(8);" + HIDE + "})()"); await pg.wait_for_timeout(100)
        await pg.screenshot(path=os.path.join(ROOT, 'shots', 'mx_fango.png'))
        # giro cronometrato: il mezzo percorre la pista nei 4 settori in ordine
        res['giro'] = await pg.evaluate("""(async()=>{const g=__g,p=g.player,M=g.MX;%s const v=p.car,m0=g.state.money;M.lap.best=0;M.lap.cp=-1;
          for(let s=0;s<=M.L+4;s+=3){const q=M.S[s%%M.L];v.pos.set(q.x,M.hAt(s%%M.L,0),q.z);v.vel.set(0,0,0);v.mesh.position.copy(v.pos);await fr(1);}
          return {record:+M.lap.best.toFixed(1),premio:g.state.money-m0,messaggio:document.getElementById('big').textContent}})()""" % FR)
        # monster truck su una curva parabolica (screenshot)
        await pg.evaluate("""(async()=>{const g=__g,p=g.player,M=g.MX;%s if(p.car){p.car.vel.set(0,0,0);g.enterExit();await fr(2)}const v=%s;let best=0,bs=0;for(let s=0;s<M.L;s++){const b=Math.abs(M.S[s].ks);if(b>best){best=b;bs=s}}
          const q=M.S[bs],side=M.S[bs].ks>0?-1:1;v.pos.set(q.x-q.tz*side*3,0,q.z+q.tx*side*3);v.a=Math.atan2(q.tx,q.tz);v.vel.set(q.tx*8,0,q.tz*8);v.mesh.position.copy(v.pos);p.pos.copy(v.pos);g.enterExit();g.setYaw(v.a+Math.PI+.9);g.setPitch(.3);g.setDist(14);await fr(20);})()""" % (FR, GET['monster']))
        await pg.evaluate(HIDE); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'mx_monster.png'))
        await ctx.close()
        # mobile verticale e orizzontale in sella alla moto: i pulsanti non coprono il personaggio
        for name, vp in [('verticale', {'width': 390, 'height': 844}), ('orizzontale', {'width': 844, 'height': 390})]:
            ctx = await b.new_context(viewport=vp, is_mobile=True, has_touch=True); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
            await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
            await pg.goto(GAME + '#debug'); await pg.wait_for_function('window.__g', timeout=30000)
            await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();" + HIDE); await pg.wait_for_timeout(1500)
            await pg.evaluate("(async()=>{const g=__g,p=g.player,v=g.MX.motos[0];%s p.pos.copy(v.pos);g.enterExit();g.setYaw(v.a+Math.PI);await fr(30)})()" % FR)
            await pg.evaluate(HIDE); await pg.wait_for_timeout(300)
            res['mobile_' + name] = await pg.evaluate("""(()=>{const g=__g,c=g.camera,v=new g.THREE.Vector3();const box=new g.THREE.Box3().setFromObject(g.player.car.mesh);const pts=[];for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y+1.2])for(const z of [box.min.z,box.max.z]){v.set(x,y,z).project(c);pts.push([(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight])}
              const P=[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1])),Math.max(...pts.map(p=>p[0])),Math.max(...pts.map(p=>p[1]))];
              const cov=[...document.querySelectorAll('#btns button,#btnsL button')].filter(b=>b.style.display!=='none').filter(b=>{const R=b.getBoundingClientRect();return R.right>P[0]&&R.left<P[2]&&R.bottom>P[1]&&R.top<P[3]}).map(b=>b.textContent);return {personaggio:P.map(Math.round),copertoDa:cov}})()""")
            await pg.screenshot(path=os.path.join(ROOT, 'shots', 'mx_mob_' + name + '.png')); await ctx.close()
        print(json.dumps(res, ensure_ascii=False)); print(errs[:5])
        await b.close()
asyncio.run(main())
