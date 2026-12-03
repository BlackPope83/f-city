import asyncio,random
from playwright.async_api import async_playwright
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')  # optional offline copy of three@0.160
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':900,'height':600}); logs=[]
        pg.on('pageerror',lambda e:logs.append('PAGEERR '+str(e)))
        (await pg.route('**/three.module.js',lambda r:r.fulfill(path=THREE_LOCAL,content_type='application/javascript'))) if os.path.exists(THREE_LOCAL) else None
        await pg.route('https://fonts.**',lambda r:r.abort())
        await pg.goto(GAME+'#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("""(()=>{const g=window.__g;g.start();const R=g.renderer;const o=R.render.bind(R);window.RERR=[];R.render=(s,c)=>{try{o(s,c)}catch(e){if(window.RERR.length<3)window.RERR.push(String(e.stack).slice(0,600))}};
          const v=g.vehicles.find(v=>v.type==='sports'); g.player.car=v; g.player.mesh.visible=false; v.pos.set(600,0,-150); })()""")
        random.seed(3)
        for i in range(60):
            k=random.choice(['w','w','w','a','d','s']); 
            await pg.keyboard.down('w'); await pg.keyboard.down(k); await pg.wait_for_timeout(500); await pg.keyboard.up(k)
            if i%10==9:
                r=await pg.evaluate("(()=>{const g=window.__g;const v=g.player.car||{};const P=g.props.filter(p=>!isFinite(p.mesh.position.x)).length;return [i=0,v.pos&&v.pos.x.toFixed(0),v.pos&&v.pos.z.toFixed(0),P,window.RERR.length]})()")
                print(i,r)
                await pg.evaluate("(()=>{const g=window.__g;if(!g.player.car){const v=g.vehicles.find(v=>v.type==='sports'&&!v.sunk);g.player.car=v;g.player.mesh.visible=false;} const v=g.player.car; if(Math.hypot(v.pos.x-600,v.pos.z+80)>150) v.pos.set(600,0,-120);})()")
        await pg.keyboard.up('w')
        print(await pg.evaluate("window.RERR")); print(logs[:5]); await b.close()
asyncio.run(main())
