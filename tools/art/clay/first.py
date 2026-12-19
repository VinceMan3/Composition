import sys,time
from playwright.sync_api import sync_playwright
import http.server,threading,functools
R=r'C:\Users\vince\OneDrive\Documents\Code\Composition'
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript'}
    def __init__(s,*a,**k): super().__init__(*a,directory=R,**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_address[1]}/'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist','--force-high-performance-gpu'])
    pg=b.new_page(viewport={'width':1200,'height':800}); pg.on('console',lambda m:print(m.text)); pg.on('pageerror',lambda e:print(e))
    pg.goto(U+'manifest.webmanifest')
    pg.set_content('<body style="margin:0;background:#33363B;display:flex"></body>')
    t=time.time()
    print(pg.evaluate('''async U=>{const {createFigure}=await import(U+'app/figure/figure3d.js');const {makePoser}=await import(U+'app/figure/poser.js');const {POSES,GROUPS}=await import(U+'app/figure/poses.js');
    const info=await (await fetch(U+'model/figure.json')).json(); let r='';
    for(const id of ['front-double-biceps','side-chest','side-triceps']){const c=document.createElement('canvas');c.style.cssText='width:400px;height:800px';document.body.append(c);
     const f=await createFigure(c,{modelUrl:U+'model/figure.bin',info,colors:{ink:'#C4B2EA',shade:'#000',tone:.6,light:'rgba(196,186,220,.5)'}});const s=POSES.find(p=>p.id==id);makePoser(f,{groups:GROUPS,parts:info.parts}).snap(s);f.setView({yaw:s.face*Math.PI/180});f.render();
     const g=f.renderer.getContext();const e=g.getExtension('WEBGL_debug_renderer_info');r=g.getParameter(e.UNMASKED_RENDERER_WEBGL)+' '+JSON.stringify(f.rig.restBox)+f.rig.floorY}
    return r}''',U),time.time()-t)
    pg.wait_for_timeout(300); pg.screenshot(path=sys.argv[1]); b.close()
