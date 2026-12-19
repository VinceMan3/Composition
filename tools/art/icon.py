"""Draws the home-screen icon: the blue cover lit by the garage's bulb, its wire
rings, and a big C. Run: python tools/art/icon.py"""
import base64, os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
F = os.path.join(REPO, 'tools/node_modules/@fontsource/shrikhand/files/shrikhand-latin-400-normal.woff2')
font = base64.b64encode(open(F, 'rb').read()).decode()
OUT = os.path.join(REPO, 'art/icon/')
# each ring: a hole in the cover, its shadow, and a steel wire lit from the left
ring = lambda x: f"""<ellipse cx="{x}" cy="103" rx="15" ry="14" fill="#1B2C3A"/><ellipse cx="{x}" cy="105" rx="15" ry="13" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>
<path d="M{x + 9} -20 V96" stroke="#14303F" stroke-opacity=".38" stroke-width="20" stroke-linecap="round" filter="url(#b)"/>
<path d="M{x} -20 V100" stroke="url(#w)" stroke-width="19" stroke-linecap="round"/>"""
html = f"""<!doctype html><style>
@font-face {{ font-family: S; src: url(data:font/woff2;base64,{font}); }}
body {{ margin: 0; }}
.i {{ position: relative; width: 512px; height: 512px; overflow: hidden;
  background: radial-gradient(75% 70% at 26% 12%, rgba(255,246,214,.62), transparent 72%), radial-gradient(110% 100% at 30% 20%, transparent 52%, rgba(14,38,58,.46) 100%),
              repeating-conic-gradient(from 0deg at 50% 62%, #9CC3DB 0deg 10deg, #B4D4E7 10deg 20deg); }}
svg {{ position: absolute; inset: 0; }}
</style><div class="i" id="i"><svg width="512" height="512" viewBox="0 0 512 512">
<defs><linearGradient id="w" gradientUnits="objectBoundingBox" x1="0" x2="1"><stop offset="0" stop-color="#5B6873"/></linearGradient>
<filter id="b" x="-200%" width="500%"><feGaussianBlur stdDeviation="5"/></filter><filter id="c" x="-20%" y="-20%" width="150%" height="150%"><feGaussianBlur stdDeviation="9"/></filter>
<linearGradient id="m" x1="0" y1="0" x2=".7" y2="1"><stop offset="0" stop-color="#A63349"/><stop offset=".55" stop-color="#7A2233"/><stop offset="1" stop-color="#5C1726"/></linearGradient></defs>
{''.join(ring(x).replace('url(#w)', '#566470') + f'<path d="M{x - 3} -20 V99" stroke="#AEB9C1" stroke-width="8" stroke-linecap="round"/><path d="M{x - 4} -20 V98" stroke="#F3F6F7" stroke-width="3" stroke-linecap="round"/>' for x in (58, 157, 256, 355, 454))}
<g font-family="S" font-size="400" text-anchor="middle">
<text x="274" y="456" fill="#12293A" opacity=".45" filter="url(#c)">C</text><text x="258" y="438" fill="#C8901B">C</text><text x="255" y="435" fill="#E9B42C">C</text>
<text x="244" y="424" fill="url(#m)">C</text></g></svg></div>"""
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={'width': 512, 'height': 512})
    page.set_content(html); page.evaluate('document.fonts.ready'); page.wait_for_timeout(200)
    page.locator('#i').screenshot(path=OUT + 'icon-512.png')
    b.close()
from PIL import Image
big = Image.open(OUT + 'icon-512.png').convert('RGB')
for size in (192, 180):
    big.resize((size, size), Image.LANCZOS).save(OUT + f'icon-{size}.png', optimize=True)
big.save(OUT + 'icon-512.png', optimize=True)
print([ (f, os.path.getsize(OUT + f) // 1024) for f in sorted(os.listdir(OUT))])
