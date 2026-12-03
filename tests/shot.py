import asyncio,sys,json
from playwright.async_api import async_playwright
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')  # optional offline copy of three@0.160
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
JS=sys.argv[2] if len(sys.argv)>2 else ''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1280,'height':720})
        logs=[]
        pg.on('console',lambda m:logs.append(m.type+': '+m.text))
        pg.on('pageerror',lambda e:logs.append('PAGEERR: '+str(e)))
        (await pg.route('**/three.module.js',lambda r:r.fulfill(path=THREE_LOCAL,content_type='application/javascript'))) if os.path.exists(THREE_LOCAL) else None
        await pg.route('https://fonts.**',lambda r:r.abort())
        await pg.goto(GAME+'#debug')
        await pg.wait_for_timeout(4000)
        steps=json.loads(sys.argv[1])
        for i,st in enumerate(steps):
            if st.get('js'): 
                r=await pg.evaluate(st['js'])
                if r is not None: print('JS:',r)
            if st.get('keys'):
                for k in st['keys']: await pg.keyboard.down(k)
            await pg.wait_for_timeout(st.get('wait',800))
            if st.get('keys'):
                for k in st['keys']: await pg.keyboard.up(k)
            if st.get('shot'): await pg.screenshot(path=st['shot'])
        print('\n'.join(logs[:30]))
        await b.close()
asyncio.run(main())
