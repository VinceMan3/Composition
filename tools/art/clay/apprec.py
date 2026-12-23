"""A lift filmed in the app's own live 3D gym, the quick way to a video: python apprec.py squat out [day|dim] [frames per second]
Draws every frame just as the app does (figure3d.js, lifts.js, gym3d.js), phone shaped and at twice the
size, then makes it smaller for clean edges. Writes out/app-<lift>/0001.png ... and out/app-<lift>.mp4.
YAW, PITCH, ZOOM, PANX, PANY: the camera. STILL=2.6 only that moment, NAME= another name."""
import sys, os, json, threading, http.server, io, subprocess, time
from playwright.sync_api import sync_playwright
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.environ.get('REPO') or os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIFT, OUT = sys.argv[1:3]; LOOK = sys.argv[3] if len(sys.argv) > 3 else 'day'; FPS = float(sys.argv[4]) if len(sys.argv) > 4 else 30
VIEW = {'bench': (-50, 24, .9, 0, -.25)}.get(LIFT, (28, 7, .8, 0, 0))      # where each lift is seen from
env = lambda k, d: float(os.environ.get(k, d)); NAME = os.environ.get('NAME', f'app-{LIFT}'); STILL = os.environ.get('STILL')
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript'}
    def __init__(s, *a, **k): super().__init__(*a, directory=R, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_address[1]}/'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--force-high-performance-gpu'])
    g = b.new_page(viewport={'width': 720, 'height': 1280}, device_scale_factor=2)
    g.on('pageerror', lambda e: print('!', e)); g.on('console', lambda m: m.type in ('error', 'warning') and 'ReadPixels' not in m.text and print('!', m.text[:300])); g.goto(U + 'manifest.webmanifest')
    g.set_content(f'<link rel="stylesheet" href="{U}content/colors.css"><body style="margin:0;background:#1b1a1c"><canvas style="width:100vw;height:100vh;display:block"></canvas>', wait_until='networkidle')
    long = g.evaluate("""async ([U, LOOK, LIFT, V]) => {
      if (LOOK === 'dim') document.documentElement.dataset.look = 'garage';
      const get = n => import(U + 'app/figure/' + n + '.js'), cs = getComputedStyle(document.documentElement), c = n => cs.getPropertyValue(n).trim();
      const { createFigure } = await get('figure3d'), { makePoser } = await get('poser'), P = await get('poses'), { makeLifter, LIFTS } = await get('lifts'), { addGym } = await get('gym3d');
      const info = await (await fetch(U + 'model/figure.json')).json();
      const colors = { clay: c('--clay'), deep: c('--clay-deep'), hair: c('--clay-hair'), trunks: c('--clay-trunks'), line: c('--clay-line'), red: c('--clay-red'),      // the same list as map3d.js
        key: c('--lamp'), keyPower: c('--lamp-power'), fill: c('--lamp-fill'), fillPower: c('--lamp-fill-power'), rim: c('--lamp-rim'), rimPower: c('--lamp-rim-power'), sky: c('--lamp-room'), ground: c('--lamp-floor'), skyPower: c('--lamp-room-power') };
      const fig = await createFigure(document.querySelector('canvas'), { modelUrl: U + 'model/figure.bin', info, colors }), poser = makePoser(fig, { groups: P.GROUPS, parts: info.parts });
      const gym = await addGym(fig, { look: LOOK, area: 'rack', base: U + 'model/gym/' }), lifter = makeLifter(fig, poser, { groups: P.GROUPS, parts: info.parts, gym });
      lifter.start(LIFT); lifter.hold(0); fig.setView({ yaw: V[0] * Math.PI / 180, pitch: V[1] * Math.PI / 180, zoom: V[2], panX: V[3], panY: V[4] });
      await new Promise(r => setTimeout(r, 2500));      // he walks to the spot, and what would hide him fades
      const next = () => new Promise(r => requestAnimationFrame(r));
      window.moment = async t => { lifter.hold(t); await next(); await next(); fig.render(); await next(); };
      return LIFTS[LIFT].keys.at(-1)[0]; }""", [U, LOOK, LIFT, [*[env(k, v) for k, v in zip(('YAW', 'PITCH', 'ZOOM', 'PANX', 'PANY'), VIEW)]]])
    shot = lambda t: (g.evaluate('t => moment(t)', t), Image.open(io.BytesIO(g.screenshot())).convert('RGB').resize((720, 1280), Image.LANCZOS))[1]
    os.makedirs(os.path.join(OUT, NAME), exist_ok=True); t0 = time.time()
    if STILL: shot(float(STILL)).save(os.path.join(OUT, f'{NAME}-still.png'))
    else:
        for f in range(round(long * FPS) + 1): shot(f / FPS).save(os.path.join(OUT, NAME, f'{f + 1:04d}.png'))
        print('apprec:', f + 1, 'frames in', round(time.time() - t0), 'seconds', flush=True)
    b.close()
if not STILL: subprocess.run([sys.executable, os.path.join(HERE, 'film.py'), os.path.join(OUT, NAME), os.path.join(OUT, f'{NAME}.mp4'), str(FPS)], check=True, stdout=subprocess.DEVNULL)
