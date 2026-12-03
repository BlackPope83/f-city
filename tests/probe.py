import asyncio
from playwright.async_api import async_playwright
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')  # optional offline copy of three@0.160
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':1088,'height':1166}); logs=[]
        pg.on('console',lambda m: logs.append(m.type+': '+m.text) if m.type in('error','warning') and 'TUNNEL' not in m.text else None)
        pg.on('pageerror',lambda e:logs.append('PAGEERR '+str(e)))
        (await pg.route('**/three.module.js',lambda r:r.fulfill(path=THREE_LOCAL,content_type='application/javascript'))) if os.path.exists(THREE_LOCAL) else None
        await pg.route('https://fonts.**',lambda r:r.abort())
        await pg.goto(GAME+'#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("""(()=>{const g=window.__g;g.start();const R=g.renderer;const o=R.render.bind(R);window.RERR=null;window.RC=0;R.render=(s,c)=>{try{o(s,c);window.RC++}catch(e){window.RERR=String(e.stack||e)}};})()""")
        # walk the player along a path into Padovaland, checking render count
        for x,z in [(300,-40),(400,-60),(450,-80),(500,-90),(540,-100),(580,-120),(620,-90),(680,-86),(700,-40),(600,0)]:
            await pg.evaluate(f"(()=>{{const g=window.__g;g.player.car=null;g.player.mesh.visible=true;g.player.pos.set({x},0,{z});}})()")
            c0=await pg.evaluate("window.RC"); await pg.wait_for_timeout(1500); c1=await pg.evaluate("window.RC")
            print(x,z,'frames',c1-c0, await pg.evaluate("window.RERR&&window.RERR.slice(0,300)"))
        print('\n'.join(logs[:10])); await b.close()
asyncio.run(main())
