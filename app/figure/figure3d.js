// The muscle map figure in 3D, drawn live in clay.
//
//   const fig = await createFigure(canvas, { modelUrl, info, colors })
//   fig.setView({ yaw, pitch, zoom, panX, panY, lift })   (radians, 1 = whole figure)
//   fig.pick(x, y)          -> part id at a point in the canvas (css pixels), or ''
//   fig.select(partId)      lights a muscle up and dims the rest; '' clears it
//   fig.setColors(colors)   the clay and the lamps, from the look's colors
//   fig.partRect(partId)    -> where a part is on screen now (css pixels), or null
//   fig.render()            draws (the figure also redraws itself when anything changes)
//   fig.onFrame = ({ ppm, floorY, w, h, view }) => ...   told after every drawing, so the
//                              garage picture behind him can keep in step
//   fig.dispose()
//
// How it draws, in four steps:
//   1. the shadow: the figure as the bulb sees it, so his arm can shade his ribs
//   2. the clay: one warm bulb up and to the left, a weak fill, and a red rim
//      from behind on the right. The bulb belongs to the room, so it stays put
//      while he turns. His shadow falls on the floor under him.
//   3. the line: a thin dark maroon line round him and where one limb passes
//      in front of another
//   4. only when a finger lands: which muscle is under it, from a small hidden
//      picture where every muscle is a flat number

import * as THREE from './three.module.js';
import { makeSkeleton } from './skeleton.js';

// ---------- reading the model file ----------
// figure.bin is written by tools/art/clay/pack.py: small numbers, one kind after
// another, then zipped. It can also come as base64 text in one or more parts,
// for hosts that only serve text.
async function unzip(bytes) {
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Response(stream).arrayBuffer();
}
async function readModel(url) {
  let bytes;
  if (Array.isArray(url) || url.endsWith('.txt')) {
    const parts = await Promise.all([].concat(url).map(async u => {
      const res = await fetch(u);
      if (!res.ok) throw new Error('model ' + res.status);
      return (await res.text()).trim();
    }));
    const bin = atob(parts.join(''));
    bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  } else {
    const res = await fetch(url);
    if (!res.ok) throw new Error('model ' + res.status);
    bytes = new Uint8Array(await res.arrayBuffer());
  }
  // some servers unzip it on the way
  const buf = bytes[0] === 0x1f && bytes[1] === 0x8b ? await unzip(bytes) : bytes.buffer;
  const dv = new DataView(buf);
  if (dv.getUint32(0, true) !== 0x35504d43) throw new Error('not a figure model');
  const n = dv.getUint32(4, true), m = dv.getUint32(8, true);
  const lo = [12, 16, 20].map(o => dv.getFloat32(o, true)), step = dv.getFloat32(24, true);
  let off = 28;
  const plane = count => { const a = new Uint8Array(buf, off, count); off += count; return a; };
  // k numbers per point, each kind stored together: woven back point by point
  const weave = (k, Arr, pad = k) => {
    const out = new Arr(n * pad);
    for (let c = 0; c < k; c++) { const p = plane(n); for (let i = 0; i < n; i++) out[i * pad + c] = p[i]; }
    return out;
  };
  // places: steps from the point before
  const pos = new Float32Array(n * 3);
  for (let c = 0; c < 3; c++) {
    const a = plane(n), b = plane(n);
    let v = 0;
    for (let i = 0; i < n; i++) { v = (v + (a[i] | (b[i] << 8))) & 65535; pos[i * 3 + c] = lo[c] + v * step; }
  }
  // triangles: each corner is "this many points back from the newest one"
  const idx = new Uint32Array(m);
  const a = plane(m), b = plane(m), c_ = plane(m);
  let top = 0;
  for (let i = 0; i < m; i++) { const back = a[i] | (b[i] << 8) | (c_[i] << 16); idx[i] = top - back; if (!back) top++; }
  const geo = new THREE.BufferGeometry();
  const set = (name, arr, size, norm = false) => geo.setAttribute(name, new THREE.BufferAttribute(arr, size, norm));
  set('position', pos, 3);
  geo.setIndex(new THREE.BufferAttribute(idx, 1));
  set('normal', weave(3, Int8Array, 4), 4, true);
  set('a_flexn', weave(3, Int8Array, 4), 4, true);      // the same, with the muscle squeezed
  set('a_fiber', weave(3, Int8Array, 4), 4, true);
  set('a_kind', weave(4, Uint8Array), 4);                // which muscle, what it is made of, open sky, cut
  set('a_joints', weave(4, Uint8Array), 4);
  set('a_weights', weave(4, Uint8Array), 4, true);
  set('a_flex', weave(4, Int8Array), 4);
  set('a_vac', weave(3, Int8Array, 4), 4);
  set('a_side', weave(4, Uint8Array), 4);                // the muscle next door, how far off its border is; how far off the nearest vein is, and how big that is
  geo.computeBoundingBox();
  geo.computeBoundingSphere();
  return geo;
}

