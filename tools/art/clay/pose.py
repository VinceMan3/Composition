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
    r=pg.evaluate('''async U=>{const {makeSkeleton}=await import(U+'app/figure/skeleton.js');const {makePoser}=await import(U+'app/figure/poser.js');const {POSES,GROUPS}=await import(U+'app/figure/poses.js');
    const info=await (await fetch(U+'model/figure.json')).json(); const out={};
    const rig=makeSkeleton(info.bones); const fig={rig,flex:new Float32Array(48),posed(){rig.update()}}; const ps=makePoser(fig,{groups:GROUPS,parts:info.parts});
    for(const s of [...POSES,{id:'boxer-a',face:62,body:{pelvis:{twist:10,bend:4},spine:{twist:-34,bend:12},head:{twist:16,bend:10}},arm:{l:{abd:20,raise:52,rot:-22,elbow:128,pron:10,fist:1,reach:10},r:{abd:24,raise:101,swing:16,rot:-30,elbow:16,pron:30,fist:1,reach:22}},leg:{l:{flex:30,knee:34,rot:10,abd:8},r:{flex:-19,knee:4,ankle:8,toes:10,rot:24,abd:12}},flex:{chest:.8,'front-delts':.9,'side-delts':.6,triceps:.8,biceps:.6,abs:.8,obliques:.7,quads:.8,calves:.7,lats:.6,forearms:.6}},
{id:'boxer-b',face:-62,body:{pelvis:{twist:-8,bend:2},spine:{twist:14,bend:-6},head:{twist:-30,bend:-14,tilt:14}},arm:{l:{abd:24,raise:30,rot:-34,elbow:104,pron:10,fist:1},r:{abd:22,raise:62,rot:-10,elbow:112,pron:10,fist:1,reach:8}},leg:{r:{flex:26,knee:30,rot:12,abd:8},l:{flex:-17,knee:4,ankle:6,toes:8,rot:24,abd:12}},flex:{chest:.6,'front-delts':.8,'side-delts':.6,biceps:.7,abs:.9,obliques:.7,quads:.8,calves:.7,forearms:.6}},
{id:'spread',face:200,body:{pelvis:{twist:4},spine:{twist:10,bend:-8},head:{twist:34,bend:-10}},arm:{l:{abd:122,swing:-8,rot:40,elbow:14,wrist:-14,fist:.1},r:{abd:116,swing:-8,rot:40,elbow:16,wrist:-14,fist:.1}},leg:{l:{abd:7,rot:12},r:{abd:6,rot:10}},flex:{lats:.9,'upper-back':1,'rear-delts':.9,'side-delts':.9,traps:.8,triceps:.8,biceps:.4,'lower-back':.8,glutes:.8,hamstrings:.6,forearms:.5}},
{id:'tribute',face:-12,body:{pelvis:{twist:-6},spine:{twist:-12,bend:-4,tilt:-6},head:{twist:26,bend:14}},arm:{r:{abd:44,swing:30,rot:-74,elbow:100,pron:40,wrist:20,fist:.6,reach:14},l:{abd:146,swing:40,rot:80,elbow:146,pron:10,fist:.5}},leg:{l:{abd:7,rot:14},r:{abd:6,rot:10,flex:4,knee:6}},flex:{chest:.8,abs:1,obliques:.9,serratus:1,lats:.7,biceps:.8,triceps:1,'front-delts':.9,'side-delts':1,forearms:.7,quads:.9}},
{id:'rest',arm:{'*':{abd:62,fist:.02}},leg:{'*':{abd:13}},flex:{}},
{id:'stand',body:{head:{bend:8,twist:12}},arm:{'*':{abd:16,elbow:14,fist:.35,rot:-8}},leg:{l:{abd:5,rot:12},r:{abd:4,rot:8,flex:5,knee:8}},flex:{chest:.5,abs:.5,quads:.5,'side-delts':.5}}]){ps.snap(s);
      out[s.id]={face:s.face||0,vac:s.vac||0,mats:Array.from(rig.mats),flex:Array.from(fig.flex),names:rig.names,head:rig.posHead.map(v=>[v.x,v.y,v.z]),tail:rig.posTail.map(v=>[v.x,v.y,v.z])}}
    return {out,fs:info.flexScale,vs:info.vacScale,headinfo:info.head,parts:info.parts,pieces:info.pieces}}''',U)
    import json; json.dump(r,open(sys.argv[1],'w')); b.close()
