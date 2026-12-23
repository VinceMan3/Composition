# The whole gym as real 3D: scene.py hands over to this when EXPORT=folder is set, after gym.py has put up
# every area with all its things (earned or not) and every kind of wall. Run it from the working folder:
#
#   GYM=1 EXPORT=out/day SPACE=rack python scene.py day x x 1 256 mapwide
#   GYM=1 EXPORT=out/dim SPACE=rack python scene.py dim x x 1 256 mapwide
#
# It writes, into that folder:
#   gym.blend      the master scene, every piece its own object, for videos (Cycles)
#   gym.glb        the light copy for the app: each piece one mesh, its light baked in
#   light-*.png    the baked light: one picture for everything, one per kind of wall
#   pieces.json    what each piece is, how big, and which picture it reads
# glb.py then makes the app's files from it (model/gym-<look>.glb and art/gym3d-<look>-*.webp).
#
# Baking: Cycles works out the light falling on every surface once, bulbs and bounces and shadows,
# and keeps it in a picture. The app then only has to look the colour up: it looks like the
# renders and costs a phone almost nothing.
import bmesh, json, re, numpy as np
OUT = os.path.abspath(EXPORT); os.makedirs(OUT, exist_ok=True)
SIZE = int(os.environ.get('SIZE', 4096)); WSIZE = int(os.environ.get('WSIZE', 2048)); SAMPLES = int(os.environ.get('SAMPLES', 256))
STAGE = os.environ.get('STAGE', 'all')
t1 = time.time()
def say(*a): print('export:', round(time.time() - t1), *a, flush=True)

# ---------- 1. every object into its piece; the rest is the building
hide_backs()
bpy.context.view_layer.update()
objs = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE', 'FONT')]
for o in objs:
    if 'grp' not in o: o['grp'] = 'shell'
groups = {}
for o in objs: groups.setdefault(o['grp'], []).append(o)
say('objects', len(objs), 'pieces', len(groups))

# real meshes: curves and letters turned into faces, bevels applied, then one object per piece
LIGHT = os.environ.get('LIGHT', '1') == '1'      # the app's copy: fewer points on letters, tubes and round things
if LIGHT:
    for o in objs:
        if o.type == 'FONT': o.data.resolution_u = min(o.data.resolution_u, 2)
        if o.type == 'CURVE': o.data.resolution_u = min(o.data.resolution_u, 4); o.data.bevel_resolution = min(o.data.bevel_resolution, 2)
        for m in o.modifiers:
            if m.type == 'BEVEL': m.segments = 1
for o in bpy.context.view_layer.objects: o.select_set(False)
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.convert(target='MESH')
say('converted')
# The plates get a clean picture of their own light: each face that shows has one whole round place, along
# the top and right of the big picture (the last fifth), so its shading runs smoothly from rim to hub.
# Letters read the light of the metal under them. (Cut up like everything else, they looked patchy.)
BAND = .2; discs = [o for o in bpy.data.objects if o.get('plate') and o.data.uv_layers.get('plate')]
def places(s):      # s: how wide each place is; the band along the top, then down the right side
    n = int(BAND / s + 1e-6); return [(i * s, 1 - (j + 1) * s) for j in range(n) for i in range(int(1 / s + 1e-6))] + [(1 - (j + 1) * s, i * s) for j in range(n) for i in range(int((1 - BAND) / s + 1e-6))]
