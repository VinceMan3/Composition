// The lifts, done in the gym: squat, bench press and deadlift.
//
// How each one is done is written down in notes/lifts.md and motion/exercises/, with
// the sources. Here each lift is a few key positions in time. Where two keys in a row
// are the same he holds still; everything between two holds is one smooth move that
// passes through the keys between without stopping. At
// each moment the hips and the chest are placed by the numbers below, and then
// the legs and the arms reach on their own: each foot to its spot on the floor,
// each hand to its place on the bar (a two-bone reach, the way an animator's rig
// works), the bar in the palm and the fingers closed round it (grip.js). So his feet
// never slide and his hands never leave the bar, whatever the numbers say. In the
// deadlift his legs are kept clear of the bar: it may touch his shins, never cross
// them. The bar is the real bar of the gym, carried along its path.
//
//   const lifter = makeLifter(fig, poser, { groups, parts, gym })
//   lifter.start('squat')    he goes to that lift's place in the gym and does it, over and over
//   lifter.stop()            he lets the bar back and stands easy
//
// Directions here are his: x to his left, y up, z forward (toward the camera),
// with the middle of his feet at 0. Meters and degrees.

import * as THREE from './three.module.js';
import { makeGrip } from './grip.js';
import { makeSkin } from './touch.js';

const D = Math.PI / 180;
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
const qa = (axis, deg) => new THREE.Quaternion().setFromAxisAngle(axis, deg * D);

// Where each lift is done, in the plan of the gym (meters, x east, y north, as in app/gym.js PLAN),
// the bar it uses (a piece of the gym, tools/art/clay/gym.py), and what else comes out or goes away.
// The bar: a 29 mm shaft (an Olympic men's bar), its plates 45 cm across.
export const BAR = { r: 0.0145, half: 0.655 };

