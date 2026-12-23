"""The lifts, frame by frame, for the videos: python liftrec.py out/lifts [frames per second] [lift ...]
Runs app/figure/lifts.js in a browser (the same moves the app shows) and writes, for each lift:
  <lift>.json  every bone's turn from standing, where he is, where the bar is, which muscles are lit
  <lift>.npz   every point of his skin in every frame, just as the app draws it: the squeeze, the trunks
               keeping their cut, the fold of the hip, the dent under the bar
master.py puts both into the Blender gym."""
import sys, threading, http.server, os, json, base64, numpy as np
from playwright.sync_api import sync_playwright
R = os.environ.get('REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = sys.argv[1]; FPS = float(sys.argv[2]) if len(sys.argv) > 2 else 30; ONLY = sys.argv[3:]
os.makedirs(OUT, exist_ok=True)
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
    ids = g.evaluate("""async U => {
      const { createFigure } = await import(U + 'app/figure/figure3d.js'), { makePoser } = await import(U + 'app/figure/poser.js');
      const P = await import(U + 'app/figure/poses.js'), { makeLifter, LIFTS } = await import(U + 'app/figure/lifts.js');
      const info = await (await fetch(U + 'model/figure.json')).json();
      const fig = await createFigure(document.querySelector('canvas'), { modelUrl: U + 'model/figure.bin', info });
      const poser = makePoser(fig, { groups: P.GROUPS, parts: info.parts });
      const lifter = makeLifter(fig, poser, { groups: P.GROUPS, parts: info.parts, gym: null });
      // numbers travel as text: 8 thousand bytes at a time
      const pack = a => { const b = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); let s = ''; for (let i = 0; i < b.length; i += 8190) s += btoa(String.fromCharCode(...b.subarray(i, i + 8190))); return s; };
      window.moment = (id, t) => { const { skin, ...m } = lifter.sample(id, t, true); return { ...m, at: pack(skin.at), faces: pack(skin.faces) }; };
      window.never = () => { const s = lifter.sample('squat', 0, true).skin; return { triangles: pack(new Uint32Array(s.triangles)), kind: pack(s.kind), side: pack(s.side) }; };
      return Object.keys(LIFTS);
    }""", U)
    get = lambda text, kind, wide: np.frombuffer(base64.b64decode(text), kind).reshape(-1, wide)
    fixed = g.evaluate('never()'); fixed = {'triangles': get(fixed['triangles'], np.uint32, 3), 'kind': get(fixed['kind'], np.uint8, 4), 'side': get(fixed['side'], np.uint8, 4)}
    bones = [x['name'] for x in json.load(open(os.path.join(R, 'model/figure.json')))['bones']]
    for id in ONLY or ids:
        first = g.evaluate('id => moment(id, 0)', id); frames, at, faces = [], [], []
        for f in range(round(first['long'] * FPS) + 1):
            m = g.evaluate('([id, t]) => moment(id, t)', [id, f / FPS]); frames.append({k: m[k] for k in ('root', 'q', 'bar')})
            at.append(get(m['at'], np.float32, 4)); faces.append(np.round(np.clip(get(m['faces'], np.float32, 4), -1, 1) * 32767).astype(np.int16))
        json.dump({'fps': FPS, 'bones': bones, **{k: first[k] for k in ('station', 'barPiece', 'hide', 'show', 'lying', 'heat')}, 'frames': frames}, open(os.path.join(OUT, f'{id}.json'), 'w'))
        np.savez(os.path.join(OUT, f'{id}.npz'), at=np.stack(at), faces=np.stack(faces), **fixed)
        print(id, len(frames), 'frames', at[0].shape[0], 'points, to', OUT, flush=True)
    b.close()