def split_plates():
    shows = [(o, f) for o in discs for f in (1, -1) if f not in o['shut']]; backs = [o for o in discs if any(f in o['shut'] for f in (1, -1))]
    s = next(BAND / n for n in range(1, 12) if len(places(BAND / n)) >= len(shows) + math.ceil(len(backs) / 9)); P = places(s); where = {}
    for (o, f), p in zip(shows, P): where[o['plate'], f] = (*p, s)
    for i, o in enumerate(backs): p = P[len(shows) + i // 9]; where[o['plate'], 0] = (p[0] + s / 3 * (i % 9 % 3), p[1] + s / 3 * (i % 9 // 3), s / 3)
    def spot(n, f, x, y):
        a, b, w = where.get((n, f)) or where.get((n, 0)); m = 3 / SIZE; return a + w / 2 + x * (w / 2 - m), b + w / 2 + y * (w / 2 - m)
    for o in discs:
        n = o['plate']; me = o.data; at = me.uv_layers['plate']; edge = 1 if (n, 1) in where else -1 if (n, -1) in where else 0; pl = me.attributes.new('pl', 'INT', 'FACE')
        for f, sd in zip(me.polygons, [d.value for d in me.attributes['side'].data]):
            pl.data[f.index].value = 1
            for l in f.loop_indices: at.data[l].uv = spot(n, edge if sd == 2 else sd, *at.data[l].uv)
        for q in o.children:
            me = q.data; at = me.uv_layers.new(name='plate'); pl = me.attributes.new('pl', 'INT', 'FACE'); T = o.matrix_world.inverted() @ q.matrix_world; g = q['face']
            for d in pl.data: d.value = 2
            for l in me.loops: v = T @ me.vertices[l.vertex_index].co; at.data[l.index].uv = spot(n, g, v.x * .90 / o['r'] * g, v.y * .90 / o['r'])
    say('plate faces that show', len(shows), 'each', round(s * SIZE), 'dots wide')
bpy.context.view_layer.update(); split_plates()
pieces = {}; plates = {}
def join(mine):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in mine: o.select_set(True)
    bpy.context.view_layer.objects.active = mine[0]
    if len(mine) > 1: bpy.ops.object.join()
    return bpy.context.view_layer.objects.active
def settle(p):      # where it stands goes into its points
    mw = p.matrix_world.copy(); p.parent = None; p.matrix_world = mw; bpy.context.view_layer.update()
    p.data.transform(p.matrix_world); p.matrix_world = Matrix.Identity(4)
for g, _ in groups.items():
    every = [o for o in bpy.data.objects if o.type == 'MESH' and o.get('grp') == g]
    if not every: continue
    # the plates wait: they are as light as they can be already, and thinning would make them blocky
    mine = [o for o in every if not o.get('plate')] or every
    rest = [o for o in every if o not in mine]
    if rest: plates[g] = join(rest); plates[g].name = 'plates of ' + g
    p = join(mine)
    p.name = g; p.data.name = g
    pieces[g] = p
for p in [*pieces.values(), *plates.values()]: settle(p)
for o in [o for o in bpy.data.objects if o.type == 'EMPTY']: bpy.data.objects.remove(o, do_unlink=True)
tris = lambda p: sum(len(f.vertices) - 2 for f in p.data.polygons)
say('joined', len(pieces), 'triangles', sum(tris(p) for p in pieces.values()))
if LIGHT:      # thin anything packed tighter than it needs to be for a phone: by how many triangles per square meter
    for g, p in pieces.items():
        n = tris(p); area = sum(f.area for f in p.data.polygons)
        r = min(1, max(.04, 9000 * area / max(1, n)), 1 if g == 'shell' or g.startswith(('wall/', 'mat/')) else 12000 / max(1, n))      # and no thing over 12,000
        if n > 4000 and r < .97:
            d = p.modifiers.new('d', 'DECIMATE'); d.ratio = r
            bpy.context.view_layer.objects.active = p; bpy.ops.object.modifier_apply(modifier='d')
    say('plates', sum(tris(p) for p in plates.values()))
for g, q in plates.items(): pieces[g] = join([pieces[g], q])
if LIGHT: say('thinned', sum(tris(p) for p in pieces.values()))
for g in sorted(pieces, key=lambda g: -len(pieces[g].data.polygons))[:25]: say('  ', g, sum(len(f.vertices) - 2 for f in pieces[g].data.polygons))

# which picture each piece reads: the walls and floor mats of one kind share one; everything else the big one
def atlas(g): return 'light-' + g.split('/')[2] if g.split('/')[0] in ('wall', 'mat') else 'light-main'
default = {a: AREAS[a][2] for a in AREAS}
def shown(g, kind=None):      # while baking: the walls of one kind, or each area's own
    w = g.split('/')
    if w[0] not in ('wall', 'mat'): return True
    return w[2] == (kind or default[w[1]])
# SHAPES=out/day/gym.blend: take the shapes (and their layout in the pictures) of a look already made,
# so both looks' pictures fit the very same shapes. Left to itself, each look comes out a little
# different here and there (a kettlebell turned another way), and its light would not line up.
SHAPES = os.environ.get('SHAPES')
if SHAPES:
    names = [g for g in pieces]
    with bpy.data.libraries.load(os.path.abspath(SHAPES)) as (src, dst): dst.meshes = [n for n in names if n in src.meshes]
    took = [n for n in names if n in src.meshes]
    for g, me in zip(took, dst.meshes):
        for i, m in enumerate(me.materials):      # their paint, our light: each material by its name in this look
            base = re.sub(r'\.\d{3}$', '', m.name) if m else None
            if base and base in bpy.data.materials and bpy.data.materials[base] is not m: me.materials[i] = bpy.data.materials[base]
        old = pieces[g].data; pieces[g].data = me; bpy.data.meshes.remove(old); me.name = g
    say('shapes from', SHAPES, len(took), 'of', len(names))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'gym.blend'))
