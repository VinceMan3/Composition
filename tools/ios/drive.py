"""Uses the app in the iPhone simulator's own Safari, with real touches.

Run by .github/workflows/iphone.yml on a Mac; it can't run on Windows.
Writes pictures, a film and what it found to out/.
"""
import json, os, signal, subprocess, sys, time
from selenium import webdriver
from selenium.webdriver.safari.options import Options
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput

UDID, PART, URL = sys.argv[1], sys.argv[2], 'http://localhost:8000/'
os.makedirs('out', exist_ok=True)
o = Options()
for k, v in {'platformName': 'iOS', 'safari:useSimulator': True, 'safari:deviceUDID': UDID}.items(): o.set_capability(k, v)
for attempt in range(6):
    try: d = webdriver.Safari(options=o); break
    except Exception as e: print('driver', e); time.sleep(10)
bad = []

def js(s, *a): return d.execute_script(s, *a)
def where(): return js("return document.querySelector('#app').dataset.page + (document.querySelector('#app').classList.contains('is-down') ? ' (down)' : '') + ' ' + location.hash")
def finger(points, ms=16):
    b = ActionBuilder(d, mouse=PointerInput('touch', 'finger'), duration=ms)
    p = b.pointer_action
    p.move_to_location(*map(int, points[0])); p.pointer_down()
    for q in points[1:]: p.move_to_location(*map(int, q))
    if len(points) == 1: p.pause(0.06)
    p.pointer_up(); b.perform()
def mid(sel): return js("const r=document.querySelector(arguments[0]).getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]", sel)
def tap(sel): finger([mid(sel)])
def shot(name): d.save_screenshot(f'out/{name}.png')
def expect(text, ok):
    print(('ok   ' if ok else 'BAD  ') + text, flush=True)
    if not ok: bad.append(text)
class Film:
    def __init__(s, name): s.name = name
    def __enter__(s):
        s.p = subprocess.Popen(['xcrun', 'simctl', 'io', UDID, 'recordVideo', '--codec=h264', '--force', f'out/{s.name}.mov'], stderr=subprocess.DEVNULL); time.sleep(2.5)
    def __exit__(s, *a): 
        time.sleep(.6); s.p.send_signal(signal.SIGINT)
        try: s.p.wait(20)
        except subprocess.TimeoutExpired: s.p.kill(); print('     no film this time')
# how steady the page ran while something moved: every gap between frames, in ms
COUNT = "window.gaps=[];let l=performance.now();window.counting=true;(function f(t){const n=performance.now();gaps.push(Math.round(n-l));l=n;if(counting)requestAnimationFrame(f)})()"
def frames(label, run):
    js(COUNT); run(); time.sleep(.7)
    g = js("counting=false;return gaps")
    print(f'     {label}: {len(g)} frames, longest gaps {sorted(g)[-6:]}', flush=True)

# ===== start
d.get(URL)
for i in range(14):     # the cover screen, until the notebook opens
    if i in (0, 1, 3): shot(f'0-opening-{i}')
    if js("return !document.querySelector('#opening')"): break
    time.sleep(.7)
print('     open after', js("return Math.round(performance.now())"), 'ms or less')
time.sleep(1)
print(js('return navigator.userAgent'), js('return [innerWidth, innerHeight, devicePixelRatio]'))
js("window.errs=[]; addEventListener('error', e => errs.push(e.message))")
shot('0-cover')
def tabs():
    for name in ['today', 'stats', 'notebook', 'more', 'today', 'more', 'stats']:
        frames(name, lambda: tap(f'.tab[data-tab="{name}"]'))
        expect(f'one tap on {name} opens it: {where()}', where() == f'{name} #{name}')
    shot('1-stats')
def map_():
    for i in range(2):
        frames('down', lambda: tap('.tab[data-tab="map"]'))
        expect(f'one tap on map goes down: {where()}', '#map' in where())
        time.sleep(2.5 if i else 5)
        shot(f'2-map-{i}')
        frames('up', lambda: tap('.tab[data-tab="notebook"]'))
        expect(f'one tap on notebook comes up: {where()}', where() == 'notebook #notebook')
        time.sleep(.5)
def drag():
    x, y = mid('.rings')
    H = js('return innerHeight')
    frames('drag down', lambda: finger([(x, y + (H * .72 - y) * i / 24) for i in range(25)], 30))
    expect(f'dragged down: {where()}', '#map' in where())
    time.sleep(1)
    shot('3-dragged')
    top = js("return document.querySelector('.peek').getBoundingClientRect().top + 14")
    frames('drag up', lambda: finger([(x, top + (y - top) * i / 24) for i in range(25)], 30))
    time.sleep(1)
    expect(f'dragged up: {where()}', '#map' not in where())
with Film(PART): {'tabs': tabs, 'map': map_, 'drag': drag}[PART]()
print('page errors', js('return errs'))
shot('4-end')
d.quit()
print('\n'.join(['', f'{len(bad)} went wrong'] + bad))
sys.exit(1 if bad else 0)
