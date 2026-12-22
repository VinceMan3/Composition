// The lifts, done in the gym: squat, bench press and deadlift.
//
// How each one is done is written down in notes/lifts.md, with the sources. Here
// each lift is a few key positions in time; between them he moves smoothly. At
// each moment the hips and the chest are placed by the numbers below, and then
// the legs and the arms reach on their own: each foot to its spot on the floor,
// each hand to its place on the bar (a two-bone reach, the way an animator's rig
// works). So his feet never slide and his hands never leave the bar, whatever
// the numbers say. The bar is the real bar of the gym, carried along its path.
//
//   const lifter = makeLifter(fig, poser, { groups, parts, gym })
//   lifter.start('squat')    he goes to that lift's place in the gym and does it, over and over
//   lifter.stop()            he lets the bar back and stands easy
//
// Directions here are his: x to his left, y up, z forward (toward the camera),
// with the middle of his feet at 0. Meters and degrees.

import * as THREE from './three.module.js';

const D = Math.PI / 180;
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
const qa = (axis, deg) => new THREE.Quaternion().setFromAxisAngle(axis, deg * D);

// Where each lift is done, in the plan of the gym (meters, x east, y north, as in app/gym.js PLAN),
// the bar it uses (a piece of the gym, tools/art/clay/gym.py), and what else comes out or goes away.
export const LIFTS = {
  squat: {
    station: { x: 0, y: 0.95, h: 0 }, bar: 'rack/bar', hide: ['rack/towel'],
    feet: { half: 0.19, toe: 25, z: -0.06 }, grip: 0.29, pron: 70,
    elbows: m => [m * 0.25, -1, -0.55],
    muscles: { primary: ['quads', 'glutes', 'adductors'], helps: ['hamstrings', 'lower-back', 'abs', 'calves'] },
    // hip: how high the hip joints are; lean: the trunk forward from upright; head: the chin, down is more
    keys: [
      [0.0, { hip: 0.835, lean: 4, head: 0 }],
      [0.6, { hip: 0.835, lean: 4, head: 0 }],
      [1.5, { hip: 0.64, lean: 22, head: -10 }],
      [2.6, { hip: 0.47, lean: 40, head: -22 }],
      [2.8, { hip: 0.47, lean: 40, head: -22 }],
      [3.45, { hip: 0.62, lean: 30, head: -16 }],
      [4.1, { hip: 0.835, lean: 4, head: 0 }],
      [4.8, { hip: 0.835, lean: 4, head: 0 }],
    ],
  },
  bench: {
    station: { x: 0, y: 0.35, h: 0 }, bar: 'rack/bar', hide: ['rack/towel', 'rack/bench'], show: ['lift/flat bench'], lying: true,
    feet: { reach: 0.42, half: 0.27, toe: 15 }, grip: 0.40, pron: 85,
    elbows: m => [0.35, -1, -m * 0.9],
    muscles: { primary: ['chest', 'front-delts', 'triceps'], helps: ['lats', 'upper-back', 'side-delts', 'forearms'] },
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
    feet: { half: 0.13, toe: 10, z: -0.08 }, grip: 0.255, pron: 100,
    elbows: m => [m * 0.4, 0, -1],
    muscles: { primary: ['glutes', 'hamstrings', 'lower-back'], helps: ['quads', 'adductors', 'traps', 'upper-back', 'lats', 'forearms'] },
    // bar: the middle of the bar off the floor; ahead: the shoulders ahead of it; out: the bar forward of the middle of the feet
    keys: [
      [0.0, { bar: 0.225, lean: 60, ahead: 0.05, out: 0, head: -18 }],
      [0.7, { bar: 0.225, lean: 60, ahead: 0.05, out: 0, head: -18 }],
      [1.45, { bar: 0.50, lean: 48, ahead: 0.03, out: 0.03, head: -16 }],
      [2.25, { bar: 0.83, lean: -2, ahead: -0.02, out: 0.085, head: 0 }],
      [2.85, { bar: 0.83, lean: -2, ahead: -0.02, out: 0.085, head: 0 }],
      [3.55, { bar: 0.50, lean: 48, ahead: 0.03, out: 0.03, head: -16 }],
      [4.3, { bar: 0.225, lean: 60, ahead: 0.05, out: 0, head: -18 }],
      [4.9, { bar: 0.225, lean: 60, ahead: 0.05, out: 0, head: -18 }],
    ],
  },
};

