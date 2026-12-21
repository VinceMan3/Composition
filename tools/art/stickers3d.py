"""The four stickers that come with the notebook, made as real things and photographed.

  python tools/art/stickers3d.py gloves|barbell|ribbons|pose out.png [samples]
  python tools/art/stickers3d.py all            renders all four into art/sticker-*.webp

gloves   old red leather boxing gloves hung from a nail by their laces
barbell  a loaded bar, iron plates painted in the notebook's colors
ribbons  two contest rosettes in pleated satin
pose     a brass medal with a lifter standing out of it, enamel rays behind"""
import sys, os, math, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, '..', '..')
NAMES = ('gloves', 'pose', 'barbell', 'ribbons')
if sys.argv[1] == 'all':
    from PIL import Image
    for n in NAMES:
        raw = os.path.join(tempfile.gettempdir(), f'sticker-{n}.png'); subprocess.run([sys.executable, __file__, n, raw, '200'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        im = Image.open(raw).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox()); im.thumbnail((500, 500), Image.LANCZOS)
        to = os.path.join(REPO, 'art', f'sticker-{n}.webp'); im.save(to, quality=86, alpha_quality=92, method=6); print(n, im.size, os.path.getsize(to) // 1024, 'KB')
    sys.exit()
sys.path.insert(0, os.path.join(HERE, 'clay'))
import numpy as np, bpy, random
from mathutils import Vector, Matrix
from lib import start, mat, light, NT
what, out = sys.argv[1], os.path.abspath(sys.argv[2]); smp = int(sys.argv[3]) if len(sys.argv) > 3 else 64
W, H, WIDE = dict(gloves=(900, 900, 3.3), barbell=(1040, 620, 4.5), ribbons=(900, 900, 3.0), pose=(900, 900, 2.3))[what]
sc = start(smp, (W, H)); sc.render.film_transparent = True; sc.cycles.max_bounces = 8; col = bpy.context.collection
def hexl(h): return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
RED, BLUE, MAROON, NAVY, GREEN, GOLD, CREAM, INK = map(hexl, ('#B0281A', '#24568C', '#8A2032', '#1B4468', '#2F5D3A', '#EDB02C', '#F2E6C8', '#1C1715'))

def coat(m, k=.6, r=.15): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value = k; b.inputs['Coat Roughness'].default_value = r; return m
def obj(V, F, m, name='o', smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.update()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m); return o
def tube(P, r, m, closed=False, flat=0):
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
    s = cu.splines.new('NURBS'); s.points.add(len(P) - 1); s.use_cyclic_u = closed; s.use_endpoint_u = not closed; s.order_u = 4
    for p, q in zip(s.points, P): p.co = (*q, 1)
    o = bpy.data.objects.new('t', cu); col.objects.link(o); cu.materials.append(m); return o
def lathe(P, m, at=(0, 0, 0), axis=(0, 0, 1), seg=96):
    """P: (radius, height) points, turned round an axis"""
    V = [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg) for r, z in P]; k = len(P)
    F = [(i * k + j, ((i + 1) % seg) * k + j, ((i + 1) % seg) * k + j + 1, i * k + j + 1) for i in range(seg) for j in range(k - 1)]
    o = obj(V, F, m); o.data.shade_smooth(); o.modifiers.new('e', 'EDGE_SPLIT').split_angle = .7; o.location = at; o.rotation_euler = Vector(axis).to_track_quat('Z', 'Y').to_euler(); return o
def star(r, z, th, m, at=(0, 0), turn=0, inner=.42, peak=.5):
    """a star that rises to a ridge, like a pressed medal star"""
    V = [(at[0], at[1], z + th)]
    for i in range(10): a = math.pi / 2 + turn + i * math.pi / 5; q = r if i % 2 == 0 else r * inner; V.append((at[0] + q * math.cos(a), at[1] + q * math.sin(a), z + th * .25))
    V += [(x, y, z - .02) for x, y, _ in V[1:]]
    F = [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)] + [(1 + i, 11 + i, 11 + (i + 1) % 10, 1 + (i + 1) % 10) for i in range(10)]
    return obj(V, F, m, smooth=False)
