"""Turns a render of the figure (white clay, see-through behind) into a drawing like the
plates in an old muscle magazine: cream paper skin, a soft tan shade, and navy pen that
follows the shape of each muscle. He is a cut-out, so he sits on any color.
Run: python ballpoint.py render.png out.png   (sketch.py does this for every drawing)"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
src, out = sys.argv[1:3]
rng = np.random.default_rng(7)
im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32) / 255
cover, lum = im[..., 3], im[..., :3] @ np.array([.3, .59, .11], np.float32)
H, W = lum.shape
s = W / 640
INK, SKIN, TAN = (np.array(c, np.float32) for c in ((30, 38, 74), (250, 238, 212), (214, 158, 98)))
g = nd.gaussian_filter
mask = cover > .5
trunks = g(((im[..., 2] - im[..., 0]) > .12).astype(np.float32), 1.0 * s) * mask       # his trunks come blue out of the render, so they can be told apart
lum = np.where(mask, lum, 0)
near = np.maximum(g(mask.astype(np.float32), 1.5 * s), .05)
soft = g(lum, 1.5 * s) / near                                   # the light on him, a little smoothed
skin = mask & (trunks < .2)
lo, hi = np.percentile(soft[skin], [3, 97])
tone = np.clip((hi - soft) / (hi - lo), 0, 1) ** .88 * mask     # 0 in full light, 1 in the deepest shade

# the way the pen runs: round each form, along the lines of equal light
b = g(lum, 5 * s) / np.maximum(g(mask.astype(np.float32), 5 * s), .05)
gy, gx = np.gradient(b)
c2, s2 = gx * gx - gy * gy, 2 * gx * gy                         # lines have no front or back, so double the angle to smooth it
a = .5 * np.arctan2(g(s2, 7 * s), g(c2, 7 * s)) + np.pi / 2 + .35
dx, dy = np.cos(a), np.sin(a)

def strokes(size, length, seed):
    """Speckle drawn out along the pen's way: each streak is one stroke."""
    n = g(np.random.default_rng(seed).normal(size=(H, W)).astype(np.float32), size * s)
    acc = n.copy(); Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    for sign in (1, -1):
        y, x, px, py = Y.copy(), X.copy(), dx * sign, dy * sign
        for _ in range(int(length)):
            y += py * s * 1.2; x += px * s * 1.2
            at = [y, x]
            vx, vy = nd.map_coordinates(dx, at, order=0, mode='nearest'), nd.map_coordinates(dy, at, order=0, mode='nearest')
            f = np.sign(vx * px + vy * py); f[f == 0] = 1; px, py = vx * f, vy * f
            acc += nd.map_coordinates(n, at, order=1, mode='nearest')
    acc = acc - g(acc, 9 * s)
    return np.clip(.5 + acc / acc[mask].std() * .28, 0, 1)      # 0 to 1, even all over

def lay(st, start, full, dark):                                 # more of the strokes show as it gets darker
    k = np.clip((tone - start) / (full - start), 0, 1)
    return np.clip((st - (1 - k * .82)) / .16, 0, 1) * (k > 0) * dark

fine, broad = strokes(.62, 11, 1), strokes(.95, 16, 2)
cuts = np.clip((g(np.where(mask, lum, soft), 6 * s) - g(lum, .7 * s)) * 6.8 - .16, 0, 1) * nd.binary_erosion(mask, iterations=int(2 * s))
ink = 1 - (1 - lay(fine, .24, .95, .72)) * (1 - lay(broad, .52, 1.05, .85)) * (1 - .92 * cuts) * (1 - .62 * np.clip((tone - .80) / .2, 0, 1))

# the outline: a pen line round him, heavier on the shaded side
inside = nd.distance_transform_edt(mask)
heavy = 1.15 + 1.5 * g(tone, 8 * s) / near
edge = np.clip((heavy * s - inside) / (.6 * s) + .5, 0, 1) * mask
edge[-int(3 * s):] = 0
ink = 1 - (1 - ink) * (1 - .97 * edge)

shade = np.clip((tone - .10) / .62, 0, 1)[..., None] * .70
paper = SKIN * (1 - shade) + TAN * shade + g(rng.normal(size=(H, W)), .8)[..., None] * 7
cloth = np.clip(.80 + .5 * (tone - .45) + .8 * cuts, .58, .97)            # the trunks: solid navy with the light on the folds
ink = ink * (1 - trunks) + np.maximum(cloth, edge) * trunks
o = np.zeros((H, W, 4), np.uint8)
o[..., :3] = np.clip(paper * (1 - ink[..., None]) + INK * ink[..., None], 0, 255)
o[..., 3] = np.clip(cover * 255, 0, 255)
Image.fromarray(o).save(out)
