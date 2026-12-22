"""Uses the app in an iPhone simulator's own Safari, with Apple's own touches.

Run by .github/workflows/iphone.yml on a Mac; it can't run on Windows. Pictures
and films go to out/. (Safari's own test driver sends touches that never become a
tap, even on a plain link, so the plain link is always tried first.)
"""
import os, signal, subprocess, sys, time
from appium import webdriver
from appium.options.ios import XCUITestOptions
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput

UDID, URL = sys.argv[1], 'http://localhost:8000/Composition/'
os.makedirs('out', exist_ok=True)
o = XCUITestOptions().load_capabilities({'platformName': 'iOS', 'appium:automationName': 'XCUITest', 'appium:udid': UDID, 'browserName': 'Safari',
    'appium:simulatorStartupTimeout': 420000, 'appium:wdaLaunchTimeout': 400000, 'appium:wdaConnectionTimeout': 400000, 'appium:newCommandTimeout': 900, 'appium:safariInitialUrl': URL + 'plain.html', 'appium:webviewConnectTimeout': 60000})
began = time.time()
for go in range(3):          # the very first try can time out while the Mac is still building its test driver
    try: d = webdriver.Remote('http://127.0.0.1:4723', options=o); break
    except Exception as e:
        print(f'try {go + 1}: {str(e)[:200]}', flush=True)
        if go == 2: raise
        time.sleep(10)
print(f'fingers ready after {time.time() - began:.0f} s', flush=True)
WEB = d.current_context if 'WEBVIEW' in (d.current_context or '') else next(c for c in d.contexts if 'WEBVIEW' in c)
bad = []

def web():
    if d.current_context != WEB: d.switch_to.context(WEB)
def js(s, *a): web(); return d.execute_script(s, *a)
TOP = None
def finger(points, ms=16, hold=.05):
    """Touches in page places; the page starts under the phone's own clock."""
    global TOP
    if TOP is None: TOP = js('return screen.height === 844 ? 47 : 0')
    d.switch_to.context('NATIVE_APP')
    b = ActionBuilder(d, mouse=PointerInput('touch', 'finger'), duration=ms); p = b.pointer_action
    p.move_to_location(int(points[0][0]), int(points[0][1] + TOP)); p.pointer_down(); p.pause(hold)
    for q in points[1:]: p.move_to_location(int(q[0]), int(q[1] + TOP))
    p.pointer_up(); b.perform()
def mid(sel): return js("const r=document.querySelector(arguments[0]).getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]", sel)
def tap(sel): finger([mid(sel)])
def where(): return js("const a=document.querySelector('#app'); return a.dataset.page + (a.classList.contains('is-down') ? ' (down)' : '') + ' ' + location.hash")
def shot(name):
    for go in range(3):      # now and then the Mac's own camera gets stuck; that is not the app's fault
        try: subprocess.run(['xcrun', 'simctl', 'io', UDID, 'screenshot', f'out/{name}.png'], stderr=subprocess.DEVNULL, timeout=45); return
        except subprocess.TimeoutExpired: print(f'     the camera got stuck on {name}', flush=True)
def color(name, box):        # the average color of a part of a picture, in page places
    from PIL import Image
    return Image.open(f'out/{name}.png').convert('RGB').resize((390, 844)).crop(box).resize((1, 1)).getpixel((0, 0))
def expect(text, ok, more=''):
    print(('ok   ' if ok else 'BAD  ') + text + (f'  {more}' if more and not ok else ''), flush=True)
    if not ok: bad.append(text)
class Film:
    def __init__(s, name): s.name = name
    def __enter__(s): s.p = subprocess.Popen(['xcrun', 'simctl', 'io', UDID, 'recordVideo', '--codec=h264', '--force', f'out/{s.name}.mov'], stderr=subprocess.DEVNULL); time.sleep(2)
    def __exit__(s, *a):
        time.sleep(.6); s.p.send_signal(signal.SIGINT)
        try: s.p.wait(15)
        except subprocess.TimeoutExpired: s.p.kill(); print('     no film this time')
LOG = """window.seen=[];window.errs=[];addEventListener('error',e=>errs.push(e.message));for(const k of ['touchstart','touchend','touchcancel','pointercancel','click','hashchange'])
addEventListener(k,()=>seen.push(k),{capture:true,passive:true});
window.gaps=[];let l=performance.now();(function f(){const n=performance.now();gaps.push(Math.round(n-l));l=n;requestAnimationFrame(f)})()"""
def steady(label): print(f'     {label}: longest gaps between frames {js("const g=gaps.sort((a,b)=>a-b).slice(-6);gaps.length=0;return g")} ms, {js("return seen.splice(0)")}', flush=True)

js(LOG)                      # the first touch sometimes only wakes the phone, so the link gets three tries; everything in the app gets one
for go in range(3):
    tap('a'); time.sleep(1.5); went = js('return location.hash') == '#went'
    print(f'     the plain link, try {go + 1}: {"opened" if went else "nothing"} {js("return seen.splice(0)")}', flush=True)
    if went: break
