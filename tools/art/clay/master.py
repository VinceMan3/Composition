"""The master scene: the whole gym (export.py's gym.blend) with him in it, rigged, doing a lift.
  python master.py out/day/gym.blend out/lifts squat out/videos [quick]
His skin comes from liftrec.py, every point of it in every frame just as the app draws it, so the
trunks, the folds and the dent under the bar are the app's own. His bones are keyed too, to build
on later; the skin does not hang on them. Moves the bar with his hands, lights the working muscles
(red the main ones, orange the helpers, as in the app), saves master-<lift>.blend and renders each
frame as a picture, then the phone-shaped video, master-<lift>.mp4. Stopped half way, it goes on
from the last finished picture. "quick" renders small and fast to check.
STILL=60 one frame only; SIDE='[x, y, z]' the camera from where he is; AIM=1.4 how high it looks;
LENS=60 closer; HIDE='rack/rack' without that piece; NAME=master-squat-behind another name for the files."""
import bpy, sys, os, json, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
GYM, REC, LIFT, OUT = argv[:4]; QUICK = len(argv) > 4 and argv[4] == 'quick'
R = os.environ.get('REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(GYM))
for im in bpy.data.images:      # the wall pictures (pic-*.png) live in the working folder, not next to gym.blend
    if im.source == 'FILE' and not os.path.exists(bpy.path.abspath(im.filepath)) and os.path.exists(os.path.basename(im.filepath)):
        im.filepath = os.path.abspath(os.path.basename(im.filepath)); im.reload()
sc = bpy.context.scene; L = json.load(open(os.path.join(REC, f'{LIFT}.json'))); FPS = L['fps']; NAME = os.environ.get('NAME', f'master-{LIFT}')
info = json.load(open(os.path.join(R, 'model/figure.json'))); B = info['bones']; NB = len(B)
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # the app (y up, z toward the camera) to Blender (z up, y north)
cv = lambda v: Vector((v[0], -v[2], v[1]))

# ---------- him: his skin, point by point
skin = np.load(os.path.join(REC, f'{LIFT}.npz')); AT, FACES, tri, kind, near = (skin[k] for k in ('at', 'faces', 'triangles', 'kind', 'side')); n = len(kind)
me = bpy.data.meshes.new('him'); me.vertices.add(n)
me.loops.add(len(tri) * 3); me.loops.foreach_set('vertex_index', tri.astype(np.int32).ravel())
me.polygons.add(len(tri)); me.polygons.foreach_set('loop_start', np.arange(0, len(tri) * 3, 3)); me.polygons.foreach_set('loop_total', np.full(len(tri), 3))
me.update(); me.shade_smooth()
him = bpy.data.objects.new('him', me); sc.collection.objects.link(him)
number = lambda name, v=None: (me.attributes.get(name) or me.attributes.new(name, 'FLOAT', 'POINT')).data.foreach_set('value', np.zeros(n, np.float32) if v is None else v.astype(np.float32))
pairs = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]).astype(np.int64); pairs = np.concatenate([pairs, pairs[:, ::-1]]); many = np.maximum(np.bincount(pairs[:, 0], minlength=n), 1)[:, None]
def tidy(p, w):      # a few sliver triangles lie folded over; the app's shading hides them, a real light shows specks. Ease just those flat.
    for _ in range(12):
        c = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]); c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-12)
        off = np.zeros(n, bool); off[tri[(c * w[tri].sum(1)).sum(1) < 1.0].ravel()] = True      # (3 is facing just as it is shaded)
        if not off.any(): break
        near_ = np.stack([np.bincount(pairs[:, 0], p[pairs[:, 1], k], n) for k in range(3)], 1) / many; d = near_ - p; d *= np.minimum(1, .0012 / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9))
        p = np.where(off[:, None], p + d * .6, p)
    return p.astype(np.float32)
def skin_at(f):      # his skin in frame f (from 0): where, which way it faces, and where the trunks end
    p, w = AT[f].copy(), FACES[f] / 32767; p[:, :3] = tidy(p[:, :3], w[:, :3])
    me.vertices.foreach_set('co', np.c_[p[:, 0], -p[:, 2], p[:, 1]].astype(np.float32).ravel())
    number('In', p[:, 3]); number('Slim', w[:, 3])
    me.normals_split_custom_set_from_vertices(np.c_[w[:, 0], -w[:, 2], w[:, 1]].astype(np.float32)); me.update()

