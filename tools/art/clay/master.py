"""The master scene: the whole gym (export.py's gym.blend) with him in it, rigged, doing a lift.
  python master.py out/day/gym.blend lifts.json squat out/videos [quick]
Builds him from model/figure.json and figure.bin (the same skin, bones and weights the app uses),
keys the lift recorded by liftrec.py onto his bones, moves the bar with his hands, lights the
working muscles (red the main ones, orange the helpers, as in the app), saves master-<lift>.blend
and renders a phone-shaped video, master-<lift>.mp4. "quick" renders small and fast to check."""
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
sc = bpy.context.scene; rec = json.load(open(REC)); L = rec['lifts'][LIFT]; FPS = rec['fps']
info = json.load(open(os.path.join(R, 'model/figure.json'))); B = info['bones']; NB = len(B)
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # the app (y up, z toward the camera) to Blender (z up, y north)
cv = lambda v: Vector((v[0], -v[2], v[1]))

# ---------- him: the skin from figure.bin, read the way app/figure/figure3d.js reads it
raw = open(os.path.join(R, 'model/figure.bin'), 'rb').read()
if raw[:2] == b'\x1f\x8b':
    import gzip; raw = gzip.decompress(raw)
n, m = np.frombuffer(raw, np.uint32, 2, 4); lo = np.frombuffer(raw, np.float32, 3, 12); step = np.frombuffer(raw, np.float32, 1, 24)[0]; off = 28
def plane(k):
    global off; a = np.frombuffer(raw, np.uint8, k, off); off += k; return a
pos = np.zeros((n, 3))
for c in range(3):
    a, b = plane(n).astype(np.int64), plane(n).astype(np.int64)
    pos[:, c] = lo[c] + (np.cumsum(a | (b << 8)) & 65535) * step
a, b, c_ = (plane(m).astype(np.int64) for _ in range(3)); back = a | (b << 8) | (c_ << 16)
top = np.concatenate([[0], np.cumsum(back == 0)[:-1]]); idx = (top - back).reshape(-1, 3)
weave = lambda k: np.stack([plane(n) for _ in range(k)], 1)
for _ in range(3): weave(3)      # the normals, the squeezed normals, the fibers: Blender works out its own
kind, joints, weights = weave(4), weave(4), weave(4) / 255
me = bpy.data.meshes.new('him'); P = np.c_[pos[:, 0], -pos[:, 2], pos[:, 1]]
me.vertices.add(n); me.vertices.foreach_set('co', P.ravel())
me.loops.add(len(idx) * 3); me.loops.foreach_set('vertex_index', idx.ravel())
me.polygons.add(len(idx)); me.polygons.foreach_set('loop_start', np.arange(0, len(idx) * 3, 3)); me.polygons.foreach_set('loop_total', np.full(len(idx), 3))
me.update(); me.validate(); me.shade_smooth()
him = bpy.data.objects.new('him', me); sc.collection.objects.link(him)

# the working muscles lit, as in the app: red the main ones, orange the ones that help
hexc = lambda h: [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)] + [1]
clay, trunks = hexc('#BC8560'), hexc('#2F567E')
part = kind[:, 0].astype(int)      # which muscle: 1 and up, by the order of figure.json "parts"
col = np.tile(clay, (n, 1))
for name, h in L['heat'].items():
    if name in info['parts']: col[part == info['parts'].index(name) + 1] = hexc(h)
