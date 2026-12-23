"""His posing trunks: snug, tight cloth, made from the shape of his own hips.

  sew(hips)     sculpt.py calls this: the pelvis as a volume -> the cloth, saved in rest.trunks.npz
  inside(r)     how far inside the trunks' edge a spot is, in meters (less than 0 is bare skin)

The first model of him is open at the front of the pelvis and hollow behind it, so the cloth is
not laid on the skin as it is: the pelvis is closed and filled first, then the cloth lies about
3 mm off that, tight across the hollows, with a piece between his legs. live.py gives the cloth
the bones and the squeeze of the skin under it, and has the skin beside the edge move just as the
cloth does, so the two never part.

The cloth goes on a little past its edge on purpose. The app draws the edge itself, point by point
and freshly in every pose (inTrunks in app/figure/figure3d.js): trunks barely stretch, so when he
bends they keep their cut and more of him shows. The lines in waist() and legs() are therefore in
both places: change one, change the other. The app also slims the cut to a narrow V when
his legs bend or open, and draws the skin that comes free on this same surface, in skin color. r is measured on him standing: x to his left, y up,
z forward, in meters."""
import numpy as np
from scipy import ndimage as ni

ease = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))
front = lambda r: ease((r[..., 2] + .085) / .15)                 # 1 in front, 0 behind
over = lambda x, a, b, p: np.clip((x - a) / b, 0, 1.3) ** p

def waist(r):       # the waistband: it dips at the front and curves up over the hips, a little lower again behind
    ax = np.sqrt(r[..., 0] ** 2 + .015 ** 2) - .015
    return front(r) * (.931 + .046 * over(ax, 0, .15, 1.35)) + (1 - front(r)) * (.958 + .019 * over(ax, 0, .15, 1.2))
def legs(r):        # the leg openings: a piece runs between his legs, wider behind, and they are cut high on the hip
    ax = np.sqrt(r[..., 0] ** 2 + .006 ** 2)
    return front(r) * (.781 + .160 * over(ax, .020, .130, .94)) + (1 - front(r)) * (.783 + .155 * over(ax, .044, .106, 1.0))
PAST = .012        # the cloth goes on this far past its edge, and the app cuts it, point by point, as he moves
def inside(r):
    return np.where(np.abs(r[..., 0]) < .26, np.minimum(r[..., 1] - legs(r), waist(r) - r[..., 1]), -1.)

def sew(H, out, tris=34000):
    import fast_simplification as fs
    from skimage import measure
    body, vx, tp, Rp = H['body'].astype(np.float32), float(H['vx']), H['tp'], H['Rp']
    org = H['z0'] * vx + H['lo']
    g = np.stack(np.meshgrid(*[np.arange(n) for n in body.shape], indexing='ij'), -1) * vx + org
    h = (g - tp) @ Rp; c = inside(h)
    # close the pelvis: bridge what is open by up to 5 cm, fill the hollow
    pad = 14; solid = np.pad(body > 0, pad, mode='edge')
    ball = lambda s, k: ni.distance_transform_edt(~s) <= k
    k = .026 / vx; big = ball(solid, k); shut = ni.distance_transform_edt(big) > k
    shut = shut[(slice(pad, -pad),) * 3] & (h[..., 1] > .838) | (body > 0); shut = ni.binary_fill_holes(shut)      # (not the gap between his legs, which is lower)
    d = ((ni.distance_transform_edt(shut) - ni.distance_transform_edt(~shut)) * vx).astype(np.float32)
    # the skin as it is where it is skin, the filled shape where it was open
    real = np.where(np.abs(d) < .004, body, d); real = np.maximum(np.minimum(body, .03), np.where(d > .004, d, -1)); real = np.where(real < 0, np.maximum(real, np.minimum(d, 0) - .0006), real)
    tight = ni.gaussian_filter(np.clip(d, -.03, .03), 4.0)      # pulled smooth over the muscle
    e = ease((c + .004) / .024); gap = .0017 + .0013 * ease(c / .012)
    skin = ni.gaussian_filter(np.clip(real, -.03, .03), 1.0)
    soft = np.maximum(skin + gap, e * tight + (1 - e) * skin + gap)
    # a natural, modest front: a rounded pouch, joined softly to the cloth round it
    x, y, z = h[..., 0], h[..., 1], h[..., 2]
    mid = (np.abs(x) < .012) & (np.abs(y - .872) < .004) & (soft > 0); zf = z[mid].max()      # how far forward the cloth is there
    low = ease((.862 - y) / .055)      # it hangs low, and gets slimmer and flatter toward the bottom
    q = np.sqrt((x / (.036 - .012 * low)) ** 2 + ((y - .843) / .046) ** 2 + ((z - (zf - .013)) / (.028 - .006 * low)) ** 2) + 1e-6
    pouch = np.maximum((1 - q) * .037, -.03); k = .024
    m = np.clip(.5 + .5 * (pouch - soft) / k, 0, 1); soft = soft * (1 - m) + pouch * m + k * m * (1 - m)
    # the folds, as detail on the surface: fanning from where the cloth is pulled, and gathered at the hip
    ax = np.abs(x); f = front(h); deep = ease((c - .006) / .012)
    for cy, w, fq, am in ((.815, f, 15, .0011), (.805, 1 - f, 11, .0008)):
        th = np.arctan2(y - cy, ax + .004); r = np.hypot(y - cy, ax)
        soft = soft + deep * w * am * np.sin(th * fq + 2.2 * np.sin(r * 38) + 1.3 * np.sign(x) * np.sin(r * 21)) * np.exp(-((r - .085) / .045) ** 2)
    soft = soft + .0006 * deep * np.sin((y - .012 * np.cos(x * 30)) * 430 + 4 * np.sin(x * 26)) * np.exp(-((ax - .138) / .026) ** 2)
    soft = ni.gaussian_filter(soft, 1.0)
    V, F, _, _ = measure.marching_cubes(soft.astype(np.float32), 0)
    V = (V * vx + org).astype(np.float32); F = F.astype(np.uint32)
    near = inside((V - tp) @ Rp) > -.022; F = F[near[F].all(1)]
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    lb = connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), shape=(len(V),) * 2), directed=False)[1]
    F = F[lb[F[:, 0]] == np.bincount(lb[F[:, 0]]).argmax()]; u, i = np.unique(F, return_inverse=True); V, F = V[u], i.reshape(-1, 3).astype(np.uint32)
    print('cloth', len(V), len(F))
    if len(F) > tris: V, F = fs.simplify(V, F, target_count=tris, agg=2); F = F.astype(np.int64)
    grad = np.stack(np.gradient(soft), -1)
    def out_of(P):
        q = ((P - org) / vx).T; n = -np.stack([ni.map_coordinates(grad[..., a], q, order=1) for a in range(3)], 1); return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
    c3 = inside((V - tp) @ Rp); F = F[(c3[F] > -PAST).any(1)]
    u, i = np.unique(F, return_inverse=True); V, F, c3 = V[u].astype(float), i.reshape(-1, 3), c3[u]
    # face out
    N = out_of(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (fn * N[F[:, 0]]).sum() < 0: F = F[:, ::-1]
    np.savez(out, V=V, F=F, N=N, cut=c3, fill=d, org=org, vx=vx, tp=tp, Rp=Rp)
    print('sewn', len(V), len(F))

if __name__ == '__main__':
    sew(np.load('rest.hips.npz'), 'rest.trunks.npz')
