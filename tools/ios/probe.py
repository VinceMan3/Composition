"""What does one tap do? A plain link first, then the app as it was, then the app now."""
import sys, time
sys.argv = [sys.argv[0], sys.argv[1], 'probe']
exec(open('tools/ios/drive.py').read().split('# ===== start')[0])
LOG = """window.seen=[];for(const k of ['touchstart','touchend','touchcancel','pointerdown','pointerup','pointercancel','mousemove','mousedown','click','hashchange'])
addEventListener(k,e=>seen.push(k+':'+((e.target.closest&&e.target.closest('a,button')||e.target).className||e.target.tagName||'')+(e.defaultPrevented?'!':'')),{capture:true,passive:true})"""
def one(label, sel, ms=.06):
    js('seen.length=0'); x, y = mid(sel); b = ActionBuilder(d, mouse=PointerInput('touch', 'finger'), duration=16); p = b.pointer_action
    p.move_to_location(int(x), int(y)); p.pointer_down(); p.pause(ms); p.pointer_up(); b.perform(); time.sleep(1.2)
    print(f'  {label}: {js("return location.hash")} {js("return seen")}', flush=True)
for name, url in [('plain link', '/plain.html'), ('last night', '/old/index.html'), ('now', '/index.html'), ('now, again', '/index.html')]:
    d.get('http://localhost:8000' + url); time.sleep(6); js(LOG); print(name, js('return [innerHeight, !!document.querySelector("#opening")]'), flush=True)
    for sel in (['a'] if 'plain' in name else ['.tab[data-tab="today"]', '.tab[data-tab="stats"]', '.tab[data-tab="today"]']):
        for ms in (.06, .15): one(f'{sel} {ms}', sel, ms)
    if name != 'plain link':
        d.find_element('css selector', '.tab[data-tab="more"]').click(); time.sleep(1); print('  driver click:', js('return location.hash'), js('return seen'))
d.quit()
