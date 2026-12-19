"""python shot.py model.bin out.png WxH shot...   shot = pose[:yaw[:zoom[:panX[:panY[:select]]]]], yaw 'f' = the pose's own side"""
import sys,threading,http.server,json,os
from playwright.sync_api import sync_playwright
from PIL import Image
R=os.environ.get('REPO',r'C:\Users\vince\OneDrive\Documents\Code\Composition'); MODEL=os.path.abspath(sys.argv[1])
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript'}
    def __init__(s,*a,**k): super().__init__(*a,directory=R,**k)
    def translate_path(s,p): return MODEL if 'TESTMODEL' in p else super().translate_path(p)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_address[1]}/'; W,Hh=map(int,sys.argv[3].split('x')); shots=sys.argv[4:]; TMPP='_s_'+os.path.basename(sys.argv[2]); COL=json.loads(os.environ.get('COL','{}')); BG=os.environ.get('BG','#6b5a4c')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist','--force-high-performance-gpu'])
    pg=b.new_page(viewport={'width':W,'height':Hh},device_scale_factor=2); pg.on('console',lambda m:print('>',m.text[:1500])); pg.on('pageerror',lambda e:print('!',e))
    pg.goto(U+'manifest.webmanifest'); pg.set_content(f'<body style="margin:0;background:{BG}"><canvas style="width:100vw;height:100vh;display:block"></canvas>')
    ok=pg.evaluate('''async ([U,C])=>{const {createFigure}=await import(U+'app/figure/figure3d.js');const {makePoser}=await import(U+'app/figure/poser.js');const P=await import(U+'app/figure/poses.js');
      const info=await (await fetch(U+'model/figure.json')).json(); const t=performance.now(); window.fig=await createFigure(document.querySelector('canvas'),{modelUrl:U+'TESTMODEL',info,colors:C}); window.poser=makePoser(fig,{groups:P.GROUPS,parts:info.parts}); window.P=P; return performance.now()-t}''',[U,COL]); print('load ms',ok)
    ims=[]
    for s in shots:
        f=s.split(':')+['']*6
        pg.evaluate('''([id,yaw,z,x,y,sel])=>{let s=P.POSES.find(p=>p.id===id); if(!s&&P.FLEX_MOVES[id])s={...P.FLEX_MOVES[id],flex:{[id]:1}}; poser.snap(s||poser.stand); fig.select(sel||''); fig.setView({yaw:(yaw===''||yaw==='f'?((s&&s.face)||0):+yaw)*Math.PI/180,zoom:+z||1,panX:+x||0,panY:+y||0}); fig.render()}''',f[:6])
        pg.screenshot(path=TMPP); ims.append(Image.open(TMPP).convert('RGB').copy())
    if os.environ.get('FPS'): print('ms per frame',pg.evaluate('''()=>{const px=new Uint8Array(4),gl=fig.renderer.getContext();const t=performance.now();for(let i=0;i<60;i++){fig.view.yaw+=.05;fig.render();gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)}return (performance.now()-t)/60}'''))
    c=min(int(os.environ.get('COLS','5')),len(ims)); w,h=ims[0].size; S=Image.new('RGB',(w*c,h*-(-len(ims)//c)))
    for i,m in enumerate(ims): S.paste(m,(i%c*w,i//c*h))
    k=float(os.environ.get('K','1')); S=S.resize((int(S.width*k),int(S.height*k)),Image.LANCZOS) if k!=1 else S
    S.save(sys.argv[2]); b.close()
