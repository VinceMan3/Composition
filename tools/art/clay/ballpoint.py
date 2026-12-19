"""Turns a render of the figure (white clay, see-through behind) into a loose ballpoint
sketch: navy pen, crosshatching by how dark each spot is, a wobbly outline.
Run: python ballpoint.py render.png out.png [seed]   (sketch.py does this for every sketch)"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from skimage import measure
src, out = sys.argv[1:3]
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 7)
im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32) / 255
cover, lum = im[..., 3], im[..., :3] @ np.array([.3, .59, .11], np.float32)
H, W = lum.shape
mask = nd.binary_fill_holes(cover > .4) & (cover > .4)
s = W / 550
NAVY = (38, 48, 110)

soft = nd.gaussian_filter(np.where(mask, 1 - lum, 0), 2 * s) / np.maximum(nd.gaussian_filter(mask.astype(np.float32), 2 * s), .2) * mask
lo, hi = np.percentile(soft[mask], [12, 97])
tone = np.clip((soft - lo) / (hi - lo), 0, 1)
# the cuts between muscles: darker than what is round them
cuts = np.clip((nd.gaussian_filter(1 - lum, 1.1 * s) - nd.gaussian_filter(np.where(mask, 1 - lum, soft), 7 * s)) * 4.2 - .1, 0, 1) * nd.binary_erosion(mask, iterations=int(2 * s))

UP = 2                                           # drawn at twice the size, then shrunk, so lines are smooth
INK = np.zeros((H, W), np.float32)               # how much pen is on each spot

def stroke(pts, width, alpha):
    alpha *= rng.uniform(.7, 1); width *= rng.uniform(.75, 1.2)
    P = np.asarray(pts, np.float32)
    x0, y0 = np.maximum(P.min(0) - 4, 0).astype(int); x1, y1 = np.minimum(P.max(0) + 5, (W, H)).astype(int)
    if x1 - x0 < 2 or y1 - y0 < 2: return
    m = Image.new('L', ((x1 - x0) * UP, (y1 - y0) * UP))
    ImageDraw.Draw(m).line([tuple(p) for p in (P - (x0, y0)) * UP], fill=255, width=max(1, round(width * UP)), joint='curve')
    m = np.asarray(m, np.float32).reshape(y1 - y0, UP, x1 - x0, UP).mean((1, 3)) / 255
    box = INK[y0:y1, x0:x1]
    box[:] = 1 - (1 - box) * (1 - m * alpha)

def hatch(angle, thresh, space, width, alpha, wob):
    d = np.array([math.cos(angle), math.sin(angle)]); n = np.array([-d[1], d[0]])
    L = math.hypot(W, H)
    for off in np.arange(-L / 2, L / 2, space):
        o = np.array([W / 2, H / 2]) + n * (off + rng.normal(0, space * .18))
        t = np.arange(-L / 2, L / 2, 2.)
        p = o + d * t[:, None] + n * (wob * np.sin(t * .045 + off))[:, None]
        xy = p.astype(int); ok = (xy[:, 0] >= 0) & (xy[:, 0] < W) & (xy[:, 1] >= 0) & (xy[:, 1] < H)
        v = np.zeros(len(t)); v[ok] = tone[xy[ok, 1], xy[ok, 0]]
        on = v > thresh + nd.uniform_filter1d(rng.normal(0, .12, len(t)), 9)
        run, most = [], rng.integers(14, 40)
        for i in range(len(t)):
            if on[i] and len(run) < most: run.append(p[i])
            else:                                  # a pen lifts every so often
                if len(run) > 3: stroke(run, width, alpha)
                run, most = [], rng.integers(14, 40)
        if len(run) > 3: stroke(run, width, alpha)

hatch(math.radians(58), .3, 4.4 * s, 1.2 * s, .62, .9 * s)
hatch(math.radians(-28), .52, 4.0 * s, 1.2 * s, .62, .9 * s)
hatch(math.radians(84), .7, 3.5 * s, 1.2 * s, .66, .7 * s)
hatch(math.radians(20), .86, 3.0 * s, 1.3 * s, .7, .6 * s)

# the outline: traced twice, a little apart, like a quick pen
for c in measure.find_contours(nd.gaussian_filter(mask.astype(np.float32), 1.2 * s), .5):
    P = c[:, ::-1]
    if len(P) < 60 * s: continue
    for k in range(2):
        drift = np.stack([nd.gaussian_filter1d(rng.normal(0, 1, len(P)), 22 * s, mode='wrap') for _ in range(2)], 1)
        Q = P + drift / drift.std() * (.55 if k == 0 else 1.5) * s
        step = int(75 * s)
        for i in range(0, len(Q), step):
            seg = Q[max(0, i - 3): i + step + 4][::3]
            seg = seg[seg[:, 1] < H - 3]           # no line along the bottom edge of the picture
            if len(seg) > 2: stroke(seg, (2.1 if k == 0 else 1.2) * s, .92 if k == 0 else .5)

A = 1 - (1 - INK) * (1 - .9 * cuts)
A *= np.clip((.985 - np.arange(H)[:, None] / H) / .15, 0, 1) ** 1.4      # the legs trail off, as a quick sketch does
o = np.zeros((H, W, 4), np.uint8); o[..., :3] = NAVY; o[..., 3] = np.clip(A * 255, 0, 255)
Image.fromarray(o).save(out)
