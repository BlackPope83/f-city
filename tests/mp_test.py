import asyncio
from playwright.async_api import async_playwright
# fake room: two peers walking/driving to exercise ghost code
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')  # optional offline copy of three@0.160
os.makedirs(os.path.join(ROOT, 'shots'), exist_ok=True)
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
FAKE = """
(()=>{const peers=[];let t0=Date.now();const me={peer:'me',by:'u0',isMe:true,sameTab:true,kind:'viewer',guest:false,presence:{},updatedAt:Date.now()};
const room={presence:async p=>{me.presence=p},peers:()=>{const t=(Date.now()-t0)/1000;const g=window.__g;const s=window.__spawn;
 return [me,{peer:'p1',by:'u1',isMe:false,sameTab:false,kind:'viewer',guest:false,updatedAt:Date.now(),presence:{n:'Lucia',x:s[0]+3+Math.sin(t)*3,y:0,z:s[1]+2,a:t,vt:null,o:'polo_antra|giacca_fischer|cap_bianco|scarpe_antinf|<script>'}},
 {peer:'p2',by:'u2',isMe:false,sameTab:false,kind:'viewer',guest:false,updatedAt:Date.now(),presence:{n:'Marco_Muletto',x:s[0]-4,y:0,z:s[1]+6+t%5,a:0,vt:'sedan',vs:'suv',vc:0xd50c2f}}]},
 onPeers:()=>()=>{},on:(tp,fn)=>{window['__on_'+tp]=fn;return()=>{}},emit:async()=>{}};
window.claude={use:async n=>n==='room'?room:null};})();
"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':1100,'height':650}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        (await pg.route('**/three.module.js',lambda r:r.fulfill(path=THREE_LOCAL,content_type='application/javascript'))) if os.path.exists(THREE_LOCAL) else None
        await pg.route('https://fonts.**',lambda r:r.abort())
        await pg.add_init_script("window.__spawn=[0,0];"+FAKE)
        await pg.goto(GAME+'#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("(()=>{const g=window.__g;window.__spawn=[g.player.pos.x,g.player.pos.z];document.getElementById('nick').value='Davide';g.start();g.setDist(9);g.setPitch(.3);})()")
        await pg.wait_for_timeout(3000)
        await pg.evaluate("window.__on_emote&&window.__on_emote({peer:'p1',sameTab:false,data:{e:2}});window.__on_horn&&window.__on_horn({peer:'p2',sameTab:false})")
        await pg.keyboard.press('1'); await pg.wait_for_timeout(1200)
        await pg.screenshot(path=os.path.join(ROOT, 'shots', 'mp1.png'))
        print(await pg.evaluate("(()=>{const g=window.__g;return [g.MP.online,[...g.MP.ghosts.values()].map(x=>x.nick+':'+x.key),document.getElementById('lbBtn').textContent]})()"))
        await pg.evaluate("window.__g.lbToggle(true)"); await pg.wait_for_timeout(500); await pg.screenshot(path=os.path.join(ROOT, 'shots', 'mp2.png'))
        print(errs); await b.close()
asyncio.run(main())
