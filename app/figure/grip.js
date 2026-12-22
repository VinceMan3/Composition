// The grip: the bar held in his palm, each finger closed round it until it touches.
//
// The bar is not put "near the wrist" and the fist left to fall where it may: a point
// on the palm side of the hand is put on the bar, the hand is turned so its palm faces
// the bar with the knuckles running along it, and then each finger and the thumb close,
// joint by joint, until they meet the bar. So whatever the arm does, the bar sits in
// the palm with the fingers round it.
//
//   const grip = makeGrip(rig)
//   grip.hand(side, bar, forearm, hold)   where the wrist goes and how the hand is turned
//   grip.close(side, bar, W)              curls that hand's fingers round the bar
//
// The thumb goes round the bar the other way from the fingers: each of its bones is
// pointed along the bar's curve, just clear of it, so it closes over the far side.
//
// bar: { c: the point of the bar in this hand, a: along the bar toward its middle, r: radius }
// hold: { at: how far from wrist to knuckles the bar sits (0 at the wrist, 1 at the knuckles),
//         ext: the wrist bent back, in degrees, palm: how far in front of the hand bone the palm's
//         skin is where the bar sits (it is thicker at the heel of the hand than at the fingers) }
import * as THREE from './three.module.js';

// Measured on the model (Dec 22): the palm's skin is about 1.6 cm in front of the hand
// bone, and each finger bone is about this thick from its middle to its skin.
const PALM = 0.016;
const FINGERS = {
  index: [0.0106, 0.0096, 0.0078], middle: [0.0111, 0.0099, 0.0073],
  ring: [0.0105, 0.0095, 0.0071], pinky: [0.0093, 0.0083, 0.0063], thumb: [0.0130, 0.0114, 0.0086],
};
// how far each joint may close (degrees), and how much skin may press flat against the bar
const MOST = { finger: [95, 110, 80], thumb: [35, 60, 75] };
const SQUASH = 0.0015;

