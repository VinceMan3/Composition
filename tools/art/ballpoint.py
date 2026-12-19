"""Turns a render of the figure (on magenta) into a loose ballpoint sketch: navy pen,
crosshatching by how dark each spot is, a wobbly outline. Saves a see-through image.
Run: python3 ballpoint.py on-white.png on-magenta.png out.png [seed]
(the figure is drawn see-through over the paper, so two renders tell where it is)"""
import sys, math
import numpy as np, cv2, cairocffi as cairo
src, mag, out = sys.argv[1:4]
rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 7)
im = cv2.imread(src)[:, :, ::-1].astype(np.float32)
m = cv2.imread(mag)[:, :, ::-1].astype(np.float32)
cover = 1 - (im[..., 1] - m[..., 1]) / 255
H, W = im.shape[:2]
R, G, B = im[..., 0], im[..., 1], im[..., 2]
mask = (cover > 0.012).astype(np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
# fill any holes (very bright spots read as paper)
ff = mask.copy(); hole = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, hole, (0, 0), 2)
mask[ff == 0] = 1
bg = mask == 0
lum = 0.3 * R + 0.59 * G + 0.11 * B
tone = np.where(bg, 0, 1 - lum / 255)
tone = cv2.GaussianBlur(tone, (0, 0), 2.2)
# the core shadows: what reads as form, pushed up so midtones get one layer of hatching
tone = np.clip((tone - 0.04) / 0.62, 0, 1) ** 0.85
lines = np.where(bg, 0, np.clip((0.55 - lum / 255) / 0.35, 0, 1))      # the drawing's own dark lines

S = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(S)
c.set_line_cap(cairo.LINE_CAP_ROUND)
c.set_line_join(cairo.LINE_JOIN_ROUND)
NAVY = (0.15, 0.19, 0.43)

def sample(x, y, a):
    xi, yi = int(x), int(y)
    return a[yi, xi] if 0 <= xi < W and 0 <= yi < H else 0

def hatch(angle, thresh, space, width, alpha, wob):
    d = np.array([math.cos(angle), math.sin(angle)]); n = np.array([-d[1], d[0]])
    L = math.hypot(W, H)
    for off in np.arange(-L / 2, L / 2, space):
        o = np.array([W / 2, H / 2]) + n * (off + rng.normal(0, space * 0.18))
        t = -L / 2; run = []
        while t < L / 2:
            p = o + d * t
            v = sample(*p, tone)
            if v > thresh + rng.normal(0, 0.04):
                run.append(p + n * wob * math.sin(t * 0.045 + off))
            else:
                if len(run) > 2: stroke(run, width, alpha)
                run = []
            if len(run) > rng.integers(10, 26):                    # a pen lifts every so often
                stroke(run, width, alpha); run = []; t += rng.uniform(1, 4)
            t += 2.0
        if len(run) > 2: stroke(run, width, alpha)

def stroke(pts, width, alpha):
    c.set_source_rgba(*NAVY, alpha * rng.uniform(0.7, 1))
    c.set_line_width(width * rng.uniform(0.75, 1.2))
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke()

s = W / 550
hatch(math.radians(58), 0.16, 4.6 * s, 1.15 * s, 0.55, 0.9 * s)
hatch(math.radians(-28), 0.38, 4.2 * s, 1.15 * s, 0.6, 0.9 * s)
hatch(math.radians(84), 0.58, 3.6 * s, 1.2 * s, 0.65, 0.7 * s)
hatch(math.radians(20), 0.76, 3.0 * s, 1.3 * s, 0.7, 0.6 * s)

# the outline: traced twice, a little apart, like a quick pen
cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
for cnt in cs:
    if len(cnt) < 30: continue
    P = cnt[:, 0, :].astype(float)
    P = P[P[:, 1] < H - 3]                     # no line along the bottom edge of the picture
    if len(P) < 30: continue
    for k in range(2):
        jit = np.cumsum(rng.normal(0, 0.25 * s, P.shape), 0)
        jit -= cv2.GaussianBlur(jit, (1, 0), 25).reshape(jit.shape) if False else 0
        Q = P + np.clip(jit, -1.6 * s, 1.6 * s)
        for i in range(0, len(Q), 70):
            seg = Q[max(0, i - 2): i + 72][:: 2]
            if len(seg) > 2: stroke(seg, (2.0 if k == 0 else 1.1) * s, 0.9 if k == 0 else 0.5)
img = np.ndarray((H, W, 4), np.uint8, S.get_data())
A = img[..., 3].astype(np.float32) / 255
# the drawing's own inner lines, as darker pen
# only thin dark lines; a big dark area is left to the hatching
lines = np.clip(lines - cv2.morphologyEx(lines.astype(np.float32), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), 0, 1)
ln = cv2.GaussianBlur(lines, (0, 0), 0.7)
A = 1 - (1 - A) * (1 - 0.85 * ln)
A *= cv2.dilate(mask, np.ones((5, 5), np.uint8)).astype(np.float32)
# the legs trail off, as a quick sketch does
yy = np.arange(H)[:, None] / H
A *= np.clip((0.985 - yy) / 0.15, 0, 1) ** 1.4
o = np.zeros((H, W, 4), np.uint8)
o[..., 0], o[..., 1], o[..., 2] = [int(v * 255) for v in NAVY]
o[..., 3] = np.clip(A * 255, 0, 255)
cv2.imwrite(out, cv2.cvtColor(o, cv2.COLOR_RGBA2BGRA))