say('saved gym.blend')
if STAGE == 'count': sys.exit()

# ---------- 2. one flat map of every surface per picture, laid out so nothing overlaps
ATLASES = sorted({atlas(g) for g in pieces})
for p in ([] if SHAPES else pieces.values()):
    me = p.data      # a new layout for the light, next to its own ('UVMap': the photos read their pictures through it)
    if 'light' in me.uv_layers: me.uv_layers.remove(me.uv_layers['light'])
    for n in [u.name for u in me.uv_layers if u.name not in ('UVMap', 'plate')]: me.uv_layers.remove(me.uv_layers[n])
    lt = me.uv_layers.new(name='light'); me.uv_layers.active = lt; lt.active_render = True      # both on the light one, or the bake crashes
for m in {m for p in pieces.values() for m in p.data.materials if m and m.node_tree}:      # so every picture says which layout it reads
    for nd in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.name != 'bake' and not n.inputs['Vector'].is_linked]:
        uv = m.node_tree.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; m.node_tree.links.new(uv.outputs['UV'], nd.inputs['Vector'])
def kind_of(me):      # for every corner: 0 most things, 1 a plate, 2 its letters
    if 'pl' not in me.attributes: return np.zeros(len(me.loops), int), np.zeros(len(me.polygons), int)
    f = np.zeros(len(me.polygons), np.int32); me.attributes['pl'].data.foreach_get('value', f); n = np.empty(len(f), np.int32); me.polygons.foreach_get('loop_total', n); return np.repeat(f, n), f
def unwrap(objs, margin):
    for o in objs: o.data.polygons.foreach_set('hide', kind_of(o.data)[1] > 0)      # the plates have their places already
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    # cut first with no gaps, then pack: a gap set while cutting is per piece, and thousands of bricks
    # each with their own gap left the picture almost empty (under 1% used; packed after, about half)
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(udim_source='ORIGINAL_AABB', rotate=False, margin_method='FRACTION', margin=margin, shape_method='CONVEX')
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in objs: o.data.polygons.foreach_set('hide', np.zeros(len(o.data.polygons), bool))
    # the packer can run past the edge with many pieces at once: squeeze it all back into the square
    uvs = []
    for o in objs:
        a = np.zeros(len(o.data.loops) * 2); o.data.uv_layers['light'].data.foreach_get('uv', a); uvs.append(a.reshape(-1, 2))
    ks = [kind_of(o.data)[0] > 0 for o in objs]; whole = uvs; uvs = [u[~k] for u, k in zip(whole, ks)]
    full = 1 - BAND if any(k.any() for k in ks) else 1
    uvs_ = [u for u in uvs if len(u)]; lo = np.min([u.min(0) for u in uvs_], 0); s = (np.max([u.max(0) for u in uvs_], 0) - lo).max()
    if lo.min() < 0 or lo.max() + s > 1 or full < 1:
        for o, u, w, k in zip(objs, uvs, whole, ks):
            w[~k] = ((u - lo) / s * (1 - 2 * margin) + margin) * full
            if k.any(): p = np.zeros(len(w) * 2); o.data.uv_layers['plate'].data.foreach_get('uv', p); w[k] = p.reshape(-1, 2)[k]
            o.data.uv_layers['light'].data.foreach_set('uv', w.ravel())
        say('fitted', round(float(s), 3))
