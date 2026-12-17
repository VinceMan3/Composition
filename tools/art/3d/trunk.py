"""One soft-tissue surface for the trunk.

The model's chest, back and stomach are separate thin sheets: in a pose they
pull apart, and nothing lies over them, so the figure reads as a bare muscle
model. This wraps the whole trunk (chest, lats, back, ribs, obliques, abs) in a
single closed skin, a few millimeters of soft tissue filling the gaps, then
sculpts what a very lean bodybuilder shows: the abs in their blocks, the line
down the middle, the edge beside them, the fingers of the serratus.

    t = make(meshes)      # a dict of:
      V, F    points and triangles
      meshes  {name: (points, triangles)} in world meters (z up, facing -y)
      part    each point's part name ('' for none)
      piece   each point's piece name: a pencil line is drawn where two pieces meet,
              so the trunk is all one; light and shadow separate it, as on skin
      reach   0..1: how far the point belongs to a muscle that crosses to the arm
              (chest, lats, teres major), fading out around them
      delt    0..1: the same for the delts
      pop     how raised the sculpted blocks and fingers are, for the squeeze
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

H = 0.0034                      # the wrap's grid, meters
LO, HI = np.array([-0.33, -0.185, 0.80]), np.array([0.33, 0.185, 1.50])

# pieces the wrap replaces (they are taken out of the model), by part
REPLACED = {
    'Clavicular head of pectoralis major muscle': 'chest-upper',
    'Sternocostal head of pectoralis major muscle': 'chest-middle',
    '(Abdominal part of pectoralis major muscle)': 'chest-lower',
    'Latissimus dorsi muscle': 'lats', 'Teres major muscle': 'teres-major',
    'Rectus abdominis muscle': 'abs', 'Linea alba': 'abs', 'Pyramidalis muscle': 'abs',
    'External abdominal oblique muscle': 'external-oblique', 'Internal abdominal oblique muscle': None,
    'Transversus abdominis muscle': None, 'Serratus anterior muscle': 'serratus',
    'Iliocostalis lumborum muscle': 'lower-back', 'Longissimus thoracis muscle': 'lower-back',
    'Iliocostalis thoracis muscle': 'lower-back', 'Spinalis thoracis muscle': 'lower-back',
    'Clavicular part of deltoid muscle': 'front-delts', 'Acromial part of deltoid muscle': 'side-delts',
    'Scapular spinal part of deltoid muscle': 'rear-delts',
    'Infraspinatus muscle': 'infraspinatus', 'Teres minor muscle': 'teres-minor',
    'Ascending part of trapezius muscle': 'traps-upper', 'Transverse part of trapezius muscle': 'traps-middle',
    'Descending part of trapezius muscle': 'traps-lower',
    'Rhomboid major muscle': 'rhomboids', 'Rhomboid minor muscle': 'rhomboids',
}
# deep things that only fill the inside
FILL = ('rib.', 'rib', 'Vertebra', 'sternum', 'Xiphoid', 'Scapula', 'intercostal', 'Sacrum', 'Hip bone', 'Psoas', 'Iliacus',
        'Quadratus lumborum', 'Multifidus', 'Subscapularis', 'Pectoralis minor', 'Supraspinatus', 'Subclavius', 'Clavicle', 'thoracis', 'Coracobrachialis', 'Humerus')


def base(n):
    return n.rsplit('.', 1)[0] if n.rsplit('.', 1)[-1] in ('l', 'r') else n


def inside(name):
    """Pieces wholly inside the wrap: they can never be seen again, so they go too."""
    return 'Vertebra C' not in name and not any(k in name for k in ('Humerus', 'Coracobrachialis', 'Hip bone', 'Sacrum', 'Psoas', 'Iliacus')) and any(k in name for k in FILL)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def samples(P, T, step=0.0016, rng=np.random.default_rng(4)):
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = np.maximum(1, np.ceil(area / step ** 2)).astype(int)
    i = np.repeat(np.arange(len(T)), n)
    u, v = rng.random(len(i)), rng.random(len(i))
    f = u + v > 1
    u[f], v[f] = 1 - u[f], 1 - v[f]
    return np.vstack([P, a[i] + u[:, None] * (b[i] - a[i]) + v[:, None] * (c[i] - a[i])])


def wrap(near, r):
    """The solid inside a ball of radius r rolled over the points (near = distance to them)."""
    lab, _ = ndi.label(near > r)
    out = lab == lab[0, 0, 0]
    return ndi.distance_transform_edt(~out).astype(np.float32) * H      # how deep inside the rolled surface + r


def make(meshes):
    import skimage.measure
    shape = np.ceil((HI - LO) / H).astype(int) + 1
    occ = np.zeros(shape, bool)
    surf = {}                                   # part -> sample points, for the labels
    for name, (P, T) in meshes.items():
        b = base(name)
        rep = b in REPLACED
        if not rep and not any(k in name for k in FILL):
            continue
        S = samples(P.astype(np.float64), T)
        if b in ('Humerus', 'Coracobrachialis muscle'):
            S = S[S[:, 2] > 1.305]               # only the top, inside the shoulder
        if b == 'Hip bone':
            S = S[(S[:, 2] > 0.885) | (np.abs(S[:, 0]) > 0.075)]   # the groin stays as it was
        S = S[((S > LO + 0.02) & (S < HI - 0.02)).all(1)]
        if not len(S):
            continue
        i = np.round((S - LO) / H).astype(int)
        occ[i[:, 0], i[:, 1], i[:, 2]] = True
        if rep and REPLACED[b]:
            surf.setdefault(REPLACED[b], []).append(S)
    occ |= occ[::-1]                            # the two sides exactly alike
    near = ndi.distance_transform_edt(~occ).astype(np.float32) * H
    # a fine wrap keeps the muscles' shapes; a wide one fills the body behind them
    fine = wrap(near, 0.008) - 0.008
    X, Y, Z = np.meshgrid(*[LO[k] + np.arange(shape[k]) * H for k in range(3)], indexing='ij', sparse=True)
    wide = wrap(near, 0.030) - 0.030 - 0.009
    wide = np.where(np.abs(X) < 0.115, wide, -0.02)
    # a middle one closes the hollow of the armpit and the groin, so nothing shows through them
    mid = wrap(near, 0.024) - 0.024 - 0.004
    pit = (np.abs(X) > 0.095) & (np.abs(X) < 0.200) & (Z > 1.275) & (Z < 1.37)
    groin = (np.abs(X) < 0.115) & (Z < 0.93) & (Y < 0.02)
    wide = np.maximum(wide, np.where(pit | groin, mid, -0.02))
    # below zero is outside: give the outside its own distance so the surface can be smoothed
    def signed(d):
        inside = d > 0
        return np.where(inside, ndi.distance_transform_edt(inside), -ndi.distance_transform_edt(~inside)).astype(np.float32) * H
    sd = signed(np.maximum(fine, wide))
    # soft tissue: light everywhere, more over the stomach and flanks
    s1, s2 = ndi.gaussian_filter(sd, 1.25), ndi.gaussian_filter(sd, 3.0)
    belly = 1 - smoothstep(1.10, 1.19, Z)
    sd = s1 * (1 - belly) + s2 * belly
    V, F, _, _ = skimage.measure.marching_cubes(sd, 0.0, spacing=(H,) * 3)
    V = V + LO
    F = F[:, ::-1]
    # keep the one big piece
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    A = sp.coo_matrix((np.ones(len(F) * 3), (F.ravel(), np.roll(F, 1, 1).ravel())), shape=(len(V),) * 2).tocsr()
    _, comp = connected_components(A, directed=False)
    keep = comp == np.bincount(comp).argmax()
    idx = np.cumsum(keep) - 1
    F = idx[F[keep[F].all(1)]]
    V = V[keep]
    # outward normals?
    vol = np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum()
    if vol < 0:
        F = F[:, ::-1]
    L = links(V, F)
    V = fair(V, L, 14)
    surf = {k: np.vstack(v) for k, v in surf.items()}
    V, pop = sculpt(V, F, L, surf)
    part, hot, kind = label(V, F, L, surf)
    V = separate(V, F, L, part)
    reach = np.isin(part, ['chest-upper', 'chest-middle', 'chest-lower', 'lats', 'teres-major']).astype(np.float64)
    for _ in range(40):
        reach = 0.4 * reach + 0.6 * (L @ reach)
    delt = np.isin(part, ['front-delts', 'side-delts', 'rear-delts']).astype(np.float64)
    for _ in range(25):
        delt = 0.4 * delt + 0.6 * (L @ delt)
    V, F, kind, extra = clean_borders(V, F, hot, kind, np.c_[reach, delt, pop])
    part = np.array(list(surf) + [''])[kind]
    return dict(V=V, F=F, part=part, piece=np.full(len(V), 'Trunk'), reach=extra[:, 0], delt=extra[:, 1], pop=extra[:, 2])


def links(V, F):
    import scipy.sparse as sp
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(V),) * 2).tocsr()
    A.data[:] = 1
    d = np.asarray(A.sum(1)).ravel()
    return sp.diags(1 / np.maximum(d, 1)) @ A


def fair(V, L, n, a=0.5, b=-0.53):
    """Smooth without shrinking (Taubin)."""
    for _ in range(n):
        V = V + a * (L @ V - V)
        V = V + b * (L @ V - V)
    return V


def normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], n)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


# ---------- what shows through very lean skin ----------
# Heights are meters above the floor, for the standing figure (1.70 m).
BLOCKS = [0.905, 1.040, 1.096, 1.152, 1.214]     # the edges of the abs' rows, bottom to top


def half_width(z):
    """How far out the abs reach at a height."""
    return np.interp(z, [0.86, 0.90, 0.96, 1.04, 1.12, 1.20, 1.25], [0.018, 0.034, 0.053, 0.063, 0.068, 0.073, 0.076])


def sculpt(V, F, L, surf):
    N = normals(V, F)
    for _ in range(25):                             # push along the body's overall shape
        N = L @ N
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]
    front = smoothstep(0.15, 0.55, -N[:, 1])
    side = smoothstep(0.35, 0.75, np.abs(N[:, 0]))
    back = smoothstep(0.25, 0.65, N[:, 1])
    d = np.zeros(len(V))
    # the abs: rows of blocks, the rows
    # bowing up a little toward the sides, and not quite level left to right, as on real people
    zz = z - 0.16 * x + 1.2 * x ** 2 + np.where(V[:, 0] > 0, 0.0025, -0.0025) * smoothstep(0.0, 0.02, x)
    hw = half_width(z)
    u = np.clip((x - 0.0035) / (hw - 0.0035), 0, 1.0)
    across = 1 - np.abs(2 * u ** 0.92 - 1) ** 2.5
    for k in range(len(BLOCKS) - 1):
        a, b = BLOCKS[k], BLOCKS[k + 1]
        v = (zz - a) / (b - a)
        inside = (v > 0) & (v < 1) & (x < hw)
        up = 1 - np.abs(2 * np.clip(v, 0, 1) - 1) ** (2.5 if k else 2.2)
        d += inside * front * across * up * [0.0046, 0.0074, 0.0084, 0.0076][k]
    pop = np.clip(d / 0.009, 0, 1)
    stomach = smoothstep(0.87, 0.92, z) * (1 - smoothstep(1.20, 1.24, z)) * front
    # the line down the middle, and the edge where the abs meet the obliques
    d -= 0.0030 * np.exp(-(x / 0.0045) ** 2) * stomach
    d -= 0.0045 * np.exp(-((x - hw - 0.004) / 0.008) ** 2) * stomach * smoothstep(0.93, 0.98, z)
    # the split between the chest's two sides
    d -= 0.0028 * np.exp(-(x / 0.0060) ** 2) * front * smoothstep(1.225, 1.25, z) * (1 - smoothstep(1.35, 1.395, z))
    # the navel
    d -= 0.0055 * np.exp(-(x / 0.0050) ** 2 - ((z - 1.020) / 0.0065) ** 2) * front
    # the belt: a groove from the point of the hip down to the groin
    t = np.clip((z - 0.865) / (0.985 - 0.865), 0, 1)
    d -= 0.0055 * np.exp(-((x - (0.036 + 0.088 * t ** 0.85)) / 0.0085) ** 2) * front * smoothstep(0.86, 0.885, z) * (1 - smoothstep(0.965, 0.995, z))
    # the obliques roll over the hip
    d += 0.0060 * np.exp(-((z - 1.030) / 0.030) ** 2) * smoothstep(0.075, 0.105, x) * (1 - back)
    # the serratus: fingers along the ribs, pointing forward and down
    s = z - 0.50 * (y + 0.02)
    ribs = smoothstep(1.105, 1.135, z) * (1 - smoothstep(1.235, 1.262, z)) * smoothstep(0.086, 0.104, x)
    ribs *= smoothstep(-0.088, -0.066, y) * (1 - smoothstep(-0.012, 0.010, y))
    wave = np.sin((s - 1.10) * 2 * np.pi / 0.037 + 22 * (y + 0.04))
    d += 0.0030 * ribs * wave
    pop = pop + ribs * np.clip(wave, 0, 1)
    # the lower back: two columns beside the spine
    low = smoothstep(0.93, 0.97, z) * (1 - smoothstep(1.12, 1.22, z)) * back
    d += 0.0060 * np.exp(-((x - 0.031) / 0.017) ** 2) * low
    d -= 0.0050 * np.exp(-(x / 0.0075) ** 2) * low
    # the valley of the spine between the traps
    d -= 0.0042 * np.exp(-(x / 0.0085) ** 2) * back * smoothstep(1.16, 1.22, z) * (1 - smoothstep(1.38, 1.43, z))
    d += 0.0030 * np.exp(-((x - 0.030) / 0.014) ** 2) * back * smoothstep(1.18, 1.24, z) * (1 - smoothstep(1.34, 1.40, z))
    # the lats: thick at the outer edge, under the arm
    from scipy.spatial import cKDTree as KD
    dl, _ = KD(surf['lats']).query(V, k=1, workers=-1)
    wing = 1 - smoothstep(0.004, 0.016, dl)
    d += 0.0065 * wing * smoothstep(0.105, 0.150, x) * smoothstep(1.10, 1.18, z) * (1 - smoothstep(1.28, 1.335, z))
    for _ in range(2):
        d = 0.5 * d + 0.5 * (L @ d)
    V = V + N * d[:, None]
    return fair(V, L, 3), pop


GROUPS = {'chest-upper': 'chest', 'chest-middle': 'chest', 'chest-lower': 'chest', 'lats': 'lats', 'teres-major': 'teres',
          'traps-upper': 'traps', 'traps-middle': 'traps', 'traps-lower': 'traps', 'rhomboids': 'rhomboids',
          'front-delts': 'front', 'side-delts': 'side', 'rear-delts': 'rear', 'infraspinatus': 'scapula', 'teres-minor': 'scapula', 'lower-back': 'lats'}   # muscles of one group run into each other; a groove is cut between groups


def label(V, F, L, surf):
    names = list(surf)
    D = np.stack([cKDTree(surf[k]).query(V, k=1, workers=-1)[0] for k in names], 1)
    at = {k: i for i, k in enumerate(names)}
    x, z, N = np.abs(V[:, 0]), V[:, 2], normals(V, F)
    for _ in range(6):
        N = L @ N
    best = D.copy()
    # the sheets over these are thin: the muscle under them is what shows
    best[:, at['abs']] = 9
    best[:, at['rhomboids']] = 9
    best[:, at['lower-back']] = 9
    lab = best.argmin(1)
    traps = np.isin(lab, [at['traps-middle'], at['traps-lower']])
    # the rhomboids: between the lower traps and the shoulder blade
    lab[traps & (D[:, at['rhomboids']] < 0.036) & (x > 0.030 + 0.25 * (z - 1.27)) & (z < 1.372) & (z > 1.275)] = at['rhomboids']
    inabs = (N[:, 1] < -0.25) & (x < half_width(z) + 0.003) & (z > 0.855) & (z < 1.222)
    chest = np.isin(lab, [at['chest-upper'], at['chest-middle'], at['chest-lower']])
    lab[inabs & ~chest] = at['abs']
    # the stomach wall belongs to the obliques; no rib or hip bone shows there
    # the serratus shows between the chest and the lat, the teres major along the top of the lat
    ribs = np.isin(lab, [at['external-oblique'], at['serratus']]) & (x > 0.088) & (V[:, 1] > -0.072) & (z - 0.5 * (V[:, 1] + 0.03) > 1.150)
    lab[ribs] = at['serratus']
    # (the rear delt and the lat cover much of these; what shows of them is a band between the two)
    blade = (N[:, 1] > 0.10) & (D[:, at['rear-delts']] > 0.0035) & (z > 1.258) & (x > 0.088)
    blade &= np.isin(lab, [at[k] for k in ('lats', 'rear-delts', 'infraspinatus', 'teres-minor', 'teres-major')])
    three = [at['infraspinatus'], at['teres-minor'], at['teres-major']]
    near = D[:, three] - np.array([0, 0.011, 0.004])      # the narrow ones get a little more room
    show = blade & (near.min(1) < 0.022)
    lab[show] = np.array(three)[near.argmin(1)][show]
    # the lower back: two columns that narrow to a point going up
    lower = (N[:, 1] > 0.3) & (z > 0.880) & (x < 0.056 * np.clip((1.185 - z) / 0.13, 0, 1) ** 0.6)
    lab[lower] = at['lower-back']
    none = (D.min(1) > 0.018) & ~ribs
    hot = np.zeros((len(V), len(names) + 1), np.float32)
    hot[np.arange(len(V)), np.where(none, len(names), lab)] = 1
    for _ in range(22):                             # smooth borders
        hot = 0.4 * hot + 0.6 * (L @ hot)
    lab = hot.argmax(1)
    part = np.array(names + [''])[lab]
    return part, hot, lab


def clean_borders(V, F, hot, kind, extra):
    """Cuts the triangles that straddle two parts along the smooth line between them, so a
    picked muscle's red ends in a clean edge instead of saw teeth. A triangle belongs to
    the part of its last point (that is how the drawing reads it), so each piece ends on
    a point of its own part."""
    tri = kind[F]
    two = np.array([len(set(t)) for t in tri]) == 2
    new_v, new_x, new_k, made, out = [], [], [], {}, []

    def cut(i, j):
        key = (min(i, j), max(i, j))
        if key not in made:
            i, j = key
            a = hot[i, kind[i]] - hot[i, kind[j]]
            b = hot[j, kind[j]] - hot[j, kind[i]]
            t = np.clip(a / max(a + b, 1e-9), 0.08, 0.92)
            made[key] = len(V) + len(new_v)
            new_v.append(V[i] + t * (V[j] - V[i]))
            new_x.append(extra[i] + t * (extra[j] - extra[i]))
            new_k.append(kind[i])
        return made[key]

    for f in F[two]:
        k = kind[f]
        lone = 0 if k[1] == k[2] else 1 if k[0] == k[2] else 2
        a, b, c = np.roll(f, -lone)
        p, q = cut(a, b), cut(a, c)
        out += [(p, q, a), (q, p, b), (q, b, c)]
    return (np.vstack([V, new_v]), np.vstack([F[~two], out]), np.r_[kind, new_k], np.vstack([extra, new_x]))


def separate(V, F, L, part):
    """A soft groove where one muscle group meets the next, instead of a drawn line."""
    g = np.array([GROUPS.get(p, 'body') for p in part])
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    soft = {('rhomboids', 'traps'), ('scapula', 'teres')}       # these meet in a fainter groove
    faint = np.zeros(len(V))
    border = np.zeros(len(V), bool)
    bare = part == ''
    cross = (g[e[:, 0]] != g[e[:, 1]]) & ~bare[e[:, 0]] & ~bare[e[:, 1]]
    border[e[cross].ravel()] = True
    for i, j in e[cross]:
        if tuple(sorted((g[i], g[j]))) in soft:
            faint[[i, j]] = 1
    dist, who = cKDTree(V[border]).query(V, k=1, workers=-1)
    faint = faint[np.where(border)[0]][who]
    for _ in range(12):
        faint = 0.5 * faint + 0.5 * (L @ faint)
        dist = 0.5 * dist + 0.5 * (L @ dist)            # no stair steps along the border
    N = normals(V, F)
    for _ in range(10):
        N = L @ N
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    # down in the groove, and a little fuller just beside it
    d = -0.0034 * np.exp(-(dist / 0.0050) ** 2) + 0.0016 * np.exp(-((dist - 0.016) / 0.009) ** 2)
    d *= (V[:, 2] > 0.95) * (1 - 0.45 * faint)
    return fair(V + N * d[:, None], L, 2)