def group(objs, M):
    for o in objs: o.matrix_world = M @ o.matrix_world
def update(): bpy.context.view_layer.update()

if what == 'gloves':
    from skimage import measure
    S = .016; gx, gy, gz = np.arange(-.95, .95, S), np.arange(-1.35, 1.05, S), np.arange(-.62, .62, S); X, Y, Z = np.meshgrid(gx, gy, gz, indexing='ij')
    ell = lambda c, r: (lambda k: k * (k - 1) / np.maximum(np.sqrt(((X - c[0]) / r[0] ** 2) ** 2 + ((Y - c[1]) / r[1] ** 2) ** 2 + ((Z - c[2]) / r[2] ** 2) ** 2), 1e-6))(np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2))
    def cap(a, b, ra, rb):
        a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1)
        return np.sqrt((X - a[0] - t * d[0]) ** 2 + (Y - a[1] - t * d[1]) ** 2 + (Z - a[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)
    def join(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
    def skin(d, m):
        V, F, *_ = measure.marching_cubes(d, 0, spacing=(S, S, S)); V += [gx[0], gy[0], gz[0]]; return obj(V, F[:, ::-1], m, 'skin')
    leather = coat(mat('leather', RED, .42, bump=.16, scale=34, var=.12, spec=.5), .5, .22); strap = coat(mat('strap', tuple(c * .55 for c in MAROON), .5, bump=.14, scale=40), .3, .3)
    canvas = mat('canvas', CREAM, .85, bump=.3, scale=110, var=.08); lace = mat('lace', hexl('#E9DDBB'), .8, bump=.3, scale=160); dark = mat('dark', (.02, .01, .008), .9); steel = mat('steel', (.5, .5, .52), .25, 1)
    def glove(flip):
        hand = join(ell((-.04, -.62, .02), (.54, .50, .43)), ell((-.02, -.12, -.02), (.40, .56, .34)), .20)
        hand = join(hand, cap((-.30, -.80, .20), (.22, -.86, .20), .25, .24), .16)                         # the knuckles rolled over
        hand = join(hand, cap((0, .10, 0), (0, .40, 0), .31, .315), .12)
        thumb = join(cap((.24, .06, .10), (.42, -.22, .20), .20, .205), cap((.42, -.22, .20), (.36, -.52, .30), .205, .165), .08)
        body = join(hand, thumb, .045) + .010 * np.sin(Y * 30 + X * 5) * np.exp(-((Y - .18) / .12) ** 2)
        front = np.clip(Z / .1, 0, 1)
        body += .034 * front * np.exp(-((Y + .42 + .22 * (X + .08) ** 2) / .022) ** 2) * np.clip((.36 - np.abs(X + .12)) / .06, 0, 1)      # where the fingers fold
        body += .016 * np.exp(-((np.hypot((X + .04) / .46, (Y + .66) / .42) - 1) / .035) ** 2) * front                                     # the seam round the pad
        body = np.maximum(body, Y - .34)
        cuff = np.maximum(np.sqrt((X / 1.0) ** 2 + (Z / .80) ** 2) - (.325 + .05 * np.clip((Y - .3) / .5, 0, 1)), np.abs(Y - .55) - .23)
        A = [skin(body, leather), skin(cuff, strap)]
        ring = lambda y, r, t, m: tube([(r * math.cos(a), y, r * .80 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 33)[:-1]], t, m, True)
        A += [ring(.775, .372, .030, canvas), ring(.325, .335, .030, canvas)]
        # the canvas panel down the cuff, and the lacing across it
        f = lambda x, y: .80 * math.sqrt(max((.325 + .05 * (y - .3) / .5) ** 2 - x * x, .001))
        P = [(x, y) for y in np.linspace(.36, .75, 9) for x in np.linspace(-.17, .15, 9)]; A.append(obj([(x, y, f(x, y) + .012) for x, y in P], [(j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9) for j in range(8) for i in range(8)], canvas))
        ys = np.linspace(.40, .70, 4)
        for y in ys:
            for x in (-.12, .10): A.append(lathe([(.030, 0), (.030, .012), (.014, .012), (.014, -.01)], steel, (x, y, f(x, y) + .012), (x * 1.6, 0, 1), 24))
        for a, b in zip(ys, ys[1:]):
            for s in (1, -1): x0, x1 = (-.12, .10) if s > 0 else (.10, -.12); A.append(tube([(x0, a, f(x0, a) + .02), (x0 * .5 + x1 * .0, a * .75 + b * .25, f(0, a) + .05), (x1 * .5, a * .25 + b * .75, f(0, b) + .05), (x1, b, f(x1, b) + .02)], .016, lace))
        A.append(tube([(.372 * math.cos(a) * .9, .78, .30 * math.sin(a) * .9) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .02, dark, True))
        update(); group(A, Matrix.Scale(-1, 4, (1, 0, 0)) if flip else Matrix()); return A
    L, R = glove(True), glove(False); update()
    group(L, Matrix.Translation((-.60, -.30, 0)) @ Matrix.Rotation(-.20, 4, 'Z') @ Matrix.Rotation(.30, 4, 'Y')); group(R, Matrix.Translation((.56, -.36, .36)) @ Matrix.Rotation(.17, 4, 'Z') @ Matrix.Rotation(-.22, 4, 'Y'))
    nail = (0, 1.42, .42); rope = mat('rope', hexl('#D9C08C'), .85, bump=.4, scale=120, var=.15)
    for s, (x, y, z) in ((-1, (-.46, .42, .30)), (1, (.46, .38, .66))):
        for d in (-.05, .05):
            A, B = Vector((x + d, y, z)), Vector(nail) + Vector((d * .4, 0, 0)); U = (B - A); side = U.cross(Vector((0, 0, 1))).normalized(); fr = side.cross(U).normalized()
            for ph in (0, math.pi): tube([tuple(A + U * t + (side * math.cos(t * 60 + ph) + fr * math.sin(t * 60 + ph)) * .016) for t in np.linspace(0, 1, 130)], .019, rope)
    lathe([(0, .10), (.05, .095), (.085, .06), (.09, .03), (.03, .0), (.028, -.3)], steel, nail, (0, .25, 1), 48)
elif what == 'barbell':
    chrome = mat('chrome', (.62, .62, .64), .2, 1); knurl = mat('knurl', (.42, .42, .44), .42, 1, bump=.8, scale=190); A = []
    A += [lathe([(0, -1.28), (.052, -1.28), (.052, 1.28), (0, 1.28)], knurl, axis=(1, 0, 0))]
    def disc(x, r, t, c, label):
        p = [(.09, .5), (.16, .5), (.18, .30), (r * .70, .24), (r * .76, .46), (r * .80, .5), (r * .95, .5), (r, .34)]; m = coat(mat('paint', c, .42, bump=.12, scale=30, var=.10, spec=.5), .35, .25)
        A.append(lathe([(a, b * t) for a, b in p] + [(a, -b * t) for a, b in p[::-1]] + [(p[0][0], p[0][1] * t)], m, (x, 0, 0), (1, 0, 0), 128))
        A.append(lathe([(.16, .52 * t), (.165, .56 * t), (.19, .56 * t), (.195, .30 * t)], mat('lip', GOLD, .35, 1), (x, 0, 0), (1, 0, 0), 96))
        for s in (1, -1):                                        # the weight, cast into the face
            cu = bpy.data.curves.new('n', 'FONT'); cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.body = label; cu.size = r * .40; cu.extrude = .012; cu.bevel_depth = .004; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
            for q in (0, math.pi):
                o = bpy.data.objects.new('n', cu); col.objects.link(o); u = (math.sin(q), math.cos(q)); o.matrix_world = Matrix.Translation((x + s * t * .27, u[1] * r * .50, 0)) @ Matrix(((0, 0, s, 0), (0, 1, 0, 0), (-s, 0, 0, 0), (0, 0, 0, 1))) @ Matrix.Rotation(q, 4, 'Z'); A.append(o)
            if not len(cu.materials): cu.materials.append(mat('num', CREAM, .5))
    FONT = os.path.join(HERE, 'notebook', 'fonts', 'shrikhand-latin-400.ttf')
    for s in (-1, 1):
        A += [lathe([(0, -.05), (.16, -.05), (.16, .05), (0, .05)], chrome, (s * 1.28, 0, 0), (1, 0, 0)), lathe([(0, -.42), (.085, -.42), (.085, .38), (.07, .42), (0, .42)], chrome, (s * 1.72, 0, 0), (1, 0, 0)),
              lathe([(.08, -.05), (.15, -.05), (.15, .05), (.08, .05)], chrome, (s * 1.91, 0, 0), (1, 0, 0))]
        disc(s * 1.415, .80, .15, MAROON, '45'); disc(s * 1.565, .80, .13, NAVY, '45'); disc(s * 1.70, .56, .11, GREEN, '25'); disc(s * 1.80, .40, .08, tuple(c * .8 for c in GOLD), '10')
    update(); group(A, Matrix.Rotation(.10, 4, 'Z') @ Matrix.Rotation(.22, 4, 'X') @ Matrix.Rotation(-.55, 4, 'Y') @ Matrix.Rotation(math.pi / 2 * 0, 4, 'X'))
elif what == 'ribbons':
    def satin(c, d=.75): m = mat('satin', c, .38, spec=.5, bump=.08, scale=200); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value = .35; b.inputs['Anisotropic'].default_value = .6; return m
    gold = mat('gold', hexl('#E0A63A'), .24, 1)
    def rosette(at, c, turn, z):
        A = []; m, m2 = satin(c), satin(tuple(min(1, v * 1.35 + .015) for v in c))
        for r0, r1, n, h, zz, mm in ((.24, .66, 30, .075, 0, m), (.20, .50, 26, .065, .085, m2)):
            seg = n * 14; rows = 10; V = []
            for j in range(rows + 1):
                t = j / rows; r = r0 + (r1 - r0) * t
                for i in range(seg):
                    a = 2 * math.pi * i / seg; w = math.sin(n * a); lean = .55 * t / n * math.cos(n * a)          # each pleat folds over the next
                    rr = r * (1 + .035 * t * w); V.append((rr * math.cos(a + lean), rr * math.sin(a + lean), zz + h * (.35 + .65 * t) * w * .6 - .10 * t * t + .05))
            A.append(obj(V, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(rows) for i in range(seg)], mm))
            A.append(tube([(r1 * (1 + .035 * math.sin(n * a)) * math.cos(a + .55 / n * math.cos(n * a)), r1 * (1 + .035 * math.sin(n * a)) * math.sin(a + .55 / n * math.cos(n * a)), zz + h * .6 * math.sin(n * a) - .05) for a in np.linspace(0, 2 * math.pi, seg + 1)[:-1]], .007, gold, True))
        A.append(lathe([(0, .20), (.24, .195), (.275, .17), (.28, .10), (.26, .05)], mat('card', CREAM, .5, bump=.1, scale=60))); A.append(tube([(.262 * math.cos(a), .262 * math.sin(a), .185) for a in np.linspace(0, 2 * math.pi, 41)[:-1]], .020, gold, True))
        A.append(star(.185, .19, .06, gold))
        for k, (x, lean, L_, mm) in enumerate(((-.17, -.10, 1.30, m), (.13, .13, 1.42, m2))):
            n = 60; V = []; w = .155; stripe = []
            for j in range(n + 1):
                t = j / n; y = -.30 - t * L_; cx = x + lean * t * 1.5; wz = -.12 - .05 * k + .055 * math.sin(t * 7 + k * 2) * (.3 + t)
                for i in range(13): u = i / 12 * 2 - 1; V.append((cx + u * w, y + (0 if j < n else 0) - (.17 * (abs(u)) * t ** 14 if False else 0) - t ** 1 * 0 + (.16 * (1 - abs(u)) * max(0, (t - .86) / .14)), wz + .012 * math.cos(u * 3)))
            F = [(j * 13 + i, j * 13 + i + 1, j * 13 + i + 14, j * 13 + i + 13) for j in range(n) for i in range(12)]; o = obj(V, F, mm); o.modifiers.new('s', 'SOLIDIFY').thickness = .012; A.append(o)
            for u in (3, 9): A.append(tube([(*V[j * 13 + u][:2], V[j * 13 + u][2] + .010) for j in range(0, n + 1, 3)], .010, gold))
        update(); group(A, Matrix.Translation((*at, z)) @ Matrix.Rotation(turn, 4, 'Z')); return A
    rosette((-.44, .62), RED, .10, 0); rosette((.42, .42), BLUE, -.07, .34)
else:
    # the lifter: photographed with the app's own figure, then raised out of the brass
    import threading, http.server, io; from playwright.sync_api import sync_playwright; from PIL import Image; from scipy import ndimage as ni
    class HH(http.server.SimpleHTTPRequestHandler):
        extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript'}
        def __init__(s, *a, **k): super().__init__(*a, directory=REPO, **k)
        def log_message(s, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), HH); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_address[1]}/'; N = 900
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': N, 'height': N}); g.goto(U + 'manifest.webmanifest'); g.set_content('<body style="margin:0;background:transparent"><canvas style="width:100vw;height:100vh;display:block"></canvas>')
        g.evaluate("""async U=>{const {createFigure}=await import(U+'app/figure/figure3d.js');const {makePoser}=await import(U+'app/figure/poser.js');const P=await import(U+'app/figure/poses.js');const info=await (await fetch(U+'model/figure.json')).json();const fig=await createFigure(document.querySelector('canvas'),{modelUrl:U+'model/figure.bin',info,colors:{floor:'rgba(0,0,0,0)'}});const poser=makePoser(fig,{groups:P.GROUPS,parts:info.parts});const s=P.POSES.find(p=>/front/.test(p.id)&&/(double|bicep)/.test(p.id))||P.POSES[0];poser.snap(s);fig.setView({yaw:0,zoom:1.62,panY:.40});fig.render()}""", U)
        im = Image.open(io.BytesIO(g.screenshot(omit_background=True))).convert('RGBA'); b.close()
    im.save(os.path.join(tempfile.gettempdir(), 'pose-src.png'))
    A = np.asarray(im).astype(np.float32) / 255; a = (A[..., 3] > .5); lum = A[..., :3].mean(-1) * a
    M = 1100; g_ = np.linspace(-1.1, 1.1, M); XX, YY = np.meshgrid(g_, g_[::-1]); RR = np.hypot(XX, YY); AN = np.arctan2(YY, XX)
    def look(img, order=1): u = (XX / .88 * .5 + .5) * (N - 1); v = (-(YY + .10) / .88 * .5 + .5) * (N - 1); return ni.map_coordinates(img, [v, u], order=order, mode='constant')
    ins = look(a.astype(np.float32)) > .5; ins &= RR < .775; d = ni.distance_transform_edt(ins) * (2.2 / M)
    lo = look(lum); w_ = ni.gaussian_filter(ins.astype(np.float32), 22) + 1e-3; det = lo - ni.gaussian_filter(lo, 22) / w_; det = ni.gaussian_filter(det * ins, 3.2)
    big = np.sqrt(np.clip(d, 0, .13) / .13); body = .10 * ni.gaussian_filter(big, 3) + .24 * det * np.clip(d / .03, 0, 1)
    s = lambda x: np.clip(x, 0, 1); ring = lambda r, w, h: h * np.sqrt(s(1 - ((RR - r) / w) ** 2))
    z = .05 * s((.80 - RR) / -.012) ; z = np.where(RR < .79, 0, .05); z = np.maximum(z, ring(.80, .022, .085)); z = np.maximum(z, ring(1.02, .05, .12)); z = np.where(RR > 1.065, np.nan, z)
    rays = (np.floor((AN + math.pi / 24) / (math.pi / 12)).astype(int) % 2 == 0); edge = np.abs(((AN + math.pi / 24) / (math.pi / 12) + .5) % 1 - .5) * (math.pi / 12) * RR; z = np.where((RR < .79) & (edge < .007), .02, z); z = np.where(ins, np.maximum(z, .045 + body), z)
    zone = np.where(ins, 0, np.where(RR < .785, np.where(edge < .007, 0, np.where(rays, 1, 2)), np.where((RR > .818) & (RR < .975), 3, 0)))
    ok = np.isfinite(z); z = np.where(ok, z, 0); z = ni.gaussian_filter(z, .8); idx = -np.ones((M, M), int); idx[ok] = np.arange(ok.sum()); V = np.c_[XX[ok], YY[ok], z[ok]]
    q = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]; jj, ii = np.nonzero(q); F = np.c_[idx[jj, ii], idx[jj + 1, ii], idx[jj + 1, ii + 1], idx[jj, ii + 1]]
    me = bpy.data.meshes.new('coin'); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); me.shade_smooth(); o = bpy.data.objects.new('coin', me); col.objects.link(o)
    # brass that has been handled: bright on top, brown down in the creases
    brass = mat('brass', hexl('#D79B35'), .36, 1); cav = ni.gaussian_filter(z, 5) - z; at = me.attributes.new('low', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.clip(cav[ok] * 75 + .12, 0, 1).astype(np.float32))
    n = NT(brass); t = n.add('Attribute'); t.attribute_name = 'low'; mx = n.add('Mix'); mx.data_type = 'RGBA'; n.link(t.outputs['Fac'], mx.inputs[0]); mx.inputs[6].default_value = (*hexl('#E2AC4C'), 1); mx.inputs[7].default_value = (*hexl('#3B210C'), 1); n.link(mx.outputs[2], n.n['Principled BSDF'].inputs['Base Color'])
    for m in (brass, *(coat(mat(k, c, .3, spec=.6), .9, .05) for k, c in (('e1', hexl('#C4341F')), ('e2', hexl('#EDA91F')), ('e3', hexl('#23512F'))))): me.materials.append(m)
    me.polygons.foreach_set('material_index', zone[jj, ii].astype(np.int32)); gold = mat('gold', hexl('#E2AC4C'), .22, 1)
    for k in range(12): an = math.pi / 2 + k * math.pi / 6; star(.052, .05, .04, gold, (.896 * math.cos(an), .896 * math.sin(an)), an - math.pi / 2)
    lathe([(1.0, .05), (1.065, .02), (1.07, -.02), (1.04, -.08), (0, -.08)], mat('side', hexl('#B97F2A'), .3, 1), seg=180)
# one bulb up and to the left, the same light as everything else in the notebook
light('AREA', (-3.6, 4.4, 6), (0, 0, 0), 520, (1, .92, .82), 1.5); light('AREA', (5, -2, 7), (0, 0, 0), 130, (1, .94, .88), 6); light('AREA', (-5, -1, 3), (0, 0, 0), 60, (.9, .95, 1), 4)
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.25, .22, .20, 1)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = WIDE; c = bpy.data.objects.new('c', cd); c.location = (0, dict(gloves=-.12, ribbons=-.10).get(what, 0), 12); col.objects.link(c); sc.camera = c
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['SAVE'])); sys.exit()      # the thing itself, for the garage (scene.py)
sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
