"""Pictures of the app on a phone, for looking over a change.

python tools/shots.py out.png look:garage tab:map shot click:.map-turn shot

 Steps: look:garage|paper tab:map click:sel js:code wait:ms drag:x1,y1,x2,y2 shot size:WxH"""
import sys, os, re, io, http.server, threading
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
from PIL import Image
class S(http.server.ThreadingHTTPServer):
    request_queue_size=64; daemon_threads=True
    def handle_error(self,*a): pass
class F(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript','.css':'text/css'}
    def __init__(s,*a,**k): super().__init__(*a,directory=REPO,**k)
    def log_message(s,*a): pass
srv=S(('127.0.0.1',0),F); threading.Thread(target=srv.serve_forever,daemon=True).start()
src=open(REPO+'/tools/test/run.py',encoding='utf-8').read()
m=re.search(r'^( *)MONTHS = r?"""(.*?)"""',src,re.S|re.M); MONTHS=m.group(2)
out,*steps=sys.argv[1:]
shots=[]
w,h=390,844
for s in steps:
    if s.startswith('size:'): w,h=map(int,s[5:].split('x'))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=float(os.environ.get('K','2')),service_workers='block',has_touch=True)
    page=c.new_page(); page.on('console',lambda m: print('console',m.type,m.text[:200]) if m.type in('error',) or (False) else None); page.on('pageerror',lambda e:print('ERR',e))
    page.clock.set_system_time('2026-11-13T12:00:00')
    page.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html'); page.wait_for_selector('.page')
    page.evaluate(MONTHS); page.reload(); page.wait_for_selector('.page'); page.wait_for_timeout(600)
    for s in steps:
        k,_,v=s.partition(':')
        if k=='look': page.evaluate("v=>{const d=document.documentElement; if(v==='garage') d.dataset.look='garage'; else delete d.dataset.look;}",v); page.evaluate("import(new URL('app/figure/map3d.js',document.baseURI)).then(m=>m.recolor?.())")
        elif k=='tab':
            page.evaluate("v=>location.hash='#'+v",v); page.wait_for_timeout(700)
            if v=='map': page.wait_for_selector('.map-stage.is-3d',timeout=60000); page.wait_for_timeout(700)
        elif k=='click': page.click(v); page.wait_for_timeout(900)
        elif k=='at': page.mouse.click(*map(float,v.split(','))); page.wait_for_timeout(1000)
        elif k=='drag':   # drag:x1,y1,x2,y2
            x1,y1,x2,y2=map(float,v.split(',')); page.mouse.move(x1,y1); page.mouse.down()
            for i in range(1,9): page.mouse.move(x1+(x2-x1)*i/8,y1+(y2-y1)*i/8); page.wait_for_timeout(30)
            page.wait_for_timeout(250); page.mouse.up(); page.wait_for_timeout(500)
        elif k=='js': print(page.evaluate(v))
        elif k=='wait': page.wait_for_timeout(int(v))
        elif k=='shot': page.mouse.move(1,1); shots.append(Image.open(io.BytesIO(page.screenshot())).convert('RGB'))
    b.close()
W=sum(i.width for i in shots)+12*(len(shots)-1); im=Image.new('RGB',(W,max(i.height for i in shots)),'#888'); x=0
for i in shots: im.paste(i,(x,0)); x+=i.width+12
im.save(out); print(im.size)