export const LIFTS = {
  squat: {
    station: { x: 0, y: 0.95, h: 0 }, bar: 'rack/bar', hide: ['rack/towel', 'rack/bench'],
    feet: { half: 0.19, toe: 25, z: -0.06 }, grip: 0.29,
    // where the bar rests: on the upper traps, above the shoulder blades (a point on the standing figure, carried by his chest).
    // They are a cushion: it sinks about 12 mm into them, and they swell up on both sides of it (Vince, Dec 22).
    back: [0, 1.4328, -0.1111],
    // into: which way it presses; soft: how far out from his spine he gives way; swell: how much rises beside it (meters)
    press: { into: [0, -0.72, 0.694], soft: 0.20, swell: 0.0035 },
    // the bar across the top of the palm, the wrist bent back under it
    hold: { at: 0.85, ext: 35, palm: 0.022 },
    // (as his chest sees it: his hands and the bar are locked to his back, so his arms go down and up with it and never turn)
    elbows: m => [m * 0.25, -1, -0.55], withChest: true,
    // the adductors are less well measured in the squat, so they help (Vince, Dec 22)
    muscles: { primary: ['quads', 'glutes'], helps: ['hamstrings', 'lower-back', 'adductors', 'abs', 'calves'] },
    // hip: how high the hip joints are; lean: the trunk forward from upright; head: the chin, down is more
    // Down in 1.8 s, a 0.4 s pause at the bottom, up in 1.4 s. At the bottom the top of his thigh at
    // the hip is about 3 cm below the top of his knee, measured on his skin (the checks measure it).
    keys: [
      [0.0, { hip: 0.835, lean: 4, head: 0 }],
      [0.6, { hip: 0.835, lean: 4, head: 0 }],
      [1.5, { hip: 0.60, lean: 22, head: -10 }],
      [2.4, { hip: 0.28, lean: 40, head: -32 }],
      [2.8, { hip: 0.28, lean: 40, head: -32 }],
      [3.5, { hip: 0.57, lean: 29, head: -15 }],
      [4.2, { hip: 0.835, lean: 4, head: 0 }],
      [4.9, { hip: 0.835, lean: 4, head: 0 }],
    ],
  },
  bench: {
    station: { x: 0, y: 0.35, h: 0 }, bar: 'rack/bar', hide: ['rack/towel', 'rack/bench'], show: ['lift/flat bench'], lying: true,
    feet: { reach: 0.28, half: 0.32, toe: 30 }, grip: 0.40,
    // the bar across the top of the palm, the wrist bent back so it sits over the forearm.
    // (Coaches put it lower, on the heel of the hand; this figure's thumb muscle is too firm
    // to sit the bar there without the bar going into it. Noted in notes/video-plan.md.)
    hold: { at: 0.85, ext: 25, palm: 0.022 },
    elbows: m => [0.35, -1, -m * 0.9],
    // at the bottom it touches down lightly: about 3 mm into the skin over the breastbone and inner chest
    press: { into: [0, 0, -1], soft: 0.17, swell: 0.001 },
    // Stastny et al. 2017 (a systematic review): the chest and triceps work about as hard as
    // each other, and both harder than the front delts, so the front delts help
    muscles: { primary: ['chest', 'triceps'], helps: ['front-delts', 'lats', 'upper-back', 'side-delts', 'forearms'] },
    // drop: how far the bar is down from arms straight (0) to on the chest (1); toward: the bar toward his feet
    keys: [
      [0.0, { drop: 0, toward: 0, arch: 8 }],
      [0.6, { drop: 0, toward: 0, arch: 8 }],
      [2.6, { drop: 1, toward: 0.07, arch: 9 }],
      [2.8, { drop: 1, toward: 0.07, arch: 9 }],
      [3.6, { drop: 0.45, toward: 0.05, arch: 9 }],
      [4.1, { drop: 0, toward: 0, arch: 8 }],
      [4.8, { drop: 0, toward: 0, arch: 8 }],
    ],
  },
  deadlift: {
    station: { x: -4.65, y: 2.08, h: 0 }, floor: 0.041, bar: 'platform/deadlift bar',
    feet: { half: 0.13, toe: 10, z: -0.08 }, grip: 0.255,
    // the bar in the hook of the fingers, the wrist straight
    hold: { at: 0.92, ext: 0, palm: 0.0135 },
    elbows: m => [m * 0.4, 0, -1],
    // How many degrees further he leans, so the bar clears his shins and thighs on the way: evenly spaced from
    // the lowest bar to the highest. Worked out with `leastLean` below and smoothed.
    clear: { from: 0.225, to: 0.80, lean: [4.73, 5.95, 5.77, 5.36, 5.4, 4.71, 3.56, 3.04, 3, 3.03, 3.46, 5.16, 7] },
    // Martín-Fuentes et al. 2020 (a systematic review): the lower back and the quads work
    // harder in the deadlift than the glutes and hamstrings
    muscles: { primary: ['lower-back', 'quads', 'glutes'], helps: ['hamstrings', 'adductors', 'traps', 'upper-back', 'lats', 'forearms'] },
    // bar: the middle of the bar off the floor; ahead: the shoulders ahead of it; out: the bar forward of the middle of the feet.
    // The bar stays over the middle of the feet; where his legs would be in its way, he is moved back until they are not.
    keys: [
      [0.0, { bar: 0.225, lean: 65.5, ahead: 0.095, out: 0, head: -22 }],
      [0.7, { bar: 0.225, lean: 65.5, ahead: 0.095, out: 0, head: -22 }],
      [1.45, { bar: 0.50, lean: 46, ahead: 0.03, out: 0.01, head: -16 }],
      [2.25, { bar: 0.80, lean: -5, ahead: -0.10, out: 0.03, head: 0 }],
      [2.85, { bar: 0.80, lean: -5, ahead: -0.10, out: 0.03, head: 0 }],
      [3.55, { bar: 0.50, lean: 46, ahead: 0.03, out: 0.01, head: -16 }],
      [4.3, { bar: 0.225, lean: 65.5, ahead: 0.095, out: 0, head: -22 }],
      [4.9, { bar: 0.225, lean: 65.5, ahead: 0.095, out: 0, head: -22 }],
    ],
  },
};

