"""The ring a coffee mug left on the page. Run: python tools/art/coffee.py"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
rng = np.random.default_rng(11); N = 660; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art/coffee-ring.png')
yy, xx = np.mgrid[:N, :N] - N / 2; r = np.hypot(xx, yy); t = np.arctan2(yy, xx)
wave = lambda ks, amp: sum(amp / k * np.sin(k * t + rng.uniform(0, 6.3)) for k in ks)
cloud = lambda s: (lambda g: g / g.std())(nd.gaussian_filter(rng.normal(size=(N, N)), s))
mid = 268 + wave(range(2, 6), 4); wide = 9 + wave(range(1, 7), 5) + cloud(16) * .8; wide = np.clip(wide, 2.5, 22)
d = (r - mid) / wide
wash = np.clip(1 - np.abs(d) ** 4, 0, 1) * .26                              # the thin stain between the edges
rim = np.exp(-((d - .92) * wide / 1.7) ** 2) * .62 + np.exp(-((d + .92) * wide / 1.5) ** 2) * .36   # it dries darkest at the edges
full = np.clip(.62 + wave(range(1, 4), .5), .08, 1)                          # heavier where the mug sat down harder
a = (wash + rim) * full * np.clip(1 + cloud(5) * .16, .4, 1.5)
for ang, far, size in ((.7, 301, 7), (.83, 318, 3.4), (2.9, 246, 4)):        # a few drops
    q = np.hypot(xx - far * np.cos(ang), yy - far * np.sin(ang)) / size; a = np.maximum(a, np.clip(1.1 - q ** 6, 0, 1) * .22 + np.exp(-((q - .95) * size / 1.1) ** 2) * .5)
o = np.zeros((N, N, 4), np.uint8); o[..., :3] = (112, 66, 28); o[..., 3] = np.clip(a, 0, 1) * 255
Image.fromarray(o).resize((330, 330), Image.LANCZOS).save(OUT, optimize=True); print(os.path.getsize(OUT) // 1024, 'KB')