// ---------- moving every point into the pose ----------
const POSE = /* glsl */`
precision highp float;
precision highp sampler2D;
in vec3 position; in vec4 normal; in vec4 a_kind; in vec4 a_joints; in vec4 a_weights; in vec4 a_flex; in vec4 a_vac;
uniform sampler2D uBones;            // one bone's matrix per row, two texels across
uniform float uFlex[48];              // how hard each part is squeezing (by part number)
uniform float uFlexScale; uniform float uVac; uniform float uVacScale;
uniform float uHips; uniform vec2 uThighs;      // which bones the hips and the thighs are
// dual quaternion skinning: each bone is a turn (r) and a move (d)
void boneDQ(float i, out vec4 r, out vec4 d) {
  int k = int(i + 0.5);
  r = texelFetch(uBones, ivec2(0, k), 0);
  d = texelFetch(uBones, ivec2(1, k), 0);
}
vec3 carry(vec4 r, vec4 d, vec3 p) {
  return p + 2.0 * cross(r.xyz, cross(r.xyz, p) + r.w * p) + 2.0 * (r.w * d.xyz - d.w * r.xyz + cross(r.xyz, d.xyz));
}
// the posed point; turn is the turn its skin took, fl how hard it squeezes
vec3 posedAt(out vec4 turn, out float fl) {
  fl = uFlex[int(a_kind.x + 0.5)];
  vec3 p = position + a_flex.xyz * (uFlexScale * fl) + a_vac.xyz * (uVacScale * uVac);
  vec4 r0, d0, r1, d1, r2, d2, r3, d3;
  boneDQ(a_joints.x, r0, d0); boneDQ(a_joints.y, r1, d1); boneDQ(a_joints.z, r2, d2); boneDQ(a_joints.w, r3, d3);
  float s1 = dot(r0, r1) < 0.0 ? -1.0 : 1.0, s2 = dot(r0, r2) < 0.0 ? -1.0 : 1.0, s3 = dot(r0, r3) < 0.0 ? -1.0 : 1.0;
  vec4 r = r0 * a_weights.x + r1 * (a_weights.y * s1) + r2 * (a_weights.z * s2) + r3 * (a_weights.w * s3);
  vec4 d = d0 * a_weights.x + d1 * (a_weights.y * s1) + d2 * (a_weights.z * s2) + d3 * (a_weights.w * s3);
  // the chest and lats stretch straight between the ribs and the arm, like a sheet pulled
  // tight; swinging in an arc (as the rest of the body does) would puff them out like a wing
  float taut = a_flex.w / 127.0;
  vec3 straight = p;
  if (taut > 0.003) straight = carry(r0, d0, p) * a_weights.x + carry(r1, d1, p) * a_weights.y + carry(r2, d2, p) * a_weights.z + carry(r3, d3, p) * a_weights.w;
  float len = length(r);
  r /= len; d /= len;
  turn = r;
  return mix(carry(r, d, p), straight, taut);
}
// ---------- his trunks ----------
// How far inside the edge of the trunks this spot is just now, in meters; less than 0 is bare skin.
// Posing trunks barely stretch: they keep their cut and hold on to his hips, and the skin slides out
// from under them. So a spot is covered only if it is covered when he stands (that comes with the
// model) and its place now, seen from his hips, is still inside the same lines. The lines are the
// ones in tools/art/clay/trunks.py; change them in both places.
float over(float x, float a, float b, float p) { return pow(clamp((x - a) / b, 0.0, 1.3), p); }
float wrap;      // set by inTrunks: how much further round the sides of the pouch the cloth's color goes
float slim;      // set by inTrunks: how far inside the slimmer line of a bent hip (see the end of it)
float inTrunks(vec3 posed, vec3 faces) {
  slim = 1.0; wrap = 0.0;
  if (a_kind.y < 100.5 || a_kind.y > 101.5 && a_kind.y < 150.0) return -0.0125;
  float still = a_kind.w * 0.00025 - 0.012;
  vec4 r, d; boneDQ(uHips, r, d);
  vec3 q = posed - 2.0 * (r.w * d.xyz - d.w * r.xyz + cross(r.xyz, d.xyz));
  q += 2.0 * cross(-r.xyz, cross(-r.xyz, q) + r.w * q);
  float ax = sqrt(q.x * q.x + 0.000225) - 0.015, ay = sqrt(q.x * q.x + 0.000036), f = smoothstep(-0.085, 0.065, q.z);
  float waist = mix(0.958 + 0.019 * over(ax, 0.0, 0.15, 1.2), 0.931 + 0.046 * over(ax, 0.0, 0.15, 1.35), f);
  float legs = mix(0.783 + 0.155 * over(ay, 0.044, 0.106, 1.0), 0.781 + 0.160 * over(ay, 0.020, 0.130, 0.94), f);
  // how far this side's thigh has turned from where it is when he stands
  vec4 rt, no; boneDQ(position.x > 0.0 ? uThighs.x : uThighs.y, rt, no);
  float bend = 2.0 * acos(min(1.0, abs(dot(r, rt)))), open = smoothstep(0.35, 1.1, bend);
  // cloth gives a little, so it goes about half way with him; and the piece between his legs never lets go
  float now = mix(q.y - legs, still, 0.45), strip = mix(0.016, 0.034, f) + 0.022 * open - ay, k = clamp(0.5 + (now - strip) / 0.05, 0.0, 1.0);
  now = mix(strip, now, k) + 0.025 * k * (1.0 - k);
  // when a thigh folds up, the leg opening rides up out of the crease at the front of that hip
  still -= 0.060 * smoothstep(0.7, 1.7, bend) * smoothstep(0.028, 0.072, abs(position.x)) * smoothstep(-0.02, 0.04, position.z);
  // As his legs bend or open, the trunks stay a slim V: narrow between his legs, just wide enough for
  // the pouch, opening out only above the crease, and over his glutes behind. The skin that comes free
  // is his own; the cloth's surface sinks in behind it there, in skin color, and only fills the hollows.
  float behind = 1.0 - smoothstep(-0.050, 0.005, q.z), low = max(0.0, q.y - 0.800);
  slim = mix(0.036 + 0.24 * min(low, 0.050) + 1.15 * max(0.0, q.y - 0.872), 0.024 + 0.95 * low, behind) + 0.15 * (1.0 - open) - ay;
  // The sides of the pouch are cloth too, all the way round to his body: from the front they hardly
  // show, so the cut still looks slim, but from the side he must be just as covered.
  vec3 side = faces + 2.0 * cross(-r.xyz, cross(-r.xyz, faces) + r.w * faces);
  wrap = 0.045 * open * smoothstep(0.35, 0.75, abs(side.x)) * smoothstep(-0.010, 0.030, q.z) * (1.0 - smoothstep(0.045, 0.075, ay)) * (1.0 - smoothstep(0.880, 0.920, q.y));
  return min(still, min(now, waist - q.y + 0.004));
}
// ---------- where a bar presses into him ----------
// uBarAt: a point on the bar, and its radius (0: no bar). uBarWay: which way it runs, and how far out from
// the middle he is soft to it. uBarIn: which way is into him, and how much the muscle beside it swells.
// The skin under the bar goes down to the bar's own round underside, and what is pushed away rises on both
// sides of it. The same sums are in touch.js (for the checks): change them in both places.
uniform vec4 uBarAt; uniform vec4 uBarWay; uniform vec4 uBarIn;
float pushed(vec3 p) {      // how far out of him this spot moves, in meters (less than 0: in)
  float R = uBarAt.w; vec3 q = p - uBarAt.xyz;
  float along = abs(dot(q, uBarWay.xyz)), h = -dot(q, uBarIn.xyz), u = abs(dot(q, cross(uBarWay.xyz, uBarIn.xyz)));
  float here = (1.0 - smoothstep(uBarWay.w - 0.05, uBarWay.w, along)) * smoothstep(-0.065, -0.040, h) * (1.0 - smoothstep(0.06, 0.09, u));
  if (here <= 0.0) return 0.0;
  float near = smoothstep(-R - 0.028, -R + 0.002, h), rim = (u - 2.4 * R) / (1.2 * R), wide = u / 0.040;
  float up = uBarIn.w * near * (exp(-rim * rim) + 0.8 * exp(-wide * wide));
  float under = (u < 0.6 * R ? -sqrt(R * R - u * u) : -0.8 * R + 0.75 * (u - 0.6 * R)) - 0.0004, now = h + up;
  float k = clamp(0.5 + 0.5 * (under - now) / 0.007, 0.0, 1.0);
  return (mix(under, now, k) - 0.007 * k * (1.0 - k) - h) * here;
}
// Where a point is in the end, with his trunks on: inside, how far in from their edge; cloth, 1 for the cloth.
vec3 bare;      // set by dressedAt: the same spot before a bar pressed it
vec3 dressedAt(out vec4 turn, out float fl, out float inside, out float cloth) {
  vec3 p = posedAt(turn, fl), n = normal.xyz + 2.0 * cross(turn.xyz, cross(turn.xyz, normal.xyz) + turn.w * normal.xyz);
  inside = inTrunks(p, n); cloth = a_kind.y > 150.0 ? 1.0 : 0.0;
  if (cloth > 0.5) p -= n * (0.009 * smoothstep(0.0, 0.014, -slim) + 0.50 * clamp(-slim, 0.0, 0.055));
  else inside = min(inside, slim);
  // the muscle in the fold of his hip (tools/art/clay/hips.py) swells forward as he folds, and fills it
  if (a_kind.y > 101.5 && a_kind.y < 150.0) {
    vec4 rp, rt, no; boneDQ(uHips, rp, no); boneDQ(position.x > 0.0 ? uThighs.x : uThighs.y, rt, no);
    // (only when it folds forward, not when the leg opens out to the side)
    vec3 leg = vec3(0.0, -1.0, 0.0), hip = vec3(1.0, 0.0, 0.0);
    leg += 2.0 * cross(rt.xyz, cross(rt.xyz, leg) + rt.w * leg); hip += 2.0 * cross(rp.xyz, cross(rp.xyz, hip) + rp.w * hip);
    p += n * 0.032 * (1.0 - smoothstep(0.35, 0.65, abs(dot(leg, hip)))) * smoothstep(0.6, 1.6, 2.0 * acos(min(1.0, abs(dot(rp, rt))))) * smoothstep(0.1, 0.8, normal.z) * (1.0 - smoothstep(-0.1, 0.5, normal.y));
  }
  bare = p;
  if (uBarAt.w > 0.0) p -= uBarIn.xyz * pushed(p);
  return p;
}`;
// Which points are drawn: the cloth up to its edge, and the skin a little way in under it.
const WORN = 'if (vCloth > 0.5 ? vIn < 0.0 : vIn > 0.034) discard;';

