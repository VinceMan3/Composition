"""The drawings in the corners of the pages: python sketch.py outdir [name ...]
The app's own clay figure, modeled in white under one hard light, then redrawn by
ballpoint.py like a plate in an old muscle magazine. He always sits in the middle."""
import sys,threading,http.server,os,io,base64,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.environ.get('REPO',r'C:\Users\vince\OneDrive\Documents\Code\Composition'); out=sys.argv[1]; only=sys.argv[2:]; os.makedirs(out,exist_ok=True)
#        pose, yaw (None = its own side), how much of him shows, measured down from the top of his head (1 = all of him)
WANT={'front-double-biceps':('front-double-biceps',None,.50),'front-lat-spread':('front-lat-spread',None,.50),'side-chest':('side-chest',None,.50),
 'side-triceps':('side-triceps',None,.50),'three-quarter-back':('back-double-biceps',205,.52),'abs-and-thighs':('abs-and-thighs',None,.72),'vacuum':('vacuum',None,.54),'back-double-biceps':('back-double-biceps',None,.52)}
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript'}
    def __init__(s,*a,**k): super().__init__(*a,directory=R,**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_address[1]}/'
JS=r'''async ([U,want])=>{const {createFigure}=await import(U+'app/figure/figure3d.js');const {makePoser}=await import(U+'app/figure/poser.js');const P=await import(U+'app/figure/poses.js');
 const info=await (await fetch(U+'model/figure.json')).json(),cv=document.querySelector('canvas');
 const fig=await createFigure(cv,{modelUrl:U+'model/figure.bin',info,colors:{clay:'#f4f4f4',deep:'#707070',hair:'#3a3a3a',trunks:'#5050f0',line:'#101010',red:'#f4f4f4',key:'#ffffff',keyPower:2.6,fill:'#ffffff',fillPower:.12,rim:'#ffffff',rimPower:.2,sky:'#ffffff',ground:'#777777',skyPower:.42,floor:'rgba(0,0,0,0)'}});
 const poser=makePoser(fig,{groups:P.GROUPS,parts:info.parts}),res={};
 for(const [n,[id,yaw]] of Object.entries(want)){const s=P.POSES.find(p=>p.id===id);if(!s){res[n]='no pose '+id+' in '+P.POSES.map(p=>p.id);continue}
  poser.snap(s);fig.select('');fig.setView({yaw:(yaw??(s.face||0))*Math.PI/180,pitch:0,zoom:.92,panX:0,panY:0,lift:0,top:0,bottom:0});fig.render();res[n]=cv.toDataURL('image/png')}
 return res}'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1300,'height':1500},device_scale_factor=2); pg.on('pageerror',lambda e:print('!',e))
    pg.goto(U+'manifest.webmanifest'); pg.set_content('<body style="margin:0"><canvas style="width:100vw;height:100vh;display:block"></canvas>')
    res=pg.evaluate(JS,[U,{k:v for k,v in WANT.items() if not only or k in only}]); b.close()
def draw(kv):
    n,u=kv
    if not u.startswith('data:'): return print(n,u)
    raw=f'{out}/_{n}.png'; im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA'); a=np.asarray(im)[...,3]>100
    # find him, take as much of him as asked for, and put that right in the middle of the picture
    ys=np.where(a.any(1))[0]; top=ys[0]; tall=(ys[-1]-top)*WANT[n][2]; part=a[top:int(top+tall)]; xs=np.where(part.sum(0)>2)[0]; w=xs[-1]-xs[0]; H_=max(tall*1.05,w*1.09*1.05); W_=H_/1.05
    x0=(xs[0]+xs[-1])/2-W_/2; y0=top-H_*.045; im.crop([int(v) for v in (x0,y0,x0+W_,y0+H_)]).resize((960,1008),Image.LANCZOS).save(raw)
    subprocess.run([sys.executable,os.path.join(HERE,'ballpoint.py'),raw,f'{out}/{n}.png'],check=True)
    im=Image.open(f'{out}/{n}.png').resize((640,672),Image.LANCZOS); f=f'{out}/sketch-{n}.webp'; im.save(f,quality=82,method=6,alpha_quality=85); print(n,os.path.getsize(f)//1024,'KB')
with ThreadPoolExecutor(4) as ex: list(ex.map(draw,res.items()))
c=[k for k in res if os.path.exists(f'{out}/sketch-{k}.webp')]; S=Image.new('RGB',(4*420,2*441*((len(c)+3)//4)),'#D8A93A')
for i,n in enumerate(c):
    m=Image.open(f'{out}/sketch-{n}.webp').convert('RGBA').resize((420,441),Image.LANCZOS)
    S.paste(m,(i%4*420,i//4*441),m); S.paste('#5C1A27',(i%4*420,(i//4+(len(c)+3)//4)*441,i%4*420+420,(i//4+(len(c)+3)//4)*441+441)); S.paste(m,(i%4*420,(i//4+(len(c)+3)//4)*441),m)
S.save('_sketch.png')