# Blender's own packer leaves most of the big picture empty: all the equipment together had about 3% of it,
# so a kettlebell was lit by some 30 by 30 dots and looked patchy. This one lays every cut piece in tidy
# rows, longest side across, tallest rows first, as big as still fits. SHARP says how much of the room a
# meter of each thing gets: the floor and the ceiling are large and plain, so they need less.
SHARP = {'shell': .30}
def pack_rows(objs, size, band=0):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    wide = int(size * (1 - band)) - 2; got = []; lo, hi = [], []; at = 0
    for o in objs:
        me = o.data; L = len(me.loops); u = np.zeros(L * 2); me.uv_layers['light'].data.foreach_get('uv', u); u = u.reshape(-1, 2)
        vi = np.zeros(L, np.int32); me.loops.foreach_get('vertex_index', vi); lt = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); nf = len(lt)
        free = kind_of(me)[0] == 0; f = np.repeat(np.arange(nf), lt)
        n = np.unique(np.c_[vi, np.round(u * 1e6)], axis=0, return_inverse=True)[1].ravel()      # corners that share a point and a place belong to one cut piece
        c = connected_components(coo_matrix((np.ones(L), (f, nf + n)), shape=(nf + n.max() + 1,) * 2), directed=False)[1][f][free]
        k, i = np.unique(c, return_inverse=True); i = i.ravel(); a, b = np.full((len(k), 2), 9.), np.full((len(k), 2), -9.); np.minimum.at(a, i, u[free]); np.maximum.at(b, i, u[free])
        got.append((o, u, free, i + at)); lo.append(a); hi.append(b); at += len(k)
    lows = lo; lo, hi = np.vstack(lo), np.vstack(hi); wh = np.maximum(hi - lo, 1e-9); turn = wh[:, 1] > wh[:, 0]; wh = np.where(turn[:, None], wh[:, ::-1], wh)
    w8 = np.concatenate([np.full(len(l), SHARP.get(g[0].name, 1.)) for g, l in zip(got, lows)])
    def lay(s):      # everything s times as big: where each piece goes, or None if it does not fit
        k = np.minimum(s * w8, (wide - 2) / wh[:, 0]); d = np.maximum(wh * k[:, None], 3); q = np.lexsort((-d[:, 0], -np.ceil(d[:, 1]))); xy = np.zeros((len(d), 2)); x = y = tall = 0.
        for j in q:
            if x + d[j, 0] + 2 > wide or not tall:
                y += tall; x = 0.; tall = np.ceil(d[j, 1]) + 2
                if y + tall > wide: return None
            xy[j] = x + 1, y + 1; x += np.ceil(d[j, 0]) + 2
        return d, xy
    a, b = 1., size * 400.; best = None
    for _ in range(24):
        m = (a * b) ** .5; t = lay(m); a, b, best = (m, b, t) if t else (a, m, best)
    if not best: return say('left as it was: too many pieces')
    d, xy = best
    for o, u, free, i in got:
        t = (u[free] - lo[i]) / np.maximum(hi[i] - lo[i], 1e-9); t = np.where(turn[i][:, None], t[:, ::-1] * (1, -1) + (0, 1), t)      # turned, never mirrored
        u[free] = (xy[i] + 1 + t * d[i]) / size; o.data.uv_layers['light'].data.foreach_set('uv', u.ravel())
    say('packed', len(d), 'pieces, filling', round(float(d.prod(1).sum() / wide ** 2), 2))
def letters(away):      # the letters are left out of the picture while it is made: they lie over their plate's
    for p in pieces.values():
        k = kind_of(p.data)[0] == 2
        if not k.any(): continue
        u = np.zeros(len(k) * 2); p.data.uv_layers['light'].data.foreach_get('uv', u); u = u.reshape(-1, 2)
        if away: u[k] = -1
        else: w = np.zeros(len(k) * 2); p.data.uv_layers['plate'].data.foreach_get('uv', w); u[k] = w.reshape(-1, 2)[k]
        p.data.uv_layers['light'].data.foreach_set('uv', u.ravel())
for a in ([] if SHAPES else ATLASES):
    size = SIZE if a == 'light-main' else WSIZE
    unwrap([pieces[g] for g in pieces if atlas(g) == a], 2 / size)
    pack_rows([pieces[g] for g in pieces if atlas(g) == a], size, BAND if a == 'light-main' else 0)
    say('laid out', a)

# ---------- 3. bake the light into those maps, one kind of wall at a time
sc.world.node_tree.nodes['Background'].inputs[0].default_value = {'dim': (.010, .007, .018, 1), 'day': (.30, .33, .36, 1)}.get(style, (.016, .012, .012, 1))
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'      # soft contrast, detail in the light and the dark (notes/visual-style.md)
sc.view_settings.exposure = float(os.environ.get('EXPOSE', {'dim': .55, 'day': -.1}.get(style, 0)))
# No margin: Blender bakes one object after another and spreads each one's edge right over its neighbors
# in the picture, which left stripes and patches on single tiles. The see-through part of the picture
# says where no surface is, and gymship.py fills it.
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = False; sc.cycles.sample_clamp_indirect = 3      # no white specks from a lucky bounce
bk = sc.render.bake; bk.use_clear = True; bk.margin = 0; bk.target = 'IMAGE_TEXTURES'
mats = {m for p in pieces.values() for m in p.data.materials if m}
for m in mats:
    nd = m.node_tree.nodes.get('bake') or m.node_tree.nodes.new('ShaderNodeTexImage'); nd.name = 'bake'; nd.interpolation = 'Linear'
    nd.select = True; m.node_tree.nodes.active = nd
