"""The ballpoint sketches in the corners of the pages: python sketch.py outdir [name ...]
The app's own clay figure, modeled in white under one hard light, then gone over
in navy pen by ballpoint.py: hatching by how dark each spot is, and a loose outline."""
import sys,threading,http.server,os,io,base64,subprocess
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.environ.get('REPO',r'C:\Users\vince\OneDrive\Documents\Code\Composition'); out=sys.argv[1]; only=sys.argv[2:]; os.makedirs(out,exist_ok=True)
#        pose, yaw (None = its own side), zoom, up
WANT={'front-double-biceps':('front-double-biceps',None,1.3,.3),'front-lat-spread':('front-lat-spread',None,1.5,.3),'side-chest':('side-chest',None,1.5,.3),
 'side-triceps':('side-triceps',None,1.5,.3),'three-quarter-back':('back-double-biceps',205,1.36,.31),'abs-and-thighs':('abs-and-thighs',None,1.22,.16),'vacuum':('vacuum',None,1.4,.28),'back-double-biceps':('back-double-biceps',None,1.3,.3)}
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript'}
    def __init__(s,*a,**k): super().__init__(*a,directory=R,**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_address[1]}/'
JS=r'''async ([U,want])=>{const {createFigure}=await import(U+'app/figure/figure3d.js');const {makePoser}=await import(U+'app/figure/poser.js');const P=await import(U+'app/figure/poses.js');
 const info=await (await fetch(U+'model/figure.json')).json(),cv=document.querySelector('canvas');
 const fig=await createFigure(cv,{modelUrl:U+'model/figure.bin',info,colors:{clay:'#f4f4f4',deep:'#707070',hair:'#3a3a3a',trunks:'#8a8a8a',line:'#101010',red:'#f4f4f4',key:'#ffffff',keyPower:3.1,fill:'#ffffff',fillPower:.12,rim:'#ffffff',rimPower:.2,sky:'#ffffff',ground:'#777777',skyPower:.42,floor:'rgba(0,0,0,0)'}});
 const poser=makePoser(fig,{groups:P.GROUPS,parts:info.parts}),res={};
 for(const [n,[id,yaw,zoom,up]] of Object.entries(want)){const s=P.POSES.find(p=>p.id===id);if(!s){res[n]='no pose '+id+' in '+P.POSES.map(p=>p.id);continue}
  poser.snap(s);fig.select('');fig.setView({yaw:(yaw??(s.face||0))*Math.PI/180,pitch:0,zoom,panX:0,panY:up,lift:0,top:0,bottom:0});fig.render();res[n]=cv.toDataURL('image/png')}
 return res}'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':550,'height':720},device_scale_factor=2); pg.on('pageerror',lambda e:print('!',e))
    pg.goto(U+'manifest.webmanifest'); pg.set_content('<body style="margin:0"><canvas style="width:100vw;height:100vh;display:block"></canvas>')
    res=pg.evaluate(JS,[U,{k:v for k,v in WANT.items() if not only or k in only}]); b.close()
def draw(kv):
    n,u=kv
    if not u.startswith('data:'): return print(n,u)
    raw=f'{out}/_{n}.png'; Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).save(raw)
    subprocess.run([sys.executable,os.path.join(HERE,'ballpoint.py'),raw,f'{out}/{n}.png'],check=True)
    im=Image.open(f'{out}/{n}.png').resize((550,720),Image.LANCZOS); f=f'{out}/sketch-{n}.webp'; im.save(f,quality=80,method=6,alpha_quality=85); print(n,os.path.getsize(f)//1024,'KB')
with ThreadPoolExecutor(4) as ex: list(ex.map(draw,res.items()))
c=[k for k in res if os.path.exists(f'{out}/sketch-{k}.webp')]; S=Image.new('RGB',(len(c)*370,960),'#F1E6C4')
for i,n in enumerate(c):
    a=Image.open(f'{out}/sketch-{n}.webp').convert('RGBA'); r=Image.open(f'{out}/_{n}.png').convert('RGBA')
    for j,m in enumerate((a,r)): m=m.resize((367,480),Image.LANCZOS); S.paste(m,(i*370,j*480),m)
S.save('_sketch.png')