// ----- moving through the keys -----
// The minimum jerk curve: how practiced human moves speed up and slow down (Flash and
// Hogan 1985). It starts and ends at rest.
const smooth = x => x * x * x * (10 + x * (-15 + 6 * x));
const same = (a, b) => Object.keys(a).every(n => a[n] === b[n]);
// A smooth line through points (x, y) that never overshoots them (a monotone cubic,
// Fritsch and Carlson 1980): between two points going the same way it does not stop.
function through(xs, ys, x) {
  const n = xs.length;
  if (n === 2) return ys[0] + (ys[1] - ys[0]) * (x - xs[0]) / (xs[1] - xs[0] || 1);
  const h = [], d = [];
  for (let i = 0; i < n - 1; i++) { h.push(xs[i + 1] - xs[i]); d.push((ys[i + 1] - ys[i]) / (h[i] || 1)); }
  const m = ys.map((_, i) => {
    if (i === 0) return d[0];
    if (i === n - 1) return d[n - 2];
    if (d[i - 1] * d[i] <= 0) return 0;
    return 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]);
  });
  let i = 0;
  while (i < n - 2 && xs[i + 1] <= x) i++;
  const t = (x - xs[i]) / (h[i] || 1), t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1];
}
// The lift split into holds (two keys the same) and moves (everything from one hold to the next).
export function phases(keys) {
  const stop = keys.map((k, i) => i === 0 || i === keys.length - 1 || (i > 0 && same(keys[i - 1][1], k[1])) || (i < keys.length - 1 && same(keys[i + 1][1], k[1])));
  const out = [];
  let a = 0;
  for (let b = 1; b < keys.length; b++) {
    if (!stop[b]) continue;
    out.push({ t0: keys[a][0], t1: keys[b][0], hold: b === a + 1 && same(keys[a][1], keys[b][1]), keys: keys.slice(a, b + 1) });
    a = b;
  }
  return out;
}
// Where he is at time t (seconds, going round and round).
export function at(keys, t) {
  const end = keys[keys.length - 1][0];
  t = ((t % end) + end) % end;
  const all = keys.__phases || (keys.__phases = phases(keys));
  const ph = all.find(p => t <= p.t1) || all[all.length - 1];
  const k = ph.keys;
  if (ph.hold) return { ...k[0][1] };
  const span = ph.t1 - ph.t0, s = smooth((t - ph.t0) / span);
  const xs = k.map(([kt]) => smooth((kt - ph.t0) / span));
  const out = {};
  for (const n of Object.keys(k[0][1])) out[n] = through(xs, k.map(([, v]) => v[n]), s);
  return out;
}

// How far the front of his thigh and shin is from the bone, from hip to knee and from knee
// to ankle, every tenth of the way (measured on the model, Dec 22): what the deadlift bar must clear.
// (The shin's numbers are 5 mm under the widest skin, so at the start the bar meets the shins; the
// checks measure the real skin and fail if the bar goes more than 5 mm into it.)
const FRONT = {
  thigh: [0.065, 0.073, 0.087, 0.099, 0.103, 0.103, 0.098, 0.095, 0.095, 0.080, 0.053],
  shin: [0.049, 0.041, 0.036, 0.039, 0.039, 0.036, 0.030, 0.022, 0.017, 0.025],
};

// How gently his knees unlock and straighten: more is softer, and stands with the knees a little more bent (meters).
const EASE = 0.008;

// Turn the rest direction `d0` (with the way the joint bends, p0) onto d1 (bending toward p1).
function aim(d0, p0, d1, p1) {
  const b = (d, p) => { const x = d.clone().normalize(), z = p.clone().addScaledVector(x, -p.dot(x)).normalize(), y = new THREE.Vector3().crossVectors(z, x); return new THREE.Matrix4().makeBasis(x, y, z); };
  const m = b(d1, p1).multiply(b(d0, p0).invert());
  return new THREE.Quaternion().setFromRotationMatrix(m);
}
// Two bones from a to c, the middle joint pushed toward `pole`: where the middle joint goes.
function reach(a, c, l1, l2, pole) {
  const ac = c.clone().sub(a), d = Math.min(ac.length(), (l1 + l2) * 0.9995), u = ac.normalize();
  const cos = Math.max(-1, Math.min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))), sin = Math.sqrt(1 - cos * cos);
  const side = pole.clone().addScaledVector(u, -pole.dot(u)).normalize();
  return { b: a.clone().addScaledVector(u, l1 * cos).addScaledVector(side, l1 * sin), c: a.clone().addScaledVector(u, d) };
}

