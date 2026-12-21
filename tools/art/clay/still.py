"""The still picture of him that stands in the garage until the live figure is ready.
python still.py            (writes art/him-up.webp and art/him-down.webp, and HIM in app/garage.js)
Run it again whenever the model, the clay colors or the lamps change."""
import base64, io, os, re, sys, threading, http.server, json
from playwright.sync_api import sync_playwright
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.css': 'text/css'}
    def __init__(s, *a, **k): super().__init__(*a, directory=R, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist'])
    for look, name in (('paper', 'up'), ('garage', 'down')):
        pg = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, service_workers='block').new_page()
        pg.on("pageerror", lambda e: print("ERR", e)); pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html#map')
        pg.wait_for_selector('.map-stage.is-3d', state='attached', timeout=15000)
        m = pg.evaluate("""async look => { document.documentElement.dataset.look = look;
          const { figure } = await import(new URL('app/figure/map3d.js', document.baseURI)), m = await figure(), { fig } = m, c = m.canvas;
          m.recolor(); const was = { ...fig.getView() }; fig.setView({ ...was, yaw: 0, pitch: 0, zoom: 1, panX: 0, panY: 0, lift: 0, side: 0 }); fig.render();
          const f = m.frame, url = c.toDataURL('image/png'), w = c.clientWidth, h = c.clientHeight;
          fig.setView({ top: 0, bottom: 0 }); const half = fig.half();          // width decides, on a phone this narrow
          c.style.width = '3000px'; fig.resize(); fig.render(); const tall = fig.half() / .515;   // and here height does
          return { url, w, h, ppm: f.ppm, floorX: f.x, floorY: f.y + .95 * f.ppm, foot: (was.top - was.bottom) / 2 + Math.max(0, h - was.top - was.bottom - tall * 1.03 * f.ppm) * .36, wide: half * w / h / .52, tall }; }""", look)
        im = Image.open(io.BytesIO(base64.b64decode(m['url'].split(',')[1])))
        k = im.width / m['w']; P = m['ppm']; above = 1.92
        y0 = round((m['floorY'] - above * P) * k); y1 = min(im.height, round((m['floorY'] + .22 * P) * k))
        im.crop((0, y0, im.width, y1)).save(f'{R}/art/him-{name}.webp', quality=86, method=6)
        r = lambda v: round(v, 4)
        him = dict(tall=r(m['tall']), wide=r(m['wide']), footX=r((m['floorX'] - m['w'] / 2) / P), footY=r((m['floorY'] - m['h'] / 2 - m['foot']) / P),
                   left=r(m['floorX'] / P), above=r((m['floorY'] - y0 / k) / P), w=r(m['w'] / P), h=r((y1 - y0) / k / P))
        print(name, him, os.path.getsize(f'{R}/art/him-{name}.webp') // 1024, 'KB')
    b.close()
f = R + '/app/garage.js'; s = open(f, encoding='utf-8').read()
line = '{ ' + ', '.join(f'{k}: {v}' for k, v in him.items()) + ' }'
open(f, 'w', encoding='utf-8').write(re.sub(r'const HIM = .*;', f'const HIM = {line};', s))
