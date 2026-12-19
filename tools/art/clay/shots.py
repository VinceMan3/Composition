import sys,re,threading,http.server,io; sys.path.insert(0,'tools/test')
from playwright.sync_api import sync_playwright; from PIL import Image as I
src=open('tools/test/run.py',encoding='utf8').read(); i=src.index('MONTHS = '); import ast
t=ast.parse(src); M=next(ast.literal_eval(n.value) for n in ast.walk(t) if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='MONTHS')
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript'}
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
out,w,h,looks=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(','); pages=sys.argv[5:]; ims=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist']); c=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=1.5 if w<700 else 1,service_workers='block'); g=c.new_page(); g.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html'); g.evaluate(M); g.reload(); g.wait_for_timeout(700)
    for l in looks:
        g.evaluate(f"document.documentElement.dataset.look='{l}'")
        for k in pages:
            g.evaluate(f"location.hash='{k}'"); g.wait_for_timeout(4500 if k=='map' else 900); ims.append(I.open(io.BytesIO(g.screenshot())).convert('RGB'))
            print(k,g.evaluate("[...document.querySelectorAll('.page *')].filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflowX==='visible'&&e.clientWidth).map(e=>e.className).slice(0,5).join('|')"))
    b.close()
n=len(pages); s=I.new('RGB',(ims[0].width*n,ims[0].height*len(looks)))
for i,x in enumerate(ims): s.paste(x,(i%n*x.width,i//n*x.height))
s.save(out)
