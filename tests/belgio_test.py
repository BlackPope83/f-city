"""Via Belgio: attività vere, impianto di calcestruzzo, serbatoi Soll, cantiere con gru, betoniera e le 3 missioni della via.
Uso: python3 tests/belgio_test.py  (screenshot in shots/belgio_*.png, stampa [] se non ci sono errori JS)"""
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
        print('attività:', await pg.evaluate("JSON.stringify({biz:__g.BEL.biz.map(b=>b.k),impianto:!!__g.BEL.plant,gas:!!__g.BEL.gas,cantiere:!!__g.BEL.site,len:Math.round(__g.BEL.len)})"))
        for k in ['eri', 'nova', 'cucco', 'beton', 'soll', 'rota', 'mant']:
            await pg.evaluate("(()=>{const g=__g,b=g.BEL.biz.find(b=>b.k==='%s'),e=b.e,d=%s;const [x,z]=[e.a[0]+e.t[0]*e.L/2+e.n[0]*d,e.a[1]+e.t[1]*e.L/2+e.n[1]*d];g.player.pos.set(x,0,z);g.setYaw(Math.atan2(-e.n[0],-e.n[1]));g.setPitch(%s);g.setDist(%s);%s})()" % (k, 40 if k in ('beton', 'mant', 'soll') else 24, .3 if k == 'mant' else .12, 9 if k in ('beton', 'mant') else 7, HIDE))
            await pg.wait_for_timeout(1300); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'belgio_%s.png' % k))
        res = {}
        # 1) Betoniera Express: un salto rovescia un quarto, poi consegna al cantiere
        res['beton'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='beton'),M=g.BEL.mixer;
          M.pos.set(d.pos[0],0,d.pos[1]);M.vel.set(0,0,0);g.player.pos.copy(M.pos);g.enterExit();if(g.player.car!==M)return 'non salito';await fr(5);
          const Q=g.getMission();if(!Q||Q.def.id!=='beton')return 'non partita';const m0=g.state.money;
          M.pos.y=3;M.vy=0;await fr(60);const load=Q.load;
          M.pos.set(Q.destP[0],0,Q.destP[1]);M.vel.set(0,0,0);await fr(4);g.enterExit();return {dopoIlSalto:load,fatta:d.done,premio:g.state.money-m0};})()""" % FRAMES)
        # 2) Palloncini in fuga: a piedi, sotto ogni palloncino
        res['palloncini'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='palloncini');g.player.pos.set(d.pos[0],0,d.pos[1]);await fr(5);
          const Q=g.getMission();if(!Q||Q.def.id!=='palloncini')return 'non partita';const m0=g.state.money,n=g.BEL.balloons.length,h=g.BEL.balloons.map(b=>+b.y.toFixed(1));
          for(const b of [...g.BEL.balloons]){b.y=1.6;await fr(1);g.player.pos.set(b.m.position.x,0,b.m.position.z);await fr(3);}
          return {palloncini:n,altezze:h,fatta:d.done,premio:g.state.money-m0};})()""" % FRAMES)
        # 3) Collaudo: andata e ritorno con un graffio
        res['collaudo'] = await pg.evaluate("""(async()=>{%s const g=__g,d=g.missions.find(m=>m.id==='collaudo'),C=g.BEL.car;g.player.pos.set(d.pos[0],0,d.pos[1]);await fr(5);
          const Q=g.getMission();if(!Q||Q.def.id!=='collaudo')return 'non partita';const nav0=g.navTarget()[1];g.player.pos.set(C.pos.x+2,0,C.pos.z);g.enterExit();if(g.player.car!==C)return 'non salito';const m0=g.state.money;
          C.pos.set(Q.far[0],0,Q.far[1]);C.vel.set(0,0,0);await fr(4);const nav1=g.navTarget()[1];C.bumps=(C.bumps||0)+1;
          C.pos.set(Q.home[0],0,Q.home[1]);C.vel.set(0,0,0);await fr(4);g.enterExit();return {nav:[nav0,nav1],fatta:d.done,premio:g.state.money-m0};})()""" % FRAMES)
        print(json.dumps(res, ensure_ascii=False))
        # betoniera e palloncini in volo
        await pg.evaluate("(()=>{const g=__g,d=g.missions.find(m=>m.id==='palloncini');d.done=false;g.startMission(d);const M=g.BEL.mixer,b=g.BEL.balloons[2];g.player.pos.set(b.m.position.x-8,0,b.m.position.z+8);g.setYaw(Math.atan2(8,-8));g.setPitch(.05);g.setDist(7);%s})()" % HIDE)
        await pg.wait_for_timeout(1300); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'belgio_palloncini.png'))
        await pg.evaluate("(()=>{const g=__g,M=g.BEL.mixer;g.player.pos.set(M.pos.x+Math.cos(M.a)*9,0,M.pos.z-Math.sin(M.a)*9);g.setYaw(Math.atan2(-Math.cos(M.a),Math.sin(M.a))+.5);g.setPitch(.15);g.setDist(6);%s})()" % HIDE)
        await pg.wait_for_timeout(1300); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'belgio_betoniera.png'))
        print(errs); await b.close()
asyncio.run(main())
