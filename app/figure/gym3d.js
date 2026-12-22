// The gym in real 3D, drawn with him in the same picture (figure3d.js), so the
// camera can tip and the bench, the rack and the floor stay solid.
//
// It comes from one Blender scene (tools/art/clay/export.py and glb.py): every
// piece of the gym is one mesh, and the light of the bulbs, their shadows and
// the light bouncing round the room are worked out there once and kept in a
// picture. Here every point only looks its colour up, so it costs a phone
// almost nothing and looks like the renders.
//
//   const gym = await addGym(fig, { look: 'day', area: 'rack', walls, things })
//   gym.setLook('day' | 'dim')       the lights up or down: the same gym, the other pictures
//   gym.setArea(id, { walk })        stand in another area; walk: he goes there through the gym
//   gym.setWalls({ rack: 'planks', ... })   which kind of wall each area has
//   gym.setThings(map)               piece name -> finish name ('' plain), or null to leave it out
//   gym.ready                        resolves when the pictures are in
//
// Files: model/gym/gym-main.glb, gym-<wall>.glb, <look>-main.webp, <look>-<wall>.webp
// and pieces.json (which piece is in which file, and the materials by number).

import { CAMERA } from './figure3d.js';

const BASE = 'model/gym/';

// The things you earn (app/gym.js), by the picture each step shows: which pieces of the gym
// it is, and which materials turn into which finish. The same as KIT in tools/art/clay/layers.py.
const ALL = { '': {}, '-chrome': { paint: 'shine' }, '-gold': { paint: 'gold' } };
const BAR = { '': {}, '-chrome': { iron: 'shine', raised: 'iron' }, '-gold': { iron: 'gold', raised: 'goldin', chrome: 'gold' } };
const kit = (pieces, fins) => Object.fromEntries(Object.entries(fins).map(([end, fin]) => [end, { pieces, fin }]));
const KITS = {
  rack: kit(['rack/rack'], ALL),
  bar: kit(['rack/bar', 'rack/towel'], { ...BAR, '-black': { raised: 'gold', chrome: 'gold' } }),
  plates: kit(['rack/wall plate 1', 'rack/wall plate 2', 'rack/wall plate 3'], { '': {}, '-chrome': { iron: 'shine', raised: 'iron' }, '-gold': { iron: 'gold', raised: 'goldin' } }),
  bells: kit(['rack/dumbbell rack'], { '': {}, '-gold': { silver: 'gold' } }),
  bench: kit(['rack/bench'], ALL),
  kettle: kit(['rack/kettlebell'], { '': {}, '-chrome': { iron: 'shine' }, '-gold': { iron: 'gold' } }),
  cup: { '': { pieces: ['rack/block'], fin: {} }, '-chrome': { pieces: ['rack/block', 'rack/cup'], fin: { chrome: 'shine' } }, '-gold': { pieces: ['rack/block', 'rack/cup'], fin: { chrome: 'gold' } } },
  gloves: { '': { pieces: ['rack/peg'], fin: {} }, '-red': { pieces: ['rack/peg', 'rack/gloves'], fin: {} }, '-gold': { pieces: ['rack/peg', 'rack/gloves'], fin: { leather: 'gold' } } },
  photo: { '': { pieces: ['rack/frame', 'rack/backing'], fin: {} }, '-hung': { pieces: ['rack/frame', 'rack/photo'], fin: {} }, '-gold': { pieces: ['rack/frame', 'rack/photo'], fin: { frame: 'gold' } } },
  rope: kit(['rack/rope'], { '': {}, '-gold': { rope: 'gold', handle: 'gold', brass: 'goldin' } }),
  floorbar: kit(['platform/deadlift bar'], BAR),
  stands: kit(['platform/squat stands'], { '': {}, '-chrome': { paint: 'shine' }, '-gold': { paint: 'gold', chrome: 'gold' } }),
  crossover: kit(['cables/crossover'], ALL), pulldown: kit(['cables/pulldown'], ALL), row: kit(['cables/cable row'], ALL),
  handles: kit(['cables/attachments'], { '': {}, '-gold': { chrome: 'gold' } }),
  legext: kit(['legs/leg extension'], ALL), legcurl: kit(['legs/leg curl'], ALL), sled: kit(['legs/leg sled'], ALL), calves: kit(['legs/calf raise'], ALL),
  pecdec: kit(['iron/pec dec'], ALL), dips: kit(['iron/dip bars'], ALL),
  tbar: kit(['iron/t-bar'], { '': {}, '-chrome': { paint: 'shine', iron: 'shine', raised: 'iron' }, '-gold': { paint: 'gold', iron: 'gold', raised: 'goldin' } }),
};
// What is up, for a list of [thing, picture] (lookOf in app/gym.js): piece name -> its finish, or
// null for a piece that is not there (a cup not yet won). Pieces not named stand there plain.
export function piecesFor(looks) {
  const out = new Map();
  for (const [id, look] of looks) {
    const k = KITS[id]; if (!k) continue;
    for (const v of Object.values(k)) for (const p of v.pieces) if (!out.has(p)) out.set(p, null);
    const step = k[look.slice(id.length)] || k[''];
    for (const p of step.pieces) out.set(p, step.fin);
  }
  return out;
}
// What can turn chrome or gold, and how it looks then (in the screen's own colours).
export const FINISH = { shine: 1, gold: 2, goldin: 3, iron: 4 };
const FIN_COLOR = {
  day: [[0, 0, 0], [0.80, 0.81, 0.83], [0.92, 0.70, 0.30], [0.62, 0.43, 0.15], [0.14, 0.15, 0.17]],
  dim: [[0, 0, 0], [0.80, 0.79, 0.77], [0.92, 0.64, 0.22], [0.58, 0.38, 0.12], [0.13, 0.13, 0.14]],
};
// Anything more than this far in front of him is between him and the camera: it is
// cut away, as the old pictures left it out (NEAR in tools/art/clay/gym.py).
const NEAR = 1.75;

