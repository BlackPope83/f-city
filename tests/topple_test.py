"""Cartelli a terra delle attività (totem), cartelli e pali delle tettoie delle aziende abbattibili con un mezzo;
la tettoia crolla quando cade metà dei pali. Palme del Corso Stati Uniti in una sola fila sullo spartitraffico.
Uso: python3 tests/topple_test.py  (screenshot in shots/topple_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os, json
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
HIDE = "for (const id of ['help','sub','big','tip','veh']) document.getElementById(id).classList.remove('on');"
RAM = """(async(tx,tz,cx,cz)=>{const g=__g,fr=n=>new Promise(r=>{let k=0;const f=()=>++k>=n?r():requestAnimationFrame(f);requestAnimationFrame(f)});
  let v=g.player.car;if(!v){v=g.vehicles.find(o=>o.type==='sedan'&&o!==g.CSU.car&&!o.micro);g.player.pos.copy(v.pos);g.enterExit();v=g.player.car}
  let a=cx===undefined?Math.random()*6.28:Math.atan2(cx-tx,cz-tz);for(let k=0;k<24;k++){const b=a+[0,Math.PI,.4,-.4,Math.PI+.4,Math.PI-.4][k%6]+Math.floor(k/6)*.9;if(!g.roofsAt(tx-Math.sin(b)*7,tz-Math.cos(b)*7).length){a=b;break}}const x=tx-Math.sin(a)*7,z=tz-Math.cos(a)*7; // partenza fuori dagli edifici
  v.pos.set(x,0,z);v.a=a;v.vel.set(Math.sin(a)*14,0,Math.cos(a)*14);v.mesh.position.copy(v.pos);await fr(25);v.vel.set(0,0,0);return true})"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("(()=>{document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();})()"); await pg.wait_for_timeout(1000)
        # totem di un'attività del Viale
        t = await pg.evaluate("(()=>{const b=__g.VRV.biz.find(b=>b.totem);return [b.totem.mesh.position.x,b.totem.mesh.position.z,b.name]})()")
        await pg.evaluate(RAM + "(%f,%f)" % (t[0], t[1])); await pg.wait_for_timeout(1200)
        res = {'totem': t[2], 'totemAbbattuto': await pg.evaluate("(()=>{const b=__g.VRV.biz.find(b=>b.totem);return +(b.totem.falling||0).toFixed(2)})()")}
        await pg.evaluate("(()=>{const g=__g,b=g.VRV.biz.find(b=>b.totem),q=b.totem.mesh.position;g.player.car.pos.set(q.x+6,0,q.z+6);g.setYaw(Math.atan2(q.x-g.player.car.pos.x,q.z-g.player.car.pos.z));g.setPitch(.25);" + HIDE + "})()")
        await pg.wait_for_timeout(600); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'topple_totem.png'))
        # tettoia di un'azienda: abbatti metà dei pali
        ci = await pg.evaluate("__g.CANOPIES.findIndex(c=>c.drop&&c.posts.length>=4&&c.m.position.y>4)")
        y0 = await pg.evaluate(f"__g.CANOPIES[{ci}].m.position.y")
        posts = await pg.evaluate(f"__g.CANOPIES[{ci}].posts.map(q=>[q.mesh.position.x,q.mesh.position.z])")
        for k in range((len(posts) + 1) // 2):
            await pg.evaluate(RAM + "(%f,%f,%f,%f)" % (posts[k][0], posts[k][1], sum(q[0] for q in posts) / len(posts), sum(q[1] for q in posts) / len(posts)))
        await pg.wait_for_timeout(2500)
        res['tettoia'] = await pg.evaluate(f"(()=>{{const c=__g.CANOPIES[{ci}];return {{pali:c.posts.length,abbattuti:c.posts.filter(q=>q.falling!==undefined).length,crollata:!!c.falling,altezza:+c.m.position.y.toFixed(2)}}}})()")
        res['tettoia']['altezzaPrima'] = y0
        await pg.evaluate(f"(()=>{{const g=__g,c=g.CANOPIES[{ci}],q=c.posts[0].mesh.position;g.player.car.pos.set(q.x+9,0,q.z+9);g.setYaw(Math.atan2(q.x-g.player.car.pos.x,q.z-g.player.car.pos.z));g.setPitch(.3);{HIDE}}})()")
        await pg.wait_for_timeout(600); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'topple_tettoia.png'))
        # pali a piedi e piano: non cadono (servono un mezzo e un po' di velocità)
        res['palme'] = await pg.evaluate("(()=>{const g=__g;let doppie=0;for(const m of g.MEDIAN){const n=g.palmsOk.filter(p=>Math.hypot(p[0]-m[0],p[1]-m[1])<3).length;if(n>1)doppie++}return {aiuole:g.MEDIAN.length,conDuePalme:doppie}})()")
        print(json.dumps(res, ensure_ascii=False))
        print(errs); await b.close()
asyncio.run(main())
