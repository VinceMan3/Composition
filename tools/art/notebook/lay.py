"""How a sheet of paper lies: python lay.py  (writes art/page-lay.webp and page-lay-down.webp)

A real page is never flat. This one bends down into the wire at the top, has the
slow waves paper gets from being handled, a crease by the corner a thumb lifts, and
its right edge rises a little. It is lit from the upper left, like everything else,
and saved as see-through light and shade that lies over the paper in both looks."""
import os, numpy as np
from PIL import Image
from scipy import ndimage as ni
W, H = 390, 720; y, x = np.mgrid[0:H, 0:W].astype(float); r = np.random.default_rng(11)
wave = lambda sy, sx: (lambda n: n / n.std())(ni.gaussian_filter(r.normal(size=(H, W)), (sy, sx), mode='reflect'))
z = 1.5 * wave(120, 70) + .55 * wave(46, 60) + .16 * wave(15, 22)              # slow waves, then smaller ones
z += -17 * np.exp(-y / 21) + 3.2 * np.exp(-((y - 62) / 34) ** 2)               # down into the wire, and the swell after it
z += 5.5 * np.clip((x - W + 46) / 46, 0, 1) ** 2                               # the right edge lifts
c = ((W - x) + (H - y)) / 2 ** .5; z += 9 * np.clip((96 - c) / 96, 0, 1) ** 2  # and the corner a thumb turns
z += -.22 * np.exp(-((c - 97) / 3.2) ** 2)                                      # with a faint crease where it bends
gy, gx = np.gradient(z); n = np.dstack([-gx, -gy, np.ones_like(z) * 1.0]); n /= np.linalg.norm(n, axis=2, keepdims=True)
L = np.array([-.42, -.50, .757]); s = n @ (L / np.linalg.norm(L)); s = s / (L[2] / np.linalg.norm(L)) - 1
s = np.clip(s, -.62, .5); a = np.where(s > 0, s * 1.25, -s * .62); a = np.clip(a, 0, .5)
im = np.zeros((H, W, 4)); im[..., :3] = np.where((s > 0)[..., None], [255, 253, 246], [38, 32, 30]); im[..., 3] = a * 255
art = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'art')
for name, light in (('page-lay', 1), ('page-lay-down', .3)):      # on dark paper the light is much fainter
    k = im.copy(); k[..., 3] *= np.where(s > 0, light, 1); f = f'{art}/{name}.webp'
    Image.fromarray(k.round().astype('uint8')).resize((W * 2, H * 2), Image.BICUBIC).save(f, quality=70, method=6, alpha_quality=80); print(name, os.path.getsize(f) // 1024, 'KB')
