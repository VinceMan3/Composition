"""The gym, cut into its pictures: python cut.py folder path/to/art

The folder is what scene.py leaves with LAYERS=folder, once for day and once for bulb.
Makes the empty room (art/garage-*.webp), every standing thing in every metal
(art/gym-*.webp, and -down for the dark gym), and content for app/gymplaces.js:
where each picture sits, in meters from the spot he stands on."""
import sys, os, json, numpy as np, bpy
from PIL import Image, ImageFilter
from scipy import ndimage as ni
src, out = sys.argv[1:3]; TALL, FEET = 4.40, 3.05; only = os.environ.get('LOOKS', 'day bulb').split()
def rd(p):
    i = bpy.data.images.load(os.path.abspath(p)); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)[::-1].copy()
def jump(a, t):
    e = np.zeros(a.shape, bool)
    for ax in (0, 1): d = np.abs(np.diff(a, axis=ax)) > t; s = [slice(None)] * 2; s[ax] = slice(0, -1); e[tuple(s)] |= d; s[ax] = slice(1, None); e[tuple(s)] |= d
    return e
fit = lambda a, h, w: np.pad(a[:2 * h, :2 * w], ((0, max(0, 2 * h - a.shape[0])), (0, max(0, 2 * w - a.shape[1])), (0, 0)), 'edge')      # rounding can lose a dot
lum = lambda c: c @ [.2126, .7152, .0722]
SIZE = {}; places = {}
for look in only:
    J = json.load(open(f'{src}/{look}.json')); W, H = J['size']; k = 2 * W / 2160; day = look == 'day'; tail = '' if day else '-down'
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; vig = 1 - (.16 if day else .5) * np.clip(np.hypot(xx * .8, yy * .75) - .45, 0, 1) ** 1.5
    def inked(C, A, N, v):      # the same hand as post.py: a little crisper, thin ink on the edges, a glow round what is bright
        C = np.clip(C + .55 * (C - ni.gaussian_filter(C, (1.1, 1.1, 0))), 0, None); depth = A[..., 2] * 12
        e = jump(A[..., 0], .002) | jump(depth, .05) | jump(N[..., 0], .16) | jump(N[..., 1], .16)
        L = ni.gaussian_filter((ni.distance_transform_edt(~e) <= (1.0 if day else 1.2) * k).astype(np.float32), .6) * np.clip(1.25 - (depth - 4) / 5.5, .25, 1)
        h, w = L.shape; L = L.reshape(h // 2, 2, w // 2, 2).mean((1, 3))[..., None] * (.30 if day else .45); C = C * (1 - L) + np.array((.12, .17, .24) if day else (.02, .008, .01)) * L
        b = np.clip(C - (.92 if day else .8), 0, None); C = C + (.25 if day else .5) * sum(ni.gaussian_filter(b, (x * W / 2000, x * W / 2000, 0)) for x in (12, 50))
        return np.clip(C * v[..., None], 0, 1)
    get = lambda n: [rd(f'{src}/{look}-{n}-{t}.png') for t in 'can']
    C, A, N = get('room'); C = C[..., :3]
    # what things stand on is black, for nothing ever lights it: fill it from the floor around it
    f = H / 2510; l = lum(C); near = ni.median_filter(l[::4, ::4], size=max(3, int(60 * f))); near = np.kron(near, np.ones((4, 4)))[:H, :W]; near = np.pad(near, ((0, H - near.shape[0]), (0, W - near.shape[1])), 'edge')
    low = np.arange(H)[:, None] > H * (FEET - .42) / TALL; bad = low & (l < near * (.55 if day else .35)) & (l < (.35 if day else .10)); bad = ni.binary_dilation(ni.binary_opening(bad, iterations=1), iterations=max(1, int(5 * f)))
    good = (~bad).astype(float); g = lambda a: ni.gaussian_filter(a, 16 * f); fill = np.dstack([g(C[..., i] * good) for i in range(3)]) / np.maximum(g(good), .02)[..., None]; m = ni.gaussian_filter(bad.astype(float), 2 * f)[..., None]; C = C * (1 - m) + fill * m
    room = inked(C, A, N, vig); full = room.copy(); cuts = {}
    for name, bx in J['box'].items():
        if name == 'room': continue
        base = next((name[:-len(e)] for e in ('-chrome', '-gold', '-black') if name.endswith(e) and name[:-len(e)] in J['box'] and not os.path.exists(f'{src}/{look}-{name}-a.png')), name)
        c = rd(f'{src}/{look}-{name}-c.png'); a, n = (rd(f'{src}/{look}-{base}-{t}.png') for t in 'an'); h, w = c.shape[:2]; X, Y = round(bx[0] * W), H - round(bx[3] * H)
        al = c[..., 3:]; under = C[Y:Y + h, X:X + w]; pic = inked(under * (1 - al) + c[..., :3] * al, fit(a, h, w), fit(n, h, w), vig[Y:Y + h, X:X + w])
        ys, xs = np.nonzero(al[..., 0] > .02); t, b_, l_, r = max(0, ys.min() - 1), ys.max() + 2, max(0, xs.min() - 1), xs.max() + 2
        cuts[name] = (np.dstack([pic, al[..., 0]])[t:b_, l_:r], X + l_, Y + t)
    order = sorted((n for n in cuts if n in ('rack', 'bar', 'plates', 'bells', 'bench', 'kettle', 'dumbbell', 'cup', 'gloves', 'photo', 'rope', 'tree', 'preacher', 'calf', 'press', 'bag', 'kettle2', 'dumbbell2')), key=lambda n: -J['y'][n])
    for n in order: q, X, Y = cuts[n]; h, w = q.shape[:2]; full[Y:Y + h, X:X + w] = full[Y:Y + h, X:X + w] * (1 - q[..., 3:]) + q[..., :3] * q[..., 3:]
    if not day:      # the bulbs turned low, the corners left dark (dim.py): one light for the room and everything in it
        l = lum(full ** 2.2); pool = ni.gaussian_filter(l, W * .07); pool /= np.percentile(pool, 99.5); gain = .20 + .30 * np.clip(pool, 0, 1) ** .6
        def dim(a, G): L = lum(a ** 2.2); gl = np.clip((L - .75) / .25, 0, 1)[..., None] if G.size == gain.size else 0; b = a ** 2.2 * G[..., None] * [1.0, .93, .82]; return np.clip(b * (1 - gl * .8) + a ** 2.2 * [1, .86, .62] * gl * .8, 0, 1) ** (1 / 2.2)
        room, full = dim(room, gain), dim(full, gain); cuts = {n: (np.dstack([dim(q[..., :3], gain[Y:Y + q.shape[0], X:X + q.shape[1]] * (1.25 if n.endswith(('-gold', '-chrome', '-black')) else 1)), q[..., 3]]), X, Y) for n, (q, X, Y) in cuts.items()}
    save = lambda a, m='RGB': Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8'), m)
    save(full).save(f'{src}/{look}-full.png'); im = save(room); w = round(H * 2.594 / TALL); nm = 'up' if day else 'down'
    for end, pic in (('', im.crop((W // 2 - w // 2, 0, W // 2 - w // 2 + w, H))), ('-wide', im)):
        if end: pic = pic.resize((2800, round(2800 * H / W)), Image.LANCZOS)
        pic.save(f'{out}/garage-{nm}{end}.webp', quality=72 if not end else 58, method=6); pic.resize((pic.width // 4, pic.height // 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3.8)).save(f'{out}/garage-{nm}{end}-soft.webp', quality=70, method=6)
    total = 0
    for n, (q, X, Y) in cuts.items():
        far = n in ('tree', 'preacher', 'calf', 'press', 'bag', 'kettle2', 'dumbbell2'); p = save(q, 'RGBA')
        if far: p = p.resize((round(p.width * .81), round(p.height * .81)), Image.LANCZOS)      # only a wide screen shows these
        f_ = f'{out}/gym-{n}{tail}.webp'; p.save(f_, quality=78 if not far else 64, method=6, alpha_quality=88); total += os.path.getsize(f_)
        u = TALL / H; places[n] = [round(v, 4) for v in ((X + q.shape[1] / 2 - W / 2) * u, Y * u, q.shape[1] * u, q.shape[0] * u, J['y'][n])]
    print(look, len(cuts), 'things', total // 1024, 'KB')
print('export const PLACES = {'); [print(f"  '{n}': {v},") for n, v in places.items()]; print('};')