# the working muscles lit, as in the app: red the main ones, orange the ones that help
hexc = lambda h: [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)]
heat = np.zeros((256, 4))
for name, h in L['heat'].items():
    if name in info['parts']: heat[info['parts'].index(name) + 1] = hexc(h) + [1]
cloth = kind[:, 1] > 150; own = np.where(cloth, 1, .5 + near[:, 1] / 504)[:, None]      # own: how far this spot is its muscle's, not the next one's
lit = heat[near[:, 0]] * (1 - own) + heat[kind[:, 0]] * own
number('Cloth', cloth); number('Cut', np.where(kind[:, 1] > 100, 0, kind[:, 3] / 255)); number('Lit', lit[:, 3]); number('Hair', np.where(kind[:, 1] > 100, 0, kind[:, 1] / 100))
attr = me.color_attributes.new('Heat', 'FLOAT_COLOR', 'POINT'); attr.data.foreach_set('color', np.c_[lit[:, :3] / np.maximum(lit[:, 3:], .001), np.ones(n)].astype(np.float32).ravel())
skin_at(0)

mat = bpy.data.materials.new('his skin'); mat.use_nodes = True; nt = mat.node_tree; N, link = nt.nodes, nt.links.new; bsdf = N['Principled BSDF']
def got(name, color=False):
    a = N.new('ShaderNodeAttribute'); a.attribute_name = name; return a.outputs['Color' if color else 'Fac']
def math_(op, a, b):
    m = N.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: link(v, m.inputs[i])
    return m.outputs[0]
def ramp(v, lo, hi, to=1):      # 0 at lo, "to" at hi, smoothly
    m = N.new('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHSTEP'; link(v, m.inputs['Value'])
    m.inputs['From Min'].default_value, m.inputs['From Max'].default_value, m.inputs['To Max'].default_value = lo, hi, to; return m.outputs['Result']
def mix(f, a, b):      # colors
    m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; link(f, m.inputs[0])
    for i, v in ((6, a), (7, b)):
        if isinstance(v, list): m.inputs[i].default_value = v + [1]
        else: link(v, m.inputs[i])
    return m.outputs[2]
cut, is_cloth = got('Cut'), got('Cloth')
c = mix(math_('MULTIPLY', cut, .62), hexc('#BC8560'), hexc('#652A1E'))      # the cuts between the muscles
c = mix(ramp(got('Hair'), .35, .65), c, hexc('#4D2C1D'))
c = mix(ramp(got('Lit'), .46, .54, .92), c, mix(math_('MULTIPLY', cut, .45), got('Heat', True), [0., 0., 0.]))
# the trunks: cloth inside the slim line, and the skin right at their edge wears their color too
line = math_('MINIMUM', got('In'), got('Slim')); fabric = math_('ADD', math_('MULTIPLY', is_cloth, math_('GREATER_THAN', got('Slim'), 0)), math_('MULTIPLY', math_('SUBTRACT', 1, is_cloth), math_('GREATER_THAN', line, 0)))
link(mix(fabric, c, hexc('#2F567E')), bsdf.inputs['Base Color'])
link(math_('SUBTRACT', .48, math_('MULTIPLY', fabric, .10)), bsdf.inputs['Roughness'])      # a soft gloss on the cloth
link(math_('MULTIPLY', math_('SUBTRACT', 1, fabric), .15), bsdf.inputs['Subsurface Weight']); bsdf.inputs['Subsurface Radius'].default_value = (.05, .02, .01)
# what is not drawn: cloth past its edge, and skin well under it (WORN in figure3d.js)
gone = math_('ADD', math_('MULTIPLY', is_cloth, math_('LESS_THAN', got('In'), 0)), math_('MULTIPLY', math_('SUBTRACT', 1, is_cloth), math_('GREATER_THAN', got('In'), .034)))
clear, show = N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMixShader')
link(gone, show.inputs[0]); link(bsdf.outputs[0], show.inputs[1]); link(clear.outputs[0], show.inputs[2]); link(show.outputs[0], N['Material Output'].inputs['Surface'])
me.materials.append(mat)

# ---------- his bones, where figure.json has them
arm = bpy.data.armatures.new('his bones'); rig = bpy.data.objects.new('his bones', arm); sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
eb = []
for bn in B:
    e = arm.edit_bones.new(bn['name']); e.head = cv(bn['head']); e.tail = cv(bn['tail']); eb.append(e)
for e, bn in zip(eb, B):
    if bn['parent'] >= 0: e.parent = eb[bn['parent']]; e.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

# ---------- where he does it: the lift's station in the plan (app/gym.js PLAN; heading 0 for all three)
st = L['station']; assert not st.get('h'), 'a turned station needs a turn here too'
rig.location = (st['x'], st['y'], 0); him.location = rig.location
for g in L['hide'] + [g for g in os.environ.get('HIDE', '').split(',') if g]: bpy.data.objects[g].hide_render = True
for o in bpy.data.objects:
    if o.name.startswith('lift/'): o.hide_render = o.name not in L['show']

# ---------- the moves: skeleton.js's sum, turned into each bone's own pose
head = [Vector(bn['head']) for bn in B]; par = [bn['parent'] for bn in B]
Bm = [rig.data.bones[bn['name']].matrix_local.copy() for bn in B]
def deform(fr):      # each bone's move from standing, in Blender's frame (skeleton.js update, with no floor rule)
    G = [None] * NB
    for i in range(NB):
        x, y, z, w = fr['q'][i]; Rq = Quaternion((w, x, y, z)).to_matrix().to_4x4()
        G[i] = (Matrix.Translation(head[i] + Vector(fr['root'])) if par[i] < 0 else G[par[i]] @ Matrix.Translation(head[i] - head[par[i]])) @ Rq
    return [C @ G[i] @ Matrix.Translation(-head[i]) @ C.inverted() for i in range(NB)]
bar = bpy.data.objects[L['barPiece']]; bar.rotation_mode = 'XYZ'
bb = [bar.matrix_world @ Vector(c) for c in bar.bound_box]; mid = sum(bb, Vector()) / 8; M0 = bar.matrix_world.copy()
for f, fr in enumerate(L['frames']):
    D = deform(fr)
    for i, bn in enumerate(B):
        Lm = Bm[i].inverted() @ (D[i] if par[i] < 0 else D[par[i]].inverted() @ D[i]) @ Bm[i]
        pb = rig.pose.bones[bn['name']]; pb.rotation_mode = 'QUATERNION'; pb.matrix_basis = Lm
        pb.keyframe_insert('rotation_quaternion', frame=f + 1); pb.keyframe_insert('location', frame=f + 1)
    p = rig.location + cv(fr['bar'])
    bar.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2 if L['lying'] else 0, 4, 'Z') @ Matrix.Translation(-mid) @ M0
    bar.keyframe_insert('location', frame=f + 1); bar.keyframe_insert('rotation_euler', frame=f + 1)
