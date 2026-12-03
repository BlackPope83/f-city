import asyncio
from playwright.async_api import async_playwright
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')  # optional offline copy of three@0.160
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
FAKE = """(()=>{const store={'u1':{nick:'Vecchio',best:750,missions:3,plugs:0,at:Date.now()-86400000}};window.__writes=[];let subs=[];
const snap=(fc)=>({metadata:{fromCache:fc},docs:Object.entries(store).map(([id,d])=>({id,data:()=>d}))});
const coll={orderBy:()=>coll,limit:()=>coll,onSnapshot:(fn)=>{subs.push(fn);setTimeout(()=>fn(snap(true)),50);setTimeout(()=>fn(snap(false)),6000);return()=>{}},doc:(id)=>({set:async(d)=>{window.__writes.push(JSON.stringify(d));store[id]=d;subs.forEach(f=>f(snap(false)))}})};
const db={collection:()=>coll};const user={id:async()=>'u1',can:async()=>true};
window.claude={use:async n=>n==='db'?db:n==='user'?user:null};})();"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(FAKE)
        (await pg.route('**/three.module.js',lambda r:r.fulfill(path=THREE_LOCAL,content_type='application/javascript'))) if os.path.exists(THREE_LOCAL) else None
        await pg.route('https://fonts.**',lambda r:r.abort())
        await pg.goto(GAME+'#debug'); await pg.wait_for_timeout(300)
        await pg.evaluate("document.getElementById('nick').value='Nuovo';window.__g.start()")
        await pg.wait_for_timeout(600)
        print('before sync writes', await pg.evaluate("__writes.length"))
        await pg.wait_for_timeout(7000)
        await pg.evaluate("__g.state.money=120; __g.state.done=(__g.state.done||0)+2;")
        await pg.evaluate("document.getElementById('lbBtn').click()"); await pg.wait_for_timeout(1200)
        print('writes', await pg.evaluate("__writes"))
        print('panel', await pg.evaluate("document.getElementById('lbList').innerText"))
        print('errs',errs[:3]); await b.close()
asyncio.run(main())
