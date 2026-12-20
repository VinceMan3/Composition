"""The garage pictures for the app, from the two wide renders:
python rooms.py bulb-mapwide.png dim-mapwide.png ../../../art
The phone's picture is the middle of the wide one, so it is always the same room."""
import sys
from PIL import Image, ImageFilter
up, down, out = sys.argv[1:4]
for name, f in (('up', up), ('down', down)):
    im = Image.open(f).convert('RGB'); W, H = im.size; w = round(H * 2.594 / 4.4)
    for end, pic in (('', im.crop((W // 2 - w // 2, 0, W // 2 - w // 2 + w, H))), ('-wide', im)):
        if end: pic = pic.resize((2800, round(2800 * H / W)), Image.LANCZOS)   # wide screens are not as sharp as phones
        pic.save(f'{out}/garage-{name}{end}.webp', quality=72 if not end else 58, method=6)
        pic.resize((pic.width // 4, pic.height // 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3.8)).save(f'{out}/garage-{name}{end}-soft.webp', quality=70, method=6)