sc.frame_start, sc.frame_end = 1, len(L['frames']); sc.render.fps = int(FPS)

# ---------- the metals and the light (notes/visual-style.md). gym.blend was made for baking: no shine at all, and
# plain grey plates, which the app colors itself. Here the metals are the flat pictures' (aged, in lib.py),
# the plates get the fine grain of a casting, and the daylight from under the door no longer burns out his front.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import aged
mats = {m for o in bpy.data.objects if o.type == 'MESH' and o is not him for m in o.data.materials if m and m.node_tree}
aged(mats)
for m in mats:
    if m.name.startswith('plate'):
        q = m.node_tree; tc, no, bu = (q.nodes.new('ShaderNode' + k) for k in ('TexCoord', 'TexNoise', 'Bump'))
        no.inputs['Scale'].default_value = 420; no.inputs['Detail'].default_value = 3; bu.inputs['Strength'].default_value = .16; bu.inputs['Distance'].default_value = .0008
        q.links.new(tc.outputs['Object'], no.inputs['Vector']); q.links.new(no.outputs[0], bu.inputs['Height'])
        for b in q.nodes:
            if b.type == 'BSDF_PRINCIPLED': q.links.new(bu.outputs[0], b.inputs['Normal'])
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'AREA' and o.data.energy > 500: o.data.energy *= float(os.environ.get('DOOR', .02))

