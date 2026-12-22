"""The gym, cut into its pictures: python cut.py folder path/to/art

The folder is what scene.py leaves with LAYERS, for day and for bulb (gym.sh runs it all):
  rooms/<area>/<wall>/  the room behind one area, with one kind of wall (one connected gym, gym.py)
  spaces/<area>/        the shadows of one area, and each thing standing in it
Makes the rooms (art/room-<area>-<wall>-up.webp and so on), the shadows (art/shade-*.webp), every standing thing
in every metal (art/gym-*.webp), all again with -down for the dark gym, and the list for
app/gymplaces.js: where each picture sits, in meters from the spot he stands on."""
import sys, os, json, numpy as np, bpy
from PIL import Image, ImageFilter
from scipy import ndimage as ni
src, out = sys.argv[1:3]; TALL, FEET = 4.40, 3.05; only = os.environ.get('LOOKS', 'day bulb').split()
FAR = ('tree', 'preacher', 'calf', 'press', 'bag', 'kettle2', 'dumbbell2', 'cable', 'cables-left', 'cables-right', 'legs-left', 'legs-right', 'iron-left', 'iron-right', 'platform-left', 'platform-right')
def rd(p):
    i = bpy.data.images.load(os.path.abspath(p)); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)[::-1].copy()
def jump(a, t):
    e = np.zeros(a.shape, bool)
    for ax in (0, 1): d = np.abs(np.diff(a, axis=ax)) > t; s = [slice(None)] * 2; s[ax] = slice(0, -1); e[tuple(s)] |= d; s[ax] = slice(1, None); e[tuple(s)] |= d
    return e
