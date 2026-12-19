// Plants his feet: takes the turns a pose asks for and settles the legs so that
// both soles really meet the floor, whatever the pose.
//
// The toes lie flat, a raised heel stays raised (as bodybuilders do it on stage),
// and a foot that was only slightly off is laid flat. When one leg would hang in
// the air, the hips come down and the other knee bends to make room.
//
// In poses.js, a leg can say:
//   air: true     this foot is meant to be off the floor (a leg curl, say)
//   kneel: true   this knee is on the floor, with the toes tucked under behind it
import * as THREE from './three.module.js';

const D = Math.PI / 180;
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0);

// where the skin of the left sole sits on the standing figure (the right is its mirror)
const SOLE = {
  foot: [[0.083, 0.013, -0.056], [0.074, 0.0145, -0.03], [0.105, 0.0145, -0.03], [0.133, 0.0097, 0.040], [0.0655, 0.0075, 0.066], [0.1045, 0.007, 0.071], [0.135, 0.0095, 0.066]],
  toes: [[0.114, 0.0083, 0.105], [0.079, 0.0089, 0.110], [0.140, 0.0105, 0.100], [0.105, 0.0095, 0.134]],
};
const KNEE = 0.055;        // from the middle of the knee to the skin in front of it
const FLAT = 14;           // a heel raised less than this many degrees is laid flat

export function soles(rig, s) {
  const m = s === 'l' ? 1 : -1;
  const at = (bone, list) => list.map(p => ({ bone: rig.index(`${bone}.${s}`), p: new THREE.Vector3(p[0] * m, p[1], p[2]) }));
  return [...at('foot', SOLE.foot), ...at('toes', SOLE.toes)];
}

// Bends one knee until the leg is as long as the space it has, then aims it, so the ankle lands on want.
function reachFor(rig, q, L, want, world) {
  const shinLen = rig.head[L.foot].clone().sub(rig.head[L.shin]);
  const thighLen = rig.head[L.shin].clone().sub(rig.head[L.thigh]);
  const thighW = world(L.thigh);
  const bend = k => new THREE.Quaternion().setFromAxisAngle(X, k * D);
  const reach = k => thighLen.clone().add(shinLen.clone().applyQuaternion(bend(k)));
  const room = want.clone().sub(L.hip);
  let lo = 0, hi = 150;
  for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (reach(m).length() > room.length()) lo = m; else hi = m; }
  const k = (lo + hi) / 2;
  const turn = new THREE.Quaternion().setFromUnitVectors(reach(k).applyQuaternion(thighW).normalize(), room.normalize());
  q[L.thigh].copy(world(rig.index('pelvis')).invert().multiply(turn.multiply(thighW)));
  q[L.shin].copy(bend(k));
}

const worldOf = (rig, q) => i => { const w = q[i].clone(); for (let p = rig.parent[i]; p >= 0; p = rig.parent[p]) w.premultiply(q[p]); return w; };
const legIds = (rig, s) => { const id = n => rig.index(`${n}.${s}`); return { s, thigh: id('thigh'), shin: id('shin'), foot: id('foot'), toes: id('toes') }; };

// Where both feet are in a pose: each ankle, and which way the foot and toes point.
export function footprints(rig, q) {
  for (let i = 0; i < rig.n; i++) rig.q[i].copy(q[i]);
  rig.update();
  const world = worldOf(rig, q);
  return { hips: rig.root.y, legs: ['l', 'r'].map(s => { const L = legIds(rig, s); return { ankle: rig.posHead[L.foot].clone(), foot: world(L.foot), toes: world(L.toes) }; }) };
}

// From one pose to the next he steps: the left foot goes while the right one holds, then
// the other way round. t runs 0 to 1; q is how the body is turned just now, and the legs in
// it are set so each foot is either exactly where it stands or on its way through the air.
const ease = t => { const c = Math.min(1, Math.max(0, t)); return c * c * (3 - 2 * c); };
export function stepFeet(rig, q, from, to, t) {
  const world = worldOf(rig, q);
  const go = [ease((t - 0.04) / 0.46), ease((t - 0.46) / 0.46)];
  const legs = ['l', 'r'].map((s, j) => {
    const a = from.legs[j], b = to.legs[j], k = go[j], far = Math.hypot(b.ankle.x - a.ankle.x, b.ankle.z - a.ankle.z);
    const want = a.ankle.clone().lerp(b.ankle, k);
    want.y += Math.min(0.055, far * 0.4) * Math.sin(Math.PI * k);
    return { ...legIds(rig, s), want, footW: a.foot.clone().slerp(b.foot, k), toesW: a.toes.clone().slerp(b.toes, k) };
  });
  for (let i = 0; i < rig.n; i++) rig.q[i].copy(q[i]);
  rig.root.y = from.hips + (to.hips - from.hips) * ease(t);
  rig.update({ ground: false });
  // the hips come down a touch when a foot is out of reach
  let sink = 0;
  for (const L of legs) {
    L.hip = rig.posHead[L.thigh].clone();
    const long = (rig.head[L.foot].distanceTo(rig.head[L.shin]) + rig.head[L.shin].distanceTo(rig.head[L.thigh])) * 0.998;
    const flat = Math.hypot(L.hip.x - L.want.x, L.hip.z - L.want.z);
    sink = Math.max(sink, L.hip.y - L.want.y - Math.sqrt(Math.max(0.01, long * long - flat * flat)));
  }
  rig.root.y -= sink;
  for (const L of legs) {
    L.hip.y -= sink;
    reachFor(rig, q, L, L.want, world);
    q[L.foot].copy(world(L.shin).invert().multiply(L.footW));
    q[L.toes].copy(L.footW.clone().invert().multiply(L.toesW));
  }
}

