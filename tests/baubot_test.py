"""BauBot, il robot da foratura che si comporta come un cagnolino: resta dentro il recinto fiscer, chiede coccole (E),
mangia tasselli (R) e poi fa la pipì di tasselli alzando il cingolo, riporta la palla lanciata (T), schiva i mezzi.
Mobile verticale/orizzontale: pulsanti Coccola/Tassello/Lancia senza coprire il personaggio.
Uso: python3 tests/baubot_test.py (screenshot in shots/baubot_*.png)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip']) document.getElementById(id).classList.remove('on');"
FR = "const fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});"
# mette il giocatore davanti al BauBot, rivolto verso di lui
FACE = """const g=__g,p=g.player,B=g.BB;if(p.car){p.car.vel.set(0,0,0);g.enterExit();await fr(2)}
  const fx=Math.sin(B.yaw),fz=Math.cos(B.yaw);p.pos.set(B.pos.x+fx*1.9,B.pos.y,B.pos.z+fz*1.9);p.yaw=Math.atan2(-fx,-fz);g.setYaw(p.yaw);"""


async def page(b, vp, mobile=False):
    ctx = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile); pg = await ctx.new_page()
    if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
    await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
    return ctx, pg


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        ctx, pg = await page(b, {'width': 1100, 'height': 650}); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(GAME + '#debug'); await pg.wait_for_function('window.__g', timeout=30000)
        await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();" + HIDE)
        await pg.wait_for_function('__g.state.started', timeout=30000); await pg.wait_for_timeout(1500)
        res = {}
        # gira da solo per 25 s (simulati a passi): sempre dentro il recinto e mai dentro un edificio
        # all'inizio: nasce lontano dal giocatore, con la palla in bocca, e non viene subito a disturbarlo
        res['inizio'] = await pg.evaluate("""(()=>{const g=__g,B=g.BB,p=g.player,S=[p.pos.x,p.pos.z];const d0=Math.hypot(B.pos.x-S[0],B.pos.z-S[1]);const palla=B.ball.st;let disturba=0,minD=99;
          const s0={pos:B.pos.clone(),yaw:B.yaw,st:B.st,love:B.love,play:B.play,tg:B.tg};for(let i=0;i<20*30;i++){g.bbUpdate(1/30);minD=Math.min(minD,Math.hypot(B.pos.x-p.pos.x,B.pos.z-p.pos.z));if(B.st==='beg'||B.ball.st==='ground'&&B.st==='return')disturba++}
          Object.assign(B,{yaw:s0.yaw,st:s0.st,love:s0.love,play:s0.play,tg:s0.tg});B.pos.copy(s0.pos);B.ball.st='mouth';return {distanzaSpawn:+d0.toFixed(1),palla,fotogrammiDisturbo:disturba,distanzaMinima20s:+minD.toFixed(1)}})()""")
        # quando ha voglia di giocare e il giocatore è vicino gli porta la palla, poi si lancia con T
        res['gioco'] = await pg.evaluate("""(()=>{const g=__g,B=g.BB,p=g.player,b=B.ball;let ok=false;b.st='mouth';B.st='wander';B.love=1;B.pee=60;B.idle=0;
          for(let k=0;k<40&&!ok;k++){const a=k*.7;p.pos.set(B.pos.x+Math.cos(a)*6,B.pos.y,B.pos.z+Math.sin(a)*6);ok=g.inPoly(p.pos.x,p.pos.z,g.BOUND)&&!g.blocked(p.pos.x,p.pos.z)}
          B.play=5;let primaDelTempo=b.st;for(let i=0;i<100;i++)g.bbUpdate(1/30);primaDelTempo=b.st;let porta=false,inMano=false,t=0;
          for(let i=0;i<900&&!inMano;i++){g.bbUpdate(1/30);if(B.st==='return'&&B.offer)porta=true;if(b.st==='hand')inMano=true;t=i}
          return {primaDelTempo,portaLaPalla:porta,pallaInMano:inMano,secondi:+(t/30).toFixed(1),messaggio:document.getElementById('sub').textContent.slice(0,80)}})()""")
        res['giro'] = await pg.evaluate("""(()=>{const g=__g,B=g.BB;g.player.pos.set(B.pos.x+80,0,B.pos.z+80);let fuori=0,dentroEdifici=0,strada=0;const x0=B.pos.x,z0=B.pos.z;B.love=1;
          for(let i=0;i<1500;i++){g.bbUpdate(1/60);if(!g.inPoly(B.pos.x,B.pos.z,g.BOUND))fuori++;if(g.blocked(B.pos.x,B.pos.z))dentroEdifici++;strada=Math.max(strada,Math.hypot(B.pos.x-x0,B.pos.z-z0))}
          return {fuori,dentroEdifici,spostamentoMax:+strada.toFixed(1)}})()""")
        # vuole coccole: con poco affetto viene dal giocatore
        res['coccole'] = await pg.evaluate("""(async()=>{%s const g=__g,p=g.player,B=g.BB;B.st='wander';B.love=.1;B.idle=0;let ok=false;
          for(let k=0;k<40&&!ok;k++){const a=k*.7;p.pos.set(B.pos.x+Math.cos(a)*5.5,B.pos.y,B.pos.z+Math.sin(a)*5.5);ok=g.inPoly(p.pos.x,p.pos.z,g.BOUND)&&!g.blocked(p.pos.x,p.pos.z)}
          const d0=Math.hypot(p.pos.x-B.pos.x,p.pos.z-B.pos.z);g.bbUpdate(1/30);const st0=B.st;for(let i=0;i<240;i++)g.bbUpdate(1/30);const d1=Math.hypot(p.pos.x-B.pos.x,p.pos.z-B.pos.z);
          p.pos.set(B.pos.x+Math.sin(B.yaw)*1.8,B.pos.y,B.pos.z+Math.cos(B.yaw)*1.8);p.yaw=B.yaw+Math.PI;await fr(4);const lab=document.getElementById('prompt').innerHTML;g.bbCuddle();g.bbUpdate(1/30);const cuori=B.hearts.filter(h=>h.t>0).length;
          return {statoIniziale:st0,distanzaPrima:+d0.toFixed(1),distanzaDopo:+d1.toFixed(1),prompt:lab.slice(0,90),statoDopoCoccola:B.st,affetto:+B.love.toFixed(2),cuori}})()""" % FR)
        await pg.evaluate("(async()=>{%s %s g.setYaw(p.yaw+.5);g.setPitch(.25);g.setDist(5);g.bbCuddle();await fr(12)})()" % (FR, FACE)); await pg.wait_for_timeout(200)
        await pg.evaluate(HIDE); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'baubot_coccole.png'))
        # pappa: 3 tasselli, poi la pipì di tasselli col cingolo alzato
        res['pappa'] = await pg.evaluate("""(async()=>{%s %s B.pee=60;B.food=0;B.ball.st='hand';let mangiati=0;
          for(let k=0;k<3;k++){B.st='wander';g.bbFeed();if(B.st==='eat')mangiati++;for(let i=0;i<50;i++)g.bbUpdate(1/30)}
          let pipi=false,alzato=0;for(let i=0;i<400&&!pipi;i++){g.bbUpdate(1/30);if(B.st==='pee')pipi=true}
          for(let i=0;i<80;i++){g.bbUpdate(1/30);alzato=Math.max(alzato,B.m.userData.tilt.rotation.z)}
          const tasselliATerra=g.BB_TAS.filter(q=>q.m.visible&&q.ground).length;return {mangiati,pipi,cingoloAlzato:+alzato.toFixed(2),tasselliATerra}})()""" % (FR, FACE))
        await pg.evaluate("(async()=>{%s const g=__g,B=g.BB,p=g.player;const lx=Math.cos(B.yaw),lz=-Math.sin(B.yaw);p.pos.set(B.pos.x+lx*4-Math.sin(B.yaw)*2,B.pos.y,B.pos.z+lz*4-Math.cos(B.yaw)*2);g.setYaw(Math.atan2(B.pos.x-p.pos.x,B.pos.z-p.pos.z)+.35);g.setPitch(.2);g.setDist(4);B.st='pee';B.t=2.6;await fr(14)})()" % FR)
        await pg.evaluate(HIDE); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'baubot_pipi.png'))
        # palla: il giocatore la prende, la lancia, il BauBot la riporta
        res['palla'] = await pg.evaluate("""(async()=>{%s const g=__g,p=g.player,B=g.BB,b=B.ball;B.st='wander';B.love=1;B.idle=0;B.pee=60;let ok=false;
          for(let k=0;k<60&&!ok;k++){const a=k*.9,r=4+k%%5*3,x=B.pos.x+Math.cos(a)*r,z=B.pos.z+Math.sin(a)*r;let fine=true;for(let d=0;d<=16;d+=2){const yy=Math.atan2(B.pos.x-x,B.pos.z-z)+Math.PI;if(!g.inPoly(x+Math.sin(yy)*d,z+Math.cos(yy)*d,g.BOUND)||g.blocked(x+Math.sin(yy)*d,z+Math.cos(yy)*d))fine=false}if(fine){p.pos.set(x,B.pos.y,z);p.yaw=Math.atan2(B.pos.x-x,B.pos.z-z)+Math.PI;ok=true}}
          b.st='ground';b.t=5;b.v.set(0,0,0);b.p.set(p.pos.x+.5,.13,p.pos.z);g.bbUpdate(1/30);
          const presa=b.st==='hand';g.bbThrow();const st0=B.st;let maxD=0,bocca=false,riportata=false,t=0;
          for(let i=0;i<1500&&!riportata;i++){g.bbUpdate(1/30);maxD=Math.max(maxD,Math.hypot(b.p.x-p.pos.x,b.p.z-p.pos.z));if(b.st==='mouth')bocca=true;if(bocca&&b.st==='hand')riportata=true;t=i}
          return {posto:ok,presa,dopoLancio:st0,distanzaLancio:+maxD.toFixed(1),inBocca:bocca,tornataInMano:riportata,secondi:+(t/30).toFixed(1),stato:B.st}})()""" % FR)
        await pg.evaluate("(async()=>{%s const g=__g,p=g.player,B=g.BB,b=B.ball;g.bbThrow();for(let i=0;i<600&&b.st!=='mouth';i++)g.bbUpdate(1/30);for(let i=0;i<20;i++)g.bbUpdate(1/30);g.setYaw(Math.atan2(B.pos.x-p.pos.x,B.pos.z-p.pos.z)+.4);g.setPitch(.3);g.setDist(6);await fr(3)})()" % FR)
        await pg.evaluate(HIDE); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'baubot_palla.png'))
        # mezzi: un'auto lanciata verso di lui non lo travolge (lui si sposta) e un'auto ferma non gli passa attraverso
        res['mezzi'] = await pg.evaluate("""(()=>{const g=__g,B=g.BB,p=g.player;let c=null;
          for(let k=0;k<400&&!c;k++){const x=B.pos.x+Math.cos(k*2.4)*(k%20),z=B.pos.z+Math.sin(k*2.4)*(k%20);let ok=true;for(let a=0;a<6.28&&ok;a+=.4)for(const r of [3,6,9])if(!g.inPoly(x+Math.cos(a)*r,z+Math.sin(a)*r,g.BOUND)||g.blocked(x+Math.cos(a)*r,z+Math.sin(a)*r))ok=false;if(ok)c=[x,z]}
          if(!c)return 'nessuno spazio libero';B.pos.set(c[0],0,c[1]);p.pos.set(c[0]+60,0,c[1]);B.st='wander';B.idle=99;const v=g.vehicles.find(o=>!o.micro&&o.type==='sedan'&&o!==p.car);const hv=[v.pos.clone(),v.a];const a=B.yaw+Math.PI/2;
          v.pos.set(B.pos.x-Math.sin(a)*14,0,B.pos.z-Math.cos(a)*14);v.a=a;v.vel.set(Math.sin(a)*9,0,Math.cos(a)*9);let minD=99,dentro=0;
          for(let i=0;i<120;i++){v.pos.addScaledVector(v.vel,1/30);g.bbUpdate(1/30);const dx=B.pos.x-v.pos.x,dz=B.pos.z-v.pos.z;minD=Math.min(minD,Math.hypot(dx,dz));}
          v.vel.set(0,0,0);v.pos.set(c[0],0,c[1]);for(let i=0;i<60;i++){B.pos.set(v.pos.x+Math.sin(a)*.3,0,v.pos.z+Math.cos(a)*.3);g.bbUpdate(1/30);const dx=B.pos.x-v.pos.x,dz=B.pos.z-v.pos.z;if(Math.abs(dx*Math.sin(a)+dz*Math.cos(a))<2.2&&Math.abs(dx*Math.cos(a)-dz*Math.sin(a))<.9)dentro++}
          v.pos.copy(hv[0]);v.a=hv[1];v.mesh.position.copy(v.pos);B.idle=0;return {distanzaMinima:+minD.toFixed(2),fotogrammiDentroAuto:dentro,dentroRecinto:g.inPoly(B.pos.x,B.pos.z,g.BOUND)}})()""")
        # parcheggio: deve raggiungere un punto dietro un'auto parcheggiata girandoci attorno, mai attraversandola
        res['parcheggio'] = await pg.evaluate("""(()=>{const g=__g,B=g.BB,p=g.player;const out=[];
          for(const v of g.vehicles){if(v.micro||v.sunk||v===p.car||!g.inPoly(v.pos.x,v.pos.z,g.BOUND))continue;const sa=Math.sin(v.a),ca=Math.cos(v.a),A=[v.pos.x+ca*3.2,v.pos.z-sa*3.2],T=[v.pos.x-ca*3.2,v.pos.z+sa*3.2];
            const carIn=(x,z)=>g.vehicles.some(w=>{if(w.micro||w.sunk)return false;const ex=x-w.pos.x,ez=z-w.pos.z,s2=Math.sin(w.a),c2=Math.cos(w.a);return Math.abs(ex*s2+ez*c2)<w.len/2+1&&Math.abs(ex*c2-ez*s2)<w.wid/2+1});
            if(g.blocked(A[0],A[1])||g.blocked(T[0],T[1])||!g.inPoly(A[0],A[1],g.BOUND)||!g.inPoly(T[0],T[1],g.BOUND)||carIn(A[0],A[1])||carIn(T[0],T[1]))continue;
            p.pos.set(v.pos.x+80,0,v.pos.z);B.pos.set(A[0],0,A[1]);B.yaw=Math.atan2(T[0]-A[0],T[1]-A[1]);Object.assign(B,{st:'wander',idle:0,love:1,pee:60,play:99,tg:T,t:0,sp:0});B.ball.st='mouth';let dentro=0,arrivato=false,i=0;
            for(;i<900&&!arrivato;i++){B.tg=T;B.t=0;g.bbUpdate(1/30);const dx=B.pos.x-v.pos.x,dz=B.pos.z-v.pos.z;if(Math.abs(dx*sa+dz*ca)<v.len/2&&Math.abs(dx*ca-dz*sa)<v.wid/2+.2)dentro++;if(Math.hypot(B.pos.x-T[0],B.pos.z-T[1])<1.3)arrivato=true}
            out.push({arrivato,secondi:+(i/30).toFixed(1),fotogrammiDentroAuto:dentro});if(out.length>=4)break}
          return out})()""")
        await ctx.close()
        # mobile: pulsanti Coccola / Tassello / Lancia, che non coprono il personaggio né il BauBot
        for name, vp in [('verticale', {'width': 390, 'height': 844}), ('orizzontale', {'width': 844, 'height': 390})]:
            ctx, pg = await page(b, vp, True); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(GAME + '#debug'); await pg.wait_for_function('window.__g', timeout=30000)
            await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();" + HIDE); await pg.wait_for_timeout(1500)
            await pg.evaluate("(async()=>{%s %s B.love=1;B.st='sit';B.t=99;B.ball.st='hand';await fr(30)})()" % (FR, FACE))
            await pg.evaluate(HIDE); await pg.wait_for_timeout(300)
            res['mobile_' + name] = await pg.evaluate("""(()=>{const g=__g,c=g.camera,v=new g.THREE.Vector3();const pts=[];for(const m of [g.player.mesh,g.BB.m]){const box=new g.THREE.Box3().setFromObject(m);for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z]){v.set(x,y,z).project(c);pts.push([(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight])}}
              const P=[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1])),Math.max(...pts.map(p=>p[0])),Math.max(...pts.map(p=>p[1]))];const vis=[...document.querySelectorAll('#btns button,#btnsL button')].filter(b=>b.style.display!=='none');
              const cov=vis.filter(b=>{const R=b.getBoundingClientRect();return R.right>P[0]&&R.left<P[2]&&R.bottom>P[1]&&R.top<P[3]}).map(b=>b.textContent);return {pulsanti:vis.map(b=>b.textContent),scena:P.map(Math.round),copertoDa:cov}})()""")
            await pg.screenshot(path=os.path.join(ROOT, 'shots', 'baubot_mob_' + name + '.png')); await ctx.close()
        print(json.dumps(res, ensure_ascii=False, indent=1)); print(errs[:5])
        await b.close()
asyncio.run(main())