const SHADOW_VERT = POSE + /* glsl */`
uniform mat4 uSun; out float vIn; flat out float vCloth;
void main() { vec4 t; float f, c; vec3 p = dressedAt(t, f, vIn, c); vCloth = c; gl_Position = uSun * vec4(p, 1.0); }`;
const SHADOW_FRAG = `precision highp float; in float vIn; flat in float vCloth; out vec4 o; void main() { ${WORN} o = vec4(1.0); }`;

const PICK_VERT = POSE + /* glsl */`
uniform mat4 modelViewMatrix; uniform mat4 projectionMatrix;
flat out vec2 vKind; out float vIn; flat out float vCloth;
void main() { vec4 t; float f, c; vec3 p = dressedAt(t, f, vIn, c); vKind = a_kind.xy; vCloth = c; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }`;
const PICK_FRAG = /* glsl */`
precision highp float; flat in vec2 vKind; in float vIn; flat in float vCloth; out vec4 o;
void main() { ${WORN} o = vec4(floor(vKind + 0.5) / 255.0, 0.0, 1.0); }`;

// for the checks: what shows round his hips that should not. Skin poking out through the cloth
// well inside its edge, and the inside of him, seen through a hole.
const FIT_VERT = POSE + /* glsl */`
uniform mat4 modelViewMatrix; uniform mat4 projectionMatrix;
out vec3 vWhere; out float vIn; flat out float vCloth;
void main() {
  vec4 t; float f, c; vec3 p = dressedAt(t, f, vIn, c);
  vCloth = c; vWhere = position;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
}`;
const FIT_FRAG = /* glsl */`
precision highp float; in vec3 vWhere; in float vIn; flat in float vCloth; out vec4 o;
void main() {
  ${WORN}
  bool hips = vWhere.y > 0.74 && vWhere.y < 1.02 && abs(vWhere.x) < 0.22;
  o = vec4(vCloth < 0.5 && vIn > 0.006 ? 1.0 : 0.0, !gl_FrontFacing && hips && vCloth < 0.5 ? 1.0 : 0.0, vCloth, 1.0);
}`;

// ---------- the clay ----------
// the bulb's shadow, softened a little, read by the clay and by the floor
const SUN = /* glsl */`
precision highp sampler2D;
uniform sampler2D tSun; uniform mat4 uSun; uniform float uSunTexel;
float blocked(vec2 uv, float z) { return step(z, texture(tSun, uv).r); }
float sunlight(vec3 p, float bias, float spread) {
  vec3 s = (uSun * vec4(p, 1.0)).xyz * 0.5 + 0.5;
  if (s.x < 0.0 || s.x > 1.0 || s.y < 0.0 || s.y > 1.0) return 1.0;
  float z = s.z - bias, sum = 0.0;
  float a = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) * 6.2831853;
  vec2 e = vec2(cos(a), sin(a));
  for (int i = 0; i < 12; i++) {
    float r = sqrt((float(i) + 0.5) / 12.0) * spread * uSunTexel;
    e = mat2(-0.7373688, 0.6754902, -0.6754902, -0.7373688) * e;   // the golden angle
    sum += blocked(s.xy + e * r, z);
  }
  return sum / 12.0;
}`;

// Which way his skin faces at p (from dressedAt); shut: how little light gets in, where he and a bar meet.
const FACES = /* glsl */`
in vec4 a_flexn;
vec3 facesAt(vec4 r, float fl, vec3 p, out float shut) {
  vec3 n = normalize(mix(normal.xyz, a_flexn.xyz, clamp(fl, 0.0, 1.0)));
  n += 2.0 * cross(r.xyz, cross(r.xyz, n) + r.w * n);
  shut = 0.0;
  if (uBarAt.w > 0.0) {
    float d0 = pushed(bare), e = 0.0012;
    vec3 g = vec3(pushed(bare + vec3(e, 0.0, 0.0)), pushed(bare + vec3(0.0, e, 0.0)), pushed(bare + vec3(0.0, 0.0, e))) - d0;
    g /= e; n = normalize(n + g * dot(uBarIn.xyz, n) / max(0.3, 1.0 - dot(g, uBarIn.xyz)));
    vec3 q = p - uBarAt.xyz; float to = length(q - uBarWay.xyz * dot(q, uBarWay.xyz)) - uBarAt.w;
    if (abs(dot(q, uBarWay.xyz)) < uBarWay.w) shut = exp(-max(to, 0.0) / 0.009);
  }
  return n;
}`;

// For the videos: every point of his skin just as it is drawn, written into a picture, one point a dot
// (uWhat 0: where it is and how far in from the edge of the trunks; 1: which way it faces and the slim line).
const TELL_VERT = POSE + FACES + /* glsl */`
uniform float uWhat; uniform vec2 uGrid; flat out vec4 vOut;
void main() {
  vec4 r; float fl, inside, cloth, shut; vec3 p = dressedAt(r, fl, inside, cloth), n = facesAt(r, fl, p, shut);
  vOut = uWhat < 0.5 ? vec4(p, inside) : vec4(n, slim + wrap);
  float i = float(gl_VertexID); gl_PointSize = 1.0;
  gl_Position = vec4((mod(i, uGrid.x) + 0.5) / uGrid.x * 2.0 - 1.0, (floor(i / uGrid.x) + 0.5) / uGrid.y * 2.0 - 1.0, 0.0, 1.0);
}`;
const TELL_FRAG = 'precision highp float; flat in vec4 vOut; out vec4 o; void main() { o = vOut; }';

const CLAY_VERT = POSE + FACES + /* glsl */`
in vec4 a_fiber; in vec4 a_side;
uniform mat4 modelViewMatrix; uniform mat4 projectionMatrix;
uniform sampler2D tHeat; uniform float uSel;
out vec3 vN; out vec3 vP; out vec3 vRest; out vec3 vFib; out vec4 vHeat; out vec4 vTell; out float vNear;
out float vMat; out vec2 vVein; out float vIn; out float vSlim; flat out float vCloth;
void main() {
  vec4 r; float fl, cloth;
  vec3 p = dressedAt(r, fl, vIn, cloth);
  vSlim = slim + wrap; vCloth = cloth;
  float shut; vN = facesAt(r, fl, p, shut);
  vFib = a_fiber.xyz;
  vP = p; vRest = position;
  // how much this spot belongs to its muscle rather than the one next door: the border
  // between them then runs smoothly across the triangles instead of along their edges
  float own = 0.5 + a_side.y / 504.0;
  vec4 h0 = texelFetch(tHeat, ivec2(int(a_kind.x + 0.5), 0), 0), h1 = texelFetch(tHeat, ivec2(int(a_side.x + 0.5), 0), 0);
  vHeat = mix(vec4(h1.rgb * h1.a, h1.a), vec4(h0.rgb * h0.a, h0.a), a_kind.y > 150.0 ? 1.0 : own);
  vTell = vec4(uSel < 0.5 ? 0.0 : abs(a_kind.x - uSel) < 0.5 ? own : abs(a_side.x - uSel) < 0.5 ? 1.0 - own : 0.0, a_kind.z / 255.0 * (1.0 - 0.50 * shut), a_kind.y > 100.5 ? 0.0 : a_kind.w / 255.0, fl);
  vMat = vCloth > 0.5 ? a_kind.y / 100.0 : a_kind.y > 100.5 ? 0.0 : a_kind.y / 100.0;
  vVein = vec2((a_side.z - 128.0) * 0.0645, a_side.w / 252.0 * mix(0.42, 1.0, clamp(fl, 0.0, 1.0)));   // millimeters to one side of it; they rise when the muscle works
  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  vNear = mv.z;
  gl_Position = projectionMatrix * mv;
}`;

