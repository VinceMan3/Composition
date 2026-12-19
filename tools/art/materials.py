"""What the stickers are made of. Takes a flat drawing (twice the size it ends up)
and makes it enamel, cloth or card, under the same light as the garage: up and to
the left. Used by badges.py.

  enamel  a pin: gold and silver lines standing up, glossy color poured between
  cloth   a patch: every color stitched, with an overlocked edge
  card    a ticket or a seal: thick stock with the printing pressed into it
  sign    a painted steel sign, bolted on"""
import numpy as np
from scipy import ndimage as nd

LIGHT = np.array([-.5, -.62, .6]); LIGHT /= np.linalg.norm(LIGHT)
G = nd.gaussian_filter
hexes = lambda *cs: np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)


def lit(h, steep=1.):
    """How much light each spot gets (0 to 1, flat is .6), and the glint."""
    gy, gx = np.gradient(h * steep)
    n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    half = LIGHT + [0, 0, 1]; half /= np.linalg.norm(half)
    return np.clip(n @ LIGHT, 0, 1), np.clip(n @ half, 0, 1) ** 40


def near(rgb, colors):
    """For each spot, which of these colors it is closest to."""
    return np.argmin(((rgb[:, :, None] - colors[None, None]) ** 2).sum(-1), -1)


def grain(shape, size, seed=3):
    g = G(np.random.default_rng(seed).normal(size=shape), size); return g / g.std()


def mix(a, b, k): return a + (b - a) * k[..., None]


def enamel(rgb, a, raised, metal, flat):
    """raised and flat: the colors that are metal, and the ones that are poured; metal: what each raised color becomes."""
    H, W = a.shape; yy, xx = np.mgrid[:H, :W]; inside = a > .5
    which = near(rgb, np.concatenate([raised, flat])); up = (which < len(raised)) & inside
    m = G(up.astype(np.float32), .9)
    h = G(up.astype(np.float32), 2.2) * 7
    edge = nd.distance_transform_edt(inside); h += np.sqrt(np.clip(edge, 0, 10) / 10) * 9          # the rim rolls over
    shade, glint = lit(h)
    # polished metal picks up the room in soft bands
    band = .5 + .5 * np.sin((yy * .9 + xx * .35) / H * 17 + G(grain((H, W), 14), 6) * 2)
    tint = metal[np.clip(which, 0, len(raised) - 1)]; tint = np.stack([G(tint[..., i], 1) for i in range(3)], -1)
    met = tint * (.42 + .82 * shade + .16 * band)[..., None] + 190 * glint[..., None] * .75
    # the poured color: deeper in the middle, dark where the wall shades it, glossy on top
    col = rgb.copy(); col[up] = 0; w = G((~up & inside).astype(np.float32), 5)
    fill = np.stack([G(col[..., i], 5) / np.maximum(w, .02) for i in range(3)], -1); col[up] = fill[up]
    wall = nd.shift(G(up.astype(np.float32), 4), (7, 6), order=1)
    back = nd.shift(G(up.astype(np.float32), 3), (-4, -3), order=1)
    col = col * (.97 - .5 * np.clip(wall - m, 0, 1) + .22 * np.clip(back - m, 0, 1) + .02 * grain((H, W), 9, 5))[..., None]
    r = np.hypot((xx - W * .36) / W, (yy - H * .2) / H)
    gloss = np.exp(-(r / .3) ** 2) * .3 + .2 * np.clip(1 - np.abs((xx * .55 + yy * .85) / (W + H) * 2 - .5) * 9, 0, 1) ** .7
    col = col + (255 - col) * (gloss * np.clip(1 - m, 0, 1))[..., None]
    return np.clip(mix(col, met, m), 0, 255)


def along_edge(inside):
    """For every spot, how far round the shape its nearest edge is."""
    from skimage import measure
    c = max(measure.find_contours(G(inside.astype(np.float32), 2), .5), key=len)
    step = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    from scipy.spatial import cKDTree
    yy, xx = np.nonzero(inside); d, i = cKDTree(c).query(np.c_[yy, xx], workers=4)
    s = np.zeros(inside.shape); e = np.zeros(inside.shape); s[yy, xx] = step[i]; e[yy, xx] = d
    return s, e, step[-1]