# ---------- the camera: three quarters from the front, or from past his feet for the bench
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.lens = float(os.environ.get('LENS', 40 if L['lying'] else 34))
aim = rig.location + Vector((0, 0, float(os.environ.get('AIM', .55 if L['lying'] else .95))))
side = Vector(json.loads(os.environ['SIDE'])) if os.environ.get('SIDE') else Vector((-1.9, -1.5, 1.4)) if L['lying'] else Vector((1.35, -2.55, .35))
cam.location = aim + side
cam.rotation_euler = (aim - cam.location).to_track_quat('-Z', 'Y').to_euler()
# a soft lamp on him, high and to the left of the camera, so he is the brightest thing in the picture
key = bpy.data.lights.new('key', 'AREA'); key.energy = float(os.environ.get('KEY', 70)); key.size = 1.4; key.color = (1, .95, .89)
kl = bpy.data.objects.new('key', key); sc.collection.objects.link(kl); flat = Vector((side.x, side.y, 0)).normalized()
kl.location = aim + Quaternion((0, 0, 1), -.75) @ flat * 2.2 + Vector((0, 0, 1.35)); kl.rotation_euler = (aim - kl.location).to_track_quat('-Z', 'Y').to_euler(); kl.visible_camera = False
# nothing between the camera and him: any piece all of which is nearer the camera than he is, and
# in front of it, steps out (as the app cuts away what is in front of him)
fwd = (aim - cam.location).normalized(); far = (aim - cam.location).length - .6
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not him and o is not bar and not o.name.startswith(('wall/', 'mat/', 'shell')):
        d = [(o.matrix_world @ Vector(c) - cam.location).dot(fwd) for c in o.bound_box]
        if max(d) < far: o.hide_render = True

# ---------- render: phone shaped, Cycles on the graphics card
sc.render.engine = 'CYCLES'; cy = sc.cycles
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'      # the card alone: shared with the processor, it only waits for it (24 seconds a frame, not 10)
    cy.device = 'GPU'; cy.denoising_use_gpu = True
except Exception as e: print('no graphics card for Cycles:', e)
cy.samples = int(os.environ.get('SAMPLES', 24 if QUICK else 64)); cy.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = (360, 640) if QUICK else (1080, 1920) if os.environ.get('FULL') else (720, 1280); sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'; sc.view_settings.exposure = float(os.environ.get('EXPOSE', .1))
sc.render.use_persistent_data = True      # the gym stays on the graphics card from frame to frame
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(OUT, f'{NAME}.blend')))
ims = sc.render.image_settings
def kind_of_file(media, fmt):
    if hasattr(ims, 'media_type'): ims.media_type = media
    ims.file_format = fmt
if os.environ.get('STILL'):      # one frame only, to look at
    f = int(os.environ['STILL']); kind_of_file('IMAGE', 'PNG'); sc.frame_set(f); skin_at(f - 1); sc.render.filepath = os.path.abspath(os.path.join(OUT, f'{NAME}-still.png'))
    bpy.ops.render.render(write_still=True)
else:
    pics = os.path.abspath(os.path.join(OUT, NAME)); os.makedirs(pics, exist_ok=True); kind_of_file('IMAGE', 'PNG'); last = len(L['frames'])
    for f in range(1, last + 1):
        to = os.path.join(pics, f'{f:04d}.png')
        if os.path.exists(to): continue
        sc.frame_set(f); skin_at(f - 1); sc.render.filepath = to[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(to[:-4] + '.part.png', to)
        print('master:', NAME, f, 'of', last, flush=True)
    # the pictures, one after another, as a video
    film = bpy.data.scenes.new('film'); fr = film.render; ims = fr.image_settings
    fr.resolution_x, fr.resolution_y, fr.resolution_percentage, fr.fps = sc.render.resolution_x, sc.render.resolution_y, 100, int(FPS); film.view_settings.view_transform = 'Standard'
    ed = film.sequence_editor_create(); strip = (ed.strips if hasattr(ed, 'strips') else ed.sequences).new_image('him', os.path.join(pics, '0001.png'), 1, 1)
    for f in range(2, last + 1): strip.elements.append(f'{f:04d}.png')
    strip.frame_final_duration = last; film.frame_start, film.frame_end = 1, last
    kind_of_file('VIDEO', 'FFMPEG'); ff = fr.ffmpeg; ff.format = 'MPEG4'; ff.codec = 'H264'; ff.constant_rate_factor = 'HIGH'
    fr.filepath = os.path.abspath(os.path.join(OUT, f'{NAME}.mp4')); bpy.ops.render.render(animation=True, scene='film')
print('master: done', NAME)
