"""Multiplayer fuori da claude.ai: due pagine collegate da un Supabase Realtime finto (BroadcastChannel).
Verifica che l'adattatore supaRoom() faccia vedere i giocatori tra loro, con emote e uscita.
Uso: python3 tests/supa_test.py   (stampa lo stato delle due pagine e [] se non ci sono errori JS)"""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
# finto @supabase/supabase-js: canale = BroadcastChannel tra le pagine dello stesso browser
FAKE_SUPA = """
// tabella scores condivisa tra le pagine tramite localStorage (stessa origine file://)
const db = () => JSON.parse(localStorage.getItem('fake_scores') || '{}');
const query = { select() { return this; }, order() { return this; }, async limit(n) { return { data: Object.values(db()).sort((a, b) => b.best - a.best).slice(0, n), error: null }; },
  async upsert(r) { const d = db(); d[r.id] = r; localStorage.setItem('fake_scores', JSON.stringify(d)); return { error: null }; } };
export function createClient(url, key) { return {
  auth: { async getSession() { return { data: { session: null } }; }, async signInAnonymously() { return { data: { session: { user: { id: 'u' + Math.random().toString(36).slice(2) } } }, error: null }; } },
  from(t) { return Object.create(query); },
  channel(name, opts) {
  const bc = new BroadcastChannel('supa:' + name), hs = [], me = opts.config.presence.key; let mine = null;
  const fire = (type, event, payload) => { for (const h of hs) if (h.type === type && h.event === event) h.fn(payload); };
  bc.onmessage = ({ data: m }) => {
    if (m.k === 'b') fire('broadcast', m.event, { payload: m.payload });
    if (m.k === 'join') { fire('presence', 'join', { newPresences: [m.p] }); if (m.hello && mine) bc.postMessage({ k: 'join', p: mine }); }
    if (m.k === 'leave') fire('presence', 'leave', { leftPresences: [m.p] });
  };
  addEventListener('pagehide', () => mine && bc.postMessage({ k: 'leave', p: mine }));
  window.__supaLeave = () => mine && bc.postMessage({ k: 'leave', p: mine });
  return {
    on(type, f, fn) { hs.push({ type, event: f.event, fn }); return this; },
    subscribe(cb) { setTimeout(() => cb('SUBSCRIBED'), 50); return this; },
    async track(p) { mine = p; bc.postMessage({ k: 'join', p, hello: true }); },
    async send(m) { bc.postMessage({ k: 'b', event: m.event, payload: m.payload }); return 'ok'; },
  };
} }; }
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        ctx = await b.new_context(viewport={'width': 1000, 'height': 600}); errs = []
        if os.path.exists(THREE_LOCAL): await ctx.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await ctx.route('**/@supabase/supabase-js@2/+esm', lambda r: r.fulfill(body=FAKE_SUPA, content_type='application/javascript'))
        await ctx.route('https://fonts.**', lambda r: r.abort())
        pages = []
        for nick in ['Anna', 'Bruno']:
            pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(5000)
            await pg.evaluate(f"document.getElementById('nick').value='{nick}';__g.start();__g.setDist&&__g.setDist(9)")
            pages.append(pg)
        st = "(()=>{const g=__g;return {online:g.MP.online,supa:!!(g.MP.room&&g.MP.room.supa),ghosts:[...g.MP.ghosts.values()].map(x=>x.nick+(x.mesh&&x.mesh.visible?'':'(nascosto)'))}})()"
        async def until(pg, js, sec=60):
            for _ in range(sec * 2):
                if await pg.evaluate(js): return True
                await pg.wait_for_timeout(500)
            return False
        ok = all([await until(pg, "__g.MP.online===1") for pg in pages])
        print('si vedono a vicenda:', ok); print('Anna ', await pages[0].evaluate(st)); print('Bruno', await pages[1].evaluate(st))
        await pages[1].bring_to_front(); await pages[1].keyboard.press('1')
        print('emote ricevuta da Anna:', await until(pages[0], "[...__g.MP.ghosts.values()].some(g=>!!g.bubble)", 20))
        await pages[0].bring_to_front(); await pages[0].evaluate("(()=>{const g=[...__g.MP.ghosts.values()][0];__g.player.pos.set(g.pos.x+3,__g.player.pos.y,g.pos.z+3)})()")
        await pages[0].wait_for_timeout(1500)
        os.makedirs(os.path.join(ROOT, 'shots'), exist_ok=True); await pages[0].screenshot(path=os.path.join(ROOT, 'shots', 'supa.png'))
        # classifica: Bruno guadagna e salva, Anna la ricarica e lo vede
        await pages[1].evaluate("__g.state.money=4321;__g.LB.t=0")
        await pages[0].wait_for_timeout(3000)
        await pages[0].evaluate("__g.state.money=1200;__g.LB.t=0"); await pages[0].wait_for_timeout(2000)
        print('classifica di Anna:', await pages[0].evaluate("(async()=>{await new Promise(r=>setTimeout(r,500));__g.lbToggle(true);return [...document.querySelectorAll('#lbList ol li')].map(li=>li.textContent)})()"))
        await pages[0].screenshot(path=os.path.join(ROOT, 'shots', 'supa_lb.png'))
        await pages[1].close(run_before_unload=True)
        print('Bruno uscito, Anna lo toglie:', await until(pages[0], "__g.MP.online===0&&__g.MP.ghosts.size===0", 20))
        print(errs); await b.close()
asyncio.run(main())