# A baked picture freezes whatever it shows. A reflection only looks right from the one spot it was
# seen from, so none is baked: shiny things turned plain light the moment you moved, and single tiles
# lit up. Nothing here gets a gloss, and metal is given the plain color it has in a dull light.
# The app adds a soft highlight that moves with you (METAL in app/figure/gym3d.js: the same colors).
calmer(style, mats)      # and the paints in MATTE: both in lib.py, shared with the flat pictures
# Plates are baked in a light, even grey, so the picture holds nothing but the light that falls on them;
# the app puts the color, the grain of the casting and the black letters on (gym3d.js).
for m in mats:
    if m.name.startswith('plate'):
        for n in list(m.node_tree.nodes):
            if n.type == 'BUMP': m.node_tree.nodes.remove(n)
PLATE = (.18, .18, .18)
bk.use_pass_glossy = False; bk.use_pass_transmission = False
for m in mats:
    for b in [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']:
        i = b.inputs; i['Specular IOR Level'].default_value = 0
        for l in list(i['Metallic'].links): m.node_tree.links.remove(l)
        i['Metallic'].default_value = 0; c = MATTE.get(re.sub(r'\.\d{3}$', '', m.name))
        if m.name.startswith('plate'):
            for l in list(i['Base Color'].links): m.node_tree.links.remove(l)
            c = PLATE
        if not c: continue
        i['Base Color'].default_value = (*c, 1)
        for r in [l.from_node for l in i['Base Color'].links if l.from_node.type == 'VALTORGB']:      # worn a little lighter and darker
            for e, v in zip(r.color_ramp.elements, (.80, 1.22)): e.color = (*[x * v for x in c], 1)
letters(True)
for a in [a for a in ATLASES if a[6:] in os.environ.get('BAKE', a[6:]).split()]:      # BAKE='main hall': only these, for a quick try
    kind = a.split('-', 1)[1]; kind = None if kind == 'main' else kind; size = SIZE if a == 'light-main' else WSIZE
    for g, p in pieces.items(): p.hide_render = not shown(g, kind); p.hide_set(p.hide_render)
    img = bpy.data.images.new(a, size, size, float_buffer=True, alpha=True)
    for m in mats: m.node_tree.nodes['bake'].image = img
    mine = [pieces[g] for g in pieces if atlas(g) == a]
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in mine: o.hide_set(False); o.hide_render = False; o.select_set(True)
    bpy.context.view_layer.objects.active = mine[0]
    bpy.ops.object.bake(type='COMBINED')
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    img.save_render(os.path.join(OUT, a + '.png'), scene=sc)
    say('baked', a)
# The bar he lifts goes with him, so it must not carry the shadow of the posts it rests on: it is baked
# once more with those out of the way, and laid over its own place in the picture. BAKE='carried': only this.
AWAY = {'rack/bar': ['rack/rack', 'rack/rope', 'rack/towel', 'rack/gloves', 'rack/peg']}
if set(os.environ.get('BAKE', 'main').split()) & {'main', 'carried'}:
    from PIL import Image
    for bar, away in AWAY.items():
        for g, p in pieces.items(): p.hide_render = not shown(g) or g in away; p.hide_set(p.hide_render)
        img = bpy.data.images.new('carried', SIZE, SIZE, float_buffer=True, alpha=True)
        for m in mats: m.node_tree.nodes['bake'].image = img
        for o in bpy.context.view_layer.objects: o.select_set(False)
        pieces[bar].select_set(True); bpy.context.view_layer.objects.active = pieces[bar]
        bpy.ops.object.bake(type='COMBINED')
        sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
        over = os.path.join(OUT, 'carried.png'); img.save_render(over, scene=sc)
        whole = os.path.join(OUT, 'light-main.png')
        if os.path.exists(whole):
            with Image.open(whole) as w, Image.open(over) as c: w, c = w.convert('RGBA'), c.convert('RGBA')
            w.paste(c, (0, 0), c.getchannel('A').point(lambda v: 255 if v > 127 else 0)); w.save(whole)
        say('baked', bar, 'without its rack')
letters(False)
for g, p in pieces.items(): p.hide_render = not shown(g); p.hide_set(False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'gym.blend'))

t_ = bpy.data.texts.new('areas'); t_.write(json.dumps({a: dict(at=AREAS[a][0], faces=AREAS[a][1], wall=AREAS[a][2]) for a in AREAS}))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'gym.blend'))
say('done: now python glb.py', OUT)