const CLAY_FRAG = /* glsl */`
precision highp float;
in vec3 vN; in vec3 vP; in vec3 vRest; in vec3 vFib; in vec4 vHeat; in vec4 vTell; in float vNear;
in float vMat; in vec2 vVein; in float vIn; in float vSlim; flat in float vCloth;
uniform vec3 uEye; uniform vec3 uKeyDir; uniform vec3 uFillDir; uniform vec3 uRimDir;
uniform vec3 uClay; uniform vec3 uDeep; uniform vec3 uHair; uniform vec3 uTrunks; uniform vec3 uRed;
uniform vec3 uKey; uniform vec3 uFill; uniform vec3 uRim; uniform vec3 uSky; uniform vec3 uGround;
uniform float uSel; uniform float uDim; uniform float uCut; uniform float uGrain; uniform float uSheen; uniform float uFar; uniform float uMid; uniform float uWeek; uniform float uPx; uniform float uVein;
layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outTell;   // how far away, picked, covered
${SUN}
float h3(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n3(vec3 x) {
  vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float ggx(float nh, float a) { float a2 = a * a, d = nh * nh * (a2 - 1.0) + 1.0; return a2 / (3.14159 * d * d); }
void main() {
  ${WORN}
  // how far inside the edge, and which side of it: cloth outside the slim line is skin too
  float rim = vCloth > 0.5 ? vSlim : min(vIn, vSlim), px = max(fwidth(rim), 1e-5);
  bool skin = vCloth < 0.5 || vSlim < 0.6 * px;
  // the skin just inside the edge wears the cloth's color too, so the edge is a clean line at any size
  float worn = skin ? smoothstep(-0.6, 0.6, rim / px) : 1.0;
  float hair = vCloth < 0.5 ? smoothstep(0.35, 0.65, vMat) : 0.0;      // vMat: 0 clay, up to 1 hair, 2 the trunks
  float fl = clamp(vTell.w, 0.0, 1.0), cut = vTell.z * uCut, sky = vTell.y;
  vec3 N = normalize(vN), V = normalize(uEye - vP);
  // where a fold has turned the surface but not its shading (deep in a bent hip), go by the surface itself
  float away = smoothstep(0.12, 0.40, -dot(N, V));
  if (away > 0.0) { vec3 G = normalize(cross(dFdx(vP), dFdy(vP))); N = normalize(mix(N, dot(G, V) < 0.0 ? -G : G, away)); }
  if (dot(N, V) < 0.0) N = normalize(N - V * dot(N, V) * 1.02);
  // the hand of the sculptor: a fine, barely there tooth, and the muscle's strands when it is squeezed
  // bare clay at rest; the strands only rise in a muscle that is really working. Each one is a fine
  // speckle smeared along the way the fibers run just there, so it follows every curve.
  float g = 0.0, work = skin ? mix(0.10, 1.0, smoothstep(0.30, 1.0, fl)) * smoothstep(0.02, 0.2, length(vFib)) * (1.0 - hair) : 0.0;
  if (work > 0.01) {
    vec3 F = normalize(vFib) * 0.0050;
    float near = clamp(1.4 - uPx * 420.0, 0.0, 1.0);            // gone before it gets finer than the screen
    for (int i = -4; i <= 4; i++) g += n3((vRest + F * float(i)) * 220.0) - 0.5;
    g *= 1.1 / 9.0 * work * near * uGrain;
  }
  vec3 dx = dFdx(vP), dy = dFdy(vP), R1 = cross(dy, N), R2 = cross(N, dx);
  float det = dot(dx, R1);
  vec3 grad = sign(det) * (dFdx(g) * R1 + dFdy(g) * R2);
  // a vein is a soft cord lying under the skin
  float cord = skin ? exp(-vVein.x * vVein.x / 1.9) * vVein.y * uVein : 0.0;
  vec3 rise = sign(det) * (dFdx(cord) * R1 + dFdy(cord) * R2);
  N = normalize(abs(det) * N - grad * 0.0015 - rise * 0.00095 + 1e-12);

  vec3 base = skin ? mix(uClay, vec3(dot(uClay, vec3(0.3, 0.5, 0.2))) * vec3(1.06, 1.0, 0.94), uWeek * 0.8) : uTrunks;   // This week: bare clay, so the colors tell
  if (skin) {
    base = mix(base, uDeep, clamp(cut * 0.62, 0.0, 0.9));
    base *= mix(vec3(1.0), vec3(0.93, 0.95, 0.97), cord);
    base = mix(base, uHair, hair);
    base *= 1.0 + g * 0.28;
    base *= 1.0 + 0.05 * (n3(vRest * 21.0) - 0.5);                // hand-mixed, never one flat color
  }
  if (skin) base *= 1.0 - 0.30 * smoothstep(-0.0035, 0.0, rim);    // the hem's own small shadow on him
  else {                                                          // a sewn hem: a fine line a finger's nail in from the edge
    float near = clamp(1.4 - uPx * 700.0, 0.0, 1.0), hem = min(vIn, vSlim);
    base *= 1.0 - near * (0.30 * exp(-pow((hem - 0.0075) / 0.0007, 2.0)) - 0.10 * smoothstep(0.0072, 0.004, hem));
  }
  float soft = clamp(fwidth(vTell.x) * 0.9, 0.004, 0.2);
  float picked = smoothstep(0.5 - soft, 0.5 + soft, vTell.x) * (skin ? 1.0 : 0.55);
  if (skin && vHeat.a > 0.01) base = mix(base, vHeat.rgb / vHeat.a * (1.0 - 0.45 * cut), smoothstep(0.46, 0.54, vHeat.a) * 0.92);
  if (skin) { base = mix(base, uTrunks, worn); picked *= 1.0 - 0.45 * worn; }
  base = mix(base, uRed * (1.0 - 0.5 * cut), picked);

  float nl = dot(N, uKeyDir), nv = max(dot(N, V), 0.02);
  float sun = sunlight(vP + N * 0.004, 0.0016, 2.6);
  // light soaks a little way into clay: red carries furthest past the edge of the shadow
  vec3 wrap = vec3(0.30, 0.15, 0.10);
  vec3 key = clamp((nl + wrap) / (1.0 + wrap), 0.0, 1.0);
  key *= key * 0.35 + 0.65;
  key *= mix(vec3(0.13, 0.035, 0.02) * smoothstep(-0.2, 0.6, nl), vec3(1.0), sun);
  vec3 shut = pow(vec3(clamp(sky * 1.5, 0.0, 1.0)), vec3(0.75, 1.0, 1.1));   // closed-in places go warm, not grey
  float cave = 1.0 - 0.75 * cut;
  vec3 light = uKey * key * (0.45 + 0.55 * clamp(sky * 1.9, 0.0, 1.0)) * (1.0 - 0.45 * cut)
             + mix(uGround, uSky, N.y * 0.5 + 0.5) * shut * cave
             + uFill * max(dot(N, uFillDir) * 0.75 + 0.25, 0.0) * shut * cave;
  vec3 col = base * light;
  float rough = skin ? mix(0.48 - 0.06 * fl, 0.44, hair) : 0.55;
  vec3 H = normalize(uKeyDir + V);
  float fres = 0.04 + 0.96 * pow(1.0 - max(dot(V, H), 0.0), 5.0);
  col += uKey * (ggx(max(dot(N, H), 0.0), rough * rough * 1.6) * fres * max(nl, 0.0) * sun * uSheen * (1.0 - cut));
  if (worn > 0.5) {      // the cloth has a gloss to it: a sharp glint where the bulb catches it, and a soft sheen all round
    col += uKey * worn * (ggx(max(dot(N, H), 0.0), 0.16) * 0.016 + pow(max(dot(N, H), 0.0), 9.0) * 0.045) * max(nl, 0.0) * sun * uSheen;
    vec3 Hf = normalize(uFillDir + V);
    col += uFill * worn * pow(max(dot(N, Hf), 0.0), 14.0) * 0.10 * sky;
  }
  float edge = pow(1.0 - nv, 2.6);
  col += uRim * edge * smoothstep(-0.15, 0.75, dot(N, uRimDir)) * (0.25 + 0.75 * sky) * (skin ? vec3(1.0) : 0.32 * uTrunks / max(uTrunks.r, max(uTrunks.g, uTrunks.b)));
  // the rest steps back while one muscle is lit up, and the picked one has an edge that glows
  if (uSel > 0.5) {
    col *= mix(uDim, 1.0, picked);
    float ring = exp(-pow((vTell.x - 0.5) / 0.10, 2.0));
    col += uRed * picked * (0.05 + 0.5 * edge) + vec3(1.0, 0.42, 0.22) * ring * 0.34;
  }
  // a soft shoulder, so the bulb never burns out, then the screen's own curve
  col = col * (1.0 + col * 0.16) / (1.0 + col * 0.72);
  outColor = vec4(pow(clamp(col, 0.0, 1.0), vec3(1.0 / 2.2)), 1.0);
  outTell = vec4(clamp((vNear - uMid) * 0.4 + 0.5, 0.0, 1.0), picked, 0.0, 1.0);
}`;

