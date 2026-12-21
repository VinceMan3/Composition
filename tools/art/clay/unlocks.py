"""Cuts the things you can earn out of the room: python unlocks.py folder path/to/art

The folder holds six drawings of the same room: day-plain, day-clue, day-all and the
same for bulb (.png). Make them with WITH= in front of go.sh, see the README. Whatever
differs from the plain room is cut out with its own shadow, and PLACES for
app/unlocks.js is printed. SPOTS says roughly where to look, in meters."""
import sys, os, subprocess, tempfile, numpy as np
from PIL import Image
from scipy import ndimage as ni
src, out = sys.argv[1:3]; TALL, WIDE, FEET = 4.40, 6.046, 3.05
SPOTS = {'gloves': (.48, 2.46, .44, .60), 'photo': (-.30, 2.21, .36, .34)}      # middle across, middle down from the top, width, height
here = os.path.dirname(os.path.abspath(__file__)); P = {}
for what in ('plain', 'clue', 'all'):
    P['up', what] = Image.open(f'{src}/day-{what}.png').convert('RGB')
    dim = os.path.join(tempfile.gettempdir(), f'dim-{what}.png'); subprocess.run([sys.executable, os.path.join(here, 'dim.py'), f'{src}/bulb-{what}.png', dim], check=True); P['down', what] = Image.open(dim).convert('RGB')
W, H = P['up', 'plain'].size; k = H / TALL
for name, (x, y, w, h) in SPOTS.items():
    box = [round(v) for v in (W / 2 + (x - w / 2) * k, (y - h / 2) * k, W / 2 + (x + w / 2) * k, (y + h / 2) * k)]
    cut = {key: np.asarray(im.crop(box)).astype(float) for key, im in P.items()}; mask = {}
    for (look, what), a in cut.items():
        if what == 'plain': continue
        d = ni.gaussian_filter(np.abs(a - cut[look, 'plain']).max(-1), 1.2); m = ni.binary_opening(d > (9 if look == 'up' else 5), iterations=2)
        lab, n = ni.label(ni.binary_dilation(m, iterations=6)); size = np.bincount(lab.ravel()); size[0] = 0; assert size.max() > 100, f'nothing found for {name} in {look} {what}'; keep = np.isin(lab, np.flatnonzero(size > size.max() * .12))
        mask[look, what] = np.clip(ni.gaussian_filter(ni.binary_dilation(m & keep, iterations=4).astype(float), 2.2) * 1.35 - .15, 0, 1)
    every = np.max(list(mask.values()), 0) > .01; ys, xs = np.flatnonzero(every.any(1)), np.flatnonzero(every.any(0)); t, b, l, r = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    for (look, what), m in mask.items():
        im = Image.fromarray(np.dstack([cut[look, what], m * 255])[t:b, l:r].round().astype('uint8'), 'RGBA'); f = f"{out}/room-{name}{'' if what == 'all' else '-empty'}{'' if look == 'up' else '-down'}.webp"
        im.save(f, quality=80, method=6, alpha_quality=90); print(os.path.basename(f), im.size, os.path.getsize(f) // 1024, 'KB')
    print(f"  {name}: {{ x: {((box[0] + (l + r) / 2) - W / 2) / k:.4f}, y: {(box[1] + (t + b) / 2) / k:.4f}, w: {(r - l) / k:.4f}, h: {(b - t) / k:.4f} }},")