fit = lambda a, h, w: np.pad(a[:2 * h, :2 * w], ((0, max(0, 2 * h - a.shape[0])), (0, max(0, 2 * w - a.shape[1])), (0, 0)), 'edge')      # rounding can lose a dot
lum = lambda c: c @ [.2126, .7152, .0722]
places = {}; KINDS = ('planks', 'brick', 'hall', 'concrete', 'tin'); SPACES = [d for d in ('rack', 'platform', 'cables', 'legs', 'iron') if os.path.isdir(f'{src}/spaces/{d}')]
COMES = dict(rack='planks', platform='hall', cables='brick', legs='tin', iron='concrete')      # the walls each place comes with, as in app/gym.js
SWATCH = dict(planks=('platform', -1.7), brick=('iron', -.8), hall=('iron', -.8), concrete=('platform', -1.7), tin=('platform', -1.7))      # a bare stretch of each kind of wall, for its small picture
for look in only:
    day = look == 'day'; tail = '' if day else '-down'; nm = 'up' if day else 'down'; have = lambda d: os.path.exists(f'{src}/{d}/{look}.done')
    W, H = json.load(open(f'{src}/rooms/rack/planks/{look}.json'))['size']; k = 2 * W / 2160
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; vig = 1 - (.16 if day else .5) * np.clip(np.hypot(xx * .8, yy * .75) - .45, 0, 1) ** 1.5
    def inked(C, A, N, v):      # the same hand as post.py: a little crisper, thin ink on the edges, a glow round what is bright
        C = np.clip(C + .55 * (C - ni.gaussian_filter(C, (1.1, 1.1, 0))), 0, None); depth = A[..., 2] * 12
        e = jump(A[..., 0], .002) | jump(depth, .05) | jump(N[..., 0], .16) | jump(N[..., 1], .16)
        L = ni.gaussian_filter((ni.distance_transform_edt(~e) <= (1.0 if day else 1.2) * k).astype(np.float32), .6) * np.clip(1.25 - (depth - 4) / 5.5, .25, 1)
        h, w = L.shape; L = L.reshape(h // 2, 2, w // 2, 2).mean((1, 3))[..., None] * (.30 if day else .45); C = C * (1 - L) + np.array((.12, .17, .24) if day else (.02, .008, .01)) * L
        b = np.clip(C - (.92 if day else .8), 0, None); C = C + (.25 if day else .5) * sum(ni.gaussian_filter(b, (x * W / 2000, x * W / 2000, 0)) for x in (12, 50))
        return np.clip(C * v[..., None], 0, 1)
    get = lambda d, n: [rd(f'{src}/{d}/{look}-{n}-{t}.png') for t in 'can']
    save = lambda a, m='RGB': Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8'), m); w = round(H * 2.594 / TALL); mid = (W // 2 - w // 2, 0, W // 2 - w // 2 + w, H)
    gain = np.ones((H, W)); total = 0; dimmed = {}
    def small(im, name, box, size): u = H / TALL; x, y, a, b = box; im.crop([round(v) for v in (W / 2 + x * u, y * u, W / 2 + (x + a) * u, (y + b) * u)]).resize(size, Image.LANCZOS).save(f'{out}/gym-{name}{tail}.webp', quality=74, method=6)      # for the strip on the Map
    def dim(a, G, lamps=False):      # the bulbs turned low, the corners left dark: one light for the room and everything in it
        if day: return a
        L = lum(a ** 2.2); gl = np.clip((L - .75) / .25, 0, 1)[..., None] if lamps else 0; b = a ** 2.2 * G[..., None] * [1.0, .93, .82]; return np.clip(b * (1 - gl * .8) + a ** 2.2 * [1, .86, .62] * gl * .8, 0, 1) ** (1 / 2.2)
    plains, gains = {}, {}
    for sp in SPACES:      # the room behind each area, in every kind of wall: its own kind first, which lights its things
        for wall in sorted(KINDS, key=lambda k: k != COMES[sp]):
            if not have(f'rooms/{sp}/{wall}'): continue
            C, A, N = get(f'rooms/{sp}/{wall}', 'room'); room = inked(C[..., :3], A, N, vig)
            if wall == COMES[sp]:
                plains[sp] = C[..., :3]; gains[sp] = np.ones((H, W))
                if not day: pool = ni.gaussian_filter(lum(room ** 2.2), W * .07); pool /= np.percentile(pool, 99.5); gains[sp] = .20 + .30 * np.clip(pool, 0, 1) ** .6
            im = save(dim(room, gains.get(sp, gain), True))
            if wall == COMES[sp]: dimmed[sp] = im
            if SWATCH[wall][0] == sp: small(im, f'wall-{wall}', (SWATCH[wall][1], 1.05, 1.0, 1.24), (150, 186))
            for end, pic in (('', im.crop(mid)), ('-wide', im)):
                if end: pic = pic.resize((2800, round(2800 * H / W)), Image.LANCZOS)
                f_ = f'{out}/room-{sp}-{wall}-{nm}{end}.webp'; pic.save(f_, quality=72 if not end else 50, method=6); total += os.path.getsize(f_); pic.resize((pic.width // 4, pic.height // 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3.8)).save(f'{out}/room-{sp}-{wall}-{nm}{end}-soft.webp', quality=70, method=6)
    print(look, 'walls', total // 1024, 'KB')
    for sp in SPACES:
        d = f'spaces/{sp}'; total = 0
        if not have(d): continue
        J = json.load(open(f'{src}/{d}/{look}.json')); q = rd(f'{src}/{d}/{look}-shade-c.png'); al = np.clip(q[..., 3:] * 1.05 - .02, 0, 1); q = np.dstack([dim(np.clip(q[..., :3], 0, 1) * vig[..., None], gains[sp]), al]); im = save(q, 'RGBA'); whole = dimmed[sp].copy().convert('RGBA'); whole.alpha_composite(im); stand = []
        for end, pic, width in (('', im.crop(mid), 740), ('-wide', im, 1600)): f_ = f'{out}/shade-{sp}{tail}{end}.webp'; pic.resize((width, round(width * pic.height / pic.width)), Image.LANCZOS).save(f_, quality=60, method=6, alpha_quality=70); total += os.path.getsize(f_)
        for name, bx in J['box'].items():
            if name in ('room', 'shade'): continue
            base = next((name[:-len(e)] for e in ('-chrome', '-gold', '-black') if name.endswith(e) and name[:-len(e)] in J['box'] and not os.path.exists(f'{src}/{d}/{look}-{name}-a.png')), name)
            c = rd(f'{src}/{d}/{look}-{name}-c.png'); a, n = (rd(f'{src}/{d}/{look}-{base}-{t}.png') for t in 'an'); h, w_ = c.shape[:2]; X, Y = round(bx[0] * W), H - round(bx[3] * H)
            al = c[..., 3:]; under = plains[sp][Y:Y + h, X:X + w_]; G = gains[sp][Y:Y + h, X:X + w_] * (1.25 if name.endswith(('-gold', '-chrome', '-black')) else 1)
            pic = dim(inked(under * (1 - al) + c[..., :3] * al, fit(a, h, w_), fit(n, h, w_), vig[Y:Y + h, X:X + w_]), G)
            ys, xs = np.nonzero(al[..., 0] > .02); t, b_, l_, r = max(0, ys.min() - 1), ys.max() + 2, max(0, xs.min() - 1), xs.max() + 2
            q = np.dstack([pic, al[..., 0]])[t:b_, l_:r]; X += l_; Y += t; far = name in FAR; p = save(q, 'RGBA'); stand.append((-J['y'][name], X, Y, p) if name == base else None)
            if far: p = p.resize((round(p.width * .9), round(p.height * .9)), Image.LANCZOS)      # only a wide screen shows the far ones
            f_ = f'{out}/gym-{name}{tail}.webp'; p.save(f_, quality=74 if not far else 60, method=6, alpha_quality=85); total += os.path.getsize(f_)
            u = TALL / H; places[name] = [round(float(v), 4) for v in ((X + q.shape[1] / 2 - W / 2) * u, Y * u, q.shape[1] * u, q.shape[0] * u, J['y'][name])]
        for _, X, Y, p in sorted((t for t in stand if t), key=lambda t: t[0]): whole.alpha_composite(p, (X, Y))
        whole.convert('RGB').save(f'{src}/{look}-{sp}.png'); small(whole, f'spot-{sp}', (-1.05, .98, 2.1, 2.60), (150, 186))
        print(look, sp, total // 1024, 'KB')
print('export const PLACES = {'); [print(f"  '{n}': {v},") for n, v in places.items()]; print('};')