// Between two key positions: eased, so he slows into each one.
function at(keys, t) {
  const end = keys[keys.length - 1][0];
  t = ((t % end) + end) % end;
  let i = 0;
  while (i < keys.length - 2 && keys[i + 1][0] <= t) i++;
  const [t0, a] = keys[i], [t1, b] = keys[i + 1], k = t1 > t0 ? (t - t0) / (t1 - t0) : 0, e = k * k * (3 - 2 * k);
  const out = {};
  for (const n of Object.keys(a)) out[n] = a[n] + (b[n] - a[n]) * e;
  return out;
}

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
  // length, the hand round the bar 7 cm past the wrist, less the grip's reach out to the side
  const ARM = grip => { const long = (arms[0].l1 + arms[0].l2) * 0.99 + 0.07, out = grip - Math.abs(rig.head[arms[0].up].x); return Math.sqrt(long * long - out * out); };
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
    for (const g of lift.muscles.helps) for (const p of groups[g] || [g]) m.set(p, '#e39a5f');
    for (const g of lift.muscles.primary) for (const p of groups[g] || [g]) m.set(p, '#d2412a');
    return m;
  };

  const v = () => new THREE.Vector3();
  const mid = (a, b) => rig.posHead[a].clone().add(rig.posHead[b]).multiplyScalar(0.5);
  let bar = null, lift = null, anim = 0, t0 = 0, miss = null;      // miss: how far each hand and foot is from its spot (the checks read it)

  // One moment of a lift: returns where the middle of the bar is, in his directions.
  function pose(L, p) {
    const lying = !!L.lying, floor = L.floor || 0;
    const spec = {
      body: lying ? { spine: { bend: -p.arch }, head: { bend: 8 } } : { pelvis: { bend: p.lean * 0.85 }, spine: { bend: p.lean * 0.15 }, head: { bend: p.head || 0 } },
      arm: { '*': { fist: 1, thumb: 1, pron: 0, shrug: lying ? -6 : 0, reach: lying ? -10 : 0 } }, leg: {},
    };
    const q = poser.quats(spec);
    for (let i = 0; i < n; i++) rig.q[i].copy(q[i]);
    if (lying) rig.q[pelvis].premultiply(LYING);
    rig.root.set(0, floor, 0);
    rig.update({ ground: false });
    let barAt;
    if (L === LIFTS.squat) {
      // the bar rides on the traps: a point behind the neck, carried by the chest, kept over the middle of the feet
      const onBack = () => { world(); return new THREE.Vector3(0, 1.43, -0.085).sub(rig.head[spine3]).applyQuaternion(W[spine3]).add(rig.posHead[spine3]); };
      const P = onBack();
      rig.root.y += p.hip - rig.posHead[I('thigh.l')].y; rig.root.z -= P.z;
      rig.update({ ground: false });
      barAt = onBack();
    } else if (L === LIFTS.deadlift) {
      // arms hang straight from the shoulders to the bar
      const sh = mid(arms[0].up, arms[1].up), want = new THREE.Vector3(0, floor + p.bar + ARM(L.grip), p.out + p.ahead);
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
      const top = sh.clone().add(new THREE.Vector3(0, ARM(L.grip) - 0.015, 0)), low = new THREE.Vector3(chest.x + p.toward, chest.y + 0.03, 0);
      barAt = top.lerp(low, p.drop); barAt.z = 0;
    }
    world();

    // the legs: each foot flat on its spot, the knee out over the toes
    const F = L.feet, want = [];
    const spots = legs.map(g => {
      if (lying) {
        const side = g.m;      // his left is away from the camera now
        return { ankle: new THREE.Vector3(rig.posHead[pelvis].x + F.reach, floor + 0.066, -side * F.half), foot: new THREE.Quaternion().setFromAxisAngle(Y, (90 + side * F.toe) * D), pole: new THREE.Vector3(-0.2, 1, -side * 0.5) };
      }
      return { ankle: new THREE.Vector3(g.m * F.half, floor + 0.066, F.z), foot: new THREE.Quaternion().setFromAxisAngle(Y, g.m * F.toe * D), pole: new THREE.Vector3(Math.sin(g.m * F.toe * D), 0, Math.cos(F.toe * D)) };
    });
    // standing tall, a leg may not reach its spot: then he sinks that much, so the feet stay down
    if (!lying) {
      const short = Math.max(...legs.map((g, i) => {
        const hip = rig.posHead[g.thigh], to = spots[i].ankle, up = hip.y - to.y, flat = Math.hypot(hip.x - to.x, hip.z - to.z), most = (g.l1 + g.l2) * 0.998;
        return flat < most ? up - Math.sqrt(most * most - flat * flat) : 0;
      }));
      if (short > 0) { rig.root.y -= short; rig.update({ ground: false }); world(); }
    }
    for (const [i, g] of legs.entries()) {
      const hip = rig.posHead[g.thigh].clone(), { ankle, foot, pole } = spots[i];
      want.push([g.foot, ankle]);
      const { b, c } = reach(hip, ankle, g.l1, g.l2, pole);
      const R = aim(g.d0, Z, b.clone().sub(hip), pole);
      rig.q[g.thigh].copy(W[pelvis].clone().invert().multiply(R));
      const shin = new THREE.Quaternion().setFromUnitVectors(g.s0, c.clone().sub(b).normalize().applyQuaternion(R.clone().invert()));
      rig.q[g.shin].copy(shin);
      rig.q[g.foot].copy(R.clone().multiply(shin).invert().multiply(foot));
      rig.q[I(`toes.${g.s}`)].identity();
    }
    // the arms: each hand round the bar, a grip out from the middle
    const along = lying ? new THREE.Vector3(0, 0, -1) : X;      // the bar runs across him
    for (const a of arms) {
      rig.update({ ground: false }); world();
      const sh = rig.posHead[a.up].clone(), grip = barAt.clone().addScaledVector(along, a.m * L.grip);
      const e = L.elbows(a.m), pole = lying ? new THREE.Vector3(e[0], e[1], e[2]) : new THREE.Vector3(...e);
      // the wrist sits 7 cm back from the bar along the forearm, and the forearm depends on where
      // the wrist is: a few rounds settle it
      let wrist = grip.clone();
      for (let k = 0; k < 6; k++) {
        const { b, c } = reach(sh, wrist, a.l1, a.l2, pole);
        const next = grip.clone().addScaledVector(c.clone().sub(b).normalize(), -0.07), moved = next.distanceTo(wrist);
        wrist = next;
        if (moved < 0.001) break;
      }
      const { b, c } = reach(sh, wrist, a.l1, a.l2, pole), fore = c.clone().sub(b).normalize();
      const parent = W[a.clav].clone().invert();
      const R = aim(a.d0, new THREE.Vector3(0, 0, -1), b.clone().sub(sh), pole);
      rig.q[a.up].copy(parent.clone().multiply(R));
      rig.q[a.sh].copy(parent.clone().multiply(new THREE.Quaternion().setFromUnitVectors(a.d0, b.clone().sub(sh).normalize())));
      rig.q[a.fore].copy(new THREE.Quaternion().setFromUnitVectors(a.f0, fore.clone().applyQuaternion(R.clone().invert())));
      rig.q[a.twist].copy(qa(a.td, a.m * L.pron * 0.6));
      rig.q[a.hand].identity();
      want.push([a.hand, wrist]);
    }
    rig.update({ ground: false });
    miss = want.map(([i, at]) => rig.posHead[i].distanceTo(at));
    return barAt;
  }

  function frame(now) {
    if (!lift) return;
    const L = LIFTS[lift], p = at(L.keys, (now - t0) / 1000);
    const b = pose(L, p);
    const end = L.keys[L.keys.length - 1][0], s = ((now - t0) / 1000) % end;
    const effort = L === LIFTS.bench ? p.drop : L === LIFTS.squat ? (0.835 - p.hip) / 0.365 : 1 - (p.bar - 0.225) / 0.605;
    const f = flexOf(L, 0.55 + 0.45 * Math.max(0, Math.min(1, effort)) * (s > 0.5 ? 1 : 0.6));
    for (let i = 0; i < 48; i++) fig.flex[i] = f[i];
    bar?.place(b, L.lying ? Math.PI / 2 : 0);
    fig.posed({ ground: false, hold: true });
    anim = requestAnimationFrame(frame);
  }

  return {
    LIFTS,
    playing: () => lift,
    miss: () => miss && [...miss],      // feet, then hands, in meters
    // One moment of a lift, for the videos made in Blender (tools/art/clay/liftrec.py): each bone's
    // turn from standing, where his feet are, where the bar is, and which muscles are lit.
    sample(id, t) {
      const L = LIFTS[id], b = pose(L, at(L.keys, t));
      return { root: rig.root.toArray(), q: rig.q.map(q => q.toArray()), bar: b.toArray(), station: L.station, barPiece: L.bar, hide: L.hide || [], show: L.show || [], lying: !!L.lying, heat: Object.fromEntries(heatOf(L)), long: L.keys[L.keys.length - 1][0] };
    },
    start(id) {
      const L = LIFTS[id];
      if (!L || !gym) return false;
      this.stop(true);
      lift = id;
      gym.goTo(L.station, { anchor: true });
      bar = gym.carry(L.bar);
      gym.hold([...(L.hide || [])], [...(L.show || [])]);
      fig.setHeat(heatOf(L));
      t0 = performance.now();
      anim = requestAnimationFrame(frame);
      return true;
    },
    stop(quiet) {
      if (!lift) return;
      cancelAnimationFrame(anim);
      lift = null; bar?.drop(); bar = null;
      gym.hold([], []);
      if (!quiet) gym.goTo(null, { anchor: false });
      fig.flex.fill(0); fig.setHeat(null);
    },
  };
}
