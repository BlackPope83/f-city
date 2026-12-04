"""Trapano: impugnato nella mano destra, fora solo dove la punta tocca davvero (muri, colonne, alberi, palme);
nel minigioco Buca e Fissa la punta del trapano sta dove punti e si fora lì (niente mirino per il trapano).
Uso: python3 tests/drill_test.py  (screenshot in shots/drill_*.png, stampa [] se non ci sono errori JS)"""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
THREE_LOCAL = os.path.join(ROOT, 'vendor', 'three.module.js')
CHROME = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
SHOT = lambda n: os.path.join(ROOT, 'shots', 'drill_' + n + '.png')
HIDE = "for (const id of ['help','sub','big']) document.getElementById(id).classList.remove('on');"
# cammina verso il bersaglio finché la punta tocca (max 25 m), poi fora
APPROACH = """(async (x,z)=>{const g=__g;const a=Math.atan2(x-g.player.pos.x,z-g.player.pos.z);g.setYaw(a);g.player.yaw=a;g.setPitch(.32);
  for(let k=0;k<500;k++){if(g.aimHit())break;const d=Math.hypot(x-g.player.pos.x,z-g.player.pos.z);if(d<.3)break;g.player.pos.x+=(x-g.player.pos.x)/d*.05;g.player.pos.z+=(z-g.player.pos.z)/d*.05;await new Promise(r=>requestAnimationFrame(r));}
  const h=g.aimHit();if(!h){const t=new g.THREE.Vector3(0,0,.3);g.handDrill.localToWorld(t);const near=[];return {tocca:false,dist:+Math.hypot(x-g.player.pos.x,z-g.player.pos.z).toFixed(2),punta:[t.x,t.y,t.z].map(v=>+v.toFixed(2)),target:[x,z]};}const n0=g.wallHoles.length;g.fireDrill();const hole=g.wallHoles[g.wallHoles.length-1];
  const tip=new g.THREE.Vector3(0,0,.3);g.handDrill.localToWorld(tip);
  return {tocca:true,superficie:h.wall,distanzaPuntaContatto:+tip.distanceTo(h.p).toFixed(2),foroFatto:g.wallHoles.length>n0,distanzaForoPunta:hole?+hole.p.distanceTo(h.p).toFixed(3):null}})"""
async def main():
    os.makedirs(os.path.join(ROOT, 'shots'), exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if os.path.exists(THREE_LOCAL): await pg.route('**/three.module.js', lambda r: r.fulfill(path=THREE_LOCAL, content_type='application/javascript'))
        await pg.route('https://fonts.**', lambda r: r.abort()); await pg.route('**/supabase-js**', lambda r: r.abort())
        await pg.goto(GAME + '#debug'); await pg.wait_for_timeout(4000)
        await pg.evaluate("(()=>{document.getElementById('nick').value='Tester';__g.start();document.activeElement.blur();__g.toggleDrill(true);})()")
        await pg.wait_for_timeout(600)
        print('mano destra:', await pg.evaluate("(()=>{const g=__g,p=new g.THREE.Vector3();g.player.mesh.updateMatrixWorld(true);g.handDrill.getWorldPosition(p);const y=g.player.yaw;const right=[-Math.cos(y),Math.sin(y)];return ((p.x-g.player.pos.x)*right[0]+(p.z-g.player.pos.z)*right[1])>0})()"))
        print('lontano dal muro:', await pg.evaluate("(()=>{const g=__g;const n=g.wallHoles.length;g.fireDrill();return {foro:g.wallHoles.length>n,msg:document.getElementById('sub').textContent}})()"))
        # muro: il primo edificio davanti, cercato con un raggio
        wall = await pg.evaluate("""(()=>{const g=__g;const ray=new g.THREE.Raycaster();const o=new g.THREE.Vector3(g.player.pos.x,1.3,g.player.pos.z);let best=null;
          for(let a=0;a<6.28;a+=.2){ray.set(o,new g.THREE.Vector3(Math.sin(a),0,Math.cos(a)));ray.far=30;const h=ray.intersectObjects(g.scene.children.filter(c=>c.isMesh&&c.userData.wall),false)[0];if(h&&(!best||h.distance<best.d))best={d:h.distance,p:[h.point.x,h.point.z]};}return best})()""")
        await pg.wait_for_timeout(1700)
        print('muro:', await pg.evaluate(APPROACH + "(" + str(wall['p'][0]) + "," + str(wall['p'][1]) + ")"))
        await pg.wait_for_timeout(600); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('muro'))
        # albero/palma più vicino (mesh istanziata 'legno')
        tree = await pg.evaluate("""(()=>{const g=__g,M=new g.THREE.Matrix4(),v=new g.THREE.Vector3();let best=null;g.scene.traverse(o=>{if(o.isInstancedMesh&&o.userData.wall==='legno')for(let i=0;i<o.count;i++){o.getMatrixAt(i,M);v.setFromMatrixPosition(M);const d=Math.hypot(v.x-g.player.pos.x,v.z-g.player.pos.z);if(!best||d<best.d)best={d,p:[v.x,v.z]};}});return best})()""")
        await pg.evaluate("(([x,z])=>{const g=__g;g.player.pos.set(x+2.5,0,z+.4);})(" + str(tree['p']) + ")")
        await pg.wait_for_timeout(600)
        print('albero:', await pg.evaluate(APPROACH + "(" + str(tree['p'][0]) + "," + str(tree['p'][1]) + ")"))
        await pg.wait_for_timeout(600); await pg.evaluate(HIDE); await pg.screenshot(path=SHOT('albero'))
        await pg.evaluate("__g.toggleDrill(false)")
        # Buca e Fissa: la punta va dove punti, e il foro si fa lì
        await pg.evaluate("__g.openLab()"); await pg.wait_for_timeout(800)
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(500)
        r = await pg.evaluate("""(async()=>{const g=__g,L=g.LAB;L.phase='play';L.hasDrill=true;L.tool='drill';L.table.visible=false;const h=L.holes.find(h=>!h.drilled);
          const v=new g.THREE.Vector3(h.x,h.y,0).project(L.cam);L.ndc.set(v.x,v.y);await new Promise(r=>setTimeout(r,400));
          const tip=new g.THREE.Vector3(0,0,.3);L.drill.updateMatrixWorld(true);L.drill.localToWorld(tip);
          return {puntaSulSegno:+Math.hypot(tip.x-h.x,tip.y-h.y).toFixed(3),puntaSulMuro:+Math.abs(tip.z).toFixed(3),mirinoVisibile:L.reticle.visible}})()""")
        await pg.screenshot(path=SHOT('lab'))
        print('Buca e Fissa:', r)
        print(errs); await b.close()
asyncio.run(main())
