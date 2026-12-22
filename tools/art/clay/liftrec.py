"""The lifts, frame by frame, for the videos: python liftrec.py out.json [frames per second]
Runs app/figure/lifts.js in a browser (the same moves the app shows) and writes each frame:
every bone's turn from standing, where he is, where the bar is, and which muscles are lit.
master.py reads it and keys the moves onto him in the Blender gym."""
import sys, threading, http.server, os, json
from playwright.sync_api import sync_playwright
R = os.environ.get('REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = sys.argv[1]; FPS = float(sys.argv[2]) if len(sys.argv) > 2 else 30
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript'}
    def __init__(s, *a, **k): super().__init__(*a, directory=R, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_address[1]}/'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 400, 'height': 400})
    g.goto(U + 'manifest.webmanifest')
    g.set_content('<body style="margin:0"><canvas style="width:100vw;height:100vh;display:block"></canvas>')
    out = g.evaluate("""async ([U, FPS]) => {
      const { createFigure } = await import(U + 'app/figure/figure3d.js'), { makePoser } = await import(U + 'app/figure/poser.js');
      const P = await import(U + 'app/figure/poses.js'), { makeLifter, LIFTS } = await import(U + 'app/figure/lifts.js');
      const info = await (await fetch(U + 'model/figure.json')).json();
      const fig = await createFigure(document.querySelector('canvas'), { modelUrl: U + 'model/figure.bin', info });
      const poser = makePoser(fig, { groups: P.GROUPS, parts: info.parts });
      const lifter = makeLifter(fig, poser, { groups: P.GROUPS, parts: info.parts, gym: null });
      const out = { fps: FPS, bones: info.bones.map(b => b.name), lifts: {} };
      for (const id of Object.keys(LIFTS)) {
        const first = lifter.sample(id, 0), frames = [];
        for (let f = 0; f <= Math.round(first.long * FPS); f++) { const s = lifter.sample(id, f / FPS); frames.push({ root: s.root, q: s.q, bar: s.bar }); }
        out.lifts[id] = { station: first.station, barPiece: first.barPiece, hide: first.hide, show: first.show, lying: first.lying, heat: first.heat, frames };
      }
      return out;
    }""", [U, FPS])
    b.close()
json.dump(out, open(OUT, 'w'))
print({k: len(v['frames']) for k, v in out['lifts'].items()}, 'frames, to', OUT)
