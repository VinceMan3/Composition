"""The app's copy of the gym, from the master scene that export.py baked:

    python glb.py out/day

reads out/day/gym.blend and writes, next to it:
  gym-main.glb         everything but the walls
  gym-<kind>.glb       the walls and floor mats of one kind (planks, brick, hall, concrete, tin),
                       so the app only loads the kinds that are up
  pieces.json          what each piece is, its size, and the materials by number

Every piece is one mesh, in small whole numbers (glTF with KHR_mesh_quantization, which three.js
and Blender both read). Each point keeps three things, twelve bytes in all: where it is, which
material it is (so a finish can turn it chrome or gold) and where its light is in the baked picture.
Which way a surface faces the app works out for itself, so it is not stored."""
import sys, os, json, struct, numpy as np, bpy
OUT = os.path.abspath(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'gym.blend'))
pieces = {o['grp']: o for o in bpy.data.objects if o.type == 'MESH' and 'grp' in o}
def file_of(g): return g.split('/')[2] if g.split('/')[0] in ('wall', 'mat') else 'main'
mats = {m for p in pieces.values() for m in p.data.materials if m}
names = sorted({m.name.split('.')[0] for m in mats})
AREAS = json.loads(bpy.data.texts['areas'].as_string()) if 'areas' in bpy.data.texts else {}
info = {}

def write(which):
    blob = bytearray(); views = []; accs = []; meshes = []; nodes = []
    def put(b, target, stride=None):
        while len(blob) % 4: blob.append(0)
        v = dict(buffer=0, byteOffset=len(blob), byteLength=len(b), target=target)
        if stride: v['byteStride'] = stride
        blob.extend(b); views.append(v); return len(views) - 1
    def acc(view, ctype, count, typ, off=0, norm=False, mn=None, mx=None):
        a = dict(bufferView=view, byteOffset=off, componentType=ctype, count=count, type=typ)
        if norm: a['normalized'] = True
        if mn is not None: a['min'] = mn; a['max'] = mx
        accs.append(a); return len(accs) - 1
    for g, p in sorted(pieces.items()):
        if file_of(g) != which: continue
        me = p.data; me.calc_loop_triangles(); nt = len(me.loop_triangles)
        if not nt: continue
        tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', tl)
        tm = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', tm)
        lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv)
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['light'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        slot = np.array([names.index(m.name.split('.')[0]) if m else 0 for m in me.materials] or [0], np.int32)
        mid = np.repeat(slot[tm], 3)
        # Blender's z up and y north become the app's y up and z toward the camera (south)
        P = co[lv[tl]][:, [0, 2, 1]] * np.array([1, 1, -1], np.float32); U = uv[tl]
        lo, hi = P.min(0), P.max(0); span = np.maximum(hi - lo, 1e-6)
        rec = np.zeros((len(tl), 12), np.uint8)      # x y z (2 bytes each), material, nothing, u v (2 bytes each)
        rec[:, 0:6] = np.ascontiguousarray(np.round((P - lo) / span * 65535).astype('<u2')).view(np.uint8)
        rec[:, 6] = mid
        rec[:, 8:12] = np.ascontiguousarray(np.round(np.clip(U, 0, 1) * 65535).astype('<u2')).view(np.uint8)
        uk, first, inv = np.unique(np.ascontiguousarray(rec).view(np.dtype((np.void, 12))).ravel(), return_index=True, return_inverse=True)
        # points in the order the triangles first use them: the numbers then run on, and zip far smaller
        inv = inv.ravel(); _, used = np.unique(inv, return_index=True); order = np.argsort(used); rank = np.empty_like(order); rank[order] = np.arange(len(order))
        first = first[order]; inv = rank[inv]
        nv = len(first); idx = inv.astype('<u2' if nv < 65536 else '<u4')
        vv = put(rec[first].tobytes(), 34962, 12)
        a_p = acc(vv, 5123, nv, 'VEC3', 0, mn=[0, 0, 0], mx=[65535] * 3)
        a_m = acc(vv, 5121, nv, 'SCALAR', 6)
        a_u = acc(vv, 5123, nv, 'VEC2', 8, True)
        a_i = acc(put(idx.tobytes(), 34963), 5123 if nv < 65536 else 5125, len(idx), 'SCALAR')
        meshes.append(dict(name=g, primitives=[dict(attributes=dict(POSITION=a_p, TEXCOORD_0=a_u, _MAT=a_m), indices=a_i, material=0)]))
        nodes.append(dict(name=g, mesh=len(meshes) - 1, translation=[float(x) for x in lo], scale=[float(x) / 65535 for x in span]))
        info[g] = dict(file=which, triangles=nt, points=nv, box=[[round(float(x), 4) for x in lo], [round(float(x), 4) for x in hi]])
    while len(blob) % 4: blob.append(0)
    doc = dict(asset=dict(version='2.0', generator='Composition tools/art/clay/glb.py'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'],
               scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(blob))],
               materials=[dict(name='baked light', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1]))], extras=dict(materials=names))
    js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    with open(os.path.join(OUT, f'gym-{which}.glb'), 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(blob), 0x004E4942)); f.write(blob)
    print(f'gym-{which}.glb', len(blob) // 1024, 'KB', len(meshes), 'pieces')

for which in sorted({file_of(g) for g in pieces}): write(which)
json.dump(dict(pieces=info, materials=names, areas=AREAS), open(os.path.join(OUT, 'pieces.json'), 'w'), indent=1)
