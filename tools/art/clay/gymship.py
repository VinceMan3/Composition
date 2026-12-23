"""Puts the exported gym into the app:  python gymship.py out/day out/dim ../../../model/gym

From each look's folder (export.py, then glb.py) it takes the baked light pictures, as webp,
named <look>-<file>.webp. The meshes are the same for both looks (the door stands the same in
both), so they are taken once, from the first folder, and zipped: gym-<file>.glb is gzip inside,
and the app unzips it (app/figure/gym3d.js), as it does the figure."""
import sys, os, json, gzip, shutil, hashlib
import numpy as np
from PIL import Image
from scipy import ndimage as ni

def fill(a):
    """The baked pictures are see-through wherever no surface is. Seen from far off, the phone blends
    neighboring pixels, and that emptiness creeps into the edges of things (dark rims round the photos).
    So every empty pixel takes the color of the surfaces nearest it: right next to a surface the very
    nearest pixel, farther out averaged from coarser and coarser copies."""
    rgb = a[..., :3]; real = a[..., 3] > 127
    far, (iy, ix) = ni.distance_transform_edt(~real, return_indices=True)
    rgb = np.where((far <= 4)[..., None], rgb[iy, ix], 0).astype(np.uint8)
    have = (far <= 4).astype(np.float32); c = rgb.astype(np.float32) * have[..., None]
    levels = [(c, have)]
    while levels[-1][1].shape[0] > 1:
        c, w = levels[-1]; h = c.shape[0] // 2
        c = c.reshape(h, 2, h, 2, 3).sum((1, 3)); w = w.reshape(h, 2, h, 2).sum((1, 3))
        levels.append((c, w))
    up = levels[-1][0] / np.maximum(levels[-1][1], 1e-6)[..., None]
    for c, w in reversed(levels[:-1]):
        up = np.repeat(np.repeat(up, 2, 0), 2, 1)
        own = c / np.maximum(w, 1e-6)[..., None]; up = np.where((w > 0)[..., None], own, up)
    return np.where(have[..., None] > 0, rgb, np.clip(up + .5, 0, 255)).astype(np.uint8)
def lighten(rgb, main):
    """The dim look, lifted so its walls read on a phone (Vince picked this level, Dec 22). The shadows
    come up the most and nothing on a wall may pass a set brightness, so he stays the brightest thing;
    walls also lose a little color. The equipment (the main picture) is lifted far less."""
    x = (rgb / 255.) ** 2.2; l = x @ np.array([.2126, .7152, .0722]) + 1e-6
    want = l * (1 + (DIM_LIFT - 1) * .35) if main else DIM_CAP * (1 - np.exp(-l * DIM_LIFT / DIM_CAP))
    y = x * (want / l)[..., None]
    if not main: y += (want[..., None] - y) * .12
    return (np.clip(y, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
DIM_LIFT, DIM_CAP = 2.2, .13
looks, dest = sys.argv[1:-1], sys.argv[-1]
os.makedirs(dest, exist_ok=True)
first = looks[0]
sums = {}
for d in looks:
    for f in sorted(os.listdir(d)):
        if f.endswith('.glb'): sums.setdefault(f, set()).add(hashlib.md5(open(os.path.join(d, f), 'rb').read()).hexdigest())
odd = [f for f, s in sums.items() if len(s) > 1]
if odd: sys.exit(f'these shapes differ between the looks, so the light would not line up: {odd}. Make the second look with SHAPES= the first look\'s gym.blend (README.md).')
for f in sorted(os.listdir(first)):
    if f.endswith('.glb'):
        with open(os.path.join(first, f), 'rb') as a, gzip.open(os.path.join(dest, f), 'wb', 9) as b: shutil.copyfileobj(a, b)
        print(f, os.path.getsize(os.path.join(dest, f)) // 1024, 'KB zipped')
info = json.load(open(os.path.join(first, 'pieces.json')))
json.dump(info, open(os.path.join(dest, 'pieces.json'), 'w'), separators=(',', ':'))
for d in looks:
    look = os.path.basename(os.path.normpath(d))
    for f in sorted(os.listdir(d)):
        if f.startswith('light-') and f.endswith('.png'):
            out = os.path.join(dest, f'{look}-{f[6:-4]}.webp')
            a = fill(np.array(Image.open(os.path.join(d, f)).convert('RGBA')))
            if look == 'dim': a = lighten(a, 'main' in f)
            Image.fromarray(a).save(out, quality=86, method=6)
            print(out, os.path.getsize(out) // 1024, 'KB')
