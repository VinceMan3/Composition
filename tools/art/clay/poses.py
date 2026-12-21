"""The little pictures of the poses on the Map: python poses.py out.webp [trunk color]
art/poses.webp has maroon trunks, for the garage look; art/poses-blue.webp blue ones (--clay-trunks by day).
One sheet, four across: standing easy first, then every pose in the order of app/figure/poses.js."""
import sys,threading,http.server,os,io
from playwright.sync_api import sync_playwright
from PIL import Image
R=os.environ.get('REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); C=176; LOW=('atlas','kneeling-classic')
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript'}
    def __init__(s,*a,**k): super().__init__(*a,directory=R,**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_address[1]}/'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist']); g=b.new_page(viewport={'width':2*C,'height':2*C}); g.goto(U+'manifest.webmanifest')
    g.set_content('<body style="margin:0;background:transparent"><canvas style="width:100vw;height:100vh;display:block"></canvas>')
    ids=g.evaluate("""async ([U,T])=>{const {createFigure}=await import(U+'app/figure/figure3d.js');const {makePoser}=await import(U+'app/figure/poser.js');window.P=await import(U+'app/figure/poses.js');const info=await (await fetch(U+'model/figure.json')).json();window.fig=await createFigure(document.querySelector('canvas'),{modelUrl:U+'model/figure.bin',info,colors:{floor:'rgba(0,0,0,0)',...(T?{trunks:T}:{})}});window.poser=makePoser(fig,{groups:P.GROUPS,parts:info.parts});return P.POSES.map(p=>p.id)}""",[U,(sys.argv+[""])[2]])
    sheet=Image.new('RGBA',(4*C,4*C))
    for i,d in enumerate(['']+ids):
        g.evaluate("""([id,low])=>{const s=P.POSES.find(p=>p.id===id)||poser.stand;poser.snap(s);fig.setView({yaw:(s.face||0)*Math.PI/180,zoom:low?1.1:1.75,panY:low?0:.42});fig.render()}""",[d,d in LOW])
        im=Image.open(io.BytesIO(g.screenshot(omit_background=True))).convert('RGBA').resize((C,C),Image.LANCZOS); sheet.paste(im,(i%4*C,i//4*C))
    b.close()
sheet.save(sys.argv[1],quality=84,method=6); print(sys.argv[1],os.path.getsize(sys.argv[1]))