expect('a plain link answers a tap (the control)', went)
d.get(URL)
for i in range(30):
    if i in (0, 2): shot(f'0-opening-{i}')
    if js("return !document.querySelector('#opening') && !!document.querySelector('.page')"): break
    time.sleep(.5)
print('     open after', js('return Math.round(performance.now())'), 'ms or less')
time.sleep(3); finger([(195, 12)]); time.sleep(1.5)   # Safari shows a tip of its own over the tabs; a tap beside it closes it
js(LOG); shot('1-cover')
for name in ['0-opening-0', '1-cover']:      # the card at both sides of the name, the very first moment it shows
    if js("return !document.querySelector('#opening')") and os.path.exists(f'out/{name}.png'): px = color(name, (12, 440, 19, 640)); expect(f'the cover is painted, nothing shows through it ({name})', px[2] - px[0] > 25, px)
with Film('tabs'):
    for name in ['today', 'stats', 'notebook', 'more', 'today', 'stats']:
        tap(f'.tab[data-tab="{name}"]'); time.sleep(.8); at = where()
        expect(f'one tap on {name} opens it', at == f'{name} #{name}', at); steady(name)
shot('2-stats')
px = color('2-stats', (60, 300, 380, 560))
expect('the paper is painted: near white, a touch warm', min(px) > 205 and 1 < px[0] - px[2] < 24, px)
with Film('map'):
    for i in range(2):
        tap('.tab[data-tab="map"]'); time.sleep(1.2); at = where()
        expect('one tap on map goes down', '#map' in at, at); steady('down')
        time.sleep(0 if i else 3); shot(f'3-map-{i}')
        tap('.tab[data-tab="notebook"]'); time.sleep(1); at = where()
        expect('one tap on notebook comes up', at == 'notebook #notebook', at); steady('up')
with Film('drag'):
    x, y = mid('.rings'); H = js('return innerHeight')
    js('gaps.length=0'); finger([(x, y + (H * .72 - y) * i / 20) for i in range(21)], 25); time.sleep(1); at = where()
    expect('a finger drags it down', '#map' in at, at); steady('drag down')
    top = js("return document.querySelector('.peek').getBoundingClientRect().top + 14")
    finger([(x, top + (y - top) * i / 20) for i in range(21)], 25); time.sleep(1); at = where()
    expect('a finger drags it up', '#map' not in at, at); steady('drag up')
# he walks to every place in the gym, and the walls change
if '(down)' not in where(): tap('.tab[data-tab="map"]'); time.sleep(1.5)
tap('.map-move-btn'); time.sleep(1); expect('Move opens the strip', js("return !!document.querySelector('.map-moves')"))
for spot in ('platform', 'cables', 'legs', 'iron'):
    js(LOG); tap(f'.map-moves [data-spot="{spot}"]'); time.sleep(3)
    there = "return document.getElementById('garage').dataset.spot === arguments[0] && +getComputedStyle(document.getElementById('room-dip')).opacity === 0 && [...document.querySelectorAll('.room-thing')].every(i => i.naturalWidth)"
    for _ in range(7):      # the 3D gym may still be coming in the background on this slow Mac; how smooth it was is the gaps below
        if js(there, spot): break
        time.sleep(1)
    expect(f'he stands in {spot}, lights up, every picture there', js(there, spot)); steady(spot); shot(f'5-{spot}')
tap('.map-moves [data-wall="brick"]'); time.sleep(3); expect('the walls change', js("return document.getElementById('garage').dataset.wall") == 'brick'); shot('6-brick')
tap('.map-move-btn'); time.sleep(1); expect('and the strip puts away', js("return !document.querySelector('.map-moves')"))
# the gym in real 3D, and a lift done in it
for _ in range(60):
    if js("return document.getElementById('garage').classList.contains('is-3d')"): break
    time.sleep(1)
expect('the real 3D gym loads', js("return document.getElementById('garage').classList.contains('is-3d')")); shot('7-gym3d')
with Film('lift'):
    tap('.map-pose-btn'); time.sleep(1)
    js("document.querySelectorAll('.map-lift')[0].scrollIntoView({block: 'nearest'})"); time.sleep(.5)
    js(LOG); tap('.map-lift'); time.sleep(3); steady('squat')
    expect('Squat: he squats, hands on the bar, feet down', js("return import(new URL('app/figure/map3d.js', document.baseURI).href).then(m => m.figure()).then(f => f.lifter.playing() === 'squat' && Math.max(...f.lifter.miss()) < 0.02)"))
    shot('8-squat')
    tap('.map-pose-btn'); time.sleep(1)
print('page errors', js('return errs')); shot('4-end')
d.quit()
print('\n'.join(['', f'{len(bad)} went wrong'] + bad))
sys.exit(1 if bad else 0)
