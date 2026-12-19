"""Pictures of the app on a phone, for looking over a change.

python tools/shots.py out.png look:garage tab:map shot click:.map-turn shot

 seed:full first for a notebook with months of training in it.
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
FULL='''() => { const pages = [], day = n => new Date(Date.UTC(2026, 10, 13) - n * 864e5).toISOString().slice(0, 10);
  const row = (w, r, n) => Array.from({ length: n }, (_, i) => ({ w: String(w), r: String(r - (i === n - 1 ? 1 : 0)), rpe: '', done: true }));
  const plan = { 5: ['Chest day', [['bench-press', 235, 5, 4], ['incline-bench-press', 165, 8, 3], ['db-fly', 35, 12, 3], ['db-curl', '', 12, 2]]], 1: ['Back day', [['deadlift', 425, 3, 3], ['barbell-row', 185, 8, 3], ['pull-up', '', 9, 3]]], 3: ['Leg day', [['squat', 345, 5, 4], ['leg-press', 450, 10, 3], ['leg-curl', 110, 12, 3]]] };
  for (let n = 120; n > 0; n--) { const date = day(n), p = plan[new Date(date + 'T12:00:00Z').getUTCDay()]; if (!p) continue; const k = Math.floor(n / 14) * 5;
    pages.push({ id: 'd' + n, date, title: p[0], startedAt: 0, filedAt: 3900000, unit: 'lb', lifts: p[1].map(([liftId, w, r, c]) => ({ liftId, sets: row(w && w - (w > 150 ? k : 0), r, c) })), cardio: p[0] === 'Back day' && n % 3 ? [{ kindId: 'heavy-bag', values: { rounds: '6', minutes: '18' }, done: true }] : [],
      summary: n % 14 === 0 || n === 2 ? { records: [{ name: p[0] === 'Leg day' ? 'Squat' : p[0] === 'Back day' ? 'Deadlift' : 'Bench Press', now: 402 - k, was: 396 - k }] } : undefined }); }
  localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb', restSeconds: 120, sex: 'men' }, draft: null, customLifts: [], pages,
    weighins: [60, 46, 32, 18, 4].map((n, i) => ({ date: day(n), w: 184 - i * 0.8 })), measures: ['arms', 'chest', 'waist'].flatMap((site, i) => [{ site, date: day(50), in: [16, 43, 33][i] }, { site, date: day(5), in: [16.5, 43.5, 32.25][i] }]) })); }'''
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
    page.evaluate(FULL if 'seed:full' in steps else MONTHS); page.reload(); page.wait_for_selector('.page'); page.wait_for_timeout(600)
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