def cloth(rgb, a, colors, satin, border=27):
    """colors: every thread color in the drawing; satin: how many of them, from the first, are sewn in long shiny stitches."""
    H, W = a.shape; yy, xx = np.mgrid[:H, :W].astype(np.float32); inside = a > .5; rng = np.random.default_rng(4)
    which = near(rgb, colors); which = nd.median_filter(which, 5); base = colors[which]
    tone = np.zeros((H, W)); h = np.zeros((H, W))
    for k in range(len(colors)):
        on = (which == k) & inside
        if not on.any(): continue
        ang = np.radians(78 if k < satin else (24 + 31 * k) % 70 - 35); gap = 7. if k < satin else 8.
        u, v = xx * np.cos(ang) + yy * np.sin(ang), -xx * np.sin(ang) + yy * np.cos(ang)
        row = np.floor(v / gap).astype(int); row -= row.min(); jump = rng.uniform(0, 1, row.max() + 1)[row]; own = rng.normal(0, 1, row.max() + 1)[row]
        thread = np.sqrt(np.clip(1 - (2 * (v / gap % 1) - 1) ** 2, 0, 1))
        t = thread * .3 + own * .025
        if k >= satin:                                                     # filling stitches: short, each row starting somewhere else
            s = (u / 44 + jump) % 1; t -= .2 * np.exp(-(np.minimum(s, 1 - s) * 44 / 3.2) ** 2)
        d = np.minimum(nd.distance_transform_edt(on), 11)
        tone[on] = t[on]; h[on] = (np.sqrt(d / 11) * (9 if k < satin else 4.5))[on]
    s, e, total = along_edge(inside); n = round(total / 11.5); rim = inside & (e < border)
    turn = (s / total * n + e * .035) % 1; loop = np.sqrt(np.clip(1 - (2 * turn - 1) ** 2, 0, 1)); tube = np.sqrt(np.clip(1 - (2 * e / border - 1) ** 2, 0, 1))
    tone[rim] = (loop * .42 - .05)[rim]; h[rim] = (tube * 15)[rim]
    base = base.copy(); base[rim] = colors[-1]
    shade, glint = lit(G(h, 1.6))
    under = nd.shift(G(rim.astype(np.float32), 5), (6, 5), order=1) * ~rim               # the edge's shadow on the cloth
    out = base * (.36 + .72 * shade + tone - .34 * under)[..., None] + 46 * (glint * (tone > .12))[..., None]
    return np.clip(out, 0, 255)


def card(rgb, a, ink):
    """ink: the colors pressed into it."""
    H, W = a.shape; yy, xx = np.mgrid[:H, :W]; inside = a > .5
    which = near(rgb, ink[0]); pressed = np.isin(which, ink[1]) & inside
    h = -G(pressed.astype(np.float32), 1.8) * 4.2 + np.sqrt(np.clip(nd.distance_transform_edt(inside), 0, 6) / 6) * 5 + grain((H, W), 1.3) * .16
    shade, glint = lit(h)
    worn = np.clip(grain((H, W), 2.2, 8) * .5 + grain((H, W), 22, 9) * .55 - 1.5, 0, 1)      # the ink rubs thin here and there
    out = rgb * (.46 + .78 * shade + .03 * grain((H, W), 12, 2))[..., None] + 30 * glint[..., None] * .3
    out = mix(out, np.full_like(out, 238.), worn * .4 * ~pressed)
    return np.clip(out * (1.06 - .16 * (xx / W * .5 + yy / H * .5))[..., None], 0, 255)


def sign(rgb, a, dark, bolts):
    H, W = a.shape; yy, xx = np.mgrid[:H, :W].astype(np.float32); inside = a > .5
    up = (near(rgb, dark[0]) == 0) & inside
    h = G(up.astype(np.float32), 1.6) * 2.2 + np.sqrt(np.clip(nd.distance_transform_edt(inside), 0, 14) / 14) * 11
    for bx, by in bolts: h = np.maximum(h, 24 * np.sqrt(np.clip(1 - ((xx - bx) ** 2 + (yy - by) ** 2) / 15 ** 2, 0, 1)) + 11 * (np.hypot(xx - bx, yy - by) < 15))
    shade, glint = lit(h); out = rgb.copy()
    for bx, by in bolts:
        r = np.hypot(xx - bx, yy - by); out[r < 15] = (176, 170, 160)
        out *= (1 - .5 * np.exp(-((np.hypot(xx - bx - 5, yy - by - 6) / 17) ** 4)) * (r >= 15))[..., None]
    r = np.hypot((xx - W * .34) / W, (yy - H * .26) / H)
    out = out * (.4 + .84 * shade)[..., None] + 150 * glint[..., None] * .8
    out += (255 - out) * (np.exp(-(r / .22) ** 2) * .34 + .13 * np.clip(1 - np.abs((xx * .6 + yy * .8) / (W + H) * 2 - .62) * 10, 0, 1))[..., None]
    return np.clip(out, 0, 255)
