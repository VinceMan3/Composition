"""Puts the exported gym into the app:  python gymship.py out/day out/dim ../../../model/gym

From each look's folder (export.py, then glb.py) it takes the baked light pictures, as webp,
named <look>-<file>.webp. The meshes are the same for both looks (the door stands the same in
both), so they are taken once, from the first folder, and zipped: gym-<file>.glb is gzip inside,
and the app unzips it (app/figure/gym3d.js), as it does the figure."""
import sys, os, json, gzip, shutil, hashlib
from PIL import Image
looks, dest = sys.argv[1:-1], sys.argv[-1]
os.makedirs(dest, exist_ok=True)
first = looks[0]
sums = {}
for d in looks:
    for f in sorted(os.listdir(d)):
        if f.endswith('.glb'): sums.setdefault(f, set()).add(hashlib.md5(open(os.path.join(d, f), 'rb').read()).hexdigest())
odd = [f for f, s in sums.items() if len(s) > 1]
if odd: print('warning: these differ between the looks, the first look\'s are used:', odd)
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
            Image.open(os.path.join(d, f)).convert('RGB').save(out, quality=86, method=6)
            print(out, os.path.getsize(out) // 1024, 'KB')
