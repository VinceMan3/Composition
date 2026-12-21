"""The notebook, made as a real thing and cut into the pieces the app lays out.

  python pad.py part look out.png [samples] [scale]

A pad shaped like Papa Al's: straight top, the two lower corners cut off, a thick
block of pages, and steel wire that runs through a hole drilled in the cover, every
page and the back. `part` is one of
  front    the cover board by itself          (stretches from its corners)
  under    the block of pages and the back    (the same, showing at the right and below)
  strip    the cover turned up over the top, above the page
  rings    the wire on the closed pad, with its holes and shadows, see-through elsewhere
  rings2   the wire when it is open: up out of the page and into the turned-up cover
  name     "Composition", cut thick and stuck on     mark  the same, small, for the strip
One screen pixel is .01 here. make.py runs them all and saves them into art/."""
import sys, os, math, random, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'clay'))
import bpy, numpy as np
from lib import *
part, look, out = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
smp = int(sys.argv[4]) if len(sys.argv) > 4 else 64; K = float(sys.argv[5]) if len(sys.argv) > 5 else 2.5
G = look == 'garage'; HERE = os.path.dirname(os.path.abspath(__file__))
W, PH, CUT = 362, 640, 34          # the pad, in screen pixels, and how much of each lower corner is cut off
#        x0   y0    w    h    of the picture, measured from the pad's top left corner
BOX = dict(front=(0, 0, W, PH), under=(0, 0, W + 11, PH + 14), strip=(0, -60, W, 46), rings=(0, -30, W, 78), rings2=(0, -34, W, 62), name=(0, 0, 330, 78), mark=(0, 0, 172, 40))[part]
bx, by, bw, bh = BOX
sc = start(smp, (round(bw * K), round(bh * K))); sc.render.film_transparent = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 60
col = bpy.context.collection
X = lambda x: x / 100; Y = lambda y: -y / 100
def hexl(h): return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
blue = hexl('#651D2B') if G else hexl('#9CC9E6'); core = hexl('#A48C78') if G else hexl('#F4F0E2')
paper = hexl('#33363B') if G else hexl('#F7F5EC'); edge = hexl('#202226') if G else hexl('#BFB59C')

def outline(x0, y0, x1, y1, cut=0, r=3):
    """a pad's outline: two soft top corners, two lower corners cut off the way his are"""
    P = []
    for cx, cy, a0 in ((x1 - r, y0 + r, 0), (x0 + r, y0 + r, math.pi / 2)):
        for i in range(7): a = a0 + math.pi / 2 * i / 6; P.append((cx + r * math.cos(a), cy - r * math.sin(a)))
    if cut: P += [(x0, y1 - cut), (x0 + cut * .06, y1 - cut * .82), (x0 + cut * .82, y1 - cut * .06), (x0 + cut, y1), (x1 - cut, y1), (x1 - cut * .82, y1 - cut * .06), (x1 - cut * .06, y1 - cut * .82), (x1, y1 - cut)]
    else: P += [(x0, y1), (x1, y1)]
    return P
