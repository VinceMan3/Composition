"""hires.py DIR OUT.png W H pose yaw zoom panY [panX]: one clean render on white"""
import sys, threading, http.server, functools
from playwright.sync_api import sync_playwright
d, out, W, H, pose, yaw, zoom, pan, *px = sys.argv[1:]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=d))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': int(W), 'height': int(H)}, device_scale_factor=2)
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); pg.wait_for_function('window.ready', timeout=120000)
    pg.add_style_tag(content='.bar,.dock,#name,#sheet{display:none!important} body::before{display:none!important} :root{--paper:#fff!important}')
    pg.evaluate("""([pose, yaw, zoom, pan, px]) => { const spec = POSES.find(p => p.id === pose) || poser.stand; poser.snap(spec);
      fig.setView({ yaw: (yaw === 'face' ? (spec.face || 0) : +yaw) * Math.PI / 180, pitch: 0, zoom, panX: px, panY: pan }); fig.render(); }""", [pose, yaw, float(zoom), float(pan), float(px[0]) if px else 0])
    pg.wait_for_timeout(300); pg.screenshot(path=out)