const VERT = /* glsl */`
in vec3 position; in vec2 uv; in float mat;
uniform mat4 modelMatrix; uniform mat4 viewMatrix; uniform mat4 projectionMatrix;
out vec2 vUv; out vec3 vWorld; flat out int vMat;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vWorld = w.xyz; vUv = uv; vMat = int(mat + 0.5);
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
const FRAG = /* glsl */`
precision highp float;
in vec2 vUv; in vec3 vWorld; flat in int vMat;
uniform sampler2D tLight; uniform vec3 uEye; uniform vec3 uFwd; uniform float uCut;
uniform float uFin[64]; uniform vec3 uFinColor[5]; uniform vec3 uLamp; uniform float uDim;
layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outTell;
void main() {
  if (dot(vWorld - uEye, uFwd) < uCut) discard;
  vec3 c = texture(tLight, vUv).rgb;
  int f = int(uFin[vMat] + 0.5);
  if (f > 0) {
    // a finish: the baked light kept, the colour changed, and a highlight from the bulb above
    vec3 n = normalize(cross(dFdx(vWorld), dFdy(vWorld)));
    vec3 v = normalize(uEye - vWorld);
    if (dot(n, v) < 0.0) n = -n;
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
    vec3 tint = uFinColor[f];
    float spec = pow(max(dot(reflect(-v, n), uLamp), 0.0), f == 4 ? 18.0 : 46.0) * (f == 4 ? 0.25 : 0.9) * uDim;
    c = tint * (0.18 + 1.35 * l) + spec * mix(vec3(1.0), tint, 0.35);
  }
  outColor = vec4(c, 1.0);
  outTell = vec4(0.0);
}`;

async function readGlb(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(url + ' ' + res.status);
  let buf = await res.arrayBuffer();
  const head = new Uint8Array(buf, 0, 2);
  if (head[0] === 0x1f && head[1] === 0x8b) buf = await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();      // zipped, and the server left it so
  const dv = new DataView(buf);
  if (dv.getUint32(0, true) !== 0x46546C67) throw new Error('not a glb');
  const jsonLen = dv.getUint32(12, true);
  const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jsonLen)));
  return { doc, bin: 20 + jsonLen + 8, buf };
}

// One piece of the gym from the glb: twelve bytes a point (x y z, material, u v) and the triangles.
function pieces(THREE, { doc, bin, buf }) {
  const out = [];
  for (const node of doc.nodes) {
    const prim = doc.meshes[node.mesh].primitives[0], A = doc.accessors, V = doc.bufferViews;
    const pa = A[prim.attributes.POSITION], view = V[pa.bufferView], n = pa.count;
    const off = bin + (view.byteOffset || 0);
    const geo = new THREE.BufferGeometry();
    const u16 = new THREE.InterleavedBuffer(new Uint16Array(buf, off, n * 6), 6);
    const u8 = new THREE.InterleavedBuffer(new Uint8Array(buf, off, n * 12), 12);
    geo.setAttribute('position', new THREE.InterleavedBufferAttribute(u16, 3, 0, false));
    geo.setAttribute('mat', new THREE.InterleavedBufferAttribute(u8, 1, 6, false));
    geo.setAttribute('uv', new THREE.InterleavedBufferAttribute(u16, 2, 4, true));
    const ia = A[prim.indices], iv = V[ia.bufferView], io = bin + (iv.byteOffset || 0);
    geo.setIndex(new THREE.BufferAttribute(ia.componentType === 5125 ? new Uint32Array(buf, io, ia.count) : new Uint16Array(buf, io, ia.count), 1));
    const s = node.scale, t = node.translation;
    geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(32767.5, 32767.5, 32767.5), 56755);
    out.push({ name: node.name, geo, t, s });
  }
  return out;
}

export async function addGym(fig, { look = 'day', area = 'rack', walls = {}, things = new Map(), base = BASE } = {}) {
  const THREE = fig.THREE;
  const info = await (await fetch(base + 'pieces.json')).json();
  const mats = info.materials, root = new THREE.Group(), meshes = new Map(), textures = new Map();
  root.matrixAutoUpdate = false;
  const finColor = Array.from({ length: 5 }, () => new THREE.Vector3());
  const shared = {
    uEye: { value: new THREE.Vector3() }, uFwd: { value: new THREE.Vector3() }, uCut: { value: 0 },
    uFinColor: { value: finColor }, uLamp: { value: new THREE.Vector3(-0.3, 0.9, 0.3).normalize() }, uDim: { value: 1 },
  };
  const loader = new THREE.TextureLoader();
  function texture(file) {
    const key = `${look}-${file}`;
    if (!textures.has(key)) textures.set(key, loader.loadAsync(`${base}${key}.webp`).then(t => {
      t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; t.needsUpdate = true; return t;
    }));
    return textures.get(key);
  }
  const loaded = new Map();      // which glb files are in
  async function load(file) {
    if (!loaded.has(file)) loaded.set(file, readGlb(`${base}gym-${file}.glb`).then(g => {
      for (const p of pieces(THREE, g)) {
        const m = new THREE.RawShaderMaterial({
          glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide,
          uniforms: { ...shared, tLight: { value: null }, uFin: { value: new Float32Array(64) } },
        });
        const mesh = new THREE.Mesh(p.geo, m);
        mesh.name = p.name; mesh.position.fromArray(p.t); mesh.scale.fromArray(p.s);
        mesh.renderOrder = -2; mesh.frustumCulled = true; mesh.userData.file = file;
        root.add(mesh); meshes.set(p.name, mesh);
      }
    }));
    return loaded.get(file);
  }
  // which pieces are up: walls and mats of the kind each area has, the rest as `things` says
  let wallOf = { ...walls }, shown = things;
  const held = { hide: new Set(), show: new Set() }, carried = new Map();
  const kindOf = name => { const w = name.split('/'); return (w[0] === 'wall' || w[0] === 'mat') && w[2]; };
  function dress() {
    for (const [name, mesh] of meshes) {
      const kind = kindOf(name);
      if (kind) { mesh.visible = (wallOf[name.split('/')[1]] || info.areas[name.split('/')[1]]?.wall) === kind; continue; }
      const fin = shown.has(name) ? shown.get(name) : '';
      mesh.visible = fin !== null && !held.hide.has(name) && (!name.startsWith('lift/') || held.show.has(name)) && !carried.has(name);
      const u = mesh.material.uniforms.uFin.value;
      u.fill(0);
      if (fin) for (const [from, to] of Object.entries(fin)) { const i = mats.indexOf(from); if (i >= 0) u[i] = FINISH[to] || 0; }
    }
    fig.queue();
  }
  async function paint() {
    const files = new Set([...loaded.keys()]);
    const tex = await Promise.all([...files].map(async f => [f, await texture(f)]));
    const by = new Map(tex);
    for (const mesh of meshes.values()) mesh.material.uniforms.tLight.value = by.get(mesh.userData.file);
    FIN_COLOR[look].forEach((c, i) => finColor[i].set(...c));
    shared.uDim.value = look === 'dim' ? 0.55 : 1;
    fig.queue();
  }
  const kinds = () => new Set(Object.keys(info.areas).map(a => wallOf[a] || info.areas[a].wall));
  await Promise.all(['main', ...kinds()].map(load));
  await paint();
  dress();

  // where he stands: the area's spot at the middle of the world, facing the camera, and the
  // gym turned with the camera as he spins, so the room keeps still
  const spot = id => { const a = info.areas[id] || info.areas.rack; return { x: a.at[0], y: a.at[1], h: a.faces * Math.PI / 180 }; };
  let home = spot(area), here = home, walk = null, anchored = false;
  const m1 = new THREE.Matrix4(), m2 = new THREE.Matrix4(), fwd = new THREE.Vector3();
  function place(camera, view) {
    let at = here;
    if (walk) {
      const t = Math.min(1, (performance.now() - walk.t0) / walk.dur), e = t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2;
      at = { x: walk.a.x + (walk.b.x - walk.a.x) * e, y: walk.a.y + (walk.b.y - walk.a.y) * e, h: walk.a.h + walk.turn * e };
      if (t >= 1) walk = null; else fig.queue();
    }
    // the plan is x east and y north; the app's world is x right, y up, z toward the camera
    m1.makeRotationY((anchored ? 0 : view.yaw) - at.h).multiply(m2.makeTranslation(-at.x, 0, at.y));
    root.matrix.copy(m1); root.matrixWorldNeedsUpdate = true;
    camera.getWorldDirection(fwd);
    shared.uEye.value.copy(camera.position); shared.uFwd.value.copy(fwd);
    shared.uCut.value = CAMERA.back - NEAR;      // the camera is always this far from the spot it looks at
  }
  fig.addScenery(root, place);

  return {
    root, info, ready: Promise.resolve(),
    async setLook(l) { if (l === look || !FIN_COLOR[l]) return; look = l; await paint(); },
    setArea(id, o = {}) { home = spot(id); if (!anchored) this.goTo(null, o); },
    // Stand somewhere else: a spot in the plan { x, y, h } (null: his area's own). anchor: the gym
    // holds still and the camera goes round him in it, as it must while he uses its things.
    goTo(to, { walk: w = true, dur = 900, anchor = anchored } = {}) {
      to = to || home;
      if (anchor !== anchored) { anchored = anchor; walk = null; here = to; fig.queue(); return; }
      if (w) {
        const a = walk ? { ...here } : here;
        let turn = ((to.h - a.h) % (2 * Math.PI) + 3 * Math.PI) % (2 * Math.PI) - Math.PI;
        walk = { a, b: to, turn, t0: performance.now(), dur };
      } else walk = null;
      here = to; fig.queue();
    },
    async setWalls(map) { wallOf = { ...map }; await Promise.all([...kinds()].map(load)); await paint(); dress(); },
    setThings(map) { shown = map; dress(); },
    // For a lift: pieces put away (the towel off the bar) and pieces brought out (a flat bench).
    hold(hide = [], show = []) { held.hide = new Set(hide); held.show = new Set(show); dress(); },
    // A piece he moves (a bar): drawn where he says, in his own directions, the rest of the gym unmoved.
    carry(name) {
      const was = meshes.get(name), box = info.pieces[name]?.box;
      if (!was || !box) return null;
      const copy = new THREE.Mesh(was.geometry, was.material), c = new THREE.Vector3(...box[0]).add(new THREE.Vector3(...box[1])).multiplyScalar(0.5);
      copy.matrixAutoUpdate = false; copy.renderOrder = -2; copy.frustumCulled = false;
      was.updateMatrix();
      const own = was.matrix.clone(), tmp = new THREE.Matrix4(), turn = new THREE.Matrix4();
      root.parent.add(copy); carried.set(name, copy); dress();
      return {
        place(p, yaw = 0) { copy.matrix.makeTranslation(p.x, p.y, p.z).multiply(turn.makeRotationY(yaw)).multiply(tmp.makeTranslation(-c.x, -c.y, -c.z)).multiply(own); fig.queue(); },
        drop() { copy.removeFromParent(); carried.delete(name); dress(); },
      };
    },
    dispose() { fig.removeScenery?.(root); for (const m of meshes.values()) { m.geometry.dispose(); m.material.dispose(); } textures.forEach(p => p.then(t => t.dispose())); },
  };
}