export function plantFeet(rig, q, legs = {}) {
  const floor = rig.floorY;
  const turned = rig.q.map(x => x.clone());
  const pelvis = rig.index('pelvis');
  const put = () => { for (let i = 0; i < rig.n; i++) rig.q[i].copy(q[i]); };
  // how every bone is turned in the room
  const world = i => { const w = q[i].clone(); for (let p = rig.parent[i]; p >= 0; p = rig.parent[p]) w.premultiply(q[p]); return w; };
  const legsOf = ['l', 'r'].map(s => {
    const own = { ...(legs['*'] || {}), ...(legs[s] || {}) };
    const id = n => rig.index(`${n}.${s}`);
    return { s, own, thigh: id('thigh'), shin: id('shin'), foot: id('foot'), toes: id('toes') };
  }).filter(L => !L.own.air);
  if (!legsOf.length) return q;
  put(); rig.update({ ground: false });

  for (const L of legsOf) {
    // the foot: which way it points, how high the heel is, and no rolling onto its side
    const fw = world(L.foot);
    const ahead = new THREE.Vector3(0, 0, 1).applyQuaternion(fw);
    const yaw = Math.atan2(ahead.x, ahead.z);
    let pitch = -Math.asin(Math.max(-1, Math.min(1, ahead.y))) / D;      // heel up is positive
    if (L.own.kneel) pitch = Math.max(pitch, 55);
    else if (pitch < FLAT) pitch = 0;
    L.toesW = new THREE.Quaternion().setFromAxisAngle(Y, yaw);
    L.footW = L.toesW.clone().multiply(new THREE.Quaternion().setFromAxisAngle(X, Math.min(pitch, 60) * D));
    // how far the ankle then has to be above the floor
    const ankle = rig.head[L.foot], ball = rig.head[L.toes];
    const ballAt = ball.clone().sub(ankle).applyQuaternion(L.footW);
    let low = Infinity;
    for (const c of soles(rig, L.s)) {
      const v = c.bone === L.foot ? c.p.clone().sub(ankle).applyQuaternion(L.footW)
        : c.p.clone().sub(ball).applyQuaternion(L.toesW).add(ballAt);
      low = Math.min(low, v.y);
    }
    L.need = floor - low;
    L.hip = rig.posHead[L.thigh].clone(); L.knee = rig.posHead[L.shin].clone(); L.ankle = rig.posHead[L.foot].clone();
    L.drop = L.own.kneel ? L.knee.y - KNEE - floor : L.ankle.y - L.need;
  }
  const drop = Math.max(...legsOf.map(L => L.drop));

  for (const L of legsOf) {
    const shinLen = rig.head[L.foot].clone().sub(rig.head[L.shin]);
    const thighW = world(L.thigh);
    const bend = k => new THREE.Quaternion().setFromAxisAngle(X, k * D);
    const want = L.ankle.clone(); want.y = L.need + drop;       // still in the frame before the hips come down
    let lo, hi, gap;
    if (L.own.kneel) {
      // the thigh stays, the shin swings until the toes touch
      gap = k => L.knee.clone().add(shinLen.clone().applyQuaternion(bend(k)).applyQuaternion(thighW)).y - want.y;
      lo = 30; hi = 130;                                        // more bend lifts the foot
      for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (gap(m) > 0) hi = m; else lo = m; }
      q[L.shin].copy(bend((lo + hi) / 2));
    } else {
      reachFor(rig, q, L, want, world);
    }
    q[L.foot].copy(world(L.shin).invert().multiply(L.footW));
    q[L.toes].copy(L.footW.clone().invert().multiply(L.toesW));
  }
  for (let i = 0; i < rig.n; i++) rig.q[i].copy(turned[i]);
  rig.update();
  return q;
}