export function makeLifter(fig, poser, { groups, parts, gym }) {
  const rig = fig.rig, I = n => rig.index(n), n = rig.n;
  const W = Array.from({ length: n }, () => new THREE.Quaternion());
  const world = () => { for (let i = 0; i < n; i++) { const p = rig.parent[i]; W[i].copy(p < 0 ? rig.q[i] : W[p]).multiply(p < 0 ? new THREE.Quaternion() : rig.q[i]); } };
  const len = (a, b) => rig.head[I(b)].distanceTo(rig.head[I(a)]);
  const dirOf = (a, b) => rig.head[I(b)].clone().sub(rig.head[I(a)]).normalize();
  const legs = ['l', 'r'].map(s => ({ s, m: s === 'l' ? 1 : -1, thigh: I(`thigh.${s}`), shin: I(`shin.${s}`), foot: I(`foot.${s}`), l1: len(`thigh.${s}`, `shin.${s}`), l2: len(`shin.${s}`, `foot.${s}`), d0: dirOf(`thigh.${s}`, `shin.${s}`), s0: dirOf(`shin.${s}`, `foot.${s}`) }));
  const arms = ['l', 'r'].map(s => ({ s, m: s === 'l' ? 1 : -1, clav: I(`clavicle.${s}`), sh: I(`shoulder.${s}`), up: I(`upperarm.${s}`), fore: I(`forearm.${s}`), twist: I(`twist.${s}`), hand: I(`hand.${s}`), l1: len(`upperarm.${s}`, `forearm.${s}`), l2: len(`forearm.${s}`, `hand.${s}`), d0: dirOf(`upperarm.${s}`, `forearm.${s}`), f0: dirOf(`forearm.${s}`, `hand.${s}`), sd0: rig.dir[I(`shoulder.${s}`)].clone(), td: rig.dir[I(`twist.${s}`)].clone(), wrist: null }));
  const spine3 = I('spine3'), pelvis = I('pelvis');
  // how far below (or above) the shoulders the bar is with the arms all but straight: his own arm
  // length, and the hand from the wrist to where the bar sits in it, less the grip's reach out to the side
  const ARM = L => { const long = (arms[0].l1 + arms[0].l2) * 0.99 + L.hold.at * 0.0907, out = L.grip - Math.abs(rig.head[arms[0].up].x); return Math.sqrt(long * long - out * out); };
  // lying on the bench, head to his right... to the camera's left: up becomes toward the head, forward becomes up
  const LYING = new THREE.Quaternion().setFromAxisAngle(Y, Math.PI / 2).multiply(new THREE.Quaternion().setFromAxisAngle(X, -Math.PI / 2));

  const flexOf = (lift, k) => {
    const out = new Float32Array(48);
    for (const [list, amt] of [[lift.muscles.primary, 0.75 * k], [lift.muscles.helps, 0.45 * k]])
      for (const g of list) for (const p of groups[g] || [g]) { const i = parts.indexOf(p); if (i >= 0) out[i + 1] = Math.max(out[i + 1], amt); }
    return out;
  };
  const heatOf = lift => {
    const m = new Map();
    for (const g of lift.muscles.helps) for (const p of groups[g] || [g]) m.set(p, '#e8853a');
    for (const g of lift.muscles.primary) for (const p of groups[g] || [g]) m.set(p, '#d2412a');
    return m;
  };

  const mid = (a, b) => rig.posHead[a].clone().add(rig.posHead[b]).multiplyScalar(0.5);
  const grip = makeGrip(rig);
  let skin = null;      // the skin worked out on the computer, made only when a check asks (touch.js)
  let bar = null, lift = null, anim = 0, t0 = 0, miss = null, held = null, line = null, still = null;
  // miss: how far each hand and foot is from its spot; held: which fingers reach the bar; line: the bar (the checks read them)

  // The legs: each foot flat on its spot, the knee pushed out over the toes.
  function legsTo(spots) {
    for (const [i, g] of legs.entries()) {
      const hip = rig.posHead[g.thigh].clone(), { ankle, foot, pole } = spots[i];
      const { b, c } = reach(hip, ankle, g.l1, g.l2, pole);
      // the front of the thigh is the way square to it in the plane the knee bends in. (The way the
      // toes point is not enough: past parallel it ends up behind the thigh, and the leg rolls over.)
      const thigh = b.clone().sub(hip), front = ankle.clone().sub(hip).cross(pole).cross(thigh);
      const R = aim(g.d0, Z, thigh, front);
      rig.q[g.thigh].copy(W[pelvis].clone().invert().multiply(R));
      const shin = new THREE.Quaternion().setFromUnitVectors(g.s0, c.clone().sub(b).normalize().applyQuaternion(R.clone().invert()));
      rig.q[g.shin].copy(shin);
      rig.q[g.foot].copy(R.clone().multiply(shin).invert().multiply(foot));
      rig.q[I(`toes.${g.s}`)].identity();
    }
    rig.update({ ground: false }); world();
  }
  // How far the bar would be into the front of his legs (seen from the side; more than 0 is in).
  function intoLegs(c) {
    let worst = -1;
    for (const g of legs) {
      const hip = rig.posHead[g.thigh], knee = rig.posHead[g.shin], ankle = rig.posHead[g.foot];
      for (const [from, to, front] of [[hip, knee, FRONT.thigh], [knee, ankle, FRONT.shin]])
        front.forEach((f, k) => {
          const t = k / 10, y = from.y + (to.y - from.y) * t, z = from.z + (to.z - from.z) * t;
          worst = Math.max(worst, f + BAR.r - Math.hypot(y - c.y, z - c.z));
        });
    }
    return worst;
  }

  // His body and legs at one moment, without the arms: where the bar is, and each foot's spot.
  function place(L, p) {
    const lying = !!L.lying, floor = L.floor || 0;
    const spec = {
      body: lying ? { spine: { bend: -p.arch }, head: { bend: 8 } } : { pelvis: { bend: p.lean * 0.85 }, spine: { bend: p.lean * 0.15 }, head: { bend: p.head || 0 } },
      arm: { '*': { shrug: lying ? -6 : 0, reach: lying ? -10 : 0 } }, leg: {},
    };
    const q = poser.quats(spec);
    for (let i = 0; i < n; i++) rig.q[i].copy(q[i]);
    if (lying) rig.q[pelvis].premultiply(LYING);
    rig.root.set(0, floor, 0);
    rig.update({ ground: false });
    let barAt;
    const onBack = () => { world(); return new THREE.Vector3(...L.back).sub(rig.head[spine3]).applyQuaternion(W[spine3]).add(rig.posHead[spine3]); };
    if (L === LIFTS.squat) {
      // the bar rides on the traps: a point behind the neck, carried by the chest, kept over the middle of the feet
      const P = onBack();
      rig.root.y += p.hip - rig.posHead[I('thigh.l')].y; rig.root.z -= P.z;
      rig.update({ ground: false });
      barAt = onBack();
    } else if (L === LIFTS.deadlift) {
      // arms hang straight from the shoulders to the bar
      const sh = mid(arms[0].up, arms[1].up), want = new THREE.Vector3(0, floor + p.bar + ARM(L), p.out + p.ahead);
      rig.root.add(want.sub(sh)); rig.root.x = 0;
      rig.update({ ground: false });
      barAt = new THREE.Vector3(0, floor + p.bar, p.out);
    } else {
      // on the bench: hips on the pad, back flat, the bar over the shoulders or down on the chest
      rig.root.set(0.25 - rig.head[pelvis].x, 0.555 - rig.head[pelvis].y, -rig.head[pelvis].z);
      rig.update({ ground: false });
      world();
      const sh = mid(arms[0].up, arms[1].up);
      const chest = new THREE.Vector3(0, 1.255, 0.13).sub(rig.head[spine3]).applyQuaternion(W[spine3]).add(rig.posHead[spine3]);
      const top = sh.clone().add(new THREE.Vector3(0, ARM(L) - 0.015, 0)), low = new THREE.Vector3(chest.x + p.toward, chest.y + 0.0265, 0);
      barAt = top.lerp(low, p.drop); barAt.z = 0;
    }
    world();

    const F = L.feet;
    const spots = legs.map(g => {
      if (lying) {
        const side = g.m;      // his left is away from the camera now
        const way = (90 + side * F.toe) * D;      // the way his toes point, and so his knee
        return { ankle: new THREE.Vector3(rig.posHead[pelvis].x + F.reach, floor + 0.066, -side * F.half), foot: new THREE.Quaternion().setFromAxisAngle(Y, way), pole: new THREE.Vector3(Math.sin(way), 0, Math.cos(way)) };
      }
      return { ankle: new THREE.Vector3(g.m * F.half, floor + 0.066, F.z), foot: new THREE.Quaternion().setFromAxisAngle(Y, g.m * F.toe * D), pole: new THREE.Vector3(Math.sin(g.m * F.toe * D), 0, Math.cos(F.toe * D)) };
    });
    // standing tall, a leg may not reach its spot: then he sinks that much, so the feet stay down
    const sink = () => {
      if (lying) return;
      const short = Math.max(...legs.map((g, i) => {
        const hip = rig.posHead[g.thigh], to = spots[i].ankle, up = hip.y - to.y, flat = Math.hypot(hip.x - to.x, hip.z - to.z), most = (g.l1 + g.l2) * 0.9995;
        return flat < most ? up - Math.sqrt(most * most - flat * flat) : -1;
      }));
      // The last bit goes gently: a nearly straight knee bends a lot for a tiny drop of the hips, so it would
      // snap loose at the start and snap straight at the top.
      const down = (short + Math.hypot(short, EASE)) / 2;
      if (down > 0.00005) { rig.root.y -= down; rig.update({ ground: false }); world(); }
    };
    sink();
    if (L === LIFTS.squat) barAt = onBack();      // the bar goes down with him: it never leaves his back
    legsTo(spots);
    return { barAt, spots };
  }

  // The deadlift: how much further he leans, for the bar to pass in front of his shins and thighs (see `clear`).
  const clearOf = (L, h) => {
    const { from, to, lean } = L.clear, x = Math.min(1, Math.max(0, (h - from) / (to - from))) * (lean.length - 1), k = Math.min(lean.length - 2, Math.floor(x)), f = x - k;
    const v = i => lean[Math.min(lean.length - 1, Math.max(0, i))], a = v(k - 1), b = v(k), c = v(k + 1), d = v(k + 2);
    return b + f * ((c - a) / 2 + f * (a - 2.5 * b + 2 * c - d / 2 + f * (1.5 * (b - c) + (d - a) / 2)));      // a smooth line through them
  };
  // For working those numbers out again, after his legs or the keys change: the least lean that clears the bar
  // at time t. (Asking this at every moment of the lift gave a slightly different answer each time, and his hips wobbled.)
  function leastLean(id, t) {
    const L = LIFTS[id], p = at(L.keys, t), into = lean => intoLegs(place(L, { ...p, lean }).barAt);
    let good = p.lean, bad = good;
    for (let k = 0; k < 60 && into(good) > 0.0005; k++) { bad = good; good += 0.5; }
    for (let k = 0; k < 8 && good !== bad; k++) { const m = (good + bad) / 2; if (into(m) <= 0.0005) good = m; else bad = m; }
    return { bar: p.bar, more: good - p.lean };
  }

  // One moment of a lift: returns where the middle of the bar is, in his directions.
  function pose(L, p) {
    const lying = !!L.lying, want = [];
    const { barAt, spots } = place(L, L.clear ? { ...p, lean: p.lean + clearOf(L, p.bar) } : p);
    for (const [i, g] of legs.entries()) want.push([g.foot, spots[i].ankle]);

    // the arms: each hand round the bar, a grip out from the middle
    const along = lying ? new THREE.Vector3(0, 0, -1) : X;      // the bar runs across him
    line = { c: barAt.clone(), a: along.clone(), r: BAR.r, half: BAR.half };
    if (L.press) Object.assign(line, { into: new THREE.Vector3(...L.press.into).applyQuaternion(W[spine3]).normalize(), soft: L.press.soft, swell: L.press.swell });
    fig.press(line);
    const bars = {};
    for (const a of arms) {
      rig.update({ ground: false }); world();
      const sh = rig.posHead[a.up].clone(), b = { c: barAt.clone().addScaledVector(along, a.m * L.grip), a: along.clone().multiplyScalar(-a.m), r: BAR.r };
      bars[a.s] = b;
      const e = L.elbows(a.m), pole = new THREE.Vector3(e[0], e[1], e[2]);
      if (L.withChest) pole.applyQuaternion(W[spine3]);
      // the wrist goes where the bar sits in the palm, and the palm turns with the forearm,
      // which turns with where the wrist is: a few rounds settle it
      let fore = b.c.clone().sub(sh).normalize(), place = grip.hand(a.s, b, fore, L.hold);
      for (let k = 0; k < 8; k++) {
        const { b: el, c } = reach(sh, place.wrist, a.l1, a.l2, pole), next = c.clone().sub(el).normalize();
        const turned = next.angleTo(fore);
        fore = next; place = grip.hand(a.s, b, fore, L.hold);
        if (turned < 0.001) break;
      }
      const wrist = place.wrist;
      const { b: el, c } = reach(sh, wrist, a.l1, a.l2, pole), fa = c.clone().sub(el).normalize();
      const parent = W[a.clav].clone().invert();
      // The point of the elbow is always on the outside of the bend, so the biceps faces the forearm. (Going by
      // the pole alone, the whole arm spun round where the upper arm swung past it: Vince saw it, Dec 23.)
      const ua = el.clone().sub(sh).normalize(), outside = fa.clone().addScaledVector(ua, -fa.dot(ua)).negate();
      const R = aim(a.d0, new THREE.Vector3(0, 0, -1), ua, outside.length() > 0.05 ? outside : pole);
      rig.q[a.up].copy(parent.clone().multiply(R));
      rig.q[a.sh].copy(parent.clone().multiply(new THREE.Quaternion().setFromUnitVectors(a.d0, el.clone().sub(sh).normalize())));
      rig.q[a.fore].copy(new THREE.Quaternion().setFromUnitVectors(a.f0, fa.clone().applyQuaternion(R.clone().invert())));
      rig.q[a.twist].identity(); rig.q[a.hand].identity();
      world();
      // the forearm turns the hand over (palm down) along its length, 40 percent at the elbow
      // and 60 at the wrist as in poser.js; the wrist bends the rest of the way
      const rel = W[a.fore].clone().invert().multiply(place.turn);
      const twist = 2 * Math.atan2(rel.x * a.td.x + rel.y * a.td.y + rel.z * a.td.z, rel.w);
      rig.q[a.fore].multiply(new THREE.Quaternion().setFromAxisAngle(a.f0, twist * 0.4));
      rig.q[a.twist].setFromAxisAngle(a.td, twist * 0.6);
      world();
      rig.q[a.hand].copy(W[a.twist].clone().invert().multiply(place.turn));
      want.push([a.hand, wrist]);
    }
    rig.update({ ground: false }); world();
    held = arms.map(a => grip.close(a.s, bars[a.s], W));
    rig.update({ ground: false });
    miss = want.map(([i, at]) => rig.posHead[i].distanceTo(at));
    return barAt;
  }

  // how hard each muscle squeezes at this moment
  function squeeze(L, p, secs) {
    const end = L.keys[L.keys.length - 1][0], s = secs % end;
    const effort = L === LIFTS.bench ? p.drop : L === LIFTS.squat ? (0.835 - p.hip) / 0.555 : 1 - (p.bar - 0.225) / 0.575;
    const f = flexOf(L, 0.55 + 0.45 * Math.max(0, Math.min(1, effort)) * (s > 0.5 ? 1 : 0.6));
    for (let i = 0; i < 48; i++) fig.flex[i] = f[i];
  }

  function frame(now) {
    if (!lift) return;
    if (still !== null) t0 = now - still * 1000;      // held at one moment (for pictures and checks)
    const L = LIFTS[lift], p = at(L.keys, (now - t0) / 1000);
    const b = pose(L, p);
    squeeze(L, p, (now - t0) / 1000);
    bar?.place(b, L.lying ? Math.PI / 2 : 0);
    fig.posed({ ground: false, hold: true });
    anim = requestAnimationFrame(frame);
  }

  return {
    LIFTS,
    playing: () => lift,
    // Hold the lift still at this many seconds in (null lets it go on again).
    hold(t) { still = t; },
    miss: () => miss && [...miss],      // feet, then hands, in meters
    leastLean,
    // For the checks: how many degrees his more bent knee is bent just now.
    knees: () => Math.max(...legs.map(g => { const [h, k, a] = [g.thigh, g.shin, g.foot].map(i => rig.posHead[i]); return k.clone().sub(h).angleTo(a.clone().sub(k)) / D; })),
    // For the checks: each arm just now. off: how many degrees its biceps is turned away from the forearm (left
    // out when the arm is too straight to tell); turn: how the upper arm is turned, as his chest sees it.
    arms: () => arms.map(a => {
      const ua = a.d0.clone().applyQuaternion(W[a.up]), fa = rig.posHead[a.hand].clone().sub(rig.posHead[a.fore]).normalize();
      const bend = fa.addScaledVector(ua, -fa.dot(ua)), front = new THREE.Vector3(0, 0, 1).applyQuaternion(W[a.up]); front.addScaledVector(ua, -front.dot(ua));
      return { off: bend.length() < 0.2 ? null : bend.angleTo(front) / D, turn: W[spine3].clone().invert().multiply(W[a.up]).toArray() };
    }),
    held: () => held && held.map(h => [...h]),      // each hand: index, middle, ring, pinky, thumb reached the bar
    // Measured on the skin, for the checks: how close the skin of each hand's palm comes to the
    // bar (0 is touching, less is into it), and how much of him is pushed into the bar.
    // How deep the squat is, on his skin, as a judge sees it from the side: the top of his leg at the
    // crease, where it leaves the hip (5 cm ahead of the joint), and the top of his knee (meters up
    // from the floor).
    depth() {
      skin ||= makeSkin(fig);
      const hip = rig.posHead[I('thigh.l')], knee = rig.posHead[I('shin.l')];
      return {
        thigh: skin.top(['thigh.l', 'pelvis'], p => Math.abs(p[0] - hip.x) < 0.04 && Math.abs(p[2] - hip.z - 0.05) < 0.015),
        knee: skin.top(['thigh.l', 'shin.l'], p => Math.hypot(p[0] - knee.x, p[1] - knee.y, p[2] - knee.z) < 0.055),
      };
    },
    // Which way each leg faces, on his skin: how many degrees the kneecap and the front of the shin
    // are turned round the leg from the way that foot's toes point (0 is the same way, 180 is a leg
    // on backward), and whether the front of the thigh is on the kneecap's side.
    facing() {
      skin ||= makeSkin(fig);
      return legs.map(g => {
        const [hip, knee, ankle, toe] = [g.thigh, g.shin, g.foot, I(`toes.${g.s}`)];
        const half = (a, b, list) => list[a].clone().lerp(list[b], 0.5);
        const cap = skin.front([hip, knee], rig.head[knee], 0.02).sub(rig.posHead[knee]);
        const shin = skin.front([knee], half(knee, ankle, rig.head), 0.02).sub(half(knee, ankle, rig.posHead));
        const thigh = skin.front([hip], half(hip, knee, rig.head), 0.02).sub(half(hip, knee, rig.posHead));
        const down = rig.posHead[ankle].clone().sub(rig.posHead[knee]).normalize();
        const round = v => v.clone().addScaledVector(down, -v.dot(down)), toes = round(rig.posTail[toe].clone().sub(rig.posHead[ankle]));
        // a kneecap sits on the outside of the bend, whichever way the thigh lies; on a straight leg that is forward
        const bend = rig.posHead[hip].clone().sub(rig.posHead[knee]).normalize().sub(down.clone().negate()).multiplyScalar(-1);
        const outside = bend.length() < 0.2 ? toes : bend, side = down.clone().cross(toes).normalize();
        const over = round(outside).angleTo(toes) / D;      // the knee itself, over the toes
        return { knee: over, cap: Math.atan2(Math.abs(cap.dot(side)), cap.dot(outside.normalize())) / D, shin: round(shin).angleTo(toes) / D, thigh: thigh.dot(cap) > 0 };
      });
    },
    touch(bones) {
      if (!line) return null;
      skin ||= makeSkin(fig);
      if (bones) return skin.each(line, bones === true ? rig.names : bones);
      const palm = s => skin.near(line, [`hand.${s}`]).gap;
      const fingers = s => ['index', 'middle', 'ring', 'pinky', 'thumb'].flatMap(f => [1, 2, 3].map(j => `${f}${j}.${s}`));
      const rest = rig.names.filter(b => !/^(hand|index|middle|ring|pinky|thumb)/.test(b));
      const into = (bones, deep) => { const r = skin.near(line, bones, deep); return { gap: r.gap, inside: r.inside }; };
      const trunk = ['spine1', 'spine2', 'spine3', 'neck', 'clavicle.l', 'clavicle.r'];
      return { pressed: -skin.near(line, trunk, 0.003, true).gap, palms: ['l', 'r'].map(palm), fingers: ['l', 'r'].map(s => into(fingers(s), 0.003)), body: into(rest, 0.005), legs: into(rig.names.filter(b => /^(thigh|shin)/.test(b)), 0.005) };
    },
    // One moment of a lift, for the videos made in Blender (tools/art/clay/liftrec.py): each bone's
    // turn from standing, where his feet are, where the bar is, and which muscles are lit.
    // skin: also every point of his skin as the app draws it (skinNow in figure3d.js).
    sample(id, t, skin) {
      const L = LIFTS[id], p = at(L.keys, t), b = pose(L, p);
      if (skin) { squeeze(L, p, t); fig.posed({ ground: false, hold: true }); skin = fig.skinNow(); }
      return { skin, root: rig.root.toArray(), q: rig.q.map(q => q.toArray()), bar: b.toArray(), station: L.station, barPiece: L.bar, hide: L.hide || [], show: L.show || [], lying: !!L.lying, heat: Object.fromEntries(heatOf(L)), long: L.keys[L.keys.length - 1][0] };
    },
    start(id) {
      const L = LIFTS[id];
      if (!L || !gym) return false;
      this.stop(true);
      lift = id;
      gym.goTo(L.station, { anchor: true });
      bar = gym.carry(L.bar);
      gym.hold([...(L.hide || [])], [...(L.show || [])]);
      fig.setHeat(heatOf(L), true);
      t0 = performance.now();
      anim = requestAnimationFrame(frame);
      return true;
    },
    stop(quiet) {
      if (!lift) return;
      cancelAnimationFrame(anim);
      lift = null; still = null; bar?.drop(); bar = null;
      gym.hold([], []);
      if (!quiet) gym.goTo(null, { anchor: false });
      fig.flex.fill(0); fig.setHeat(null); fig.press(null);
    },
  };
}
