"""Renders every piece of the notebook in both looks (LOOK=paper or LOOK=garage for one) and saves them into art/pad-*.webp.

  python tools/art/notebook/make.py [part ...]        (all of them if none is named)

The pieces are described at the top of pad.py; styles/notebook.css puts them together."""
import subprocess, sys, os, tempfile
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, '..', '..', '..', 'art')
PARTS = dict(front=(2.2, 80), under=(2.2, 82), strip=(2.6, 82), rings=(3, 86), rings2=(3, 86), name=(3, 88), mark=(3, 90))
for part in sys.argv[1:] or PARTS:
    for look, end in [l for l in (('paper', ''), ('garage', '-down')) if os.environ.get('LOOK', l[0]) == l[0]]:
        raw = os.path.join(tempfile.gettempdir(), f'pad-{part}-{look}.png'); scale, quality = PARTS[part]
        subprocess.run([sys.executable, os.path.join(HERE, 'pad.py'), part, look, raw, '160', str(scale)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        to = os.path.join(ART, f'pad-{part}{end}.webp'); im = Image.open(raw).convert('RGBA')
        if part == 'strip' and look == 'garage':   # further from the lamp than the page is
            *rgb, a = im.split(); im = Image.merge('RGBA', [c.point(lambda v: round(v * .8)) for c in rgb] + [a])
        if part in ('name', 'mark'):               # the last faint dust of the shadow would show as a box on a pale screen
            *rgb, a = im.split(); im = Image.merge('RGBA', rgb + [a.point(lambda v: max(0, round((v - 10) * 255 / 245)))])
        im.save(to, quality=quality, method=6, alpha_quality=92)
        print(os.path.basename(to), os.path.getsize(to) // 1024, 'KB')
