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
const BAR = { '': {}, '-chrome': { iron: 'shine', raised: 'iron' }, '-gold': { iron: 'gold', raised: 'iron', chrome: 'gold' } };
const kit = (pieces, fins) => Object.fromEntries(Object.entries(fins).map(([end, fin]) => [end, { pieces, fin }]));
const KITS = {
  rack: kit(['rack/rack'], ALL),
  bar: kit(['rack/bar', 'rack/towel'], { ...BAR, '-black': { raised: 'iron', chrome: 'gold' } }),
  plates: kit(['rack/wall plate 1', 'rack/wall plate 2', 'rack/wall plate 3'], { '': {}, '-chrome': { iron: 'shine', raised: 'iron' }, '-gold': { iron: 'gold', raised: 'iron' } }),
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
  tbar: kit(['iron/t-bar'], { '': {}, '-chrome': { paint: 'shine', iron: 'shine', raised: 'iron' }, '-gold': { paint: 'gold', iron: 'gold', raised: 'iron' } }),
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
// The pieces with a metal finish, now or once earned (and see `plate`: anything with plates on it)
const CAST = new Set(['rack/kettlebell', 'rack/kettlebell 2']);      // cast iron like the plates, until they turn
const metalPieces = new Set([...CAST].concat(Object.values(KITS).flatMap(k => Object.values(k)).filter(k => Object.keys(k.fin).length).flatMap(k => k.pieces)));
// What can turn chrome or gold, and how it looks then (in the screen's own colours).
export const FINISH = { shine: 1, gold: 2, goldin: 3, iron: 4, cast: 5 };
// Old nickel, old brass (Vince's picks): easy to tell from iron, and never a mirror.
const FIN_COLOR = {
  day: [[0, 0, 0], [0.50, 0.49, 0.468], [0.645, 0.467, 0.20], [0.33, 0.22, 0.09], [0.035, 0.035, 0.04], [0.235, 0.235, 0.247]],
  dim: [[0, 0, 0], [0.50, 0.49, 0.468], [0.645, 0.467, 0.20], [0.33, 0.22, 0.09], [0.035, 0.035, 0.04], [0.235, 0.235, 0.247]],
};
// Each finish: how strong its highlight is, how tight, the least light it shows, and its edge.
const SPEC = [[0, 1, 0, 0], [0.10, 7, 0.12, 0.04], [0.14, 9, 0.14, 0.05], [0.05, 8, 0.20, 0], [0.16, 10, 0.20, 0], [0.12, 8, 0.10, 0.05]];
// How much of each finish is what it mirrors (0 looks painted, 1 a polished mirror's contrast).
const MIRROR = [0, 0.62, 0.66, 0.4, 0, 0.60];
// Every other material that shines a little: how light its paint is in the baked picture (0: never
// takes a finish), and how much it shines. The light paints are the MATTE colors of export.py.
const METAL = {
  iron: [0.034, 0.05], paint: [0.027, 0.045], steel: [0.228, 0.13], chrome: [0.265, 0.13], silver: [0.20, 0.10], plate: [0.18, 0], raised: [0.18, 0], brass: [0.16, 0.08], nail: [0.092, 0.05],
  vinyl: [0, 0.05], leather: [0, 0.05], rubber: [0, 0.012], oak: [0, 0.025], handle: [0, 0.03], frame: [0, 0.03], 'g-floor-brick': [0, 0.015], 'g-blockblue': [0, 0.02], 'g-blockcream': [0, 0.02], 'g-tin': [0, 0.05],
};
// Anything more than this far in front of him is between him and the camera: it is
// cut away, as the old pictures left it out (NEAR in tools/art/clay/gym.py).
const NEAR = 1.75;
// While he lifts the camera goes all the way round him, so more than that has to make way: a wall this
// close in front of him goes altogether, and what stands there (a post, a trophy) fades out where it would
// cross him. What he uses, the bar and the bench, always stays. uKeep: 0 a thing, 1 stays, 2 a wall.
const CLEAR = 0.14;
// A small thing (a kettlebell, a dumbbell, the trophy) goes or stays whole, never sliced: up to this far
// from its middle to its edge, in meters. uWhole: its middle, and that distance (0 for anything bigger).
const SMALL = 0.36;

const VERT = /* glsl */`
in vec3 position; in vec2 uv; in float mat; in vec3 normal;
uniform mat4 modelMatrix; uniform mat4 viewMatrix; uniform mat4 projectionMatrix; uniform vec4 uWhole;
out vec2 vUv; out vec3 vWorld; out vec3 vSpot; out vec3 vN; flat out int vMat;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vN = mat3(normalize(modelMatrix[0].xyz), normalize(modelMatrix[1].xyz), normalize(modelMatrix[2].xyz)) * normal;
  vWorld = w.xyz; vSpot = uWhole.w > 0.0 ? (modelMatrix * vec4(uWhole.xyz, 1.0)).xyz : vWorld; vUv = uv; vMat = int(mat + 0.5);
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
const FRAG = /* glsl */`
precision highp float;
in vec2 vUv; in vec3 vWorld; in vec3 vSpot; in vec3 vN; flat in int vMat;
uniform sampler2D tLight; uniform vec3 uEye; uniform vec3 uFwd; uniform float uCut;
uniform float uFin[80]; uniform vec3 uFinColor[6]; uniform vec3 uLamp; uniform float uDim; uniform vec2 uMetal[80]; uniform vec4 uSpec[6]; uniform float uMirror[6]; uniform float uPlate; uniform float uClear; uniform float uFar; uniform float uKeep; uniform vec4 uWhole;
layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outTell;
float dot3(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float grain(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(dot3(i), dot3(i + vec2(1, 0)), f.x), mix(dot3(i + vec2(0, 1)), dot3(i + vec2(1, 1)), f.x), f.y); }
void main() {
  vec3 way = vSpot - uEye; float ahead = dot(way, uFwd);
  if (ahead < uCut) discard;
  if (uClear > 0.5 && uKeep != 1.0 && ahead - uWhole.w < uFar && (uWhole.w > 0.0 || vWorld.y > 0.04)) {
    if (uKeep > 1.5) discard;
    // how far to the side of him it would be seen, in meters at the distance he is
    vec3 side = normalize(vec3(-uFwd.z, 0.0, uFwd.x));
    float off = abs(dot(way, side) / max(ahead, 0.1) * uFar + dot(uEye, side)) - uWhole.w;
    if (smoothstep(0.545, 0.565, off) <= dot3(floor(gl_FragCoord.xy))) discard;
  }
  vec3 c = texture(tLight, vUv).rgb;
  int f = int(uFin[vMat] + 0.5);
  vec2 metal = uMetal[vMat];      // how bright its own paint is in the baked light, and how much it shines plain
  if (f > 0 || metal.y > 0.0) {
    vec3 n = dot(vN, vN) > 0.1 ? normalize(vN) : normalize(cross(dFdx(vWorld), dFdy(vWorld)));      // round things have their own directions, see rounded()
    vec3 v = normalize(uEye - vWorld);
    if (dot(n, v) < 0.0) n = -n;
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722)), up = max(dot(reflect(-v, n), uLamp), 0.0);
    if (f > 0) {
      // a finish: the light that falls there (the baked picture with its paint taken out), the metal's own
      // color, and a broad, soft highlight from the bulbs above. uSpec: highlight, how tight, floor, edge
      // (bright light levels off gently: cut off short, a kettlebell in the sun was one flat grey)
      float raw = metal.x > 0.0 ? pow(l, 2.2) / metal.x * 0.42 : 0.0;
      float lit = metal.x > 0.0 ? pow(raw / (1.0 + raw * 0.38) * 1.22, 0.4545) : l * 1.35;
      vec4 q = uSpec[f];
      float bump = 0.0, side = 1.0 - max(dot(n, v), 0.0);
      if (float(vMat) == uPlate) {
        // the grain of a casting: tiny bumps lit from above, fading out before they could shimmer
        // (two sizes, turned against each other, so no weave shows)
        vec2 p = vUv * 3400.0, k = mat2(0.80, 0.60, -0.60, 0.80) * p * 1.7; float near = clamp(1.6 - 1.3 * length(fwidth(p)), 0.0, 1.0);
        bump = near * (0.6 * (grain(p) - grain(p + vec2(0.10, -0.45))) + 0.5 * (grain(k) - grain(k + vec2(-0.18, -0.42))));
      }
      // metal is mostly what it mirrors, blurred: a dark floor, the room, the bright lamps above, and a
      // band of light from the side. A painted thing would look the same from everywhere; this does not.
      vec3 m = normalize(reflect(-v, n) + vec3(0.0, bump * 0.22, 0.0));
      float room = mix(0.32, 1.10, smoothstep(-0.38, 0.38, m.y)) + 0.75 * smoothstep(0.35, 0.95, m.y)
                 + 0.85 * exp(-pow((dot(m, normalize(vec3(-0.55, 0.22, 0.80)))  - 0.93) / 0.16, 2.0));
      float shine = uMirror[f];
      c = uFinColor[f] * (q.z + (1.0 - q.z) * lit) * mix(1.0, room, shine)
        + mix(vec3(1.0), uFinColor[f], 0.60) * lit * uDim * (pow(up, q.y) * q.x + side * side * side * q.w);
      c *= 1.0 + 0.24 * bump;
    } else c += (0.35 + 0.65 * smoothstep(0.02, 0.3, l)) * metal.y * uDim * pow(up, 7.0) * vec3(1.0, 0.97, 0.92);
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

// Which way every point of a round thing faces, so its shine runs smoothly round it: worked out here, as
// the file has no room for it. Faces that meet at less than about 35 degrees are one curve; anything
// sharper stays an edge, and there the point is doubled.
function rounded(THREE, geo, s, u16, u8) {
  const idx = geo.index.array, T = idx.length / 3, N = u16.length / 6, SOFT = 0.82;
  const ids = new Map(), at = new Uint32Array(N);
  for (let i = 0; i < N; i++) { const k = (u16[i * 6] * 65536 + u16[i * 6 + 1]) * 65536 + u16[i * 6 + 2]; let j = ids.get(k); if (j === undefined) ids.set(k, j = ids.size); at[i] = j; }
  const F = new Float32Array(T * 4), start = new Uint32Array(ids.size + 1);
  for (let t = 0; t < T; t++) {
    const a = idx[t * 3] * 6, b = idx[t * 3 + 1] * 6, c = idx[t * 3 + 2] * 6;
    const ux = (u16[b] - u16[a]) * s[0], uy = (u16[b + 1] - u16[a + 1]) * s[1], uz = (u16[b + 2] - u16[a + 2]) * s[2];
    const vx = (u16[c] - u16[a]) * s[0], vy = (u16[c + 1] - u16[a + 1]) * s[1], vz = (u16[c + 2] - u16[a + 2]) * s[2];
    const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1;
    F[t * 4] = x / l; F[t * 4 + 1] = y / l; F[t * 4 + 2] = z / l; F[t * 4 + 3] = l;
    for (let k = 0; k < 3; k++) start[at[idx[t * 3 + k]] + 1]++;
  }
  for (let i = 0; i < ids.size; i++) start[i + 1] += start[i];
  const fill = start.slice(), near = new Uint32Array(T * 3);
  for (let t = 0; t < T; t++) for (let k = 0; k < 3; k++) near[fill[at[idx[t * 3 + k]]]++] = t;
  const src = [], nor = [], next = [], first = new Int32Array(N).fill(-1), out = new Uint32Array(T * 3);
  for (let t = 0; t < T; t++) for (let k = 0; k < 3; k++) {
    const v = idx[t * 3 + k], j = at[v], fx = F[t * 4], fy = F[t * 4 + 1], fz = F[t * 4 + 2]; let x = 0, y = 0, z = 0;
    for (let e = start[j]; e < start[j + 1]; e++) { const q = near[e] * 4; if (F[q] * fx + F[q + 1] * fy + F[q + 2] * fz > SOFT) { const w = F[q + 3]; x += F[q] * w; y += F[q + 1] * w; z += F[q + 2] * w; } }
    let l = Math.hypot(x, y, z); if (!l) { x = fx; y = fy; z = fz; l = Math.hypot(x, y, z) || 1; } x /= l; y /= l; z /= l;
    let o = first[v]; while (o >= 0 && nor[o * 3] * x + nor[o * 3 + 1] * y + nor[o * 3 + 2] * z < 0.9995) o = next[o];
    if (o < 0) { o = src.length; src.push(v); nor.push(x, y, z); next.push(first[v]); first[v] = o; }
    out[t * 3 + k] = o;
  }
  const P = new Uint16Array(src.length * 6), D = new Int8Array(src.length * 4);
  src.forEach((v, i) => { for (let k = 0; k < 6; k++) P[i * 6 + k] = u16[v * 6 + k]; for (let k = 0; k < 3; k++) D[i * 4 + k] = Math.round(nor[i * 3 + k] * 127); });
  const g16 = new THREE.InterleavedBuffer(P, 6), g8 = new THREE.InterleavedBuffer(new Uint8Array(P.buffer), 12);
  geo.setAttribute('position', new THREE.InterleavedBufferAttribute(g16, 3, 0, false));
  geo.setAttribute('mat', new THREE.InterleavedBufferAttribute(g8, 1, 6, false));
  geo.setAttribute('uv', new THREE.InterleavedBufferAttribute(g16, 2, 4, true));
  geo.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(D, 4), 3, 0, true));
  geo.setIndex(new THREE.BufferAttribute(out, 1));
}

