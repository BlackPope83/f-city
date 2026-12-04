"""Mobile (verticale e orizzontale): durante "Dipingi di rosso il Rosso" (zaino, pistolone e pulsante Spruzza), il messaggio di aiuto e i pulsanti
non devono coprire il personaggio. Screenshot in shots/mob_paint_*.png; stampa i rettangoli e [] se non ci sono errori."""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        for name, vp in [('verticale', {'width': 390, 'height': 844}), ('orizzontale', {'width': 844, 'height': 390})]:
            ctx = await b.new_context(viewport=vp, is_mobile=True, has_touch=True); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
            await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
            await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
            await pg.evaluate("document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();")
            await pg.wait_for_timeout(1500)
            await pg.evaluate("(()=>{const g=__g,d=g.missions.find(d=>d.id==='paint');g.player.pos.set(d.pos[0],0,d.pos[1]);})()")
            await pg.wait_for_timeout(1500)
            await pg.evaluate("(()=>{const g=__g,w=g.PAINT.walls.slice().sort((a,b)=>b.e.L-a.e.L)[0],e=w.e;g.player.pos.set(e.a[0]+e.t[0]*e.L/2+e.n[0]*9,0,e.a[1]+e.t[1]*e.L/2+e.n[1]*9);const a=Math.atan2(-e.n[0],-e.n[1]);g.setYaw(a);g.player.yaw=a;g.setPitch(-.3);})()")
            btn = await pg.evaluate("(()=>{const b=[...document.querySelectorAll('#btns button')].find(b=>b.textContent==='Spruzza'&&b.style.display!=='none');if(!b)return null;const R=b.getBoundingClientRect();return [R.left+R.width/2,R.top+R.height/2]})()")
            print(name, 'pulsante Spruzza:', btn)
            if btn: await pg.evaluate("(([x,y])=>{const b=document.elementFromPoint(x,y);const t=new Touch({identifier:7,target:b,clientX:x,clientY:y});b.dispatchEvent(new TouchEvent('touchstart',{touches:[t],changedTouches:[t],bubbles:true,cancelable:true}));})(" + str(btn) + ")")
            await pg.wait_for_timeout(2500)
            r = await pg.evaluate("""(()=>{const g=__g,c=g.camera,v=new g.THREE.Vector3();const box=new g.THREE.Box3().setFromObject(g.player.mesh);const pts=[];for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z]){v.set(x,y,z).project(c);pts.push([(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight])}
              const P={x0:Math.min(...pts.map(p=>p[0])),x1:Math.max(...pts.map(p=>p[0])),y0:Math.min(...pts.map(p=>p[1])),y1:Math.max(...pts.map(p=>p[1]))};
              const hit=[];for(const el of document.querySelectorAll('#help.on, #mobile button, .mbtn, #prompt')){const s=getComputedStyle(el);if(s.display==='none'||s.visibility==='hidden'||+s.opacity===0)continue;const R=el.getBoundingClientRect();if(!R.width)continue;const ov=Math.max(0,Math.min(R.right,P.x1)-Math.max(R.left,P.x0))*Math.max(0,Math.min(R.bottom,P.y1)-Math.max(R.top,P.y0));if(ov>0.15*(P.x1-P.x0)*(P.y1-P.y0))hit.push((el.id||el.className||el.tagName)+' '+Math.round(ov/((P.x1-P.x0)*(P.y1-P.y0))*100)+'%')}
              return {copertura:+g.PAINT.cov.toFixed(3),personaggio:[P.x0,P.y0,P.x1,P.y1].map(Math.round),aiuto:document.getElementById('help').classList.contains('on'),coperto_da:hit}})()""")
            print(name, r); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'mob_paint_' + name + '.png')); await ctx.close()
        print(errs); await b.close()
asyncio.run(main())