def circle(x, y, r, n=28): return [(x + r * math.cos(-2 * math.pi * i / n), y + r * math.sin(-2 * math.pi * i / n)) for i in range(n)]
def slab(P, z0, th, m, bev=.006, holes=()):
    """a cut piece of card: outline P, its back at z0"""
    cu = bpy.data.curves.new('slab', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    for Q in [P, *holes]:
        s = cu.splines.new('POLY'); s.points.add(len(Q) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, Q): p.co = (X(q[0]), Y(q[1]), 0, 1)
    cu.extrude = max(th / 2 - bev, .0005); cu.bevel_depth = bev; cu.bevel_resolution = 2; cu.offset = -bev
    o = bpy.data.objects.new('slab', cu); o.location = (0, 0, z0 + th / 2); col.objects.link(o); cu.materials.append(m); return o
def worn(P, reach, seed=4):
    """where the printed skin has rubbed through to the board: along the edges, more at the corners, ragged"""
    from PIL import Image, ImageDraw; from scipy import ndimage as ni
    k = 4; x0 = min(p[0] for p in P); y0 = min(p[1] for p in P); w = int(max(p[0] for p in P) - x0); h = int(max(p[1] for p in P) - y0)
    im = Image.new('L', ((w + 8) * k, (h + 8) * k), 0); ImageDraw.Draw(im).polygon([((x - x0 + 4) * k, (y - y0 + 4) * k) for x, y in P], fill=255); A = np.asarray(im) > 127
    d = ni.distance_transform_edt(A) / k; r = np.random.default_rng(seed)
    n = sum(ni.gaussian_filter(r.normal(size=A.shape).astype(np.float32), g) * g * q for g, q in ((1.2, .5), (5, .9), (22, 1.5), (80, 2.2))); n /= n.std()
    corner = np.clip((.46 - ni.gaussian_filter(A.astype(np.float32), 44)) / .2, 0, 1)
    v = np.clip((reach * np.clip(.35 + .5 * n, 0, 3) * (1 + 2.6 * corner) - d) * 2.2, 0, 1) * A
    f = os.path.join(os.path.dirname(out), f'_worn-{part}-{look}.png'); Image.fromarray((v * 255).astype(np.uint8)).save(f); return f, (x0 - 4, y0 - 4, w + 8, h + 8)
def board(P, reach):
    """the cover's card: its color with a little shine, faint scratches, and worn edges"""
    m = mat('cover', blue, .56, spec=.28, bump=.05, scale=25); n = NT(m); b = n.n['Principled BSDF']; L = n.link; b.inputs['Coat Weight'].default_value = .05; b.inputs['Coat Roughness'].default_value = .4
    tc = n.add('TexCoord'); mp = n.add('Mapping'); mp.inputs['Rotation'].default_value = (0, 0, .7); mp.inputs['Scale'].default_value = (1, 14, 1); L(tc.outputs['Object'], mp.inputs[0])
    a = n.add('TexNoise'); a.inputs['Scale'].default_value = 3; a.inputs['Detail'].default_value = 9; a.inputs['Roughness'].default_value = .75; L(mp.outputs[0], a.inputs['Vector'])
    r = n.add('ValToRGB'); r.color_ramp.elements[0].position = .63; r.color_ramp.elements[1].position = .78; L(a.outputs[0], r.inputs[0]); q = n.add('Math'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = .10; L(r.outputs[0], q.inputs[0])
    s = n.add('Mix'); s.data_type = 'RGBA'; L(q.outputs[0], s.inputs[0]); s.inputs[6].default_value = (*blue, 1); s.inputs[7].default_value = (.85, .82, .72, 1)
    f, (wx, wy, ww, wh) = worn(P, reach); m2 = n.add('Mapping'); m2.vector_type = 'TEXTURE'; m2.inputs['Location'].default_value = (X(wx), Y(wy + wh), 0); m2.inputs['Scale'].default_value = (ww / 100, wh / 100, 1); L(tc.outputs['Object'], m2.inputs[0])
    t = n.add('TexImage'); t.image = bpy.data.images.load(f); t.image.colorspace_settings.name = 'Non-Color'; L(m2.outputs[0], t.inputs[0])
    x = n.add('Mix'); x.data_type = 'RGBA'; L(t.outputs[0], x.inputs[0]); L(s.outputs[2], x.inputs[6]); x.inputs[7].default_value = (*core, 1); L(x.outputs[2], b.inputs['Base Color']); return m
def letters(s, x, y, size, m, z, th, bev, offs=0):
    cu = bpy.data.curves.new('t', 'FONT'); cu.font = bpy.data.fonts.load(os.path.join(HERE, 'fonts', 'shrikhand-latin-400.ttf'), check_existing=True); cu.body = s; cu.size = size / 100
    cu.extrude = max(th / 2 - bev, .0004); cu.bevel_depth = bev; cu.bevel_resolution = 3; cu.offset = offs; cu.align_x = 'CENTER'
    o = bpy.data.objects.new('t', cu); o.location = (X(x), Y(y), z + th / 2); col.objects.link(o); cu.materials.append(m); return o

# The camera looks straight at the cover, from a little right and below, so the cover
# lands exactly where it is on the screen and everything deeper shows at the right and below it.
D = 16; OX, OY = X(181) + 5.2, Y(330) - 6.4
def seen(y, z): return OY + (y - OY) * D / (D - z)      # where a point ends up, top to bottom
WIRE = mat('wire', (.30, .31, .335) if not G else (.26, .265, .29), .23, 1)
N = 14; XS = [8 + (W - 16) * (i + .5) / N for i in range(N)]
def loop(x, yc, ry, zc, rz, keep, r=.0155, lean=.02):
    """one turn of doubled wire: a whole ring through the pad, drawn where keep(y, z) says it shows"""
    for dx in (-.03, .03):
        run = []
        for i in range(0, 121):
            a = -math.pi * .62 + i / 120 * math.pi * 2; y, z = yc - ry * math.cos(a), zc + rz * math.sin(a + math.pi / 2 - math.pi / 2)
            run.append((X(x) + dx + lean * math.sin(a), y, z))
        run = [p for p in run if keep(p[1], p[2])]
        if len(run) < 4: continue
        cu = bpy.data.curves.new('w', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
        s = cu.splines.new('POLY'); s.points.add(len(run) - 1); s.use_smooth = True
        for p, q in zip(s.points, run): p.co = (*q, 1)
        o = bpy.data.objects.new('w', cu); col.objects.link(o); cu.materials.append(WIRE)
def bore(x, y, r, depth, top=0):
    """a drilled hole: you see the cut edges of the pages going down it"""
    n = 40; V, F = [], []
    for j in range(13):
        z = top - depth * j / 12
        for i in range(n): a = 2 * math.pi * i / n; V.append((X(x) + r * math.cos(a), Y(y) + r * math.sin(a), z))
    for j in range(12):
        for i in range(n): F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    F.append(tuple(12 * n + i for i in range(n)))
    me = bpy.data.meshes.new('bore'); me.from_pydata(V, [], F); o = bpy.data.objects.new('bore', me); col.objects.link(o)
    me.materials.append(mat('bore1', edge, .95)); me.materials.append(mat('bore2', tuple(c * .35 for c in edge), .95)); me.materials.append(mat('bore3', (.012, .009, .007), .95))
    for k, p in enumerate(me.polygons): p.material_index = 2 if k == len(F) - 1 else (k // n) % 2
catch = []
if part == 'front':
    P = outline(0, 0, W, PH, CUT); slab(P, -.055, .055, board(P, 1.9), .012)
elif part == 'under':
    back = mat('back', tuple(c * .8 for c in blue), .45, spec=.4); slab(outline(2, 1, W + 2, PH + 2, CUT), -.36, .05, back, .010)
    leaf = [mat('l0', edge, .95, bump=.5, scale=90, var=.3), mat('l1', paper, .9, var=.08), mat('l2', tuple(c * .9 for c in paper), .9, var=.12)]; R = random.Random(5); n = 30; z0, z1 = -.30, -.06
    for i in range(n): d, e, t = R.uniform(-1, 1), R.uniform(-1.2, 1), (z1 - z0) / n; slab(outline(2 + d, 1, W - 1 + d, PH - 2 + e, CUT), z0 + i * t, t * .8, leaf[0 if i % 3 == 0 else 1 + i % 2], .0012)
    slab(outline(0, 0, W, PH, CUT), -.055, .05, mat('top', core, .8), .004)
elif part == 'strip':
    P = outline(0, -60, W, -14, 0, 3); slab(P, -.05, .05, board(P, 1.2), .010)
elif part == 'rings':            # closed: the wire comes up out of the cover, over the top edge, and down the back
    hy = 24; keep = lambda y, z: (z > -.30 and y < -.1) or seen(y, z) > .004 or z > -.02
    catch.append(slab(outline(-40, 0, W + 40, PH, 0), -.05, .05, mat('c', blue, .5), .004, [circle(x, hy, 5.6) for x in XS]))
    for x in XS: bore(x, hy, .056, .30, -.003); loop(x, Y(hy) + .205, .215, -.165, .30, keep)
elif part == 'rings2':           # open: out of the page, over the gap, and into the turned-up cover
    up, dn = -23, 9
    slab([(-40, -14.5), (-40, 1), (W + 40, 1), (W + 40, -14.5)], -.06, .01, mat('gap', (.016, .011, .008), .95), .001)
    catch.append(slab([(-40, -90), (-40, -14), (W + 40, -14), (W + 40, -90)], -.05, .05, mat('c', blue, .5), .006, [circle(x, up, 5.2) for x in XS]))
    catch.append(slab([(-40, 0), (-40, 200), (W + 40, 200), (W + 40, 0)], -.05, .05, mat('c2', paper, .8), .004, [circle(x, dn, 5.2) for x in XS]))
    yc = (Y(up) + Y(dn)) / 2; ry = abs(Y(up) - Y(dn)) / 2 + .012
    for x in XS: bore(x, up, .052, .22, -.003); bore(x, dn, .052, .30, -.003); loop(x, yc, ry, -.10, .235, lambda y, z: z > -.16)
else:
    big = part == 'name'; s, cx, base = (60, 163, 55) if big else (33, 85, 28.5); th = 1 if big else .62
    # small, over the rings, dark on blue could not be read: near-white on a deep blue edge there
    face, rim = ('#F4ECDD', '#1A070C') if G else ('#2C557C', '#E0B95C') if big else ('#FDFBF4', '#2C557C')
    enam = mat('enam', hexl(face), .26, spec=.6); e = enam.node_tree.nodes['Principled BSDF']; e.inputs['Coat Weight'].default_value = .7; e.inputs['Coat Roughness'].default_value = .1
    under = mat('under', hexl(rim), .42, spec=.5)
    catch.append(slab([(-200, -200), (-200, 400), (600, 400), (600, -200)], -.05, .05, mat('c', blue, .5), .004))
    letters('Composition', cx + 1.7 * th, base + 1.9 * th, s, under, 0, .026 * th, .004 * th, .002 * th); letters('Composition', cx, base, s, enam, .020 * th, .046 * th, .008 * th, -.003 * th)
for o in catch: o.is_shadow_catcher = True
cx, cy = X(bx + bw / 2), Y(by + bh / 2)
if part in ('name', 'mark'): OX, OY = cx + 1.2, cy - 1.6
# one bulb up and to the left, its glow on everything, and a little light off the room
k = .88 if G else 1; mx, my = (X(181), Y(150)) if part in ('front', 'under') else (cx, cy)
far = part in ('front', 'under', 'strip'); light('AREA', (mx - 4.4, my + 4.6, 5.6) if not far else (mx - 7, my + 8, 10), (mx, my, 0), (560 if not far else 1750) * k, ((1, .88, .74) if not far else (1, .94, .88)) if G else (1, .97, .93), 1.1); light('AREA', (mx + 5, my - 3, 9), (mx, my, 0), 260 * k, (1, .92, .84), 6); light('AREA', (mx - 1, my + 6, 3), (mx, my, 0), 70 * k, (1, .80, .58), 1.4)
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.27, .275, .28, 1) if not G else (.18, .155, .14, 1)
cd = bpy.data.cameras.new('c'); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = 36 * D / (bw / 100); m_ = max(bw, bh) / 100
if bh > bw: cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.lens = 36 * D / (bh / 100)
cd.shift_x = (cx - OX) / m_; cd.shift_y = (cy - OY) / m_
c = bpy.data.objects.new('c', cd); c.location = (OX, OY, D); col.objects.link(c); sc.camera = c
sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