export function makeGrip(rig) {
  const I = n => rig.index(n), D = Math.PI / 180;
  const Z = new THREE.Vector3(0, 0, 1);
  const hands = {};
  for (const s of ['l', 'r']) {
    const h = I(`hand.${s}`);
    const u = rig.dir[h].clone(), L = rig.tail[h].distanceTo(rig.head[h]);
    const across = rig.head[I(`index1.${s}`)].clone().sub(rig.head[I(`pinky1.${s}`)]);
    across.addScaledVector(u, -across.dot(u)).normalize();
    const tip = rig.tail[I(`middle3.${s}`)].clone().sub(rig.head[I(`middle1.${s}`)]);
    const palm = tip.addScaledVector(u, -tip.dot(u)).addScaledVector(across, -tip.dot(across)).normalize();
    const hand = new THREE.Vector3().crossVectors(u, across).dot(palm) > 0 ? 1 : -1;      // a left hand and a right hand are mirrors
    const rest = new THREE.Matrix4().makeBasis(u, across, palm).invert();
    // the fingers, base to tip, and the line each joint closes about (as poser.js bends them)
    const toward = rig.head[I(`middle2.${s}`)].clone().sub(rig.head[I(`thumb1.${s}`)]).normalize();
    const chains = Object.entries(FINGERS).map(([name, thick]) => ({
      thumb: name === 'thumb', thick,
      bones: [1, 2, 3].map(j => I(`${name}${j}.${s}`)),
      hinge: [1, 2, 3].map(j => { const b = I(`${name}${j}.${s}`); return new THREE.Vector3().crossVectors(rig.dir[b], name === 'thumb' ? toward : Z).normalize(); }),
    }));
    hands[s] = { h, L, hand, rest, chains };
  }

  // the hand's own directions, in the world: along the hand, along the knuckles, out of the palm
  function frame(H, a, along) {
    const U = along.clone(), A = a.clone().normalize();
    const N = new THREE.Vector3().crossVectors(U, A).multiplyScalar(H.hand).normalize();
    return { U, A, N };
  }

  return {
    PALM,
    length: s => hands[s].L,      // wrist to knuckles
    // Where the wrist must be, and the hand's turn, for the bar in this hand with the forearm
    // pointing `fore` (elbow to wrist). The hand points along the forearm, bent back by `ext`.
    hand(s, bar, fore, hold) {
      const H = hands[s], A = bar.a.clone().normalize();
      const F = fore.clone().addScaledVector(A, -fore.dot(A)).normalize();
      const N0 = frame(H, A, F).N;
      const U = F.clone().multiplyScalar(Math.cos(hold.ext * D)).addScaledVector(N0, -Math.sin(hold.ext * D));
      const { N } = frame(H, A, U);
      const wrist = bar.c.clone().addScaledVector(U, -hold.at * H.L).addScaledVector(N, -((hold.palm ?? PALM) + bar.r));
      const turn = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(U, A, N).multiply(H.rest));
      return { wrist, turn };
    },
    // Each joint closes until its bone, as thick as the finger, would push into the bar.
    // W: every bone's turn in the world, with this hand already placed (lifts.js keeps it).
    close(s, bar, W) {
      const H = hands[s], A = bar.a.clone().normalize();
      const gapTo = (p, q) => {       // from the bar's middle line to the segment p..q, seen end on
        const a = p.clone().sub(bar.c), b = q.clone().sub(bar.c);
        a.addScaledVector(A, -a.dot(A)); b.addScaledVector(A, -b.dot(A));
        const ab = b.clone().sub(a), t = Math.max(0, Math.min(1, -a.dot(ab) / Math.max(ab.lengthSq(), 1e-12)));
        return a.addScaledVector(ab, t).length();
      };
      const turn = new THREE.Quaternion(), worldTurn = new THREE.Quaternion(), tail = new THREE.Vector3();
      const touching = [];
      // the way the fingers go round the bar (from the palm toward the finger tips); the thumb goes the other way
      const U = rig.posHead[H.chains[1].bones[0]].clone().sub(rig.posHead[H.h]), N = bar.c.clone().sub(rig.posHead[H.h]);
      N.addScaledVector(A, -N.dot(A)); U.addScaledVector(A, -U.dot(A));
      const way = -Math.sign(new THREE.Vector3().crossVectors(N.multiplyScalar(-1), U).dot(A)) || 1;
      for (const c of H.chains) {
        let parent = W[H.h].clone(), head = rig.posHead[c.bones[0]].clone(), touched = false;
        c.bones.forEach((b, j) => {
          const seg = rig.tail[b].clone().sub(rig.head[b]), most = (c.thumb ? MOST.thumb : MOST.finger)[j], need = bar.r + c.thick[j] - SQUASH;
          if (c.thumb) {
            // pointed along the bar's curve: from where it starts, toward the point where its line would just
            // touch a circle round the bar as thick as the thumb (or straight round, if it starts that close)
            const out = head.clone().sub(bar.c); out.addScaledVector(A, -out.dot(A));
            const d = out.length(); out.normalize();
            const round = new THREE.Vector3().crossVectors(A, out).multiplyScalar(way);
            const dir = d > need ? out.clone().multiplyScalar(-Math.sqrt(1 - (need / d) ** 2)).addScaledVector(round, need / d)
              : round.clone().addScaledVector(out, Math.min(1, (need - d) / need));
            dir.normalize();
            const local = dir.applyQuaternion(parent.clone().invert());
            rig.q[b].setFromUnitVectors(seg.clone().normalize(), local);
            touched = true;
          } else {
            const at = deg => { turn.setFromAxisAngle(c.hinge[j], deg * D); worldTurn.copy(parent).multiply(turn); return tail.copy(seg).applyQuaternion(worldTurn).add(head); };
            const clear = deg => gapTo(head, at(deg)) >= need;
            // close in steps until the next would touch, then narrow it down
            let lo = -15, hi = null;
            if (clear(lo)) {
              for (let d = lo + 5; d <= most; d += 5) { if (clear(d)) lo = d; else { hi = d; break; } }
              if (hi !== null) { for (let k = 0; k < 6; k++) { const m = (lo + hi) / 2; if (clear(m)) lo = m; else hi = m; } touched = true; }
            } else touched = true;
            rig.q[b].setFromAxisAngle(c.hinge[j], (hi === null ? Math.min(lo, most) : lo) * D);
          }
          parent = parent.clone().multiply(rig.q[b]);
          head = seg.clone().applyQuaternion(parent).add(head);
        });
        touching.push(touched);
      }
      return touching;      // index, middle, ring, pinky, thumb: whether each one reached the bar
    },
  };
}
