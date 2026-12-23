// Where his skin is, worked out here instead of on the graphics card, so a check can
// measure it: is the bar in his palm, does it pass through his shins, do his fingers
// touch it. The same sums as the drawing (dual quaternion skinning in figure3d.js),
// without the squeeze, which moves the skin a few millimeters at most. Where a bar presses
// into him the skin gives way as it does in the drawing (pushed() there).
//
//   const skin = makeSkin(fig)
//   skin.near(bar, bones)   for the bones named, how close the skin comes to the bar
//
// A bar here is a line: `c` a point on it, `a` its direction, `r` its radius, `half`
// how far it runs each way from c. All in his directions, as lifts.js gives them.

import * as THREE from './three.module.js';

export function makeSkin(fig) {
  const { rig, geo } = fig;
  const P = geo.attributes.position.array, J = geo.attributes.a_joints.array, W = geo.attributes.a_weights.array;
  const count = P.length / 3;
  const byBone = new Map();      // the points each bone carries most of
  for (let i = 0; i < count; i++) {
    const b = J[i * 4];
    if (!byBone.has(b)) byBone.set(b, []);
    byBone.get(b).push(i);
  }
  const out = new Float64Array(3);
  // one point, posed: the bones' turns and moves blended by its weights
  function posed(i) {
    const m = rig.mats, o0 = J[i * 4] * 8;
    let rx = 0, ry = 0, rz = 0, rw = 0, dx = 0, dy = 0, dz = 0, dw = 0;
    for (let k = 0; k < 4; k++) {
      const w = W[i * 4 + k] / 255;
      if (!w) continue;
      const o = J[i * 4 + k] * 8;
      const s = k && m[o0] * m[o] + m[o0 + 1] * m[o + 1] + m[o0 + 2] * m[o + 2] + m[o0 + 3] * m[o + 3] < 0 ? -w : w;
      rx += m[o] * s; ry += m[o + 1] * s; rz += m[o + 2] * s; rw += m[o + 3] * s;
      dx += m[o + 4] * s; dy += m[o + 5] * s; dz += m[o + 6] * s; dw += m[o + 7] * s;
    }
    const len = Math.hypot(rx, ry, rz, rw);
    rx /= len; ry /= len; rz /= len; rw /= len; dx /= len; dy /= len; dz /= len; dw /= len;
    const px = P[i * 3], py = P[i * 3 + 1], pz = P[i * 3 + 2];
    // p + 2 r x (r x p + w p) + 2 (w d - dw r + r x d)
    const cx = ry * pz - rz * py + rw * px, cy = rz * px - rx * pz + rw * py, cz = rx * py - ry * px + rw * pz;
    out[0] = px + 2 * (ry * cz - rz * cy) + 2 * (rw * dx - dw * rx + ry * dz - rz * dy);
    out[1] = py + 2 * (rz * cx - rx * cz) + 2 * (rw * dy - dw * ry + rz * dx - rx * dz);
    out[2] = pz + 2 * (rx * cy - ry * cx) + 2 * (rw * dz - dw * rz + rx * dy - ry * dx);
    return out;
  }
  // how far a posed point is from the bar's middle line, or Infinity past its ends
  const step = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  function press(p, bar) {
    const { into: n, a, c, r: R, soft, swell } = bar, x = p[0] - c.x, y = p[1] - c.y, z = p[2] - c.z;
    const along = Math.abs(x * a.x + y * a.y + z * a.z), h = -(x * n.x + y * n.y + z * n.z);
    const u = Math.abs(x * (a.y * n.z - a.z * n.y) + y * (a.z * n.x - a.x * n.z) + z * (a.x * n.y - a.y * n.x));
    const here = (1 - step(soft - 0.05, soft, along)) * step(-0.065, -0.040, h) * (1 - step(0.06, 0.09, u));
    if (here <= 0) return;
    const near = step(-R - 0.028, -R + 0.002, h), rim = (u - 2.4 * R) / (1.2 * R), wide = u / 0.040;
    const now = h + swell * near * (Math.exp(-rim * rim) + 0.8 * Math.exp(-wide * wide));
    const under = (u < 0.6 * R ? -Math.sqrt(R * R - u * u) : -0.8 * R + 0.75 * (u - 0.6 * R)) - 0.0004, k = Math.max(0, Math.min(1, 0.5 + 0.5 * (under - now) / 0.007));
    const d = (under + (now - under) * k - 0.007 * k * (1 - k) - h) * here;
    p[0] -= n.x * d; p[1] -= n.y * d; p[2] -= n.z * d;
  }
  function off(p, bar) {
    const x = p[0] - bar.c.x, y = p[1] - bar.c.y, z = p[2] - bar.c.z;
    const t = x * bar.a.x + y * bar.a.y + z * bar.a.z;
    if (Math.abs(t) > bar.half) return Infinity;
    return Math.hypot(x - t * bar.a.x, y - t * bar.a.y, z - t * bar.a.z);
  }
  return {
    // the skin of these bones nearest the bar: its gap to the bar's surface (less than 0 is
    // inside the bar), and how many points are more than `deep` inside. firm: as if he were not soft
    near(bar, bones, deep = 0.003, firm = false) {
      let gap = Infinity, inside = 0;
      for (const b of bones) for (const i of byBone.get(rig.index(b)) || []) {
        const p = posed(i); if (bar.into && !firm) press(p, bar);
        const d = off(p, bar) - bar.r;
        if (d < gap) gap = d;
        if (d < -deep) inside++;
      }
      return { gap, inside };
    },
    // the point of the skin of these bones (by number) that is furthest forward on him standing, level
    // with `at` (within `band`) and straight ahead of it: a kneecap, the front of a shin. Where it is now.
    front(bones, at, band) {
      let best = -1, z = -Infinity;
      for (const b of bones) for (const i of byBone.get(b) || [])
        if (Math.abs(P[i * 3 + 1] - at.y) < band && Math.abs(P[i * 3] - at.x) < 0.012 && P[i * 3 + 2] > z) { z = P[i * 3 + 2]; best = i; }
      return new THREE.Vector3(...posed(best));
    },
    // the highest point of the skin of these bones that `keep` lets through (keep gets [x, y, z])
    top(bones, keep) {
      let best = -Infinity;
      for (const b of bones) for (const i of byBone.get(rig.index(b)) || []) { const p = posed(i); if (p[1] > best && keep(p)) best = p[1]; }
      return best;
    },
    // the same, bone by bone: each bone's nearest gap (for finding what is in the way)
    each(bar, bones) {
      const out = {};
      for (const b of bones) { const r = this.near(bar, [b]); if (r.gap < Infinity) out[b] = Math.round(r.gap * 10000) / 10; }
      return out;      // millimeters
    },
  };
}