// One piece of the gym from the glb: twelve bytes a point (x y z, material, u v) and the triangles.
function pieces(THREE, { doc, bin, buf }, shiny) {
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
    if (shiny(node.name, m => { for (let i = 6; i < n * 12; i += 12) if (u8.array[i] === m) return true; return false; })) rounded(THREE, geo, s, u16.array, u8.array);
    geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(32767.5, 32767.5, 32767.5), 56755);
    out.push({ name: node.name, geo, t, s });
  }
  return out;
}

// A small thing's middle, and how far its corners are from there. (Its points are packed: they always
// run from 0 to 65535 each way, and its scale turns them into meters.)
function whole(THREE, p) {
  const mid = 32767.5, far = Math.hypot(...p.s) * mid;
  return far <= SMALL && !p.name.startsWith('wall/') ? new THREE.Vector4(mid, mid, mid, far) : new THREE.Vector4(0, 0, 0, 0);
}

export async function addGym(fig, { look = 'day', area = 'rack', walls = {}, things = new Map(), base = BASE } = {}) {
  const THREE = fig.THREE;
  const info = await (await fetch(base + 'pieces.json')).json();
  const mats = info.materials, root = new THREE.Group(), meshes = new Map(), textures = new Map();
  root.matrixAutoUpdate = false;
  const finColor = Array.from({ length: 6 }, () => new THREE.Vector3());
  const shared = {
    uEye: { value: new THREE.Vector3() }, uFwd: { value: new THREE.Vector3() }, uCut: { value: 0 }, uFar: { value: 0 }, uClear: { value: 0 },
    uFinColor: { value: finColor }, uLamp: { value: new THREE.Vector3(-0.3, 0.9, 0.3).normalize() }, uDim: { value: 1 },
  };
  shared.uMetal = { value: Array.from({ length: 80 }, (_, i) => new THREE.Vector2(...(METAL[mats[i]] || [0, 0]))) };
  shared.uPlate = { value: mats.indexOf('plate') };
  shared.uSpec = { value: SPEC.map(q => new THREE.Vector4(...q)) };
  shared.uMirror = { value: MIRROR };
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
      for (const p of pieces(THREE, g, (name, has) => metalPieces.has(name) || has(shared.uPlate.value))) {
        const m = new THREE.RawShaderMaterial({
          glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide,
          uniforms: { ...shared, tLight: { value: null }, uFin: { value: new Float32Array(80) }, uWhole: { value: whole(THREE, p) }, uKeep: { value: p.name.startsWith('wall/') ? 2 : p.name.startsWith('lift/') ? 1 : 0 } },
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
      if (CAST.has(name)) u[mats.indexOf('iron')] = FINISH.cast;
      // plates have no color in the baked light, only their letters' and their own metal's
      for (const [m, f] of [['plate', fin?.iron || 'cast'], ['raised', 'iron']]) { const i = mats.indexOf(m); if (i >= 0) u[i] = FINISH[f]; }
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
    shared.uClear.value = anchored ? 1 : 0; shared.uFar.value = CAMERA.back - CLEAR;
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
      root.parent.add(copy); carried.set(name, copy); was.material.uniforms.uKeep.value = 1; dress();
      return {
        place(p, yaw = 0) { copy.matrix.makeTranslation(p.x, p.y, p.z).multiply(turn.makeRotationY(yaw)).multiply(tmp.makeTranslation(-c.x, -c.y, -c.z)).multiply(own); fig.queue(); },
        drop() { copy.removeFromParent(); carried.delete(name); was.material.uniforms.uKeep.value = 0; dress(); },
      };
    },
    dispose() { fig.removeScenery?.(root); for (const m of meshes.values()) { m.geometry.dispose(); m.material.dispose(); } textures.forEach(p => p.then(t => t.dispose())); },
  };
}