// his shadow on the garage floor, and nothing else of the floor
const FLOOR_VERT = /* glsl */`
precision highp float;
in vec3 position; out vec3 vP;
uniform mat4 modelViewMatrix; uniform mat4 projectionMatrix;
void main() { vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const FLOOR_FRAG = /* glsl */`
precision highp float;
in vec3 vP; uniform vec4 uShade; uniform vec3 uHeel[4]; uniform vec3 uToe[4]; uniform vec2 uFade;
layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outTell;
${SUN}
void main() {
  float far = length(vP.xz - uFade);
  float dark = (1.0 - sunlight(vP, 0.002, 5.0 + far * 7.0)) * 0.62 * smoothstep(1.35, 0.25, far);
  // where a sole meets the floor there is a tight dark line all round it
  float touch = 0.0;
  for (int i = 0; i < 4; i++) {
    // how far this spot is from the sole, measured along the whole foot
    vec2 run = uToe[i].xy - uHeel[i].xy, d = vP.xz - uHeel[i].xy;
    float t = clamp(dot(d, run) / max(dot(run, run), 1e-6), 0.0, 1.0);
    float out_ = max(0.0, length(d - run * t) - 0.024), down = mix(uHeel[i].z, uToe[i].z, t);
    touch = max(touch, (0.66 * exp(-out_ * out_ / 0.00050) + 0.30 * exp(-out_ * out_ / 0.0060)) * down);
  }
  float a = clamp(max(dark, min(touch, 0.9)), 0.0, 0.9) * uShade.a;
  outColor = vec4(uShade.rgb * a, a);
  outTell = vec4(0.0);
}`;

// ---------- the line, and the finished picture ----------
const LINE_VERT = /* glsl */`
in vec3 position; out vec2 vUv;
void main() { vUv = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const LINE_FRAG = /* glsl */`
precision highp float;
in vec2 vUv; out vec4 outColor;
uniform sampler2D tColor; uniform sampler2D tTell; uniform vec2 uRes; uniform float uWide; uniform vec4 uLine;
void main() {
  vec4 c = texture(tColor, vUv);
  vec4 t = texture(tTell, vUv);
  vec2 o = uWide / uRes;
  float solid = t.a, out_ = 0.0, fold = 0.0;
  for (int i = 0; i < 8; i++) {
    float a = float(i) * 0.785398;
    vec4 s = texture(tTell, vUv + vec2(cos(a), sin(a)) * o);
    out_ = max(out_, s.a * (1.0 - solid));                          // just outside him
    if (s.a > 0.98 && solid > 0.98) fold = max(fold, s.x - t.x);     // something nearer, right beside this
  }
  fold = smoothstep(0.018, 0.045, fold);
  float line = max(out_, fold * 0.75) * uLine.a;
  // the line sits under the clay's soft edge and over the far surface
  vec4 col = c;
  float under = out_ * uLine.a * (1.0 - c.a * step(0.5, solid));
  col = mix(c, vec4(uLine.rgb, 1.0), max(under * (1.0 - solid), fold * 0.7 * uLine.a));
  outColor = col;
}`;

// Where the garage's camera stood: meters back from him, and up from the floor.
export const CAMERA = { back: 6.6, high: 0.95 };

export async function createFigure(canvas, { modelUrl, info, colors = {} } = {}) {
  const geo = await readModel(modelUrl);
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, premultipliedAlpha: true, antialias: false, preserveDrawingBuffer: true });
  renderer.debug.checkShaderErrors = false;                 // asking makes everything wait for the answer
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;   // the clay pass already speaks the screen's own curve
  renderer.autoClear = false;
  const dpr = Math.min(window.devicePixelRatio || 1, 2.25);
  renderer.setPixelRatio(dpr);

  const box = geo.boundingBox;
  const height = box.max.y - box.min.y;
  // ----- the skeleton: bone matrices go to the shader as a small float picture -----
  const rig = makeSkeleton(info.bones);
  const boneAt = name => Math.max(0, info.bones.findIndex(b => b.name === name));
  const boneTex = new THREE.DataTexture(rig.mats, 2, rig.n, THREE.RGBAFormat, THREE.FloatType);
  boneTex.needsUpdate = true;
  const flex = new Float32Array(48);
  // the framing follows the pose: the standing box, stretched as far as the bones moved
  const frame = new THREE.Box3().copy(box), boneBox = new THREE.Box3();
  const middle = new THREE.Vector3();                       // the middle of him, however he is posed
  function reframe() {
    rig.box(boneBox);
    frame.min.copy(box.min).add(boneBox.min).sub(rig.restBox.min);
    frame.max.copy(box.max).add(boneBox.max).sub(rig.restBox.max);
    frame.min.y = Math.min(frame.min.y, 0);
    frame.getCenter(middle);
  }
  reframe();
  let size = { w: 1, h: 1 };
  const view = { yaw: 0, pitch: 0, zoom: 1, panX: 0, panY: 0, lift: 0, top: 0, bottom: 0, side: 0, foot: 0 };
  // The same camera that took the picture of the garage (tools/art/clay/scene.py): this far
  // back and this high. It looks at the line he turns on, straight up from between his feet,
  // so the floor he stands on and the floor in the picture are one floor.
  const camera = new THREE.PerspectiveCamera(20, 1, 0.5, 40), DIST = CAMERA.back;
  const center = new THREE.Vector3(0, CAMERA.high, 0);
  // As he turns, the widest he can be is measured once for the pose, so he never grows or shrinks.
  const fitW = () => 2 * Math.max(-frame.min.x, frame.max.x, -frame.min.z, frame.max.z);
  // Half the picture's height at zoom 1, in meters: the whole figure fits, arms and all,
  // between the words at the top and the bottom (view.top and view.bottom, in pixels),
  // and left of anything down the right side (view.side).
  const room = () => Math.max(80, size.h - view.top - view.bottom);
  const half = () => Math.max((frame.max.y - frame.min.y) * 0.515, (fitW() * 0.52) * room() / Math.max(80, size.w - view.side)) * size.h / room();

  // ----- what every pass needs to pose him -----
  const pose = {
    uBones: { value: boneTex }, uFlex: { value: flex }, uFlexScale: { value: info.flexScale || 0 },
    uVac: { value: 0 }, uVacScale: { value: info.vacScale || 0 }, uHips: { value: boneAt('pelvis') }, uThighs: { value: new THREE.Vector2(boneAt('thigh.l'), boneAt('thigh.r')) },
    uBarAt: { value: new THREE.Vector4() }, uBarWay: { value: new THREE.Vector4() }, uBarIn: { value: new THREE.Vector4() },
  };
  // a bar that presses into him, as lifts.js gives it ({ c, a, r, into, soft, swell }); null or no `into`: none
  function press(b) {
    if (!b?.into) { pose.uBarAt.value.w = 0; return; }
    pose.uBarAt.value.set(b.c.x, b.c.y, b.c.z, b.r); pose.uBarWay.value.set(b.a.x, b.a.y, b.a.z, b.soft); pose.uBarIn.value.set(b.into.x, b.into.y, b.into.z, b.swell);
  }
  const SUN_SIZE = 1024;
  const sunMap = new THREE.DepthTexture(SUN_SIZE, SUN_SIZE, THREE.UnsignedIntType);
  sunMap.minFilter = sunMap.magFilter = THREE.NearestFilter;
  const sunTarget = new THREE.WebGLRenderTarget(SUN_SIZE, SUN_SIZE, { depthTexture: sunMap, depthBuffer: true });
  const sunCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 8);
  const sun = { tSun: { value: sunMap }, uSun: { value: new THREE.Matrix4() }, uSunTexel: { value: 1 / SUN_SIZE } };
  const raw = o => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, ...o });

  const heatPx = new Uint8Array(256 * 4);
  const heatTex = new THREE.DataTexture(heatPx, 256, 1, THREE.RGBAFormat, THREE.UnsignedByteType);
  heatTex.needsUpdate = true;
  const v3 = (...a) => ({ value: new THREE.Vector3(...a) });
  const clay = raw({
    vertexShader: CLAY_VERT, fragmentShader: CLAY_FRAG, side: THREE.DoubleSide,
    uniforms: {
      ...pose, ...sun,
      tHeat: { value: heatTex }, uSel: { value: 0 }, uWeek: { value: 0 },
      uEye: v3(), uKeyDir: v3(), uFillDir: v3(), uRimDir: v3(),
      uClay: v3(), uDeep: v3(), uHair: v3(), uTrunks: v3(), uRed: v3(),
      uKey: v3(), uFill: v3(), uRim: v3(), uSky: v3(), uGround: v3(),
      uDim: { value: 0.5 }, uCut: { value: 1 }, uGrain: { value: 1 }, uVein: { value: 1 }, uSheen: { value: 1 }, uFar: { value: 40 }, uMid: { value: -6 }, uPx: { value: 0.001 },
    },
  });
  const shadowMat = raw({ vertexShader: SHADOW_VERT, fragmentShader: SHADOW_FRAG, side: THREE.DoubleSide, uniforms: { ...pose, uSun: sun.uSun }, colorWrite: false });
  const pickMat = raw({ vertexShader: PICK_VERT, fragmentShader: PICK_FRAG, side: THREE.DoubleSide, uniforms: pose });
  const man = new THREE.Mesh(geo, clay);
  man.frustumCulled = false;
  const floorGeo = new THREE.PlaneGeometry(3.4, 3.4).rotateX(-Math.PI / 2).translate(0, 0.0055, 0);
  const floor = new THREE.Mesh(floorGeo, raw({
    vertexShader: FLOOR_VERT, fragmentShader: FLOOR_FRAG, transparent: true, depthWrite: false,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    uniforms: { ...sun, uShade: { value: new THREE.Vector4(0, 0, 0, 1) }, uHeel: { value: [0, 1, 2, 3].map(() => new THREE.Vector3()) }, uToe: { value: [0, 1, 2, 3].map(() => new THREE.Vector3()) }, uFade: { value: new THREE.Vector2() } },
  }));
  floor.frustumCulled = false;
  floor.renderOrder = -1;
  const scene = new THREE.Scene(), alone = new THREE.Scene();
  scene.add(floor, man);
  const ghost = new THREE.Mesh(geo, shadowMat);     // the same man, for the shadow and for taps
  ghost.frustumCulled = false;
  alone.add(ghost);

  let target = null, tapTarget = null, tapFresh = false;
  function makeTargets(w, h) {
    if (target) { target.dispose(); tapTarget.dispose(); }
    target = new THREE.WebGLRenderTarget(Math.round(w * dpr), Math.round(h * dpr), { count: 2, samples: 4, type: THREE.UnsignedByteType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true });
    tapTarget = new THREE.WebGLRenderTarget(w, h, { type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true });
  }
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), raw({
    vertexShader: LINE_VERT, fragmentShader: LINE_FRAG, depthTest: false, depthWrite: false, blending: THREE.NoBlending,
    uniforms: { tColor: { value: null }, tTell: { value: null }, uRes: { value: new THREE.Vector2() }, uWide: { value: 1 }, uLine: { value: new THREE.Vector4() } },
  }));
  quad.frustumCulled = false;
  const post = new THREE.Scene();
  post.add(quad);
  const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

  // Anything else drawn in the same picture as him (the gym, app/figure/gym3d.js), and what
  // it needs told before each drawing: where the camera is.
  let scenery = null, sceneryUpdate = null;
  let selected = 0;
  let queued = false;
  let sunStale = true, sunYaw = null;

  // ----- colors: written in the screen's numbers, worked out in light's -----
  function parseRgba(s, fallback) {
    if (!s) return fallback;
    s = String(s).trim();
    if (s === 'transparent') return [0, 0, 0, 0];
    const m = s.match(/rgba?\(([^)]+)\)/);
    if (m) {
      const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number);
      return [p[0] / 255, p[1] / 255, p[2] / 255, p.length > 3 ? p[3] : 1];
    }
    const hex = s.replace('#', '');
    const full = hex.length === 3 ? [...hex].map(c => c + c).join('') : hex;
    const v = parseInt(full, 16);
    return Number.isNaN(v) ? fallback : [(v >> 16 & 255) / 255, (v >> 8 & 255) / 255, (v & 255) / 255, 1];
  }
  const lin = c => Math.pow(c, 2.2);
  const u = clay.uniforms;
  function setColors(c) {
    const set = (vec, val, fb, k = 1) => { const p = parseRgba(val, fb); vec.set(lin(p[0]) * k, lin(p[1]) * k, lin(p[2]) * k); };
    set(u.uClay.value, c.clay, [0.80, 0.55, 0.40, 1]);
    set(u.uDeep.value, c.deep, [0.42, 0.16, 0.12, 1]);
    set(u.uHair.value, c.hair, [0.30, 0.17, 0.11, 1]);
    set(u.uTrunks.value, c.trunks, [0.48, 0.13, 0.20, 1]);
    set(u.uRed.value, c.red, [0.79, 0.19, 0.17, 1]);
    set(u.uKey.value, c.key, [1, 0.87, 0.72, 1], Number(c.keyPower) || 3.9);
    set(u.uFill.value, c.fill, [0.75, 0.6, 0.55, 1], Number(c.fillPower) || 0.3);
    set(u.uRim.value, c.rim, [0.9, 0.3, 0.2, 1], Number(c.rimPower) || 1.6);
    set(u.uSky.value, c.sky, [0.75, 0.6, 0.48, 1], Number(c.skyPower) || 0.5);
    set(u.uGround.value, c.ground, [0.55, 0.36, 0.26, 1], Number(c.skyPower) || 0.5);
    quad.material.uniforms.uLine.value.set(...parseRgba(c.line, [0.23, 0.06, 0.06, 0.85]));
    floor.material.uniforms.uShade.value.set(...parseRgba(c.floor, [0.03, 0.015, 0.01, 1]));
    if (c.tune) for (const [k, v] of Object.entries(c.tune)) if (u[k]) u[k].value = Array.isArray(v) ? new THREE.Vector3(...v) : v;
    queue();
  }

  const Y = new THREE.Vector3(0, 1, 0);
  // the lamps hang in the room: they keep their side of the picture while he turns
  const KEY = new THREE.Vector3(-0.62, 0.66, 0.42).normalize(), FILL = new THREE.Vector3(0.82, 0.05, 0.50).normalize(), RIM = new THREE.Vector3(0.80, 0.28, -0.62).normalize();
  function placeLights() {
    u.uKeyDir.value.copy(KEY).applyAxisAngle(Y, view.yaw);
    u.uFillDir.value.copy(FILL).applyAxisAngle(Y, view.yaw);
    u.uRimDir.value.copy(RIM).applyAxisAngle(Y, view.yaw);
    if (!sunStale && sunYaw === view.yaw) return false;
    const r = Math.max(1.02, frame.min.distanceTo(frame.max) * 0.5);
    sunCam.left = -r; sunCam.right = r; sunCam.top = r; sunCam.bottom = -r; sunCam.near = 0.1; sunCam.far = 8;
    sunCam.position.copy(middle).addScaledVector(u.uKeyDir.value, 4);
    sunCam.lookAt(middle);
    sunCam.updateProjectionMatrix(); sunCam.updateMatrixWorld();
    sun.uSun.value.multiplyMatrices(sunCam.projectionMatrix, sunCam.matrixWorldInverse);
    sunStale = false; sunYaw = view.yaw;
    return true;
  }

  function placeCamera() {
    // a low or wide pose leaves room over: most of it goes above his head, so his feet stay down by the bottom
    const over = room() - (frame.max.y - frame.min.y) * 1.03 * size.h / (2 * half());
    const ppm = size.h / (2 * half()), sp = Math.sin(view.pitch), cp = Math.cos(view.pitch);
    view.foot = (view.top - view.bottom) / 2 + Math.max(0, over) * 0.36 + (middle.y - CAMERA.high) * ppm;
    // looking down on him, the spot he stands on keeps its place on the screen (less so once you have zoomed in)
    const low = CAMERA.high + view.panY, hold = Math.min(1, Math.max(0, 2.2 - 1.2 * view.zoom));
    view.foot += (low - low * cp * DIST / (DIST + low * sp)) * ppm * view.zoom * hold;
    const dist = DIST;                                          // zooming is done with the lens, not by walking up to him
    camera.fov = 2 * Math.atan(half() / view.zoom / DIST) * 180 / Math.PI;
    // a pan slides along the picture, whichever way he is turned
    const t = new THREE.Vector3(center.x + view.panX * Math.cos(view.yaw), center.y + view.panY, center.z - view.panX * Math.sin(view.yaw));
    const dir = new THREE.Vector3(Math.sin(view.yaw) * Math.cos(view.pitch), Math.sin(view.pitch), Math.cos(view.yaw) * Math.cos(view.pitch));
    camera.position.copy(t).addScaledVector(dir, dist);
    camera.up.set(0, 1, 0);
    camera.lookAt(t);
    // slide the picture up for the card without moving the figure in space
    camera.setViewOffset(size.w, size.h, view.side / 2, -view.lift - view.foot, size.w, size.h);
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    u.uEye.value.copy(camera.position);
    u.uMid.value = -dist;
    u.uPx.value = (2 * half() / view.zoom) / (size.h * dpr);     // one screen dot, in meters on him
  }

  // where his soles are, for the tight dark line under them
  const FEET = [['foot.l', 0], ['toes.l', 1], ['foot.r', 2], ['toes.r', 3]].map(([n, k]) => [rig.index(n), k]);
  function placeFloor() {
    const f = floor.material.uniforms;
    let x = 0, z = 0;
    for (const [b, k] of FEET) {
      const a = rig.posHead[b], t = rig.posTail[b];
      const down = (y, rest) => Math.max(0, 1 - Math.max(0, y - rest) / 0.05);
      // the heel sits a little behind the ankle
      const back = k % 2 ? 0 : 0.045 / Math.max(0.05, Math.hypot(t.x - a.x, t.z - a.z));
      f.uHeel.value[k].set(a.x - (t.x - a.x) * back, a.z - (t.z - a.z) * back, down(a.y, k % 2 ? 0.035 : 0.095));
      f.uToe.value[k].set(t.x, t.z, down(t.y, 0.035));
      x += (a.x + t.x) / 8; z += (a.z + t.z) / 8;
    }
    f.uFade.value.set(x, z);
    floor.position.set(0, scenery ? 0.0065 : 0, 0);      // just above the gym's mats, so his shadow lies on them
  }

  function resize() {
    const w = Math.max(1, canvas.clientWidth), h = Math.max(1, canvas.clientHeight);
    if (w === size.w && h === size.h && target) return;
    size = { w, h };
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    makeTargets(w, h);
  }

  function render() {
    queued = false;
    resize();
    placeCamera();
    if (placeLights()) {
      ghost.material = shadowMat;
      renderer.setRenderTarget(sunTarget);
      renderer.clear();
      renderer.render(alone, sunCam);
    }
    placeFloor();
    sceneryUpdate?.(camera, view);
    u.uSel.value = selected;
    renderer.setRenderTarget(target);
    renderer.setClearColor(0x000000, 0);
    renderer.clear();
    renderer.render(scene, camera);
    renderer.setRenderTarget(null);
    const q = quad.material.uniforms;
    q.tColor.value = target.textures[0];
    q.tTell.value = target.textures[1];
    q.uRes.value.set(target.width, target.height);
    q.uWide.value = dpr * Math.min(1.5, Math.max(0.8, 0.7 + 0.25 * view.zoom));
    renderer.clear();
    renderer.render(post, postCam);
    tapFresh = false;
    // what the garage needs to stay one place with him: pixels to a meter where he stands
    // (before any zoom), and where on the screen the camera is looking
    api.onFrame?.({ ppm: size.h / (2 * half()), x: size.w / 2 - view.side / 2, y: size.h / 2 + view.foot + view.lift, w: size.w, h: size.h, view });
  }
  // after turning bones or changing squeezes: send them to the shader and redraw
  // ground: set his lowest point on the floor (off while a lift places him itself);
  // hold: keep the camera's framing as it is, so it does not breathe in and out as he squats
  function posed({ vac = 0, ground = true, hold = false } = {}) {
    rig.update({ ground });
    boneTex.needsUpdate = true;
    pose.uVac.value = vac;
    if (!hold) reframe();
    sunStale = true;
    queue();
  }
  function queue() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(render);
  }

  // ----- which muscle is where: drawn only when somebody asks -----
  // For the videos (tools/art/clay/liftrec.py): every point of his skin as it is drawn right now, four numbers
  // each, as TELL_VERT says, and what never changes about them.
  let telling = null;
  function skinNow() {
    const n = geo.attributes.position.count, w = 512, h = Math.ceil(n / w);
    if (!telling) {
      const mat = raw({ vertexShader: TELL_VERT, fragmentShader: TELL_FRAG, depthTest: false, depthWrite: false, uniforms: { ...pose, uWhat: { value: 0 }, uGrid: { value: new THREE.Vector2(w, h) } } });
      const all = new THREE.BufferGeometry(); for (const k in geo.attributes) all.setAttribute(k, geo.attributes[k]);      // (without the triangles, so each point is drawn once)
      const dots = new THREE.Points(all, mat), only = new THREE.Scene(); dots.frustumCulled = false; only.add(dots);
      telling = { mat, only, onto: new THREE.WebGLRenderTarget(w, h, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false }) };
    }
    const read = what => {
      telling.mat.uniforms.uWhat.value = what;
      renderer.setRenderTarget(telling.onto); renderer.render(telling.only, camera);
      const px = new Float32Array(w * h * 4); renderer.readRenderTargetPixels(telling.onto, 0, 0, w, h, px);
      renderer.setRenderTarget(null);
      return px.subarray(0, n * 4);
    };
    return { at: read(0), faces: read(1), triangles: geo.index.array, kind: geo.attributes.a_kind.array, side: geo.attributes.a_side.array };
  }
  function drawTaps() {
    if (!target || tapFresh) return;
    ghost.material = pickMat;
    renderer.setRenderTarget(tapTarget);
    renderer.setClearColor(0x000000, 0);
    renderer.clear();
    renderer.render(alone, camera);
    renderer.setRenderTarget(null);
    tapFresh = true;
  }
  const px = new Uint8Array(4);
  function pick(x, y) {
    if (!target) return '';
    drawTaps();
    renderer.readRenderTargetPixels(tapTarget, Math.round(x), Math.round(tapTarget.height - 1 - y), 1, 1, px);
    return px[0] > 0 && px[3] > 127 ? info.parts[px[0] - 1] : '';
  }
  // the muscles within reach of a fingertip: part id -> how far off it is, in pixels
  function near(x, y, reach) {
    const out = new Map(), n = 2 * reach + 1, block = new Uint8Array(n * n * 4);
    if (!target) return out;
    drawTaps();
    renderer.readRenderTargetPixels(tapTarget, Math.round(x) - reach, Math.round(tapTarget.height - 1 - y) - reach, n, n, block);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const k = (j * n + i) * 4, d = Math.hypot(i - reach, j - reach);
      if (!block[k] || block[k + 3] < 128 || d > reach) continue;
      const part = info.parts[block[k] - 1];
      if (!(out.get(part) <= d)) out.set(part, d);
    }
    return out;
  }
  // is there anything of him at this point? (for the checks)
  function pickPiece(x, y) {
    if (!target) return 0;
    drawTaps();
    renderer.readRenderTargetPixels(tapTarget, Math.round(x), Math.round(tapTarget.height - 1 - y), 1, 1, px);
    return px[3] > 127 ? 1 + px[1] : 0;
  }
  // every muscle's share of the picture right now: part id -> { left, top, right, bottom, count }
  // from, to: only between these two places across the picture
  function partRects(from = 0, to = Infinity) {
    const out = new Map();
    if (!target) return out;
    drawTaps();
    const w = tapTarget.width, h = tapTarget.height, all = new Uint8Array(w * h * 4);
    renderer.readRenderTargetPixels(tapTarget, 0, 0, w, h, all);
    const x0 = Math.max(0, Math.round(from)), x1 = Math.min(w, Math.round(to));
    for (let j = 0; j < h; j++) for (let i = x0; i < x1; i++) {
      const k = (j * w + i) * 4, id = all[k];
      if (!id || all[k + 3] < 128) continue;
      const y = h - 1 - j;
      let r = out.get(id);
      if (!r) out.set(id, r = { left: i, top: y, right: i, bottom: y, count: 0 });
      if (i < r.left) r.left = i; if (i > r.right) r.right = i; if (y < r.top) r.top = y; if (y > r.bottom) r.bottom = y;
      r.count++;
    }
    return new Map([...out].map(([id, r]) => [info.parts[id - 1], r]));
  }
  const partRect = partId => (partId && partRects().get(partId)) || null;

  // For the checks: how the trunks fit as he is posed now, seen from `yaw` and `pitch` (degrees; under
  // 0 is from below). In square millimeters: covered skin that shows, holes, and cloth in view.
  let fitting = null;
  function fit(yaw, pitch) {
    const N = 480, R = 0.30;
    fitting ||= {
      mat: raw({ vertexShader: FIT_VERT, fragmentShader: FIT_FRAG, side: THREE.DoubleSide, uniforms: pose }),
      to: new THREE.WebGLRenderTarget(N, N, { type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true }),
      cam: new THREE.OrthographicCamera(-R, R, R, -R, 0.1, 8), px: new Uint8Array(N * N * 4),
    };
    const { mat, to, cam, px: all } = fitting, a = yaw * Math.PI / 180, b = pitch * Math.PI / 180, at = rig.posHead[rig.index('pelvis')];
    cam.position.set(Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)).multiplyScalar(4).add(at);
    cam.lookAt(at); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    boneTex.needsUpdate = true;
    ghost.material = mat;
    renderer.setRenderTarget(to); renderer.setClearColor(0x000000, 0); renderer.clear();
    renderer.render(alone, cam);
    renderer.readRenderTargetPixels(to, 0, 0, N, N, all);
    renderer.setRenderTarget(null);
    const one = (2 * R * 1000 / N) ** 2, out = { bare: 0, holes: 0, cloth: 0 };
    for (let k = 0; k < all.length; k += 4) { if (all[k] > 127) out.bare += one; if (all[k + 1] > 127) out.holes += one; if (all[k + 2] > 127) out.cloth += one; }
    return out;
  }

  // This week's shading: a color per part, sent as a one-row picture
  function setHeat(byPart, warm = false) {      // warm: his skin keeps its own color (the lifts); without it, bare clay
    heatPx.fill(0);
    if (byPart) for (const [part, css] of byPart) {
      const i = info.parts.indexOf(part) + 1;
      if (i < 1 || !css) continue;
      const [r, g, b] = parseRgba(css, [0, 0, 0, 0]);
      heatPx.set([lin(r) * 255, lin(g) * 255, lin(b) * 255, 255], i * 4);
    }
    heatTex.needsUpdate = true;
    u.uWeek.value = byPart && !warm ? 1 : 0;
    queue();
  }

  const api = {
    THREE, renderer, camera, info, view, height, geo,
    setView(v) { Object.assign(view, v); queue(); },
    addScenery(obj, update) { if (scenery) scene.remove(scenery); scenery = obj; sceneryUpdate = update; scene.add(obj); floor.position.y = 0.0065; queue(); },
    removeScenery(obj) { if (scenery === obj) { scene.remove(obj); scenery = sceneryUpdate = null; queue(); } },
    getView() { return { ...view }; },
    select(partId) { selected = partId ? info.parts.indexOf(partId) + 1 : 0; queue(); },
    rig, flex, posed, press, skinNow, center: () => middle.clone(), half, pick, near, pickPiece, partRect, partRects, fit, setColors, setHeat, render, queue, resize: () => { resize(); queue(); },
    dispose() { if (target) { target.dispose(); tapTarget.dispose(); } sunTarget.dispose(); geo.dispose(); heatTex.dispose(); renderer.dispose(); },
    onFrame: null,
  };
  // The phone gets his clay, shadow and outline ready in the background, before the first
  // drawing asks for them; otherwise everything would stand still until they are.
  resize();
  const ready = [];
  for (const [what, cam, onto, dress] of [[alone, sunCam, sunTarget, shadowMat], [alone, camera, tapTarget, pickMat], [scene, camera, target], [post, postCam, null]]) {
    if (dress) ghost.material = dress;
    renderer.setRenderTarget(onto);
    ready.push(renderer.compileAsync(what, cam));
  }
  renderer.setRenderTarget(null);
  await Promise.all(ready);
  setColors(colors);
  return api;
}