deep = np.array(hexc('#652A1E'))
cut = (kind[:, 3] / 255)[:, None]; col = col * (1 - .7 * cut) + deep * .7 * cut      # the cuts between the muscles, as in the app
cloth = kind[:, 1] == 200      # his trunks; a lit muscle under them shows through, half and half
col[cloth] = np.where((col[cloth] == clay).all(1, keepdims=True) | (cut[cloth] > 0), trunks, (np.array(trunks) + col[cloth]) / 2)
attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); attr.data.foreach_set('color', np.clip(col, 0, 1).astype(np.float32).ravel()); print('master: skin colors', col.min(0).round(3), col.max(0).round(3))
mat = bpy.data.materials.new('his skin'); mat.use_nodes = True; nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
ca = nt.nodes.new('ShaderNodeAttribute'); ca.attribute_name = 'Col'; nt.links.new(ca.outputs['Color'], bsdf.inputs['Base Color'])      # (named 'heat', it reads black in Cycles)
bsdf.inputs['Roughness'].default_value = .48; bsdf.inputs['Subsurface Weight'].default_value = .15; bsdf.inputs['Subsurface Radius'].default_value = (.05, .02, .01)
me.materials.append(mat)

# ---------- his bones, where figure.json has them, each weighted as the app weights it
arm = bpy.data.armatures.new('his bones'); rig = bpy.data.objects.new('his bones', arm); sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
eb = []
for bn in B:
    e = arm.edit_bones.new(bn['name']); e.head = cv(bn['head']); e.tail = cv(bn['tail']); eb.append(e)
for e, bn in zip(eb, B):
    if bn['parent'] >= 0: e.parent = eb[bn['parent']]; e.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
for i, bn in enumerate(B):
    vg = him.vertex_groups.new(name=bn['name'])
    for k in range(4):
        sel = (joints[:, k] == i) & (weights[:, k] > 0)
        for w in np.unique(weights[sel, k]): vg.add(np.nonzero(sel & (weights[:, k] == w))[0].tolist(), float(w), 'ADD')
him.parent = rig; md = him.modifiers.new('bones', 'ARMATURE'); md.object = rig; md.use_deform_preserve_volume = True      # the app's dual quaternions

# ---------- where he does it: the lift's station in the plan (app/gym.js PLAN; heading 0 for all three)
st = L['station']; assert not st.get('h'), 'a turned station needs a turn here too'
rig.location = (st['x'], st['y'], 0)
for g in L['hide']: bpy.data.objects[g].hide_render = True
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

# ---------- the camera: three quarters from the front, or from past his feet for the bench
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.lens = 32
aim = rig.location + Vector((0, 0, .55 if L['lying'] else .95))
side = Vector(json.loads(os.environ['SIDE'])) if os.environ.get('SIDE') else Vector((-1.9, -1.5, 1.4)) if L['lying'] else Vector((1.35, -2.55, .35))      # SIDE='[x, y, z]': the camera from where he is
cam.location = aim + side
cam.rotation_euler = (aim - cam.location).to_track_quat('-Z', 'Y').to_euler()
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
    for d in pr.devices: d.use = True
    cy.device = 'GPU'
except Exception as e: print('no graphics card for Cycles:', e)
cy.samples = int(os.environ.get('SAMPLES', 24 if QUICK else 64)); cy.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = (360, 640) if QUICK else (1080, 1920) if os.environ.get('FULL') else (720, 1280); sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(OUT, f'master-{LIFT}.blend')))
ims = sc.render.image_settings
def kind_of_file(media, fmt):
    if hasattr(ims, 'media_type'): ims.media_type = media
    ims.file_format = fmt
if os.environ.get('STILL'):      # one frame only, to look at
    kind_of_file('IMAGE', 'PNG'); sc.frame_set(int(os.environ['STILL'])); sc.render.filepath = os.path.abspath(os.path.join(OUT, f'still-{LIFT}.png'))
    bpy.ops.render.render(write_still=True)
else:
    kind_of_file('VIDEO', 'FFMPEG'); ff = sc.render.ffmpeg; ff.format = 'MPEG4'; ff.codec = 'H264'; ff.constant_rate_factor = 'HIGH'
    sc.render.filepath = os.path.abspath(os.path.join(OUT, f'master-{LIFT}.mp4'))
    bpy.ops.render.render(animation=True)
print('master: done', sc.render.filepath)
