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
        if o.type == 'FONT': o.data.resolution_u = 2
        if o.type == 'CURVE': o.data.resolution_u = min(o.data.resolution_u, 4); o.data.bevel_resolution = min(o.data.bevel_resolution, 2)
        for m in o.modifiers:
            if m.type == 'BEVEL': m.segments = 1
for o in bpy.context.view_layer.objects: o.select_set(False)
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.convert(target='MESH')
say('converted')
pieces = {}
for g, _ in groups.items():
    mine = [o for o in bpy.data.objects if o.type == 'MESH' and o.get('grp') == g]
    if not mine: continue
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in mine: o.select_set(True)
    bpy.context.view_layer.objects.active = mine[0]
    if len(mine) > 1: bpy.ops.object.join()
    p = bpy.context.view_layer.objects.active
    p.name = g; p.data.name = g
    pieces[g] = p
for p in pieces.values():
    mw = p.matrix_world.copy(); p.parent = None; p.matrix_world = mw
for o in [o for o in bpy.data.objects if o.type == 'EMPTY']: bpy.data.objects.remove(o, do_unlink=True)
for p in pieces.values():
    p.data.transform(p.matrix_world); p.matrix_world = Matrix.Identity(4)
tris = lambda p: sum(len(f.vertices) - 2 for f in p.data.polygons)
say('joined', len(pieces), 'triangles', sum(tris(p) for p in pieces.values()))
if LIGHT:      # thin anything packed tighter than it needs to be for a phone: by how many triangles per square meter
    for g, p in pieces.items():
        n = tris(p); area = sum(f.area for f in p.data.polygons)
        r = min(1, max(.04, 9000 * area / max(1, n)), 1 if g == 'shell' or g.startswith(('wall/', 'mat/')) else 12000 / max(1, n))      # and no thing over 12,000
        if n > 4000 and r < .97:
            d = p.modifiers.new('d', 'DECIMATE'); d.ratio = r
            bpy.context.view_layer.objects.active = p; bpy.ops.object.modifier_apply(modifier='d')
    say('thinned', sum(tris(p) for p in pieces.values()))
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
    for u in [u for u in me.uv_layers if u.name != 'UVMap']: me.uv_layers.remove(u)
    lt = me.uv_layers.new(name='light'); me.uv_layers.active = lt; lt.active_render = True      # both on the light one, or the bake crashes
for m in {m for p in pieces.values() for m in p.data.materials if m and m.node_tree}:      # so every picture says which layout it reads
    for nd in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.name != 'bake' and not n.inputs['Vector'].is_linked]:
        uv = m.node_tree.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; m.node_tree.links.new(uv.outputs['UV'], nd.inputs['Vector'])
def unwrap(objs, margin):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    # cut first with no gaps, then pack: a gap set while cutting is per piece, and thousands of bricks
    # each with their own gap left the picture almost empty (under 1% used; packed after, about half)
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(udim_source='ORIGINAL_AABB', rotate=False, margin_method='FRACTION', margin=margin, shape_method='CONVEX')
    bpy.ops.object.mode_set(mode='OBJECT')
    # the packer can run past the edge with many pieces at once: squeeze it all back into the square
    uvs = []
    for o in objs:
        a = np.zeros(len(o.data.loops) * 2); o.data.uv_layers['light'].data.foreach_get('uv', a); uvs.append(a.reshape(-1, 2))
    lo = np.min([u.min(0) for u in uvs], 0); s = (np.max([u.max(0) for u in uvs], 0) - lo).max()
    if lo.min() < 0 or lo.min() + s > 1:
        for o, u in zip(objs, uvs): o.data.uv_layers['light'].data.foreach_set('uv', ((u - lo) / s * (1 - 2 * margin) + margin).ravel())
        say('squeezed', round(float(s), 3))
for a in ([] if SHAPES else ATLASES):
    size = SIZE if a == 'light-main' else WSIZE
    unwrap([pieces[g] for g in pieces if atlas(g) == a], 2 / size)
    say('laid out', a)

# ---------- 3. bake the light into those maps, one kind of wall at a time
sc.world.node_tree.nodes['Background'].inputs[0].default_value = {'dim': (.010, .007, .018, 1), 'day': (.30, .33, .36, 1)}.get(style, (.016, .012, .012, 1))
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXPOSE', 0))
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = False
bk = sc.render.bake; bk.use_clear = True; bk.margin = 6; bk.margin_type = 'EXTEND'; bk.target = 'IMAGE_TEXTURES'
mats = {m for p in pieces.values() for m in p.data.materials if m}
for m in mats:
    nd = m.node_tree.nodes.get('bake') or m.node_tree.nodes.new('ShaderNodeTexImage'); nd.name = 'bake'; nd.interpolation = 'Linear'
    nd.select = True; m.node_tree.nodes.active = nd
# A baked picture freezes whatever it shows. A reflection only looks right from the one spot it was
# seen from, so none is baked: shiny things turned plain light the moment you moved, and single tiles
# lit up. Nothing here gets a gloss, and metal is given the plain color it has in a dull light.
# The app adds a soft highlight that moves with you (METAL in app/figure/gym3d.js: the same colors).
MATTE = dict(iron=(.034, .034, .037), paint=(.026, .027, .030), steel=(.23, .228, .222), chrome=(.27, .265, .255),
             silver=(.20, .20, .205), raised=(.008, .008, .009), brass=(.24, .150, .058), nail=(.10, .092, .082))
bk.use_pass_glossy = False; bk.use_pass_transmission = False
for m in mats:
    for b in [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']:
        i = b.inputs; i['Specular IOR Level'].default_value = 0
        for l in list(i['Metallic'].links): m.node_tree.links.remove(l)
        i['Metallic'].default_value = 0; c = MATTE.get(re.sub(r'\.\d{3}$', '', m.name))
        if not c: continue
        i['Base Color'].default_value = (*c, 1)
        for r in [l.from_node for l in i['Base Color'].links if l.from_node.type == 'VALTORGB']:      # worn a little lighter and darker
            for e, v in zip(r.color_ramp.elements, (.80, 1.22)): e.color = (*[x * v for x in c], 1)
for a in ATLASES:
    kind = a.split('-', 1)[1]; kind = None if kind == 'main' else kind; size = SIZE if a == 'light-main' else WSIZE
    for g, p in pieces.items(): p.hide_render = not shown(g, kind); p.hide_set(p.hide_render)
    img = bpy.data.images.new(a, size, size, float_buffer=True)
    for m in mats: m.node_tree.nodes['bake'].image = img
    mine = [pieces[g] for g in pieces if atlas(g) == a]
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in mine: o.hide_set(False); o.hide_render = False; o.select_set(True)
    bpy.context.view_layer.objects.active = mine[0]
    bpy.ops.object.bake(type='COMBINED')
    img.save_render(os.path.join(OUT, a + '.png'), scene=sc)
    say('baked', a)
for g, p in pieces.items(): p.hide_render = not shown(g); p.hide_set(False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'gym.blend'))

t_ = bpy.data.texts.new('areas'); t_.write(json.dumps({a: dict(at=AREAS[a][0], faces=AREAS[a][1], wall=AREAS[a][2]) for a in AREAS}))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'gym.blend'))
say('done: now python glb.py', OUT)
