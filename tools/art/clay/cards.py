"""The 46 card pictures: python cards.py outdir [part ...]
Each muscle in red, held in its own Flex it pose, see-through behind him. Drawn by the app's own code."""
import sys,threading,http.server,json,os,io,base64
from playwright.sync_api import sync_playwright
from PIL import Image
R=os.environ.get('REPO',r'C:\Users\vince\OneDrive\Documents\Code\Composition'); out=sys.argv[1]; only=sys.argv[2:]; os.makedirs(out,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript'}
    def __init__(s,*a,**k): super().__init__(*a,directory=R,**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_address[1]}/'; W,Hh=736,530
# looked over one by one: a better side, pose or closeness for the ones that need it
SAY=json.load(open('cards.json')) if os.path.exists('cards.json') else {}
JS=r'''async ([U,only,SAY,TR])=>{
 const {createFigure}=await import(U+'app/figure/figure3d.js');const {makePoser}=await import(U+'app/figure/poser.js');const P=await import(U+'app/figure/poses.js');const {PARTS}=await import(U+'content/muscles.js');
 const info=await (await fetch(U+'model/figure.json')).json(); const cv=document.querySelector('canvas');
 const css=getComputedStyle(document.documentElement), g=n=>css.getPropertyValue(n).trim();
 const fig=await createFigure(cv,{modelUrl:U+'model/figure.bin',info,colors:{clay:g('--clay'),deep:g('--clay-deep'),hair:g('--clay-hair'),trunks:TR,line:g('--clay-line'),red:g('--clay-red'),key:g('--lamp'),keyPower:g('--lamp-power'),fill:g('--lamp-fill'),fillPower:.5,rim:g('--lamp-rim'),rimPower:g('--lamp-rim-power'),sky:g('--lamp-room'),ground:g('--lamp-floor'),skyPower:.62,floor:'rgba(0,0,0,0)',tune:{uDim:.86}}});
 const poser=makePoser(fig,{groups:P.GROUPS,parts:info.parts}), res={}, D=Math.PI/180, W=cv.clientWidth,H=cv.clientHeight;
 const still={panX:0,panY:0,zoom:1,pitch:0,lift:0,top:0,bottom:0};
 for(const part of PARTS){ if(only.length&&!only.includes(part.id))continue;
  const say=SAY[part.id]||{}, find=id=>id==='stand'?poser.stand:P.POSES.find(p=>p.id===id)||P.FLEX_MOVES[id], back=part.view==='back';
  fig.select(part.id);
  // the pose and the side it shows best in: its own Flex it move if it can, and as square on as it can be
  let best=null; const mid=back?180:0;
  for(const [pose,k] of say.pose?[[say.pose,1]]:[[part.group,1],['stand',.5],['front-double-biceps',.5],['back-double-biceps',.5]]){
   const move=find(pose); poser.snap({...move,flex:{[part.group]:.8}}); const ppm2=(H/(2*fig.half()))**2;
   for(const yaw of say.yaw!==undefined?[say.yaw]:[-80,-60,-45,-30,-15,0,15,30,45,60,80,100,120,135,150,165,180,195,210,225,240,260]){ fig.setView({...still,yaw:yaw*D}); fig.render(); const r=fig.partRect(part.id); if(!r)continue;
    let off=Math.abs(yaw-mid); if(off>180)off=360-off; const n=r.count/ppm2*k*(1-off/(part.view==='both'?330:230)); if(!best||n>best.n)best={n,yaw,pose}; } }
  if(!best){res[part.id]=null;continue}
  poser.snap({...find(best.pose),flex:{[part.group]:.8}});
  fig.setView({...still,yaw:best.yaw*D}); fig.render();
  const all=fig.partRect(part.id), ppm=H/(2*fig.half()), c=W/2;
  let b=all; const l=fig.partRects(0,c).get(part.id), r=fig.partRects(c).get(part.id);
  if(l&&r&&r.left-l.right>.05*ppm) b=l.count>r.count*.75?l:r;      // one side of him
  const wide=b.right-b.left, tall=b.bottom-b.top, z=Math.min(say.max||4,(say.fill||.46)*H/tall,(say.fill||.46)*1.25*W/wide);
  const x=((b.left+b.right)/2-W/2)/ppm, y=-((b.top+b.bottom)/2-H/2)/ppm;
  fig.setView({...still,yaw:best.yaw*D,zoom:z,panX:x*(say.in??.82),panY:y,lift:-H*.07}); fig.render();
  res[part.id]={pose:best.pose,url:cv.toDataURL('image/png'),yaw:best.yaw,z:+z.toFixed(2)};
 } return res }'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':W,'height':Hh},device_scale_factor=2); pg.on('pageerror',lambda e:print('!',e))
    pg.goto(U+'manifest.webmanifest'); pg.set_content(f'<link rel=stylesheet href="{U}content/colors.css"><body style="margin:0"><canvas style="width:100vw;height:100vh;display:block"></canvas>'); pg.wait_for_timeout(300)
    # the same lamps for both looks (the garage's): only his trunks change, maroon or blue
    TR=pg.evaluate("()=>{const v=()=>getComputedStyle(document.documentElement).getPropertyValue('--clay-trunks').trim(),blue=v();document.documentElement.dataset.look='garage';return [v(),blue]}")
    res=pg.evaluate(JS,[U,only,SAY,TR[0]]); day=pg.evaluate(JS,[U,only,SAY,TR[1]]); b.close()
import numpy as np
tot=0; cells=[]; blues=[]
for k,v in res.items():
    if not v: print('HIDDEN',k); continue
    im=Image.open(io.BytesIO(base64.b64decode(v['url'].split(',')[1]))).resize((W,Hh),Image.LANCZOS); f=f'{out}/card-{k}.webp'; im.save(f,quality=74,method=6,alpha_quality=80); tot+=os.path.getsize(f)
    blue=Image.open(io.BytesIO(base64.b64decode(day[k]['url'].split(',')[1]))).resize((W,Hh),Image.LANCZOS)      # a second picture, only where his trunks show
    if (np.abs(np.asarray(blue).astype(int)-np.asarray(im)).max(2)>14).mean()>.002: f=f'{out}/card-{k}-blue.webp'; blue.save(f,quality=74,method=6,alpha_quality=80); tot+=os.path.getsize(f); blues.append(k)
    bg=Image.new('RGBA',im.size,'#A9CBE0'); bg.alpha_composite(im); cells.append((k,v,bg.convert('RGB').resize((W//3,Hh//3))))
print('blue trunks show on:',blues); print(len(cells),'pictures',tot//1024,'KB')
from PIL import ImageDraw
c=8; S=Image.new('RGB',(c*W//3+c,-(-len(cells)//c)*(Hh//3+14)),'white'); d=ImageDraw.Draw(S)
for i,(k,v,im) in enumerate(cells): x,y=i%c*(W//3+1),i//c*(Hh//3+14); S.paste(im,(x,y+14)); d.text((x+2,y+1),f"{k} {v['pose'][:9]} {v['yaw']} x{v['z']}",fill='black')
S.save('_cards.png')
