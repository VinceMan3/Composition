"""Checks for steps 1 and 2. Run: python3 test/run.py [base_url] [out_dir]"""
import sys, os, json, re, pathlib
exec(open(os.path.join(os.path.dirname(__file__), 'common.py')).read())
KEY = 'composition.app.v1'
saved = lambda page: json.loads(page.evaluate(f"localStorage.getItem('{KEY}')"))
toast = lambda page: page.evaluate("document.getElementById('toast').hidden ? '' : document.getElementById('toast').textContent")

def has_turned(page, side):
    # he has turned round: wait for the heading to say so (up to 5 seconds on a busy computer), then let the turn finish
    try: page.wait_for_function("side => document.querySelector('.map-heading')?.textContent === side", arg=side, timeout=5000)
    except Exception: pass      # the check after this one says what is wrong
    page.wait_for_timeout(500)

def go(page, name):
    page.evaluate("n => { location.hash = n; }", name); settle(page, name)

def part(page, id):
    # A divider along the top of a tab.
    page.click(f'.divider[data-divider={id}]'); page.wait_for_timeout(160)

def location_is(page, name):
    return page.evaluate('location.hash') == '#' + name

def tab(page, name):
    # The cover has no tab: the "Composition" name at the top opens it.
    page.click('#wordmark' if name == 'cover' else f'.tab[data-tab={name}]'); settle(page, name)

TODAY = '2026-11-13T12:00:00'

def open_app(browser, w=390, h=844, **kw):
    ctx = browser.new_context(service_workers='block', viewport={'width': w, 'height': h}, **kw)
    page = ctx.new_page(); errors = []; wire(page, errors)
    # The checks' saved pages are dated around this day, so the calendar and
    # "this week" read the same whatever day the checks run.
    page.clock.set_system_time(TODAY)
    page.goto(BASE); page.wait_for_selector('.page'); page.evaluate('document.fonts.ready'); page.wait_for_timeout(250)
    return ctx, page, errors

def add_lift(page, text):
    page.click('text=+ Lift'); settle(page, 'add')
    page.fill('.search', text); page.wait_for_timeout(60)
    page.click(f'.pick-name:text-is("{text}")'); settle(page, 'today')

SEED = """() => {
  const set = (w, r) => ({ w: String(w), r: String(r), rpe: '', done: true });
  const data = { version: 1, settings: { sound: true, units: 'lb', restSeconds: 120 }, draft: null, customLifts: [],
    pages: [{ id: 'old1', date: '2026-11-09', title: 'Chest day', startedAt: 1, filedAt: 2, unit: 'lb',
      lifts: [{ liftId: 'bench-press', sets: [set(185, 5), set(185, 5), set(185, 4)] },
              { liftId: 'db-fly', sets: [set(30, 12), set(30, 10)] },
              { liftId: 'plank', sets: [set('', 45)] }] }] };
  localStorage.setItem('composition.app.v1', JSON.stringify(data));
}"""

# A few months of pages, for anything that needs a well used notebook.
MONTHS = """() => {
      const set = (w, r) => ({ w: String(w), r: String(r), rpe: '', done: true });
      const days = ['2026-10-28', '2026-10-30', '2026-11-02', '2026-11-04', '2026-11-06', '2026-11-09', '2026-11-11'];
      const pages = days.map((date, i) => ({ id: 'm' + i, date, title: i % 2 ? 'Back day' : 'Leg day', startedAt: 0, filedAt: 1, unit: 'lb',
        lifts: [{ liftId: i % 2 ? 'deadlift' : 'squat', sets: [set(300, 5)] }], cardio: i === 6 ? [{ kindId: 'heavy-bag', values: {}, done: true }] : [] }));
      localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb', restSeconds: 120 }, draft: null, customLifts: [], pages }));
    }"""

# The working notes Claude reads each session keep Vince's no em dash rule.
for _doc in ['CLAUDE.md'] + ['notes/' + n for n in sorted(os.listdir(os.path.join(REPO, 'notes')))]:
    check(_doc + ' has no em dashes', '\u2014' not in open(os.path.join(REPO, _doc), encoding='utf-8').read())

# Back day's corner sketch is not the same picture as the one framed on Stats.
check('back day has its own sketch, not the Stats one', "Back: 'sketch-back-double-biceps" not in open(os.path.join(REPO, 'content/poses.js')).read())

# Every stylesheet closes what it opens. The preview joins them into one, and a
# stray brace there silently drops the first rule of the next sheet.
for sheet in ['content/colors.css'] + sorted('styles/' + f for f in os.listdir(os.path.join(REPO, 'styles')) if f.endswith('.css')):
    text = re.sub(r'/\*.*?\*/', '', open(os.path.join(REPO, sheet)).read(), flags=re.S)
    depth, low = 0, 0
    for ch in text:
        depth += (ch == '{') - (ch == '}'); low = min(low, depth)
    check(f'{sheet}: every brace is closed, none extra', depth == 0 and low == 0, f'{depth} {low}')
    check(f'{sheet}: no blended backgrounds, which an iPhone leaves out (cream paper turned white)', 'background-blend-mode' not in text)

# One set of materials: only printed headings keep a hard offset shadow, and
# words come in the sizes named at the top of base.css (the trading cards are
# printed, so they have their own).
for _f in ['styles/base.css', 'styles/pages.css', 'styles/tabs.css', 'styles/feel.css']:
    _css = re.sub(r'/\*.*?\*/', '', open(os.path.join(REPO, _f), encoding='utf-8').read(), flags=re.S)
    _hard = [m for m in re.findall(r'box-shadow:[^;]*', _css) if re.search(r'\b[1-9]px [1-9]px 0 var', m)]
    check(_f + ': no printed shadows on buttons or cards', not _hard, str(_hard[:2]))
    _own = [m for m in re.findall(r'font-size: (\d+)px', _css) if int(m) > 10 and m != '23']
    check(_f + ': every size of writing is one of the named ones', not _own, str(_own))

# The 3D figure has to load quickly on a phone.
_size = os.path.getsize(os.path.join(REPO, 'model/figure.bin'))
check('the 3D model is under 6 MB', _size < 6e6, str(_size))
for _f in sorted(f for f in os.listdir(os.path.join(REPO, 'art')) if f.startswith(('room-', 'shade-'))):
    check(f'{_f} is under 250 KB', os.path.getsize(os.path.join(REPO, 'art', _f)) < 250e3)
_missing = [f'room-{a}-{w}-{l}{e}.webp' for a in ('rack', 'platform', 'cables', 'iron', 'legs') for w in ('planks', 'brick', 'hall', 'concrete', 'tin') for l in ('up', 'down') for e in ('', '-wide', '-soft', '-wide-soft') if not os.path.exists(os.path.join(REPO, 'art', f'room-{a}-{w}-{l}{e}.webp'))]
check('the connected gym: every area has its room in every wall, both lights, both sizes', not _missing, str(_missing[:4]))
# The gym in real 3D (model/gym, made by tools/art/clay/export.py, glb.py and gymship.py).
_gym = os.path.join(REPO, 'model/gym')
_pieces = json.load(open(os.path.join(_gym, 'pieces.json')))
_files = sorted({v['file'] for v in _pieces['pieces'].values()})
_need = [f'gym-{f}.glb' for f in _files] + [f'{l}-{f}.webp' for f in _files for l in ('day', 'dim')]
check('3D gym: every piece of it, and its light in both looks, is there', all(os.path.exists(os.path.join(_gym, f)) for f in _need), str([f for f in _need if not os.path.exists(os.path.join(_gym, f))]))
_gz = [f for f in _need if f.endswith('.glb') and open(os.path.join(_gym, f), 'rb').read(2) != b'\x1f\x8b']
check('3D gym: its shapes are squeezed small for the phone', not _gz, str(_gz))
_mb = sum(os.path.getsize(os.path.join(_gym, f)) for f in _need if f.startswith(('gym-main', 'day-main', 'gym-planks', 'day-planks'))) / 1e6
check('3D gym: the first look (the gym and one wall) is under 12 MB to fetch', _mb < 12, f'{_mb:.1f} MB')
_lifts = open(os.path.join(REPO, 'app/figure/lifts.js'), encoding='utf-8').read()
_named = set(re.findall(r"bar: '([^']+)'", _lifts)) | {n for g in re.findall(r"(?:hide|show): \[([^\]]*)\]", _lifts) for n in re.findall(r"'([^']+)'", g)}
check('3D gym: every bar and bench the lifts use is a piece of the gym', _named <= set(_pieces['pieces']), str(sorted(_named - set(_pieces['pieces']))))
# Every plate of a bar the lifts carry is part of that bar, so it lifts with it. Anything the export could
# not file under a piece goes to the building (`shell`), so none of the building may sit inside a bar's
# space (Dec 22: two plates of the deadlift bar were filed with the building and stayed on the floor).
def _glb_points(name):
    import gzip, struct
    b = open(os.path.join(_gym, name), 'rb').read()
    b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); data = b[20 + n + 8:]
    out = {}
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        a = j['accessors'][j['meshes'][nd['mesh']]['primitives'][0]['attributes']['POSITION']]; v = j['bufferViews'][a['bufferView']]
        raw = data[v.get('byteOffset', 0) + a.get('byteOffset', 0):]; stride = v.get('byteStride', 6)
        t, sc = nd.get('translation', [0, 0, 0]), nd.get('scale', [1, 1, 1])
        out[nd['name']] = [tuple(t[k] + sc[k] * struct.unpack_from('<HHH', raw, i * stride)[k] for k in range(3)) for i in range(a['count'])]
    return out
_pts = _glb_points('gym-main.glb')
for _bar in sorted(n for n in _named if 'bar' in n):
    (_x0, _y0, _z0), (_x1, _y1, _z1) = _pieces['pieces'][_bar]['box']
    _in = sum(1 for (x, y, z) in _pts['shell'] if _x0 + .01 < x < _x1 - .01 and _y0 + .01 < y < _y1 - .01 and _z0 + .01 < z < _z1 - .01)
    check(f'3D gym: {_bar}: every plate is part of the bar, so all of them lift with it', _in == 0, f'{_in} points of the building inside it')

with sync_playwright() as p:
    # No 3D here, so these checks cover the flat drawing (what phones without
    # WebGL2 get, and what shows while the 3D figure loads). The 3D figure has
    # its own checks near the end, in a browser that can draw it.
    browser = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-3d-apis'])

    # ---------- every page fits, at three sizes ----------
    for label, w, h in [('phone', 390, 844), ('small', 360, 640), ('desktop', 1280, 800)]:
        if os.environ.get('ONE_SIZE', label) != label: continue   # check-all.py runs the sizes side by side
        ctx, page, errors = open_app(browser, w, h, device_scale_factor=2 if label != 'desktop' else 1)
        check(f'{label}: fonts loaded', page.evaluate("['Bowlby One','Archivo Narrow','Special Elite','Handlee'].every(f => document.fonts.check('16px \"'+f+'\"'))"))
        page.evaluate(SEED); page.reload(); page.wait_for_selector('.page'); page.wait_for_timeout(200)
        def fits(name):
            page.wait_for_timeout(100)
            o = overflow(page)
            bad = [b for b in o['bad'] if 'chip' not in str(b) and 'sticker' not in str(b) and b not in ('IMG', 'tc-sun', 'tc-bands') and 'tab-mark' not in str(b)]   # chips scroll sideways, stickers may hang off the cover, and the card's own window cuts off its sunburst and rings, and the tab highlighter springs a hair past the end, on purpose (the tab bar clips it)
            check(f'{label}: {name} fits the width', not bad and not o['hscroll'] and not o['doc'], json.dumps(o) if (bad or o['hscroll'] or o['doc']) else '')
            page.screenshot(path=f'{OUT}/{label}-{name}.png')
        fits('cover')
        tab(page, 'today'); fits('start')
        page.click('.repeat'); page.wait_for_selector('.title-input'); fits('writing')
        page.click('text=+ Lift'); settle(page, 'add'); fits('add')
        page.click('.browse > .btn'); page.click('text=+ Add helper muscles'); fits('add-new-lift')
        go(page, 'today')
        for i in range(3): page.click(f'.check >> nth={i}')
        page.click('.rest-btn'); page.wait_for_timeout(250); fits('resting'); page.click('.rest-stop')
        page.click('text=File page'); page.click('css=.page-foot >> text=Tap again'); settle(page, 'filed'); page.wait_for_timeout(800); fits('filed')
        tab(page, 'notebook'); page.click('.filed-row >> nth=0'); settle(page, 'page'); fits('page')
        page.click('text=Fix this page'); page.wait_for_selector('.title-input'); fits('page-fix'); page.click('text=Back without saving')
        page.click('.lift-link >> nth=0'); settle(page, 'lift'); fits('lift')
        go(page, 'library'); fits('library')
        go(page, 'gym'); fits('gym'); part(page, 'backup'); fits('backup'); part(page, 'settings')
        go(page, 'stats'); fits('stats-full')
        for d in ['body', 'calendar', 'records', 'lifts']: part(page, d); fits('stats-' + d)
        go(page, 'calc'); fits('calc')
        for name in ['notebook', 'stats', 'more', 'map']:
            tab(page, name); fits(name)
            check(f'{label}: {name} tab marked current', page.get_attribute(f'.tab[data-tab={name}]', 'aria-current') == 'page')
        page.wait_for_selector('.map-stage.is-ready')
        page.locator('.mm-front .mm-muscle[data-part="chest-middle"]').first.click(); page.wait_for_timeout(450); fits('map-card')
        page.click('.tc-front .tc-flip'); page.wait_for_timeout(500); fits('map-card-back')
        page.click('.map-list-btn'); page.wait_for_timeout(200); fits('map-list')
        tab(page, 'cover'); fits('cover-after')
        check(f'{label}: on the cover no tab is marked', page.locator('.tab[aria-current]').count() == 0)
        imgs = page.evaluate("[...document.images].map(i => [i.src.split('/').pop(), i.complete && i.naturalWidth > 0])")
        check(f'{label}: cover art loads', all(ok for _, ok in imgs), str(imgs))
        plate = page.evaluate("(() => { const g = document.querySelector('.gold'), r = g.getBoundingClientRect(), n = [...g.querySelectorAll('span')].every(e => e.scrollWidth <= e.clientWidth + 1 || getComputedStyle(e).display === 'inline'); return [r.width, r.height, n]; })()")
        check(f'{label}: the gold plate is on the cover and nothing on it is cut off', plate[0] > 200 and plate[1] > 70 and plate[2], str(plate))
        check(f'{label}: no console errors', not errors, '; '.join(errors[:4]))
        ctx.close()

    # ---------- turning pages ----------
    ctx, page, errors = open_app(browser)
    page.click('.tab[data-tab=today]'); page.wait_for_selector('.sheet')
    mid = page.evaluate("({up: !!document.querySelector('.sheet-up'), strips: document.querySelectorAll('.sheet-strip').length, shade: !!document.querySelector('.shade.is-clearing'), below: document.querySelector('.stack > .page').dataset.page})")
    check('forward: the old page curls up in strips over the new one', mid == {'up': True, 'strips': 5, 'shade': True, 'below': 'today'}, str(mid))
    settle(page, 'today')
    page.click('#wordmark'); page.wait_for_selector('.sheet')
    mid = page.evaluate("({down: !!document.querySelector('.sheet-down'), shade: !!document.querySelector('.shade.is-falling'), pages: document.querySelectorAll('.stack > .page').length})")
    check('backward: the new page falls onto the old one', mid == {'down': True, 'shade': True, 'pages': 2}, str(mid))
    settle(page, 'cover')
    flip = page.evaluate("parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--flip'))")
    check('flip is quicker than step 1', flip < 400, str(flip))
    for name in ['today', 'stats', 'notebook', 'more', 'map', 'stats']:
        page.click(f'.tab[data-tab={name}]', no_wait_after=True)
    settle(page, 'stats')
    check('rapid taps: ends on last tab, nothing left over', page.evaluate("[document.querySelectorAll('.stack > *').length, location.hash]") == [1, '#stats'])
    tab(page, 'cover'); page.click('.cover-card .btn'); settle(page, 'today')
    check('cover button opens today', page.evaluate("location.hash") == '#today')
    page.click('#wordmark'); settle(page, 'cover')
    page.go_back(); settle(page, 'today')
    check('browser back flips back', True)
    go(page, 'stats')
    page.evaluate("location.hash = 'add'"); settle(page, 'today'); check('add a lift without a page goes to today', page.evaluate("location.hash") == '#today')
    go(page, 'stats')
    page.evaluate("location.hash = 'filed'"); settle(page, 'today'); check('page filed with nothing filed goes to today', page.evaluate("location.hash") == '#today')
    page.evaluate("location.hash = 'nonsense'"); settle(page, 'cover')
    check('unknown address falls back to cover', True)
    go(page, 'more'); part(page, 'gym')
    page.wait_for_function("[...document.querySelectorAll('.page .gym-view img')].every(i => i.complete)")
    check('gym page: every thing has its picture', page.evaluate("[...document.querySelectorAll('.page .gym-view img')].filter(i => i.naturalWidth > 0).length") == 23)
    part(page, 'settings')
    check('turning pages: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- the verse ----------
    ctx, page, errors = open_app(browser)
    v = page.evaluate("[document.querySelector('.verse-text').textContent.length > 20, /\\d+:\\d+/.test(document.querySelector('.verse-ref').textContent)]")
    check('cover shows a verse and its reference', v == [True, True], str(v))
    ctx.close()
    seen = []
    for day in ['2026-11-12T09:00:00', '2026-11-12T23:30:00', '2026-11-13T00:10:00', '2026-11-14T12:00:00']:
        ctx = browser.new_context(service_workers='block', viewport={'width': 390, 'height': 844}); page = ctx.new_page(); errors = []; wire(page, errors)
        page.clock.set_fixed_time(day)
        page.goto(BASE); page.wait_for_selector('.verse-ref')
        seen.append(page.text_content('.verse-ref')); ctx.close()
    check('verse holds all day and changes at midnight', seen[0] == seen[1] and seen[1] != seen[2] and seen[2] != seen[3], str(seen))

    # ---------- logging a first page ----------
    ctx, page, errors = open_app(browser)
    page.add_init_script("window.__bells = 0;")
    tab(page, 'today')
    check('no past pages: no repeat list', page.locator('.repeat').count() == 0 and 'false' not in page.inner_text('.page'))
    page.fill('.write-in', 'Push day'); page.keyboard.press('Enter'); page.wait_for_selector('.title-input')
    check('typed title starts the page', page.input_value('.title-input') == 'Push day' and saved(page)['draft']['title'] == 'Push day')
    page.click('text=File page')
    check('cannot file an empty page', toast(page) == 'Check off at least one thing first.' and saved(page)['draft'] is not None)
    add_lift(page, 'Bench Press')
    check('lift added with three open sets', page.locator('.set-row').count() == 3 and page.text_content('.lift-last') == 'first time in the notebook')
    check('first open set is the active one, with the tools under it', page.evaluate("document.querySelector('.set-row.is-active + .set-tools') !== null && document.querySelectorAll('.set-row.is-active').length === 1"))
    page.click('.check >> nth=0')
    check('checking an empty set asks for reps', toast(page) == 'Write the reps first.' and page.get_attribute('.check >> nth=0', 'aria-pressed') == 'false')
    ins = page.locator('.set-row input')
    ins.nth(0).fill('185'); ins.nth(1).fill('5'); page.fill('.rpe', '8.5')
    check('plates for 185', page.inner_text('.plates').replace('\n', ' ').upper().split() == 'EACH SIDE 45 25 ON A 45 LB BAR'.split(), page.inner_text('.plates'))
    page.click('.warm-btn'); page.wait_for_timeout(100)
    warm = page.evaluate("[...document.querySelectorAll('.warm-step')].map(r => [r.querySelector('.warm-n').textContent, [...r.querySelectorAll('.plate')].map(p => p.textContent).join(' ')])")
    check('warm-ups up to 185: the bar, then about 40, 60 and 80 percent on whole plates', warm == [['45 × 10', ''], ['75 × 5', '10 5'], ['115 × 3', '35'], ['145 × 2', '45 5']], str(warm))
    page.click('.warm-btn'); page.wait_for_timeout(100)
    check('the warm-ups fold away again, and stay off the page', page.is_hidden('.warmups') and len(saved(page)['draft']['lifts'][0]['sets']) == 3)
    page.click('button[aria-label="More weight"]')
    check('+5 raises the weight', ins.nth(0).input_value() == '190' and saved(page)['draft']['lifts'][0]['sets'][0]['w'] == '190')
    page.click('button[aria-label="Less weight"]'); page.click('button[aria-label="More reps"]'); page.click('button[aria-label="Fewer reps"]')
    check('steppers return to 185 x 5', [ins.nth(0).input_value(), ins.nth(1).input_value()] == ['185', '5'])
    page.click('.check >> nth=0'); page.wait_for_timeout(350)
    s0 = saved(page)['draft']['lifts'][0]['sets'][0]
    check('set checked and saved with RPE', s0 == {'w': '185', 'r': '5', 'rpe': '8.5', 'done': True}, str(s0))
    check('check mark is drawn', page.evaluate("getComputedStyle(document.querySelector('.check path')).strokeDashoffset") == '0px')
    check('next set becomes active, pencilled with the set above', page.evaluate("[...document.querySelectorAll('.set-row')].findIndex(r => r.classList.contains('is-active'))") == 1 and [ins.nth(2).get_attribute('placeholder'), ins.nth(3).get_attribute('placeholder')] == ['185', '5'])
    page.click('.check >> nth=1'); page.wait_for_timeout(100)
    check('a tap on the check takes the pencilled numbers', saved(page)['draft']['lifts'][0]['sets'][1]['w'] == '185' and ins.nth(2).input_value() == '185')
    page.click('text=+ Set'); check('add a set', page.locator('.set-row').count() == 4)
    page.click('text=− Set'); check('remove a set', page.locator('.set-row').count() == 3)
    page.click('.check >> nth=0'); check('a set can be unchecked', saved(page)['draft']['lifts'][0]['sets'][0]['done'] is False)
    page.click('.check >> nth=0')
    # a lift of your own
    page.click('text=+ Lift'); settle(page, 'add')
    check('lift list shows all lifts', page.locator('.pick').count() == 97, str(page.locator('.pick').count()))
    page.click('.chip:text-is("Legs")'); n_legs = page.locator('.pick').count()
    check('filter narrows the list', 0 < n_legs < 97, str(n_legs))
    check('lift already on the page is marked', page.evaluate("(document.querySelector('.chip').click(), [...document.querySelectorAll('.pick')].filter(b => b.disabled).length)") == 1)
    check('write-in button is always there', page.locator('text=+ Write in a new lift').count() == 1)
    page.fill('.search', 'Papa press')
    check('write-in button picks up the search', page.text_content('.browse > .btn') == '+ Write in a new lift: Papa press')
    page.click('.browse > .btn')
    check('form opens with the name filled in', page.input_value('.panel .write-in') == 'Papa press' and page.locator('.browse').is_hidden())
    page.click('.panel .chips:not(.muscle-chips) .chip:text-is("Chest")'); page.click('.panel .chip:text-is("Dumbbell")')
    works = '.muscle-chips[data-kind=works]'; helps = '.muscle-chips[data-kind=helps]'
    check('muscles it works: helpers are tucked away at first', page.locator(helps).is_hidden() and page.locator('text=+ Add helper muscles').is_visible())
    page.click(f'{works} .chip:text-is("Chest")'); page.click(f'{works} .chip:text-is("Triceps")')
    page.click('text=+ Add helper muscles')
    page.click(f'{helps} .chip:text-is("Front delts")'); page.click(f'{helps} .chip:text-is("Triceps")')
    check('a muscle is main or a helper, never both', page.get_attribute(f'{works} .chip:text-is("Triceps")', 'aria-pressed') == 'false' and page.get_attribute(f'{helps} .chip:text-is("Triceps")', 'aria-pressed') == 'true')
    page.click(f'{works} .chip:text-is("Triceps")')
    check('and tapping it as main takes it off the helpers', page.get_attribute(f'{helps} .chip:text-is("Triceps")', 'aria-pressed') == 'false')
    page.click('text=Add it to the page'); settle(page, 'today')
    d = saved(page)
    check('own lift is saved with its body part, gear and muscles, and added', d['customLifts'][0] == {'id': 'my-papa-press', 'name': 'Papa press', 'group': 'Chest', 'gear': 'Dumbbell', 'works': 'chest, triceps', 'helps': 'front delts'} and d['draft']['lifts'][1]['liftId'] == 'my-papa-press', str(d['customLifts']))
    check('new lift scrolls into view', page.evaluate("document.querySelector('.page').scrollTop") > 50 or page.evaluate("document.querySelector('.page').scrollHeight <= document.querySelector('.page').clientHeight + 60"))
    go(page, 'library'); page.fill('.search', 'Papa press'); page.click('.pick >> nth=0'); settle(page, 'lift')
    check('its lift page shows the muscles it works, ready to change', page.locator('.lift-muscles').count() == 1 and page.get_attribute(f'{works} .chip:text-is("Chest")', 'aria-pressed') == 'true' and 'chest, triceps' in page.inner_text('.head-block'))
    page.click(f'{works} .chip:text-is("Triceps")'); page.click(f'{works} .chip:text-is("Upper chest")')
    d = saved(page)['customLifts'][0]
    check('changing them saves at once, in the list order', d.get('works') == 'chest, upper chest' and 'chest, upper chest' in page.inner_text('.head-block'), str(d))
    for name in ['Chest', 'Upper chest']: page.click(f'{works} .chip:text-is("{name}")')
    page.click(f'{helps} .chip:text-is("Front delts")')
    d = saved(page)['customLifts'][0]
    check('clearing them all leaves the lift as it was', 'works' not in d and 'helps' not in d, str(d))
    page.click(f'{works} .chip:text-is("Chest")'); page.click(f'{works} .chip:text-is("Triceps")')
    go(page, 'library'); page.fill('.search', 'Bench Press'); page.click('.pick >> nth=0'); settle(page, 'lift')
    check('built-in lifts have no muscle chooser', page.locator('.lift-muscles').count() == 0)
    go(page, 'today')
    # draft survives a reload and shows on the cover
    page.reload(); page.wait_for_selector('.page')
    go(page, 'cover'); check('cover knows a page is in progress', page.text_content('.cover-card-title') == 'Push day' and '2 lifts so far' in page.inner_text('.cover-card'))
    tab(page, 'today'); check('draft survives a reload', page.input_value('.title-input') == 'Push day' and page.inner_text('.set-count') == '2 of 6 sets' and page.locator('.check[aria-pressed=true]').count() == 2)
    # rest timer
    page.evaluate("(() => { const d = JSON.parse(localStorage.getItem('composition.app.v1')); d.settings.restSeconds = 15; localStorage.setItem('composition.app.v1', JSON.stringify(d)); })()")
    page.reload(); page.wait_for_selector('.rest-btn')
    check('rest does not start by itself', page.evaluate("document.getElementById('rest').hidden"))
    page.click('.rest-btn'); page.wait_for_timeout(300)
    check('rest starts when pressed', page.evaluate("!document.getElementById('rest').hidden") and page.text_content('.rest-time') in ('0:15', '0:14'))
    page.click('.rest-controls button >> nth=1'); page.wait_for_timeout(250)
    check('+15 adds time', page.text_content('.rest-time') in ('0:30', '0:29'), page.text_content('.rest-time'))
    tab(page, 'notebook'); check('rest keeps running on other pages', page.evaluate("!document.getElementById('rest').hidden"))
    page.click('.rest-controls button >> nth=0'); page.click('.rest-controls button >> nth=0'); page.wait_for_timeout(1500)
    check('rest ends with its message', page.evaluate("document.getElementById('rest').classList.contains('is-over')") and page.text_content('.rest-label') == 'Rest over. Back to work.')
    tab(page, 'today'); page.click('.rest-btn'); page.click('.rest-stop')
    check('done hides the timer', page.evaluate("document.getElementById('rest').hidden"))
    # filing
    page.click('text=File page')
    check('filing warns about unchecked sets', 'unchecked will be left off' in toast(page) and saved(page)['draft'] is not None)
    page.click('css=.page-foot >> text=Tap again'); settle(page, 'filed'); page.wait_for_timeout(800)
    d = saved(page); pg = d['pages'][-1]
    check('page moves to the notebook, open sets and empty lifts left off', d['draft'] is None and len(d['pages']) == 1 and len(pg['lifts']) == 1 and len(pg['lifts'][0]['sets']) == 2)
    totals = [t.replace(',', '') for t in page.locator('.total-n').all_text_contents()]
    check('totals: 1 lift, 2 sets, 1850 lb', totals[:3] == ['1', '2', '1850'], str(totals))
    check('stamp lands', page.evaluate("getComputedStyle(document.querySelector('.stamp-big')).visibility") == 'visible')
    check('first page has no records', page.locator('.record:not(.is-gym)').count() == 0 and page.text_content('.compare-change') == 'first time')
    check('one page earns nothing for the gym: it is hard to earn', page.locator('.record.is-gym').count() == 0 and saved(page)['gym']['earned'] == {}, str(saved(page)['gym']))
    tab(page, 'notebook'); check('notebook lists the page', 'Push day' in page.inner_text('.filed-list') and '1 lift · 2 sets' in page.inner_text('.filed-list'))
    go(page, 'cover'); check('cover says filed today', 'Filed today'.upper() in page.inner_text('.cover-card').upper())
    check('first page: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- repeating a page ----------
    ctx, page, errors = open_app(browser)
    page.evaluate(SEED); page.reload(); page.wait_for_selector('.page')
    tab(page, 'today')
    check('repeat is offered first', 'Chest day' in page.inner_text('.repeat.is-next') and 'FROM LAST MONDAY' in page.inner_text('.repeat.is-next').upper() and page.is_hidden('.write-in'))
    page.click('.repeat'); page.wait_for_selector('.title-input')
    d = saved(page)['draft']
    check('repeat copies the lifts and set counts', [l['liftId'] for l in d['lifts']] == ['bench-press', 'db-fly', 'plank'] and [len(l['sets']) for l in d['lifts']] == [3, 2, 1])
    check('last time is written under the lift', page.locator('.lift-last').first.text_content() == 'last time: 185 × 5, 5, 4', page.locator('.lift-last').first.text_content())
    check('one lift is open, the others wait on one line each', page.locator('.lift.is-open').count() == 1 and [t.replace('\n', ' ') for t in page.locator('.lift.is-folded').all_inner_texts()] == ['Dumbbell Fly 2 sets', 'Plank 1 set'], str(page.locator('.lift.is-folded').all_inner_texts()))
    ins = page.locator('.set-row input'); pencil = lambda n: ins.nth(n).get_attribute('placeholder')
    check('last time is pencilled in', [pencil(0), pencil(1), pencil(5)] == ['185', '5', '4'])
    ins.nth(0).fill('190'); page.click('.check >> nth=0'); page.wait_for_timeout(100)
    check('beating last time is noted', page.locator('.set-note').first.text_content() == '+5 lb on last time' and 'up' in page.locator('.set-note').first.get_attribute('class'))
    check("today's weight carries down the page", pencil(2) == '190')
    page.click('.check >> nth=1'); page.click('.check >> nth=2'); page.wait_for_timeout(100)
    notes = page.locator('.set-note:not([hidden])').all_text_contents()
    check('each set compares with the same set last time', notes == ['+5 lb on last time', '+5 lb on last time', '+5 lb on last time'], str(notes))
    page.wait_for_selector('.lift.is-done')
    check('a finished lift folds away with its best set, and the next one opens', page.inner_text('.lift.is-done').replace('\n', ' ') == 'Bench Press 190 × 5' and page.inner_text('.lift.is-open .lift-name') == 'Dumbbell Fly' and page.inner_text('.lift-place').upper() == '2ND OF 3', page.inner_text('.lift.is-done'))
    check('and the count at the top keeps up', page.inner_text('.set-count') == '3 of 6 sets')
    page.click('.check >> nth=0'); page.wait_for_timeout(80)
    check('matching last time says so', page.locator('.set-note:not([hidden])').first.text_content() == 'same as last time')
    page.click('.lift.is-folded:has-text("Plank")')
    check('tapping a folded lift opens it; a timed one counts seconds', page.locator('.lift.is-open').count() == 1 and 'SEC' in page.inner_text('.set-cols').upper())
    check('and the one you left says how far it got', '1 of 2' in page.inner_text('.lift:has-text("Dumbbell Fly")'))
    page.click('text=File page'); page.click('css=.page-foot >> text=Tap again'); settle(page, 'filed'); page.wait_for_timeout(700)
    check('record is called out', page.locator('.record:not(.is-gym)').count() == 1 and 'Bench Press' in page.inner_text('.record:not(.is-gym)') and 'est. max 222 lb · was 216' in page.inner_text('.record:not(.is-gym)'), page.locator('.record').first.inner_text() if page.locator('.record').count() else 'none')
    rows = page.locator('.compare-row').all_inner_texts()
    check('each lift compares with last time', len(rows) == 2 and '+5 lb' in rows[0] and 'same' in rows[1], str(rows))
    page.screenshot(path=f'{OUT}/filed-record.png')
    # tear out
    tab(page, 'today'); page.click('text=A fresh page'); page.click('.chip:text-is("Arms")'); page.wait_for_selector('.title-input')
    page.click('text=Tear out this page'); check('tear out needs two taps', saved(page)['draft'] is not None)
    page.click('text=Tap again to throw it away'); page.wait_for_selector('.repeat')
    check('page torn out', saved(page)['draft'] is None and len(saved(page)['pages']) == 2)
    check('repeating: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- settings, backup, restore ----------
    ctx, page, errors = open_app(browser)
    page.evaluate(SEED); page.reload(); page.wait_for_selector('.page')
    tab(page, 'more')
    page.click('.seg[aria-label="Sound"] button:last-child')
    check('sound off saved', saved(page)['settings']['sound'] is False and toast(page) == 'Sound is off.')
    page.click('button[aria-label="Fifteen seconds longer"]')
    check('rest length changes and saves', saved(page)['settings']['restSeconds'] == 135 and page.text_content('.stepper-value') == '2:15')
    page.reload(); page.wait_for_selector('.page')
    check('settings survive a reload', page.get_attribute('.seg[aria-label="Sound"] button:last-child', 'aria-pressed') == 'true' and page.text_content('.stepper-value') == '2:15')
    tab(page, 'today'); page.click('.repeat'); page.wait_for_selector('.rest-btn')
    check('rest button shows the new length', page.text_content('.rest-btn') == 'Rest 2:15')
    tab(page, 'more')
    page.click('.seg[aria-label="Sound"] button:first-child')
    for i in range(5): page.click(f'.page .wrap button:nth-child({i+1})')
    page.wait_for_timeout(350)
    check('stamp appears', page.evaluate("!document.querySelector('.stamp').hidden"))
    part(page, 'backup'); page.click('text=Make a backup'); backup = page.input_value('textarea[readonly]'); b = json.loads(backup)
    check('backup holds pages and the page in progress', b['app'] == 'composition' and len(b['data']['pages']) == 1 and b['data']['draft']['title'] == 'Chest day')
    with page.expect_download() as dl: page.click('text=Save it as a file'); said = toast(page)   # read now: the message is only up for a moment
    d = dl.value; d.save_as(os.path.join(TMP, 'check-backup.json')); fb = json.load(open(os.path.join(TMP, 'check-backup.json')))
    check('backup: it can be saved as a dated file', d.suggested_filename.startswith('composition-backup-2026-11-13') and fb['app'] == 'composition' and len(fb['data']['pages']) == 1 and said == 'Backup file saved.', d.suggested_filename + ' ' + said)
    with page.expect_download() as dl: page.click('text=Save a spreadsheet')
    d = dl.value; d.save_as(os.path.join(TMP, 'check-sheet.csv')); rows = open(os.path.join(TMP, 'check-sheet.csv'), newline='').read().split('\r\n')
    check('spreadsheet: a dated CSV with a header row', d.suggested_filename == 'composition-2026-11-13.csv' and rows[0] == 'Date,Page,Kind,Name,Set,Weight,Unit,Reps,RPE,Detail', rows[0])
    lifts = [r for r in rows[1:] if ',Lift,' in r]
    check('spreadsheet: one row for each set written on a filed page', len(lifts) >= 1 and all(r.split(',')[0] for r in lifts), str(rows[:4]))
    page.evaluate("localStorage.clear()"); page.reload(); page.wait_for_selector('.page')
    part(page, 'backup'); page.click('text=Restore from this backup'); check('restore: empty box refused', toast(page) == 'Paste a backup first.')
    page.fill('textarea:not([readonly])', 'hello there'); page.click('text=Restore from this backup')
    check('restore: junk refused', toast(page) == "That doesn't look like a Composition backup.")
    page.fill('textarea:not([readonly])', backup); page.click('text=Restore from this backup')
    check('restore: first tap only arms', len(saved(page)['pages']) == 0)
    page.click('text=Tap again to replace everything'); page.wait_for_timeout(200)
    check('restore: second tap brings everything back', len(saved(page)['pages']) == 1 and saved(page)['draft']['title'] == 'Chest day' and saved(page)['settings']['restSeconds'] == 135)
    page.evaluate("localStorage.clear()"); page.reload(); page.wait_for_selector('.page'); tab(page, 'more'); part(page, 'backup')
    page.set_input_files('.restore-file', os.path.join(TMP, 'check-backup.json')); page.wait_for_timeout(200)
    check('restore: a picked backup file fills the box and arms the button', len(saved(page)['pages']) == 0 and page.locator('text=Tap again to replace everything').count() == 1)
    page.click('text=Tap again to replace everything'); page.wait_for_timeout(200)
    check('restore: the file brings everything back', len(saved(page)['pages']) == 1 and saved(page)['draft']['title'] == 'Chest day')
    page.evaluate(f"localStorage.setItem('{KEY}', '{{not json')"); page.reload(); page.wait_for_selector('.page')
    check('damaged save: app still opens', page.locator('.stack > .page').count() == 1)
    page.evaluate(f"localStorage.setItem('{KEY}', JSON.stringify({{version:1, settings:{{sound:true}}, pages:[]}}))"); page.reload(); page.wait_for_selector('.page')
    tab(page, 'today'); check('a step 1 save still opens', page.locator('.write-in').count() == 1)
    check('settings: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- the gold plate on the cover, the gym page ----------
    ctx, page, errors = open_app(browser)
    check('the gold plate greets someone new', 'Page one is waiting' in page.inner_text('.gold'), page.inner_text('.gold'))
    lies = page.evaluate("""() => { const b = ['.verse', '.gold', '.cover-card'].map(q => document.querySelector(q).getBoundingClientRect()); return [b[1].top - b[0].bottom, b[2].top - b[1].bottom, b[1].left, innerWidth - b[1].right]; }""")
    check('the plate lies between the verse and the card, touching neither', min(lies[:2]) >= 4 and min(lies[2:]) > 10, str(lies))
    check('the today card is small', page.evaluate("document.querySelector('.cover-card').offsetHeight") < 90)
    go(page, 'gym')
    check('the gym page lists 23 things in five places, none earned yet', page.locator('.gym-card').count() == 23 and page.locator('.gym-place').count() == 5 and page.locator('.gym-card.is-plain').count() == 23 and '0 of 44' in page.inner_text('.page'), page.inner_text('.page')[:80])
    check('each says what it takes', all(t in page.inner_text('.gym-card[data-thing=bar]') for t in ('1000', '1250', '1500', '0 of 1000 lb')), page.inner_text('.gym-card[data-thing=bar]'))
    check('nothing to put away yet', page.locator('.gym-card .btn').count() == 0)
    # seeing a thing in chrome or gold before it is earned
    check('preview: every card offers each metal it can turn, by name', page.locator('.gym-card[data-thing=bench] .gym-see').all_inner_texts() == ['See it in chrome', 'See it in gold'] and page.locator('.gym-card[data-thing=bar] .gym-see').count() == 3 and page.locator('.gym-see').count() == 44, str(page.locator('.gym-card[data-thing=bench] .gym-see').all_inner_texts()))
    check('preview: the buttons are big enough to tap', page.locator('.gym-see').evaluate_all("els => els.every(e => e.offsetHeight >= 36)"))
    page.click('.gym-card[data-thing=bench] .gym-see[data-look=bench-gold]'); page.wait_for_timeout(250)
    card_ = "[document.querySelector('.gym-card[data-thing=bench] .gym-view img').dataset.gym, document.querySelector('.gym-card[data-thing=bench] .gym-tag')?.textContent, document.querySelector('.room-thing[data-thing=bench]')?.dataset.gym, document.querySelector('.room-thing[data-thing=bench]')?.classList.contains('is-preview')]"
    check('preview: the card and the garage show it in gold, marked as a preview', page.evaluate(card_) == ['bench-gold', 'Preview', 'bench-gold', True], str(page.evaluate(card_)))
    check('preview: nothing is earned by looking', not (saved(page).get('gym') or {}).get('earned'), str(saved(page).get('gym')))
    page.wait_for_timeout(4200)
    check('preview: after a few seconds both go back to plain', page.evaluate(card_) == ['bench', None, 'bench', False], str(page.evaluate(card_)))
    page.click('.gym-card[data-thing=rack] .gym-see[data-look=rack-chrome]'); page.wait_for_timeout(150); page.click('.gym-card[data-thing=bench] .gym-see[data-look=bench-chrome]'); page.wait_for_timeout(150)
    check('preview: one at a time; a second one puts the first back', page.evaluate("[...document.querySelectorAll('.gym-tag')].length") == 1 and page.evaluate("document.querySelector('.gym-card[data-thing=rack] .gym-view img').dataset.gym") == 'rack' and page.evaluate("document.querySelector('.room-thing[data-thing=rack]')?.dataset.gym") == 'rack')
    check('gym page: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- earning things for the gym ----------
    EARN = """() => {
      const set = (w, r) => ({ w: String(w), r: String(r), rpe: '', done: true });
      const day = n => '2026-10-' + String(n).padStart(2, '0');
      const page = (n, lifts, cardio) => ({ id: 'p' + n, date: day(n), title: 'Day ' + n, startedAt: 1, filedAt: 2, unit: 'lb', lifts, cardio: cardio || [] });
      const bag = { kindId: 'heavy-bag', values: { rounds: '6', minutes: '18' }, done: true };
      const run = miles => ({ kindId: 'running', values: { miles: String(miles), minutes: '30' }, done: true });
      const pages = [
        page(1, [{ liftId: 'squat', sets: [set(365, 3)] }], [bag, run(4)]),
        page(3, [{ liftId: 'bench-press', sets: [set(245, 2)] }], [bag, run(3)]),
        page(5, [{ liftId: 'deadlift', sets: [set(455, 1)] }], [bag]),
        page(12, [], [bag, run(3.5)]),
        page(20, [], [bag]),
      ];
      localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb', restSeconds: 120 }, draft: null, customLifts: [], pages }));
    }"""
    ctx, page, errors = open_app(browser)
    page.evaluate(EARN); page.reload(); page.wait_for_selector('.page'); page.wait_for_timeout(900)
    earned = sorted(saved(page)['gym']['earned'])
    want = sorted(['bench-chrome', 'rack-chrome', 'plates-chrome', 'bar-chrome'])
    check('past training earns the right metals', earned == want, str(earned))
    check('and each keeps the day it happened', saved(page)['gym']['earned'] == {'rack-chrome': '2026-10-01', 'bench-chrome': '2026-10-03', 'plates-chrome': '2026-10-05', 'bar-chrome': '2026-10-05'}, str(saved(page)['gym']['earned']))
    check('the gold plate shows the Big Three and the next club', page.inner_text('.gold').split()[-2:] == ['pound', 'club'] and 'BIG THREE' in page.inner_text('.gold').upper(), page.inner_text('.gold'))
    go(page, 'gym'); page.wait_for_timeout(200)
    src = "document.querySelector('.gym-card[data-thing=bench] img').src.split('/').pop()"
    if '_local' not in BASE: check('an earned bench is shown in chrome', page.evaluate(src).startswith('gym-bench-chrome'), page.evaluate(src))
    page.click('.gym-card[data-thing=bench] .btn')
    check('it can be put away, and goes back to plain', saved(page)['gym']['away'] == {'bench': True} and page.inner_text('.gym-card[data-thing=bench] .btn').upper() == 'PUT IT OUT' and 'bench-chrome' in saved(page)['gym']['earned'], str(saved(page)['gym']))
    page.click('.gym-card[data-thing=bench] .btn'); check('and put out again', saved(page)['gym']['away'] == {'bench': False})
    tab(page, 'cover')
    page.screenshot(path=f'{OUT}/cover-full.png')
    check('earning: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- cardio ----------
    ctx, page, errors = open_app(browser)
    tab(page, 'today'); page.click('.chip:text-is("Boxing")'); page.wait_for_selector('.title-input')
    check('cardio choices stay closed until asked for', page.locator('.page-foot .chips').is_hidden())
    page.click('text=+ Cardio')
    check('cardio button sits beside the lift button', page.evaluate("document.querySelector('a[href=\"#add\"]').nextElementSibling.textContent") == '+ Cardio' and page.locator('.page-foot .chip').count() == 12)
    page.click('.chip:text-is("Heavy Bag")')
    check('boxing is added, marked in purple', page.locator('.cardio.is-boxing').count() == 1 and page.locator('.cardio-box').all_inner_texts() == ['ROUNDS', 'MIN'] or [t.upper() for t in page.locator('.cardio-box').all_inner_texts()] == ['ROUNDS', 'MIN'])
    page.click('.cardio .check')
    check('cardio needs a number before it can be checked', toast(page) == 'Write a number first.' and saved(page)['draft']['cardio'][0]['done'] is False)
    cb = page.locator('.cardio-box input'); cb.nth(0).fill('6'); cb.nth(1).fill('18')
    page.click('.cardio .check')
    page.click('text=+ Cardio'); page.click('.chip:text-is("Running")')
    check('running asks for miles and minutes', [t.upper() for t in page.locator('.cardio >> nth=1').locator('.cardio-box').all_inner_texts()] == ['MI', 'MIN'])
    d = saved(page)['draft']
    check('cardio is saved on the page', d['cardio'][0] == {'kindId': 'heavy-bag', 'values': {'rounds': '6', 'minutes': '18'}, 'done': True} and d['cardio'][1]['kindId'] == 'running', str(d['cardio']))
    page.reload(); page.wait_for_selector('.cardio'); check('cardio survives a reload', page.locator('.cardio').count() == 2 and page.locator('.cardio .check[aria-pressed=true]').count() == 1)
    page.click('text=File page'); page.click('css=.page-foot >> text=Tap again'); settle(page, 'filed'); page.wait_for_timeout(700)
    pg = saved(page)['pages'][-1]
    check('a page with only cardio can be filed; unchecked cardio is left off', len(pg['lifts']) == 0 and len(pg['cardio']) == 1)
    check('filed page lists the cardio', '6 rounds · 18 min' in page.inner_text('.page') and 'Heavy Bag' in page.inner_text('.page'))
    tab(page, 'notebook'); check('notebook mentions the cardio', 'heavy bag' in page.inner_text('.filed-list'))
    tab(page, 'today'); page.click('.repeat'); page.wait_for_selector('.cardio')
    check('repeating a page brings its cardio back, empty', saved(page)['draft']['cardio'] == [{'kindId': 'heavy-bag', 'values': {}, 'done': False}])
    check('cardio: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- step 3: looking back ----------
    HISTORY = """() => {
      const set = (w, r) => ({ w: String(w), r: String(r), rpe: '', done: true });
      const benches = [[185,5],[190,5],[195,5],[200,4],[205,5]];
      const pages = benches.map(([w, r], i) => ({ id: 'h' + i, date: '2026-10-' + String(1 + i * 7).padStart(2, '0'),
        title: 'Chest day', startedAt: 0, filedAt: 3600000, unit: 'lb',
        lifts: [{ liftId: 'bench-press', sets: [set(w, r), set(w, r)] }, { liftId: 'db-fly', sets: [set(30, 12)] }],
        cardio: i === 4 ? [{ kindId: 'heavy-bag', values: { rounds: '6', minutes: '18' }, done: true }] : [] }));
      localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb', restSeconds: 120 }, draft: null, customLifts: [], pages }));
    }"""
    ctx, page, errors = open_app(browser)
    page.evaluate(HISTORY); page.reload(); page.wait_for_selector('.page')
    tab(page, 'notebook')
    check('notebook lists pages newest first, each one opens', page.locator('.filed-row').count() == 5 and page.locator('.filed-day').first.text_content() == 'Thu29')
    page.click('.filed-row >> nth=0'); settle(page, 'page')
    check('a filed page opens read-only', page.locator('.page input').count() == 0 and page.locator('text=Fix this page').count() == 1)
    check('it shows every set and the cardio', '205 × 5, 5' in page.inner_text('.page') and '6 rounds · 18 min' in page.inner_text('.page'))
    page.click('text=Fix this page'); page.wait_for_selector('.title-input')
    check('fixing opens the boxes', page.locator('.set-row input').count() == 9)
    page.fill('.title-input', 'Heavy chest'); ins = page.locator('.set-row input'); ins.nth(0).fill('210')
    page.click('text=Back without saving'); page.wait_for_selector('.lift-link')
    check('backing out keeps the page as it was', saved(page)['pages'][4]['lifts'][0]['sets'][0]['w'] == '205' and saved(page)['pages'][4]['title'] == 'Chest day')
    page.click('text=Fix this page'); page.wait_for_selector('.title-input')
    page.fill('.title-input', 'Heavy chest'); page.locator('.set-row input').nth(0).fill('210')
    page.click('text=Save the fixes'); page.wait_for_selector('.lift-link')
    pg5 = saved(page)['pages'][4]
    check('saving fixes the page and works its records out again', pg5['title'] == 'Heavy chest' and pg5['lifts'][0]['sets'][0]['w'] == '210' and pg5['summary']['records'][0]['now'] == 245, str(pg5['summary']['records']))
    check('fixed page reads back with the new numbers', 'Heavy chest' in page.text_content('.heading') and '210 × 5' in page.inner_text('.page'))
    page.click('.lift-link >> nth=0'); settle(page, 'lift')
    check('from a page, back says back to the page', page.locator('a[href="#page"]').count() == 1)
    check('a lift name opens its history', page.text_content('.heading') == 'Bench Press' and page.locator('.chart svg').count() == 1)
    check('history shows the best numbers', [t.replace('\n', ' ') for t in page.locator('.total-n').all_inner_texts()] == ['245 lb', '210 lb'], str(page.locator('.total-n').all_inner_texts()))
    check('the chart plots every page and rings the best', page.locator('.chart circle').count() == 5 and page.locator('.chart ellipse').count() == 1)
    page.click('.chart .chip:text-is("Heaviest weight")')
    check('the chart switches to heaviest weight', 'Heaviest weight' in page.text_content('.chart .kicker') and '210' in page.inner_text('.chart'))
    rows = page.locator('.session-row').count()
    check('every session is listed, newest first', rows == 5 and 'OCT 29' in page.locator('.session-row').first.inner_text().upper())
    page.click('.session-row >> nth=4'); settle(page, 'page')
    check('a session opens its page', 'Oct 1' in page.text_content('.page .kicker'))
    go(page, 'notebook'); part(page, 'library')
    check('library puts logged lifts first', page.locator('.pick-name').first.text_content() == 'Bench Press' and '5 pages' in page.locator('.pick').first.inner_text())
    page.fill('.search', 'row'); check('library search', all('row' in t.lower() for t in page.locator('.pick-name').all_text_contents()) and page.locator('.pick').count() > 0)
    page.click('.pick >> nth=0'); settle(page, 'lift')
    check('from the library, back goes to the library', page.locator('a[href="#library"]').count() == 1)
    check('a lift never logged says so', 'Not in the notebook yet' in page.inner_text('.page'))
    go(page, 'notebook'); part(page, 'pages'); page.click('.filed-row >> nth=0'); settle(page, 'page')
    page.click('text=Repeat this page'); settle(page, 'today')
    check('repeat from an old page starts today with its lifts', [l['liftId'] for l in saved(page)['draft']['lifts']] == ['bench-press', 'db-fly'])
    go(page, 'notebook'); page.click('.filed-row >> nth=1'); settle(page, 'page')
    page.click('text=Repeat this page')
    check('cannot repeat while a page is open today', toast(page) == "Finish today's page first." and location_is(page, 'page'))
    page.click('.page-actions .link-btn'); page.click('text=Tap again to throw it away'); settle(page, 'notebook')
    check('a page can be torn out of the notebook', len(saved(page)['pages']) == 4)
    page.reload(); page.wait_for_selector('.page')
    page.evaluate("location.hash = 'page'"); settle(page, 'notebook')
    check('an old page address after a reload goes to the notebook', True)
    check('step 3: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- harder things to earn ----------
    STRONG = """() => {
      const set = (w, r) => ({ w: String(w), r: String(r), rpe: '', done: true });
      const lifts = [{ liftId: 'squat', sets: [set(405, 1)] }, { liftId: 'bench-press', sets: [set(275, 1), set(225, 12)] }, { liftId: 'deadlift', sets: [set(500, 1)] }];
      const pages = [{ id: 's1', date: '2026-10-01', title: 'Heavy', startedAt: 0, filedAt: 1, unit: 'lb', lifts, cardio: [] }];
      localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb', restSeconds: 120 }, draft: null, customLifts: [], pages }));
    }"""
    ctx, page, errors = open_app(browser)
    page.evaluate(STRONG); page.reload(); page.wait_for_selector('.page'); page.wait_for_timeout(300)
    e = saved(page)['gym']['earned']
    check('clubs count real lifts: 1180 earns chrome plates only', 'bar-chrome' in e and 'bar-black' not in e, str(sorted(e)))
    check('an estimated max does not earn a club', 'bar-gold' not in e)
    tab(page, 'stats'); part(page, 'body'); page.fill('.weigh-in', '180'); page.click('.weigh-row .btn'); page.wait_for_timeout(250)
    e = saved(page)['gym']['earned']
    check('weighing in is saved', saved(page)['weighins'][-1]['w'] == 180)
    check('no cup until the standards are picked', not any(k.startswith('cup-') for k in saved(page)['gym']['earned']))
    part(page, 'lifts'); page.click('.standards-row .chip:text-is("Men")'); page.wait_for_timeout(300); part(page, 'body')
    page.fill('.weigh-in', '180'); page.click('.weigh-row .btn'); page.wait_for_timeout(250)
    e = saved(page)['gym']['earned']
    said = toast(page)
    check('the cup goes by the standards: a 500 deadlift at 180 lb is Elite, a 405 squat and 275 bench are not yet', 'cup-chrome' in e and 'cup-gold' not in e, str(sorted(e)))
    check('earning one says so, even from the Stats page', 'Silver cup' in said, said)
    page.evaluate("""() => { const d = JSON.parse(localStorage.getItem('composition.app.v1'));
      d.pages[0].lifts[1].sets.push({ w: '225', r: '12', rpe: '', done: true });
      localStorage.setItem('composition.app.v1', JSON.stringify(d)); }""")
    page.reload(); page.wait_for_selector('.page')
    check('a million pounds is still far off', 'bells-gold' not in saved(page)['gym']['earned'])
    page.evaluate("""() => { const d = JSON.parse(localStorage.getItem('composition.app.v1'));
      const set = { w: '400', r: '10', rpe: '', done: true };
      for (let i = 0; i < 250; i++) d.pages.push({ id: 'm' + i, date: '2026-11-01', title: 'Volume', startedAt: 0, filedAt: 1, unit: 'lb', lifts: [{ liftId: 'squat', sets: [set] }], cardio: [] });
      localStorage.setItem('composition.app.v1', JSON.stringify(d)); }""")
    page.reload(); page.wait_for_selector('.page')
    check('a million pounds moved turns the dumbbells gold', 'bells-gold' in saved(page)['gym']['earned'])
    # someone who had stickers: they are kept safe in the notebook, and the gym counts everything they ever did
    page.evaluate("""() => { const d = JSON.parse(localStorage.getItem('composition.app.v1')); delete d.gym;
      d.earned = { 'bench-225': '2026-10-01' }; d.stickers = { gloves: { x: .2, y: .5, z: 2 } }; d.stickersSince = '2026-11-01';
      d.pages = d.pages.slice(0, 120); localStorage.setItem('composition.app.v1', JSON.stringify(d)); }""")
    page.reload(); page.wait_for_selector('.page'); page.wait_for_timeout(300); d = saved(page)
    check('old stickers are kept safe, and the gym counts from the first page', d['stickers'] == {'gloves': {'x': .2, 'y': .5, 'z': 2}} and d['earned'] == {'bench-225': '2026-10-01'} and {'bench-chrome', 'photo-hung', 'bar-chrome'} <= set(d['gym']['earned']) and len(d['pages']) == 120, str([d['gym'], d['stickers']]))
    # weeks in a row, miles, and what stays earned
    page.evaluate("""() => { const p = [], at = n => new Date(Date.UTC(2026, 0, 5) + n * 864e5).toISOString().slice(0, 10);
      for (let w = 0; w < 13; w++) for (const d of [0, 2, 4]) if (!(w === 6 && d === 4)) p.push({ id: `w${w}${d}`, date: at(w * 7 + d), title: 'Run', startedAt: 0, filedAt: 1, unit: 'lb', lifts: [], cardio: [{ kindId: 'running', values: { miles: '7', minutes: '60' }, done: true }] });
      localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb' }, draft: null, customLifts: [], pages: p })); }""")
    page.reload(); page.wait_for_selector('.page'); page.wait_for_timeout(300)
    check('250 miles turn the rope gold; a broken week starts the count again', list(saved(page)['gym']['earned']) == ['rope-gold'], str(saved(page)['gym']))
    page.evaluate("""() => { const d = JSON.parse(localStorage.getItem('composition.app.v1')); d.pages.push({ ...d.pages[0], id: 'missing', date: '2026-02-20' }); localStorage.setItem('composition.app.v1', JSON.stringify(d)); }""")
    page.reload(); page.wait_for_selector('.page'); page.wait_for_timeout(300)
    check('twelve weeks in a row earn the chrome kettlebell, on the day the twelfth was made', saved(page)['gym']['earned'].get('kettle-chrome') == '2026-03-27', str(saved(page)['gym']))
    page.evaluate("""() => { const d = JSON.parse(localStorage.getItem('composition.app.v1')); d.pages = d.pages.slice(0, 3); localStorage.setItem('composition.app.v1', JSON.stringify(d)); }""")
    page.reload(); page.wait_for_selector('.page'); page.wait_for_timeout(300)
    check('what is earned stays earned', set(saved(page)['gym']['earned']) == {'rope-gold', 'kettle-chrome'})
    # the page that earns it: the filed page shows the thing itself
    page.evaluate("""() => { const p = Array.from({ length: 49 }, (_, i) => ({ id: 'h' + i, date: new Date(Date.UTC(2026, 6, 1 + i)).toISOString().slice(0, 10), title: 'Day', startedAt: 0, filedAt: 1, unit: 'lb', lifts: [], cardio: [] }));
      const draft = { id: 'fifty', date: '2026-11-13', title: 'Fifty', startedAt: 1, lifts: [{ liftId: 'squat', sets: [{ w: '200', r: '5', rpe: '', done: true }] }], cardio: [] };
      localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb' }, draft, customLifts: [], pages: p })); }""")
    page.reload(); page.wait_for_selector('.page'); tab(page, 'today')
    page.click('text=File page')
    settle(page, 'filed'); page.wait_for_timeout(700)
    check('filing the 50th page hangs your photograph, and says so there and then', page.locator('.record.is-gym').count() == 1 and 'Your photograph' in page.inner_text('.record.is-gym') and page.evaluate("document.querySelector('.record.is-gym img').naturalWidth") > 0, page.inner_text('.page')[:200])
    page.screenshot(path=f'{OUT}/filed-earned.png')
    # the machines: each goes by its own lift, cables by sets, the deadlift bar by bodyweight
    page.evaluate("""() => { const set = (w, n = 1) => Array.from({ length: n }, () => ({ w: String(w), r: '5', rpe: '', done: true })), lift = (liftId, w, n) => ({ liftId, sets: set(w, n) });
      const day = (n, lifts) => ({ id: 'm' + n, date: '2026-10-0' + n, title: 'Day', startedAt: 0, filedAt: 1, unit: 'lb', lifts, cardio: [] });
      localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb' }, draft: null, customLifts: [], weighins: [{ date: '2026-09-01', w: 150 }],
        pages: [day(1, [lift('lat-pulldown', 179), lift('leg-press', 1000), lift('lying-leg-curl', 100), lift('seated-leg-curl', 140), lift('deadlift', 299)]), day(2, [lift('deadlift', 300), lift('lat-pulldown', 180), lift('chest-dip', 90), lift('triceps-pushdown', 50, 498)])] })); }""")
    page.reload(); page.wait_for_selector('.page'); page.wait_for_timeout(500); e = saved(page)['gym']['earned']
    check('each machine goes by its own lift', e == {'sled-chrome': '2026-10-01', 'sled-gold': '2026-10-01', 'legcurl-chrome': '2026-10-01', 'pulldown-chrome': '2026-10-02', 'floorbar-chrome': '2026-10-02', 'dips-chrome': '2026-10-02', 'crossover-chrome': '2026-10-02'}, str(e))
    # standing somewhere else, from the page
    go(page, 'gym'); page.click('[data-spot=legs]'); page.wait_for_function("document.getElementById('garage').dataset.spot === 'legs'", timeout=6000)
    check('Stand here moves him, and the button says he is there', saved(page)['gym']['spot'] == 'legs' and page.locator('button[data-spot=legs]').first.is_disabled() and page.evaluate("document.getElementById('garage').dataset.wall") == 'tin')
    page.reload(); page.wait_for_selector('.page'); check('and he is still there next time', page.evaluate("document.getElementById('garage').dataset.spot") == 'legs')
    check('gym: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- the round timer ----------
    ctx = browser.new_context(service_workers='block', viewport={'width': 390, 'height': 844})
    page = ctx.new_page(); errors = []; wire(page, errors)
    page.clock.install()
    page.add_init_script("""window.__sounds = [];""")
    page.goto(BASE); page.wait_for_selector('.page')
    page.evaluate("""() => { const d = { version: 1, settings: { sound: true, units: 'lb', restSeconds: 120, roundCount: 2, roundSeconds: 30, breakSeconds: 15 }, draft: null, customLifts: [], pages: [] };
      localStorage.setItem('composition.app.v1', JSON.stringify(d)); }""")
    page.reload(); page.wait_for_selector('.page')
    tab(page, 'more')
    check('round settings show', '2×' in page.inner_text('.page') and '0:30' in page.inner_text('.page'))
    page.click('button[aria-label="One round more"]')
    check('round count changes and saves', saved(page)['settings']['roundCount'] == 3)
    page.click('button[aria-label="One round fewer"]')
    tab(page, 'today'); page.click('.chip:text-is("Boxing")'); page.wait_for_selector('.title-input')
    page.click('text=+ Cardio'); page.click('.chip:text-is("Heavy Bag")')
    check('a boxing entry has a round timer button', page.text_content('.cardio .btn-small') == 'Rounds 2 × 0:30')
    page.click('.cardio .btn-small'); page.clock.run_for(500)
    check('round 1 starts', page.text_content('.rest-label') == 'Round 1 of 2' and page.evaluate("document.getElementById('rest').classList.contains('is-rounds')"))
    page.clock.run_for(30500)
    check('the break follows the round', page.text_content('.rest-label') == 'Break · Round 2 next' and page.evaluate("document.getElementById('rest').classList.contains('is-break')"))
    check('the finished round is written in', page.input_value('.cardio-box input >> nth=0') == '1' and saved(page)['draft']['cardio'][0]['values']['rounds'] == '1')
    tab(page, 'notebook')
    page.clock.run_for(15500)
    check('round 2 runs while you are on another page', page.text_content('.rest-label') == 'Round 2 of 2')
    page.clock.run_for(30500)
    check('after the last round it says so', page.text_content('.rest-label') == '2 rounds done. Good work.')
    tab(page, 'today')
    check('both rounds and the minutes are written in', [page.input_value('.cardio-box input >> nth=0'), page.input_value('.cardio-box input >> nth=1')] == ['2', '1'])
    page.clock.run_for(7000)
    check('the bar tucks away after', page.evaluate("document.getElementById('rest').hidden"))
    page.click('.cardio .btn-small'); page.clock.run_for(5000); page.click('.rest-stop')
    check('done stops the rounds early', page.evaluate("document.getElementById('rest').hidden") and saved(page)['draft']['cardio'][0]['values']['rounds'] == '2')
    check('round timer: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- the smallest phone ----------
    ctx, page, errors = open_app(browser, 320, 568)
    page.evaluate(SEED); page.reload(); page.wait_for_selector('.page')
    for name in ['today', 'notebook', 'stats']:
        go(page, name); settle(page, name)
        over = page.evaluate("""() => { const p = document.querySelector('.page'), pic = p.querySelector('.b3-frame').getBoundingClientRect(), r = document.createRange();
          r.selectNodeContents(p.querySelector('h1')); return [...r.getClientRects()].filter(b => b.right > pic.left && b.bottom > pic.top && b.top < pic.bottom).length; }""")
        check(f'320 px, {name}: the picture stays off the heading', over == 0, str(over))
    go(page, 'more'); settle(page, 'more')
    out = page.evaluate("[...document.querySelectorAll('.setting')].filter(d => { const [w, c] = [...d.children].map(e => e.getBoundingClientRect()); return c.right > d.getBoundingClientRect().right + 1 || w.right > c.left; }).length")
    check('320 px, more: every setting fits on its line', out == 0 and page.locator('.setting').count() == 8, str(out))
    for name in ['notebook', 'stats', 'more']:
        go(page, name); cut = page.evaluate("(() => { const b = document.querySelector('.dividers').getBoundingClientRect(); return [...document.querySelectorAll('.divider')].filter(d => d.scrollWidth > d.clientWidth + 1 || d.getBoundingClientRect().right > b.right).length; })()")
        check(f'320 px, {name}: every divider reads in full', cut == 0, str(cut))
    ctx.close()

    # ---------- a new notebook says how it works ----------
    ctx, page, errors = open_app(browser)
    tab(page, 'today')
    steps = page.locator('.welcome-steps li')
    check('new notebook: Today says how a page works, in three steps', steps.count() == 3 and page.locator('.welcome').is_visible())
    box = page.evaluate("(() => { const w = document.querySelector('.welcome').getBoundingClientRect(); return [w.left, innerWidth - w.right]; })()")
    check('new notebook: the note fits the phone', min(box) >= 0, str(box))
    tab(page, 'stats'); check('new notebook: Stats says what it is waiting for', page.locator('.empty-note').is_visible())
    tab(page, 'notebook'); check('new notebook: the empty notebook points to page one', page.locator('.empty-go').is_visible())
    page.click('.empty-go'); settle(page, 'today'); check('new notebook: its button opens Today', page.url.endswith('#today'))
    page.evaluate(SEED); page.reload(); page.wait_for_selector('.page')
    tab(page, 'today'); check('new notebook: the note is gone once a page is filed', page.locator('.welcome').count() == 0)
    tab(page, 'notebook'); check('new notebook: so is the button', page.locator('.empty-go').count() == 0)
    pushed = page.evaluate("[document.documentElement, document.body, document.getElementById('app')].map(e => { e.scrollLeft = 60; const at = e.scrollLeft; e.scrollLeft = 0; return at; })")
    page.evaluate("(() => { const k = 'composition.app.v1', d = JSON.parse(localStorage.getItem(k)); d.pages[0].lifts[0].sets = Array.from({ length: 30 }, () => ({ w: '925', r: '12', rpe: '', done: true })); localStorage.setItem(k, JSON.stringify(d)); })()")
    page.reload(); page.wait_for_selector('.page'); tab(page, 'notebook'); page.locator('.filed-list a, .filed-list button').first.click(); page.wait_for_selector('.page:not(.is-parked) .total-n'); page.wait_for_timeout(300)
    big = page.evaluate("[...document.querySelectorAll('.page:not(.is-parked) .total-n')].map(e => [e.textContent, e.scrollWidth - e.clientWidth])")
    check('a filed page: the pounds moved fit their box, even on a huge day', any(len(t) >= 7 for t, _ in big) and max(o for _, o in big) <= 0, str(big))
    check('the notebook can never be pushed sideways, not even by the browser', pushed == [0, 0, 0], str(pushed))
    check('new notebook: no errors', errors == [], str(errors))
    ctx.close()

    # ---------- the first open ----------
    ctx = browser.new_context(service_workers='block', viewport={'width': 390, 'height': 844}); page = ctx.new_page()
    page.goto(BASE); page.wait_for_selector('.page')
    check('the first time, the garage light flickers on', page.evaluate("document.body.classList.contains('is-first-open')") and page.evaluate("getComputedStyle(document.body, '::after').pointerEvents") == 'none')
    page.wait_for_timeout(1900)
    check('and then stays on', not page.evaluate("document.body.classList.contains('is-first-open')"))
    page.reload(); page.wait_for_selector('.page')
    check('it happens once only', not page.evaluate("document.body.classList.contains('is-first-open')"))
    ctx.close()
    ctx = browser.new_context(service_workers='block', viewport={'width': 390, 'height': 844}, reduced_motion='reduce'); page = ctx.new_page()
    page.goto(BASE); page.wait_for_selector('.page')
    check('with reduced motion the light is already on', page.evaluate("getComputedStyle(document.body, '::after').display") == 'none')
    ctx.close()

    # ---------- round 5: quick turns, notes, this week, poses ----------
    ctx, page, errors = open_app(browser)
    page.evaluate(SEED); page.reload(); page.wait_for_selector('.page')
    page.click('.tab[data-tab=today]'); page.wait_for_selector('.sheet')
    check('the cover turns with the full curl', page.evaluate("!document.querySelector('.sheet').classList.contains('is-quick')"))
    settle(page, 'today')
    # looked at all at once, since the turn is over in under a fifth of a second
    dur, sheets, pages = page.evaluate("""() => { document.querySelector('.tab[data-tab=notebook]').click();
      return new Promise(done => { const look = () => { const up = document.querySelector('.page.turn-up');
        if (up) done([getComputedStyle(up).animationDuration, document.querySelectorAll('.sheet').length, document.querySelectorAll('.stack > .page').length]); else requestAnimationFrame(look); }; look(); }); }""")
    check('inner pages turn quickly, as the real page with no copies', dur == '0.18s' and sheets == 0 and pages == 2, str([dur, sheets, pages]))
    settle(page, 'notebook')
    check('this week shows seven days with today circled', page.locator('.week-day').count() == 7 and page.locator('.week-day.is-today').count() == 1)
    tab(page, 'today'); page.click('.repeat'); page.wait_for_selector('.title-input')
    check('a lift with no note offers one', page.locator('.lift >> nth=0').locator('.day-note .note-shown.is-empty').count() == 2)
    page.click('.note-shown >> nth=0'); page.keyboard.type('Elbows tucked, pause on the chest')
    page.click('.note-done'); page.wait_for_timeout(400)
    check('a note saves to the lift', saved(page)['liftNotes'].get('bench-press') == 'Elbows tucked, pause on the chest')
    check('it reads back in pen', page.text_content('.note-shown >> nth=0') == 'Elbows tucked, pause on the chest')
    check('chest page gets the chest pose', 'sketch-side-chest' in page.get_attribute('.small-fig img', 'src'))
    sk = page.locator('.small-fig .b3-frame').bounding_box(); lh = page.locator('.lift >> nth=0').bounding_box()
    check('the sketch sits small in the top right corner', sk['width'] < 130 and sk['x'] > 240, str(sk))
    check('the sketch stays clear of the first lift', sk['y'] + sk['height'] <= lh['y'] + 6, f"{sk} {lh}")
    go(page, 'notebook'); part(page, 'library'); page.click('.pick >> nth=0'); settle(page, 'lift')
    check('the note shows on the lift history too', 'Elbows tucked' in page.inner_text('.lift-notes'))
    page.click('.lift-notes .note-shown'); page.fill('.lift-notes .note-box', ''); page.click('.lift-notes .note-done'); page.wait_for_timeout(400)
    check('clearing a note removes it', 'bench-press' not in saved(page)['liftNotes'])
    go(page, 'today')
    for i in range(3): page.click(f'.check >> nth={i}')
    page.click('text=File page'); page.click('css=.page-foot >> text=Tap again'); settle(page, 'filed'); page.wait_for_timeout(500)
    go(page, 'notebook'); part(page, 'pages')
    check('a page filed today is marked in this week', page.locator('.week-day.is-today .week-mark.is-lift').count() == 1 and '2 days in' in page.inner_text('.is-pages .head-block'))
    page.click('.week-day.is-today'); settle(page, 'page')
    check('tapping a marked day opens its page', 'Chest day' in page.text_content('.heading'))
    check('round 5: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- quick and steady: the pages stay ready ----------
    ctx, page, errors = open_app(browser)
    page.evaluate(MONTHS); page.reload(); page.wait_for_selector('.page')
    full_pile = lambda n=5: page.wait_for_function("n => window.pile().length === n", arg=n, timeout=15000)
    full_pile()
    check('ready: all five tabs are drawn under the cover, out of reach', page.evaluate("window.pile().map(p => p.dataset.page).sort().join()") == 'map,more,notebook,stats,today' and page.evaluate("window.pile().every(p => p.inert && p.querySelector('.page-inner').childElementCount)"))
    tab(page, 'today'); covered = page.evaluate("window.pile().filter(p => p.dataset.page !== 'map').map(p => { const c = getComputedStyle(p); return [c.visibility, c.display, c.opacity, Number(c.zIndex) < Number(getComputedStyle(document.querySelector('.page')).zIndex)]; })")
    check('smooth: the waiting pages are covered up, never hidden, so a phone keeps them painted', len(covered) == 3 and all(c[0] == 'visible' and c[1] != 'none' and c[2] == '1' and c[3] for c in covered), str(covered))
    # An iPhone drops a tap if the touch itself makes something hidden appear, so a touch may change nothing there.
    stirred = page.evaluate("""async () => { let n = 0; const w = new MutationObserver(r => { n += r.length; }); w.observe(document.getElementById('stack'), { subtree: true, childList: true, attributes: true });
      const t = document.querySelector('.tab[data-tab=stats]'); for (const k of ['pointerdown', 'touchstart']) t.dispatchEvent(new Event(k, { bubbles: true })); await new Promise(r => setTimeout(r, 120)); dispatchEvent(new PointerEvent('pointerup')); w.disconnect(); return n; }""")
    check('tabs: a finger landing on one changes nothing yet, or an iPhone would ignore the tap', stirred == 0, str(stirred))
    same = page.evaluate("""async () => { const before = document.querySelector('.page'), was = window.pile().find(p => p.dataset.page === 'stats'), seen = [];
      const inner = was.firstChild, watch = new MutationObserver(rs => rs.forEach(r => r.addedNodes.forEach(n => seen.push(n.className)))); watch.observe(document.getElementById('stack'), { childList: true });
      document.querySelector('.tab[data-tab=stats]').click(); await new Promise(r => { const look = () => document.querySelectorAll('.page').length === 1 && document.querySelector('.page') !== before ? r() : setTimeout(look, 20); look(); }); watch.disconnect();
      const now = document.querySelector('.page'); return [now === was, now.firstChild === inner, seen.filter(c => !/shade/.test(c))]; }""")
    check('ready: opening a tab shows the page that was waiting, with nothing built', same == [True, True, []], str(same))
    top = lambda: page.evaluate("Math.round(document.querySelector('.page').scrollTop)")
    down = lambda y: page.evaluate("y => { document.querySelector('.page').scrollTop = y; }", y)
    settle(page, 'stats'); down(300); tab(page, 'today'); tab(page, 'stats')
    check('place: a page is where you left it', top() == 300, str(top()))
    page.click('.tab[data-tab=stats]'); page.wait_for_function("document.querySelector('.page').scrollTop < 1", timeout=3000)
    check('place: tapping the open tab goes to the top', top() == 0 and page.evaluate('location.hash') == '#stats')
    go(page, 'library'); down(1400); spot = top(); page.evaluate("document.querySelectorAll('.pick')[20].click()"); settle(page, 'lift'); go(page, 'library')
    check('place: the lift library too, after looking at a lift', spot > 1000 and top() == spot, f'{spot} {top()}')
    tab(page, 'notebook'); part(page, 'pages'); page.click('.filed-row >> nth=0'); settle(page, 'page'); down(200); spot = top(); page.click('.lift-link >> nth=0'); settle(page, 'lift')
    check('place: a page you go deeper into starts at its top', top() == 0)
    go(page, 'page'); check('place: and the page before it is where it was', top() == spot, f'{spot} {top()}')
    tab(page, 'today'); page.click('text=A fresh page'); page.click('.chip >> nth=0'); page.wait_for_selector('.title-input')
    check('place: a new page starts at its top', top() == 0)
    for name in ['Squat', 'Bench Press', 'Deadlift', 'Plank']: add_lift(page, name)
    page.wait_for_timeout(400)
    seen = page.evaluate("(() => { const l = [...document.querySelectorAll('.lift')].pop().getBoundingClientRect(), p = document.querySelector('.page').getBoundingClientRect(); return l.top >= p.top - 1 && l.bottom <= p.bottom + 1; })()")
    check('place: a lift just added is open and in full view', seen and page.inner_text('.lift.is-open .lift-name') == 'Plank', str(top()))
    y = lambda sel, n=0: page.evaluate("([s, n]) => document.querySelectorAll(s)[n].getBoundingClientRect().top", [sel, n])
    page.evaluate("document.querySelector('.page').style.overflowAnchor = 'none'")   # Safari does not hold a page still by itself, so neither may Chrome here
    page.evaluate("document.querySelectorAll('.lift')[2].scrollIntoView({ block: 'center' })"); a = y('.lift', 2); page.evaluate("document.querySelectorAll('.lift')[2].click()"); b = y('.lift', 2)
    check('still: opening a lift does not move it, unless it has to come into view', b <= a + 1.5 and b > 0 and page.inner_text('.lift.is-open .lift-name') == 'Deadlift', f'{a} {b}')
    page.evaluate("document.querySelector('.lift.is-open').scrollIntoView({ block: 'center' })")
    had = page.locator('.set-row').count(); a = y('.is-open .lift-name'); page.evaluate("document.querySelector('.is-open .lift-foot .btn').click()"); b = y('.is-open .lift-name')
    check('still: adding a set does not move the page', abs(a - b) < 1.5 and page.locator('.set-row').count() == had + 1, f'{a} {b}')
    a = y('.set-row', 1); page.evaluate("document.querySelectorAll('.set-row')[1].querySelector('input').focus()"); b = y('.set-row', 1)
    check('still: moving to another set does not move what you tapped, short of the top of the page', (abs(a - b) < 1.5 or top() == 0) and page.locator('.set-row.is-active + .set-tools').count() == 1, f'{a} {b}')
    page.click('.lift >> nth=0')
    before = page.evaluate("window.pile().find(p => p.dataset.page === 'stats').firstChild.dataset.same = 'yes'")
    page.locator('.lift >> nth=0').locator('.set-row input').first.fill('300'); page.wait_for_timeout(1500)
    check('ready: writing a set does not redraw the other tabs', page.evaluate("window.pile().find(p => p.dataset.page === 'stats').firstChild.dataset.same") == 'yes')
    page.locator('.lift >> nth=0').locator('.set-row input').nth(1).fill('5'); page.locator('.lift >> nth=0').locator('.check').first.click()
    page.click('text=File page'); page.wait_for_selector('.toast:not([hidden])'); page.wait_for_timeout(250)   # it floats up into place
    check('filing: the note stays clear of the button it is about', page.evaluate("document.querySelector('.toast').getBoundingClientRect().bottom <= document.querySelector('.page-foot').getBoundingClientRect().top + 1"))
    page.click('css=.page-foot >> text=Tap again'); settle(page, 'filed')
    check('filing: one lift is not called lifts', page.evaluate("[...document.querySelectorAll('.page .total')].every(t => t.querySelector('.total-n').textContent !== '1' || !/s$/i.test(t.querySelector('.label').textContent))"))
    n_pages = len(saved(page)['pages'])
    page.wait_for_function("window.pile().find(p => p.dataset.page === 'stats')?.firstChild.dataset.same !== 'yes' && /Fri13/.test(window.pile().find(p => p.dataset.page === 'notebook').textContent)", timeout=15000)
    check('ready: a filed page is written into the waiting tabs by itself', page.evaluate("!!window.pile().find(p => p.dataset.page === 'today')"))
    tab(page, 'today'); check('place: Today starts over at its top once a page is filed', top() == 0 and page.locator('.repeat.is-next').count() == 1)
    page.evaluate("(() => { document.querySelector('.tab[data-tab=more]').click(); })()"); settle(page, 'more'); part(page, 'backup')
    page.click('text=Make a backup'); tab(page, 'today'); tab(page, 'more')
    check('ready: an old backup is not left lying around', page.is_hidden('textarea[readonly]') and page.evaluate("document.querySelector('textarea[readonly]').value") == '')
    check('ready: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- quick and steady: how soon a turn starts (measured alone) ----------
    # check-all.py runs a section marked "alone" after the rest, with nothing else going on.
    ctx, page, errors = open_app(browser)
    page.evaluate(MONTHS); page.reload(); page.wait_for_selector('.page')
    page.wait_for_function("window.pile().length === 5", timeout=15000)
    tab(page, 'stats')
    slow = ctx.new_cdp_session(page); slow.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    # the first moment the page is really moving: an animation can count as started while it is still held back
    starts = [page.evaluate("""async n => { const t = performance.now(); let at = 0; document.querySelector(`.tab[data-tab=${n}]`).click();
      while (performance.now() - t < 420) { await new Promise(requestAnimationFrame); const a = !at && document.querySelector('.turn-up, .turn-down')?.getAnimations()[0]; if (a && a.playState === 'running' && a.currentTime > 0) at = performance.now(); }
      return Math.round(at - t); }""", n) for n in ['notebook', 'more', 'map', 'today', 'stats'] * 3]
    slow.send('Emulation.setCPUThrottlingRate', {'rate': 1})
    # the best of the fifteen, as the laptop has work of its own; a turn that was not seen to start counts as slow
    check('speed: on a phone four times slower, a page is really moving within 100 ms of the tap', min([n for n in starts if n > 0] or [999]) <= 100, str(starts))
    ctx.close()

    # ---------- quick and steady: the sound of a page ----------
    # The sounds are played into a recording and looked at. (The preview is one packed file, so sound.js can't be asked by itself there.)
    ctx, page, errors = open_app(browser)
    if '_local' not in BASE:
        heard = page.evaluate("""async () => {
          const out = {}, runs = 8;   // the hiss is different every time, so listen eight times and take the middle
          const one = async name => {
            window.AudioContext = class extends OfflineAudioContext { constructor() { super(1, 44100, 44100); } get state() { return 'running'; } resume() { return Promise.resolve(); } };
            let made; const Real = window.AudioContext; window.AudioContext = function () { return (made = new Real()); };
            const s = await import(new URL('app/sound.js?' + name + Math.random(), document.baseURI)); s.play(name);
            const x = (await made.startRendering()).getChannelData(0);
            // how bright it is: how often the wave crosses zero, as a pitch, in the first and second half of the sound
            let peak = 0, end = 0; x.forEach((v, i) => { peak = Math.max(peak, Math.abs(v)); if (Math.abs(v) > 0.002) end = i; });
            const pitch = (a, b) => { let n = 0; for (let i = a + 1; i < b; i++) if ((x[i] > 0) !== (x[i - 1] > 0)) n++; return Math.round(n / 2 / ((b - a) / 44100)); };
            const start = x.findIndex(v => Math.abs(v) > 0.002), mid = (start + end) >> 1;
            return { peak: +peak.toFixed(3), ms: Math.round((end - start) / 44.1), lead: Math.round(start / 44.1), first: pitch(start, mid), then: pitch(mid, end), last: Math.abs(x[end + 50]) };
          };
          for (const name of ['flick', 'flip', 'pencil']) {
            const all = []; for (let i = 0; i < runs; i++) all.push(await one(name));
            out[name] = Object.fromEntries(Object.keys(all[0]).map(k => [k, all.map(a => a[k]).sort((a, b) => a - b)[runs / 2]]));
          }
          return out; }""")
        f, c, pencil = heard['flick'], heard['flip'], heard['pencil']
        check('sound: a page sinks in pitch, it does not rise like a tear', f['then'] < f['first'] and c['then'] < c['first'], str(heard))
        check('sound: a page is a soft, short hush', 0.02 < f['peak'] < pencil['peak'] * .75 and 100 < f['ms'] < 260 and f['first'] < 1500, str(f))
        check('sound: it starts a little ahead, so the beginning is never clipped', f['lead'] >= 20, str(f))
        woke = page.evaluate("""async () => {
          const runs = []; let state = 'interrupted';
          const param = { setValueAtTime() {}, linearRampToValueAtTime() {}, exponentialRampToValueAtTime() {} }, node = () => ({ connect: n => n, start() { runs.push(state); }, stop() {}, gain: param, frequency: param, Q: {} });
          window.AudioContext = class { sampleRate = 1000; currentTime = 0; get state() { return state; } resume() { return new Promise(r => setTimeout(() => { state = 'running'; r(); }, 80)); }
            createGain() { return node(); } createBufferSource() { return node(); } createBiquadFilter() { return node(); } createOscillator() { return node(); } createBuffer() { return { getChannelData: () => new Float32Array(8) }; } };
          const s = await import(new URL('app/sound.js?woke', document.baseURI)); s.play('flick'); const early = runs.length; await new Promise(r => setTimeout(r, 200)); return [early, runs.length, runs.every(s => s === 'running')]; }""")
        check('sound: a phone that put its sound to sleep wakes it first, then plays the whole thing', woke[0] == 0 and woke[1] >= 2 and woke[2], str(woke))
    check('sound: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- quick and steady: in Safari's engine ----------
    if os.path.exists(p.webkit.executable_path):
        safari = p.webkit.launch()
        ctx, page, errors = open_app(safari, has_touch=True, is_mobile=True)
        page.evaluate(MONTHS); page.reload(); page.wait_for_selector('.page')
        top = lambda: page.evaluate("Math.round(document.querySelector('.page').scrollTop)")
        tab(page, 'stats'); page.evaluate("document.querySelector('.page').scrollTop = 300"); tab(page, 'today'); tab(page, 'stats')
        check('Safari: a page is where you left it', top() == 300, str(top()))
        tab(page, 'today'); page.click('text=A fresh page'); page.click('.chip >> nth=0'); page.wait_for_selector('.title-input')
        for name in ['Squat', 'Bench Press', 'Deadlift', 'Plank']: add_lift(page, name)
        page.wait_for_timeout(500)
        seen = page.evaluate("(() => { const l = [...document.querySelectorAll('.lift')].pop().getBoundingClientRect(), p = document.querySelector('.page').getBoundingClientRect(); return l.top >= p.top - 1 && l.bottom <= p.bottom + 1; })()")
        check('Safari: a lift just added is open and in full view', seen and page.inner_text('.lift.is-open .lift-name') == 'Plank', str(top()))
        page.click('.lift >> nth=2'); page.evaluate("document.querySelector('.lift.is-open').scrollIntoView({ block: 'center' })")
        y = lambda: page.evaluate("document.querySelector('.is-open .lift-name').getBoundingClientRect().top")
        a = y(); page.locator('text=+ Set').click(); b = y()
        check('Safari: adding a set does not move the page', abs(a - b) < 1.5, f'{a} {b}')
        for name in ['notebook', 'more', 'map', 'stats', 'cover']: tab(page, name)
        check('Safari: every tab opens, no console errors', not errors, '; '.join(errors[:4]))
        ctx.close(); safari.close()
    else:
        print("SKIP Safari's engine is not here (python -m playwright install webkit)")

    # ---------- step 5: stats ----------
    STATS = """() => {
      const set = (w, r) => ({ w: String(w), r: String(r), rpe: '', done: true });
      const pages = [
        { id: 'a', date: '2026-10-05', title: 'Leg day', startedAt: 0, filedAt: 1, unit: 'lb', lifts: [{ liftId: 'squat', sets: [set(315, 5)] }], cardio: [] },
        { id: 'b', date: '2026-10-12', title: 'Chest day', startedAt: 0, filedAt: 1, unit: 'lb', lifts: [{ liftId: 'bench-press', sets: [set(225, 5)] }, { liftId: 'db-fly', sets: [set(35, 12)] }], cardio: [{ kindId: 'heavy-bag', values: { rounds: '6' }, done: true }] },
        { id: 'c', date: '2026-10-19', title: 'Back day', startedAt: 0, filedAt: 1, unit: 'lb', lifts: [{ liftId: 'deadlift', sets: [set(405, 3)] }], cardio: [],
          summary: { records: [{ name: 'Deadlift', now: 446, was: 430 }] } },
        { id: 'd', date: '2026-11-02', title: 'Leg day', startedAt: 0, filedAt: 1, unit: 'lb', lifts: [{ liftId: 'squat', sets: [set(335, 3)] }], cardio: [] },
      ];
      localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb', restSeconds: 120 }, draft: null, customLifts: [], pages, weighins: [{ date: '2026-10-01', w: 181 }] }));
    }"""
    ctx, page, errors = open_app(browser)
    page.evaluate("localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { bodyweight: 181 }, pages: [] }))"); page.reload(); page.wait_for_selector('.page')
    check('an old bodyweight setting becomes a weigh-in', saved(page)['weighins'][0]['w'] == 181 and 'bodyweight' not in saved(page)['settings'])
    page.evaluate(STATS); page.reload(); page.wait_for_selector('.page')
    tab(page, 'stats')
    cards = page.locator('.b3-row').all_inner_texts()
    check('the Big Three show their maxes, marked as estimated', '369' in cards[0] and 'ESTIMATED' in cards[0].upper() and '263' in cards[1] and '446' in cards[2], str([c[:60] for c in cards]))
    check('levels wait for the standards to be picked', page.locator('.level').count() == 0 and 'Pick the standards' in page.inner_text('.page'))
    check('with a weigh-in but no standards, the total asks for Men or Women', 'Pick Men or Women' in page.inner_text('.b3-total'))
    page.click('.standards-row .chip:text-is("Men")'); page.wait_for_selector('.level')
    check('picking standards saves and shows levels', saved(page)['settings']['sex'] == 'men' and page.locator('.level').count() == 3)
    lv = page.locator('.b3-row >> nth=1').inner_text()
    check('bench 263 at 181 lb is Advanced, with pounds to Elite', 'ADVANCED' in lv.upper() and '60 to Elite' in lv, repr(lv))
    tot = page.inner_text('.b3-total')
    check('total is the heaviest three: 335 + 225 + 405 = 965', '965' in tot)
    check('Wilks and DOTS are worked out', '297.' in tot or '298.' in tot or '296.' in tot, tot)
    check('the chart starts on a lift with two pages', page.locator('.stats-part >> nth=0').locator('.chart svg').count() == 1)
    page.click('.stats-part >> nth=0 >> .chip:text-is("Bench Press")')
    check('a lift with one page says it needs another', 'Two pages with a lift' in page.inner_text('.stats-part >> nth=0'))
    part(page, 'body'); page.fill('.weigh-in', '179.4'); page.click('.weigh-row .btn'); page.wait_for_timeout(300)
    wi = saved(page)['weighins']
    check('weighing in saves today', wi[-1]['w'] == 179.4 and len(wi) == 2)
    page.fill('.weigh-in', '179'); page.keyboard.press('Enter'); page.wait_for_timeout(300)
    check('a second weigh-in today replaces the first', len(saved(page)['weighins']) == 2 and saved(page)['weighins'][-1]['w'] == 179)
    page.fill('.weigh-in', 'abc'); page.click('.weigh-row .btn')
    check('a weigh-in needs a number', toast(page) == 'Write your weight first.')
    check('bodyweight chart appears with two weigh-ins', page.locator('.is-body .stats-part svg').count() == 1)
    page.locator('.is-body .lift-remove').first.click(); page.locator('.is-body >> text=Tap again').click(); page.wait_for_timeout(200)
    check('a weigh-in can be removed', len(saved(page)['weighins']) == 1)
    part(page, 'calendar'); cal = page.locator('.cal-box')
    check('calendar opens on this month', 'November 2026' in cal.inner_text() and cal.locator('.cal-day.has-page').count() == 1)
    page.click('button[aria-label="Earlier month"]')
    check('it goes back a month, marking lifting and boxing', 'October 2026' in page.inner_text('.cal-box') and page.locator('.cal-box .cal-day.has-page').count() == 3 and page.locator('.cal-box .week-mark.is-box').count() == 1)
    page.locator('.cal-box .cal-day.has-page').first.click(); settle(page, 'page')
    check('a calendar day opens its page', 'Leg day' in page.text_content('.heading'))
    go(page, 'stats')
    check('Stats opens on the divider you left', page.get_attribute('.divider[data-divider=calendar]', 'aria-selected') == 'true')
    part(page, 'records')
    check('records are pinned with their ribbons', page.locator('.record-row').count() == 1 and 'Deadlift' in page.inner_text('.record-row') and page.locator('.record-row img').count() == 1)
    part(page, 'lifts'); page.click('text=Calculator'); settle(page, 'calc')
    vals = [page.locator('.calc-in').nth(i).input_value() for i in range(4)]
    check('calculator starts from your numbers', vals == ['181', '335', '225', '405'], str(vals))
    page.locator('.calc-in').nth(2).fill('330'); page.wait_for_timeout(100)
    out = page.inner_text('.calc-out')
    check('trying a 330 bench updates the total and level', '1070' in out and 'ELITE' in out.upper(), out[:200])
    check('nothing in the calculator is saved', all(s.get('w') != '330' for p in saved(page)['pages'] for e in p['lifts'] for s in e['sets']))
    page.click('.calc-out ~ * >> text=nothing', timeout=100) if False else None
    page.click('.standards-row .chip:text-is("Women")'); page.wait_for_timeout(80)
    check('switching standards changes the levels and scores', 'WORLD CLASS' in page.inner_text('.calc-out').upper() or 'ELITE' in page.inner_text('.calc-out').upper())
    check('the switch in the calculator is not saved', saved(page)['settings']['sex'] == 'men')
    page.click('text=Use my numbers')
    check('use my numbers resets it', page.locator('.calc-in').nth(2).input_value() == '225' and page.get_attribute('.standards-row .chip:text-is("Men")', 'aria-pressed') == 'true')
    check('step 5: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- a note for today ----------
    ctx, page, errors = open_app(browser)
    page.evaluate(SEED); page.reload(); page.wait_for_selector('.page')
    tab(page, 'today'); page.click('.repeat'); page.wait_for_selector('.title-input')
    page.locator('.day-note .note-shown').last.click(); page.keyboard.type('Left shoulder felt off'); page.locator('.day-note .note-done:visible').click(); page.wait_for_timeout(400)
    check('a note for today saves on the lift', saved(page)['draft']['lifts'][0].get('note') == 'Left shoulder felt off')
    for i in range(3): page.click(f'.check >> nth={i}')
    page.click('text=File page'); page.click('css=.page-foot >> text=Tap again'); settle(page, 'filed'); page.wait_for_timeout(400)
    check('it is filed with the page', saved(page)['pages'][-1]['lifts'][0].get('note') == 'Left shoulder felt off')
    go(page, 'notebook'); page.click('.filed-row >> nth=0'); settle(page, 'page')
    check('it shows on the filed page', 'Left shoulder felt off' in page.inner_text('.page'))
    page.click('.lift-link >> nth=0'); settle(page, 'lift')
    check('and beside that session in the history', 'Left shoulder felt off' in page.inner_text('.session-row >> nth=0'))
    check('day notes: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- round 7: fixes, tested maxes, units, the garage ----------
    ctx, page, errors = open_app(browser)
    tab(page, 'today'); page.fill('.write-in', 'Upper body power and conditioning'); page.keyboard.press('Enter'); page.wait_for_selector('.title-input')
    box = page.locator('.title-input')
    check('a long title wraps instead of cutting off', box.input_value() == 'Upper body power and conditioning' and page.evaluate("(b => b.scrollHeight <= b.clientHeight + 2 && b.clientHeight > 40)(document.querySelector('.title-input'))"))
    box.click(); page.keyboard.press('Control+End'); page.keyboard.type(' day'); page.keyboard.press('Enter'); page.wait_for_timeout(100)
    check('typing in the title saves, Enter finishes it', saved(page)['draft']['title'] == 'Upper body power and conditioning day' and page.evaluate("document.activeElement.className") != 'title-input')
    page.click('text=Tear out this page'); page.click('text=Tap again to throw it away')
    check('round 7 fixes: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    ctx, page, errors = open_app(browser)
    page.evaluate(STATS); page.reload(); page.wait_for_selector('.page')
    tab(page, 'stats'); page.click('.standards-row .chip:text-is("Men")'); page.wait_for_selector('.level')
    check('stats no longer has its own log form', page.locator('text=+ Log a max').count() == 0)
    page.click('.b3-row >> nth=0'); settle(page, 'lift')
    check('the squat page has the log-a-max button, and back goes to Stats', page.locator('text=+ Log a max').count() == 1 and page.get_attribute('a[href="#stats"]', 'href') == '#stats')
    page.click('text=+ Log a max'); page.wait_for_selector('.log-max:not([hidden])')
    page.fill('.log-max .calc-in >> nth=0', '405'); page.click('text=Save the max'); page.wait_for_timeout(300)
    m = saved(page)['maxes']
    check('a tested max is logged straight in, no page needed', len(m) == 1 and m[0]['liftId'] == 'squat' and m[0]['w'] == 405 and m[0]['unit'] == 'lb' and len(saved(page)['pages']) == 4, str(m))
    check('it is called a record', toast(page).startswith('New record: Squat 405 lb'), toast(page))
    page.click('text=Back to Stats'); settle(page, 'stats')
    row = page.locator('.b3-row >> nth=0').inner_text()
    check('the squat shows the tested 405', '405' in row and 'TESTED' in row.upper(), row[:80])
    check('the total counts it as lifted: 405 + 225 + 405', '1035' in page.inner_text('.b3-total'))
    page.click('.b3-row >> nth=0'); settle(page, 'lift')
    check('the lift history lists logged maxes', 'MAXES LOGGED' in page.inner_text('.page').upper() and 'TESTED MAX' in page.inner_text('.totals').upper())
    page.locator('.lift-remove').first.click(); page.locator('text=Tap again').first.click(); page.wait_for_timeout(200)
    check('a logged max can be removed', saved(page)['maxes'] == [])
    go(page, 'notebook'); part(page, 'library'); page.fill('.search', 'Dumbbell Fly'); page.click('.pick >> nth=0'); settle(page, 'lift')
    check('other lifts get no estimated max', 'ESTIMATED' not in page.inner_text('.page').upper() and 'HEAVIEST LIFTED' in page.inner_text('.page').upper() and 'BEST SET' in page.inner_text('.page').upper())
    check('tested maxes: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    ctx, page, errors = open_app(browser)
    page.evaluate(STATS); page.reload(); page.wait_for_selector('.page')
    tab(page, 'more'); page.click('.seg button:text-is("kg")')
    check('kg is saved', saved(page)['settings']['units'] == 'kg')
    tab(page, 'stats')
    check('stats show in kg: 263 lb is 119.5 kg', '119.5' in page.locator('.b3-row >> nth=1').inner_text() and ' kg' in page.inner_text('.b3-total'), page.locator('.b3-row >> nth=1').inner_text()[:60])
    tab(page, 'today'); page.click('.repeat:has-text("Leg day")'); page.wait_for_selector('.title-input')
    check('a new page is written in kg', saved(page)['draft']['unit'] == 'kg' and 'KG' in page.inner_text('.set-cols').upper())
    check('last time is converted: 335 lb is 152.5 kg', page.locator('.set-row input').nth(0).get_attribute('placeholder') == '152.5')
    check('plates are in kilos', 'KG' in page.inner_text('.plates').upper() and '20' in page.inner_text('.plates'))
    go(page, 'notebook'); page.click('.filed-row >> nth=0'); settle(page, 'page')
    check('old pages keep their pounds', 'lb' in page.inner_text('.page') or '335' in page.inner_text('.page'))
    tab(page, 'more'); page.click('.seg button:text-is("Lights down")')
    check('the dim garage switches on and is saved', page.evaluate("document.documentElement.dataset.look") == 'garage' and saved(page)['settings']['look'] == 'garage')
    paper = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--paper').trim()")
    check('the paper turns gunmetal grey', paper.lower() == '#33363b', paper)
    ink = page.evaluate("[getComputedStyle(document.documentElement).getPropertyValue('--map-ink').trim(), getComputedStyle(document.documentElement).getPropertyValue('--pen').trim()]")
    check('in the garage the muscle map is drawn in the purple pen', ink[0].lower() == ink[1].lower() == '#c4b2ea', str(ink))
    cover = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--blue').trim()")
    check('and the baby blue turns maroon', cover.lower() == '#5c1a27', cover)
    page.wait_for_timeout(600); page.wait_for_load_state('networkidle')   # the dim room's picture is still on its way
    page.reload(); page.wait_for_selector('.page')
    check('it stays on after a reload', page.evaluate("document.documentElement.dataset.look") == 'garage')
    page.click('.seg button:text-is("Lights up")')
    check('and switches back', page.evaluate("document.documentElement.dataset.look") == 'paper')
    check('units and look: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- offline ----------
    import re as _re
    sw = open(os.path.join(REPO, 'sw.js')).read()
    listed = set(_re.findall(r"'\./(art/[^']+)'", sw))
    on_disk = set()
    for root, _, files in os.walk(os.path.join(REPO, 'art')):
        for f in files: on_disk.add(os.path.relpath(os.path.join(root, f), REPO).replace(os.sep, '/'))
    check('every drawing is on the offline list', on_disk <= listed, str(sorted(on_disk - listed)))
    if '_local' not in BASE:  # the single-file preview has no offline copy
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        page = ctx.new_page(); errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(BASE); page.wait_for_selector('.page')
        page.evaluate("navigator.serviceWorker.ready"); page.wait_for_timeout(5000)
        saved_n = page.evaluate("caches.open('" + _re.search(r"CACHE = '([^']+)'", sw).group(1) + "').then(c => c.keys()).then(k => k.length)")
        check('the offline copy saves the app after one visit', saved_n > 40, str(saved_n))
        ctx.set_offline(True)
        page.reload(); page.wait_for_selector('.page', timeout=8000)
        page.click('.tab[data-tab=today]'); page.wait_for_timeout(500)
        page.click('.chip >> nth=0'); page.wait_for_selector('.title-input', timeout=5000)
        page.click('.tab[data-tab=stats]'); page.wait_for_timeout(600)
        broken = page.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
        check('with no signal it opens, starts a page and shows Stats with its art', page.locator('.b3-row').count() == 3 and not broken, str(broken))
        check('offline: no script errors', not errors, '; '.join(errors[:4]))
        # a newer version goes in whole, or not at all
        ctx.close()
        import http.server, threading
        newer = {'wording': False, 'broken': False}
        class Site(http.server.SimpleHTTPRequestHandler):   # a site of its own, where a new version can come out
            extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.css': 'text/css'}
            def __init__(self, *a, **kw): super().__init__(*a, directory=REPO, **kw)
            def log_message(self, *a): pass
            def do_GET(self):
                if newer['broken'] and self.path.endswith('/content/lifts.js'): return self.send_error(500)
                if not (newer['wording'] and self.path.endswith('/content/wording.js')): return super().do_GET()
                body = open(os.path.join(REPO, 'content', 'wording.js'), encoding='utf-8').read().replace("today: 'Today',", "today: 'Newday',", 1).encode()
                self.send_response(200); self.send_header('Content-Type', 'text/javascript'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
        class Server(http.server.ThreadingHTTPServer): request_queue_size = 128   # a busy laptop turned some files away
        site = Server(('127.0.0.1', 0), Site); threading.Thread(target=site.serve_forever, daemon=True).start()
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}); page = ctx.new_page()
        page.goto(f'http://127.0.0.1:{site.server_address[1]}/index.html'); page.evaluate("navigator.serviceWorker.ready"); page.wait_for_timeout(5500)
        newer.update(wording=True, broken=True)
        ask = "navigator.serviceWorker.ready.then(r => r.active.postMessage({ save: [], renew: true }))"
        label = lambda: page.inner_text('.tab[data-tab=today]').strip().lower()
        page.evaluate(ask); page.wait_for_timeout(3000); page.reload(); page.wait_for_selector('.page')
        check('updates: if one file of a new version does not come, none of it goes in', label() == 'today', label())
        newer['broken'] = False
        page.evaluate(ask); page.evaluate("async () => { for (let i = 0; i < 200; i++) { if ((await (await caches.match(new URL('content/wording.js', location.href).href)).text()).includes('Newday')) return; await new Promise(r => setTimeout(r, 200)); } }")
        page.reload(); page.wait_for_selector('.page')
        check('updates: once it all comes, the next launch has it', label() == 'newday', label())
        ctx.close()

    # ---------- the cover screen while it gets ready ----------
    ctx = browser.new_context(service_workers='block', viewport={'width': 390, 'height': 844}); page = ctx.new_page(); errors = []; wire(page, errors)
    page.route('**/room-rack-planks-up.webp', lambda r: (time.sleep(.8), r.continue_()))
    page.goto(BASE, wait_until='commit', opened=False); page.wait_for_function("document.querySelector('.opening-note')?.textContent", timeout=15000)
    first = page.evaluate("[document.querySelector('.opening-note').textContent, document.elementFromPoint(195, 800).closest('.opening') !== null]")
    check('opening: a screen says it is getting ready, and covers everything', first == ['Getting the garage ready', True], str(first))
    page.wait_for_function("document.querySelector('.opening.is-done')", timeout=15000, polling=20)
    ready_ = page.evaluate("[document.querySelectorAll('.page').length + window.pile().length, [...document.getElementById('stack').querySelectorAll('img:not([loading=lazy])')].every(i => i.complete)]")
    check('opening: once it lifts, all the tabs are drawn and their pictures are in', ready_[0] >= 6 and ready_[1], str(ready_))
    page.wait_for_function("!document.querySelector('#opening')"); check('opening: and then it is gone', True)
    if '_local' not in BASE:   # every picture on the opening screen's list is really in, from the right folder
        got = page.evaluate("performance.getEntriesByType('resource').map(e => e.name).filter(n => n.includes('/art/'))")
        want_ = ['room-rack-planks-up', 'room-rack-planks-up-soft', 'him-up', 'poses-blue', 'page-lay', 'pad-front', 'pad-under', 'pad-strip', 'pad-mark', 'pad-name', 'pad-rings', 'pad-rings2', 'paper-grain', 'ink-stamp']
        lost = [n for n in want_ if not any(g.endswith(f'/Composition/art/{n}.webp') for g in got)]
        check('opening: every picture it waits for comes from the right folder', not lost, str(lost))
    check('opening: no errors', not errors, '; '.join(errors[:4])); ctx.close()
    ctx = browser.new_context(service_workers='block', viewport={'width': 390, 'height': 844}); page = ctx.new_page(); wire(page, [])
    page.add_init_script("HTMLImageElement.prototype.decode = () => new Promise(() => {})")   # a picture that never comes
    page.goto(BASE, opened=False); began = time.time(); page.wait_for_function("!document.querySelector('#opening')", timeout=20000)
    check('opening: a bad connection holds nobody up for long', time.time() - began < 13, f'{time.time() - began:.1f}'); ctx.close()

    # ---------- muscle map art ----------
    import xml.dom.minidom as _xml
    MAP_PARTS = {
        'traps': ['traps-upper', 'traps-middle', 'traps-lower'], 'front-delts': ['front-delts'],
        'side-delts': ['side-delts'], 'rear-delts': ['rear-delts'],
        'chest': ['chest-upper', 'chest-middle', 'chest-lower'],
        'biceps': ['biceps-long', 'biceps-short', 'brachialis'],
        'triceps': ['triceps-long', 'triceps-lateral', 'triceps-medial'],
        'forearms': ['brachioradialis', 'wrist-flexors', 'wrist-extensors'],
        'upper-back': ['rhomboids', 'infraspinatus', 'teres-minor', 'teres-major'],
        'lats': ['lats'], 'lower-back': ['lower-back'], 'abs': ['abs'],
        'obliques': ['external-oblique', 'serratus'], 'glutes': ['glute-max', 'glute-med'],
        'quads': ['rectus-femoris', 'vastus-lateralis', 'vastus-medialis', 'sartorius', 'tfl', 'hip-flexors'],
        'hamstrings': ['biceps-femoris', 'semitendinosus', 'semimembranosus'],
        'adductors': ['adductor-longus', 'adductor-magnus', 'gracilis', 'pectineus'],
        'calves': ['gastroc-medial', 'gastroc-lateral', 'soleus'], 'shins': ['tibialis-anterior']}
    part_group = {pt: g for g, pts in MAP_PARTS.items() for pt in pts}
    seen = {}
    for view in ('front', 'back'):
        path = os.path.join(REPO, 'art', f'muscle-{view}-map.svg')   # the tap shapes the app uses
        svg = open(path).read()
        try:
            _xml.parseString(svg); ok = True
        except Exception as e:
            ok = False
        check(f'muscle map {view}: the tap shapes file is well formed', ok)
        shapes = _re.findall(r'<path class="mm-muscle" data-group="([^"]+)" data-part="([^"]+)"', svg)
        wrong = [(g, pt) for g, pt in shapes if part_group.get(pt) != g]
        check(f'muscle map {view}: every shape names a known part in the right group', shapes and not wrong, str(wrong[:4]))
        for g, pt in shapes: seen.setdefault(pt, set()).add(view)
        check(f'muscle map {view}: only the muscle shapes take taps', '.mm-gloss{pointer-events:none}' in svg)
        # every part can actually be tapped: some point inside it reaches it
        ctx = browser.new_context(viewport={'width': 390, 'height': 700}, device_scale_factor=2)
        page = ctx.new_page()
        page.set_content(f"<html><body style='margin:0'><style>svg{{width:380px}}</style>{svg}</body></html>")
        missed = page.evaluate("""() => {
          const out = [];
          const svg = document.querySelector('svg');
          const done = new Set();
          for (const el of document.querySelectorAll('.mm-muscle')) {
            const key = el.dataset.part;
            if (done.has(key)) continue;
            const b = el.getBBox(), m = el.getScreenCTM();
            let hit = false;
            for (let i = 1; i < 12 && !hit; i++) for (let j = 1; j < 12 && !hit; j++) {
              const p = svg.createSVGPoint(); p.x = b.x + b.width * i / 12; p.y = b.y + b.height * j / 12;
              if (!el.isPointInFill(p)) continue;
              const s = p.matrixTransform(m);
              const at = document.elementFromPoint(s.x, s.y);
              if (at && at.dataset && at.dataset.part === key) hit = true;
            }
            if (hit) done.add(key);
          }
          for (const el of document.querySelectorAll('.mm-muscle')) if (!done.has(el.dataset.part)) out.push(el.dataset.part);
          return [...new Set(out)];
        }""")
        check(f'muscle map {view}: every part can be tapped', not missed, str(missed))
        # muscle shapes do not overlap: paint each and count shared pixels
        over = page.evaluate("""() => {
          const els = [...document.querySelectorAll('.mm-muscle')];
          const W = 560, H = 860, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
          const c = cv.getContext('2d'); const count = new Uint8Array(W * H);
          for (const el of els) {
            c.clearRect(0, 0, W, H); c.fill(new Path2D(el.getAttribute('d')));
            const px = c.getImageData(0, 0, W, H).data;
            for (let i = 0; i < W * H; i++) if (px[i * 4 + 3] > 200) count[i]++;
          }
          let inside = 0, shared = 0;
          for (const n of count) { if (n) inside++; if (n > 1) shared++; }
          return [shared, inside];
        }""")
        check(f'muscle map {view}: no two muscles overlap', over[0] <= over[1] * 0.002, f'{over[0]} of {over[1]} pixels shared')
        ctx.close()
    missing = [pt for pt in part_group if pt not in seen]
    check('muscle map: all 19 groups and every part are drawn', not missing and len(MAP_PARTS) == 19, str(missing))

    # ---------- muscle map content ----------
    import subprocess as _sp
    probe = r'''
      const M = await import(process.argv[1] + '/app/muscles.js');
      const { LIFTS } = await import(process.argv[1] + '/content/lifts.js');
      const by = id => LIFTS.find(l => l.id === id);
      const fs = await import('node:fs');
      const out = {
        groups: M.GROUPS.map(g => g.id), parts: M.PARTS.map(p => [p.id, p.group, p.view]),
        empty: M.PARTS.filter(p => !p.name || !p.does || !p.fact).map(p => p.id),
        long: M.PARTS.filter(p => [p.does, p.fact].some(t => (t.match(/[.!?](\s|$)/g) || []).length > 2)).map(p => p.id),
        unknown: M.unknownNames(LIFTS),
        pickUnknown: M.PICK.filter(n => !M.knowsName(n)),
        untrained: M.PARTS.filter(p => { const r = M.liftsFor(p.id, LIFTS); return !r.main.length && !r.help.length; }).map(p => p.id),
        bench: M.partsFor(by('bench-press')), incline: M.partsFor(by('incline-bench-press')),
        curl: M.partsFor(by('barbell-curl')), squat: M.partsFor(by('squat')),
        hammer: M.liftsFor('brachialis', LIFTS).main.map(l => l.id),
        week: (() => {
          const set = (w, r, done = true) => ({ w: String(w), r: String(r), rpe: '', done });
          const data = { customLifts: [], pages: [
            { date: '2026-11-04', lifts: [{ liftId: 'squat', sets: [set(300, 5)] }] },
            { date: '2026-11-10', lifts: [{ liftId: 'bench-press', sets: [set(185, 5), set(185, 5), set(185, 5, false)] }, { liftId: 'boxing', sets: [] }] },
            { date: '2026-11-12', lifts: [{ liftId: 'standing-calf-raise', sets: [set(200, 12), set(200, 12), set(200, 12), set(200, 12)] }] },
          ], draft: { date: '2026-11-13', lifts: [{ liftId: 'bench-press', sets: [set(185, 5)] }] } };
          const t = M.training(data, new Date(2026, 10, 13));
          const pick = id => t.get(id);
          return { chest: pick('chest-middle'), delts: pick('front-delts'), calf: pick('soleus'), quad: pick('vastus-lateralis'), abs: pick('abs') };
        })(),
        dashes: /[\u2014\u2013]/.test(fs.readFileSync(new URL(process.argv[1] + '/content/muscles.js'), 'utf8')),
      };
      console.log(JSON.stringify(out));
    '''
    r = _sp.run(['node', '--input-type=module', '-e', probe, pathlib.Path(REPO).as_uri()], capture_output=True, text=True, encoding='utf-8')
    mc = json.loads(r.stdout) if r.returncode == 0 else None
    check('muscle content: the list loads', mc is not None, r.stderr[-300:])
    if mc:
        check('muscle content: 19 groups and 46 parts, each in a known group', len(mc['groups']) == 19 and len(mc['parts']) == 46 and len({p[0] for p in mc['parts']}) == 46 and all(p[1] in mc['groups'] for p in mc['parts']) and {p[1] for p in mc['parts']} == set(mc['groups']))
        drawn = {}
        for view in ('front', 'back'):
            for g, pt in _re.findall(r'<path class="mm-muscle" data-group="([^"]+)" data-part="([^"]+)"', open(os.path.join(REPO, 'art', f'muscle-{view}-map.svg')).read()):
                drawn.setdefault(pt, [g, set()])[1].add(view)
        off = [p for p in mc['parts'] if p[0] not in drawn or drawn[p[0]][0] != p[1] or drawn[p[0]][1] != ({'front', 'back'} if p[2] == 'both' else {p[2]})]
        check('muscle content: every part matches the drawings, group and view', not off and set(drawn) == {p[0] for p in mc['parts']}, str(off[:4]))
        check('muscle content: every part has a name, what it does and a fun fact', not mc['empty'], str(mc['empty']))
        check('muscle content: each line is one or two sentences', not mc['long'], str(mc['long']))
        check('muscle content: no em or en dashes', not mc['dashes'])
        check('muscle content: every muscle name in the lift list counts toward the map', not mc['unknown'], str(mc['unknown']))
        check('muscle content: every muscle you can pick for your own lift counts too', not mc['pickUnknown'], str(mc['pickUnknown']))
        check('muscle content: every part is trained by some lift in the library', not mc['untrained'], str(mc['untrained']))
        # Stastny et al. 2017 (motion/evidence/sources.toml): chest and triceps alike, front delts less
        check('folding: bench works all of the chest and the triceps, helped by the front delts', sorted(mc['bench']['works']) == ['chest-lower', 'chest-middle', 'chest-upper', 'triceps-lateral', 'triceps-long', 'triceps-medial'] and sorted(mc['bench']['helps']) == ['front-delts'], str(mc['bench']))
        check('folding: incline bench works the upper chest only', mc['incline']['works'] == ['chest-upper'], str(mc['incline']))
        check('folding: "biceps" is the two heads, brachialis on its own', mc['curl'] == {'works': ['biceps-long', 'biceps-short'], 'helps': ['brachialis', 'brachioradialis', 'wrist-flexors', 'wrist-extensors']}, str(mc['curl']))
        check('folding: "quads" is the big three, not the hip flexors', set(mc['squat']['works']) == {'rectus-femoris', 'vastus-lateralis', 'vastus-medialis', 'glute-max', 'glute-med'}, str(mc['squat']))
        wk = mc['week']
        check('sets this week: checked sets count, a full set for main muscles and half for helpers, today\'s page too', wk['chest'] == {'week': 3, 'last': '2026-11-13'} and wk['delts'] == {'week': 1.5, 'last': '2026-11-13'} and wk['calf'] == {'week': 4, 'last': '2026-11-12'}, str(wk))
        check('sets this week: last week counts toward last trained only', wk['quad'] == {'week': 0, 'last': '2026-11-04'} and wk['abs'] == {'week': 0, 'last': '2026-11-04'}, str(wk))
        check('folding: hammer curls train the brachialis as a main muscle', 'hammer-curl' in mc['hammer'], str(mc['hammer']))

    # ---------- the muscle map tab ----------
    MAPSEED = """() => {
      const set = (w, r) => ({ w: String(w), r: String(r), rpe: '', done: true });
      const d = new Date(), pad = n => String(n).padStart(2, '0');
      const today = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
      localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb', restSeconds: 120 }, draft: null, customLifts: [],
        pages: [{ id: 'p1', date: today, title: 'Chest day', startedAt: 1, filedAt: 2, unit: 'lb',
          lifts: [{ liftId: 'bench-press', sets: [set(185, 5), set(185, 5), set(185, 5)] }, { liftId: 'overhead-press', sets: [set(95, 8), set(95, 8)] }] }] }));
    }"""
    ctx, page, errors = open_app(browser)
    check('the app still opens on the cover', page.evaluate("document.getElementById('app').dataset.page") == 'cover')
    labels = page.evaluate("[...document.querySelectorAll('.tab')].map(t => t.textContent.trim())")
    check('the tabs are Map, Today, Notebook, Stats and More', labels == ['Map', 'Today', 'Notebook', 'Stats', 'More'], str(labels))
    page.evaluate(MAPSEED); page.reload(); page.wait_for_selector('.page')
    tab(page, 'map'); page.wait_for_selector('.map-stage.is-ready')
    check('a phone that cannot draw him gets the flat drawing on paper, and nobody in the garage', page.locator('#stack .page-map').count() == 1 and page.evaluate("document.getElementById('him').hidden") and page.locator('.app.is-down').count() == 0)
    check('the map opens on the front', page.text_content('.map-heading') == 'Front' and page.locator('.mm-front.is-shown').count() == 1 and page.locator('.mm-back.is-shown').count() == 0)
    check('the drawing is in the page, so muscles can be tapped', page.locator('.map-fig .mm-front .mm-muscle').count() > 40)
    layers = page.evaluate("""() => [...document.querySelectorAll('.mm-front .mm-layer')].map(e => {
      const m = getComputedStyle(e).webkitMaskImage || getComputedStyle(e).maskImage; return m; })""")
    check('the light, shading and pencil layers point at their pictures', len(layers) == 3 and all('art/muscle-front-' in m and m.startswith('url("http') for m in layers), str(layers))
    pics = page.evaluate("""() => Promise.all(['light', 'shade', 'ink'].map(k => new Promise(r => { const i = new Image(); i.onload = () => r(i.naturalWidth); i.onerror = () => r(0); i.src = 'art/muscle-front-' + k + '.webp'; })))""")
    check('and the pictures load', all(pics), str(pics))
    check('no card until a muscle is tapped', page.locator('.map-dock.is-open').count() == 0 and page.is_visible('.map-hint'))
    page.locator('.mm-front .mm-muscle[data-part="chest-middle"]').first.click(); page.wait_for_timeout(450)
    red = page.evaluate("[...document.querySelectorAll('.mm-front .mm-muscle')].filter(e => e.style.getPropertyValue('--mm-fill')).map(e => e.dataset.part)")
    span = page.evaluate("(() => { const b = [...document.querySelectorAll('.map-fig .mm-front .mm-muscle[data-part=chest-middle]')].map(e => e.getBBox()); return [Math.min(...b.map(r => r.x)), Math.max(...b.map(r => r.x + r.width))]; })()")
    check('a tapped muscle turns red, both sides of the body', red and set(red) == {'chest-middle'} and span[0] < 250 and span[1] > 310, str(red) + str(span))
    check('and gets its sheen', page.evaluate("[...document.querySelectorAll('.mm-front .mm-gloss path')].filter(e => e.style.opacity === '1').every(e => e.dataset.part === 'chest-middle')") and page.evaluate("[...document.querySelectorAll('.mm-front .mm-gloss path[data-part=chest-middle]')].every(e => e.style.opacity === '1')"))
    front_text = page.inner_text('.tc-front')
    check('its card slides up: the front has the number, name and team', page.locator('.map-dock.is-open .tc').count() == 1 and '02' in front_text and 'Middle chest' in front_text and 'CHEST' in front_text.upper(), front_text[:200])
    page.wait_for_function("(() => { const i = document.querySelector('.tc-photo .tc-art'); return i && i.complete; })()")
    art = page.evaluate("(() => { const i = document.querySelector('.tc-photo .tc-art'), p = i.parentElement; return [i.getAttribute('src'), i.naturalWidth, Math.round(i.clientWidth - p.clientWidth), Math.round(i.clientHeight - p.clientHeight)]; })()")
    check('the front is all art: the clay figure squeezing that muscle, filling the card', art[:2] == ['art/card-chest-middle.webp', 736] and 0 <= min(art[2:]) and max(art[2:]) <= 24, str(art))   # a little over, so it can slide behind the frame
    lost = page.evaluate("""async () => { const { PARTS } = await import('./content/muscles.js'); const out = [];
      await Promise.all(PARTS.map(p => new Promise(r => { const i = new Image(); i.onload = () => r(); i.onerror = () => { out.push(p.id); r(); }; i.src = `art/card-${p.id}.webp`; }))); return out; }""") if 'index.html' in page.url else []
    check('every muscle has its picture', not lost, str(lost))
    tabs = page.evaluate("[...document.querySelectorAll('.map-tab')].map(t => [t.textContent, t.getAttribute('aria-pressed')])")
    check('tabs for the other parts of the group sit above the card', tabs == [['Upper chest', 'false'], ['Middle chest', 'true'], ['Lower chest', 'false']], str(tabs))
    lean = lambda: page.evaluate("(s => [+s.getPropertyValue('--x'), +s.getPropertyValue('--y')])(document.querySelector('.tc').style)")
    page.wait_for_timeout(900); rest = lean(); box = page.locator('.tc-photo').bounding_box()
    left, mid = box['x'] + 40, box['y'] + 110
    page.mouse.move(left, mid); page.mouse.down(); start = lean(); path = []
    for i in range(1, 6): page.mouse.move(left + i * 5, mid); path.append(lean()[0])
    check('the card goes the way the finger goes, from the first move, even from its far side', path[0] > start[0] and path == sorted(path) and path[-1] - start[0] > 0.15, f'{start} {path}')
    page.mouse.move(box['x'] + box['width'] + 8, box['y'] + 10, steps=6); held = lean(); page.wait_for_timeout(300)
    check('and stays with it, off the edge of the card too', abs(rest[0] + .5) < .02 and held[0] > 0.7 and held[1] < -0.05 and lean() == held, f'{rest} {held} {lean()}')
    page.mouse.move(box['x'] + box['width'] - 2, box['y'] + 10)
    check('turn the finger round, and the card turns round at once', lean()[0] < held[0] - 0.03, f'{held} {lean()}')
    page.mouse.up()
    check('and a drag is not a tap, so it does not flip', page.locator('.tc-inner.is-flipped').count() == 0)
    page.mouse.move(5, 5); page.wait_for_timeout(1200); check('let go, and it settles back', [round(v, 1) for v in lean()] == [-0.5, 0.4], str(lean()))
    paints = page.evaluate("[...document.styleSheets].filter(x => (x.href || '').startsWith(location.origin) || !x.href).flatMap(x => [...x.cssRules]).filter(r => (r.selectorText || '').startsWith('.tc')).flatMap(r => [...r.style].filter(p => p !== 'transform' && /var\\(--[xy]\\)/.test(r.style.getPropertyValue(p))).map(p => r.selectorText + ' ' + p))")
    check('the lean only slides layers, nothing is drawn again for it', not paints, str(paints))
    page.mouse.click(box['x'] + 90, mid); page.wait_for_timeout(500); turned = page.locator('.tc-inner.is-flipped').count(); page.mouse.click(box['x'] + 90, box['y'] + 60); page.wait_for_timeout(500)
    check('a tap on the card flips it, and flips it back', turned == 1 and page.locator('.tc-inner.is-flipped').count() == 0)
    page.click('.tc-front .tc-flip'); page.wait_for_timeout(500)
    back_text = page.inner_text('.tc-back')
    check('the back: what it does and did you know', 'bear hug' in back_text and 'DID YOU KNOW?' in back_text.upper() and 'International Chest Day' in back_text, back_text[:200])
    rows = page.evaluate("[...document.querySelectorAll('.tc-lift')].map(r => [r.querySelector('.tc-lift-name').textContent, !!r.querySelector('.tc-lift-mine'), r.querySelector('.tc-lift-role').textContent])")
    check('flipped: the back shows sets this week and last trained', page.locator('.tc-inner.is-flipped').count() == 1 and page.text_content('.tc-stat-n >> nth=0') == '3' and page.text_content('.tc-stat-n >> nth=1') == 'Today', back_text[:160])
    check('and the lifts that train it, ones you have done first', rows[0] == ['Bench Press', True, 'Main'] and not any(r[1] for r in rows[1:]) and [r[2] for r in rows] == sorted([r[2] for r in rows], key=lambda x: x != 'Main') and len(rows) > 8, str(rows[:3]))
    check('the front is hidden from screen readers while flipped', page.get_attribute('.tc-front', 'aria-hidden') == 'true' and page.get_attribute('.tc-back', 'aria-hidden') == 'false')
    page.click('.map-tab:text-is("Upper chest")'); page.wait_for_timeout(450)
    check('a tab switches to that part: card and red', page.locator('.tc[data-part="chest-upper"]').count() == 1 and page.evaluate("[...document.querySelectorAll('.mm-front .mm-muscle')].filter(e => e.style.getPropertyValue('--mm-fill')).every(e => e.dataset.part === 'chest-upper')") and page.get_attribute('.map-tab:text-is("Upper chest")', 'aria-pressed') == 'true')
    up = page.evaluate("[...document.querySelectorAll('.tc-lift')].map(r => [r.querySelector('.tc-lift-name').textContent, r.querySelector('.tc-lift-role').textContent])")
    n = page.evaluate("document.querySelector('.tc-stat-n').textContent")
    check('upper chest: a helper set counts half (bench 3, overhead press 2 x 1/2)', n == '4', n)
    check('switching parts with a tab keeps the card flipped', page.locator('.tc-inner.is-flipped').count() == 1)
    check('the lifts wait behind a button, with their count', page.is_hidden('.tc-liftpane') and page.inner_text('.tc-to-lifts:not(.is-back)').startswith('Lifts that train it ·'))
    page.click('.tc-to-lifts:not(.is-back)'); page.wait_for_timeout(200)
    lifts_box = page.evaluate("document.querySelector('.tc-lifts').getBoundingClientRect().height")
    check('the lift list slides in with room on the back of the card', lifts_box > 50 and page.is_hidden('.tc-about'), str(lifts_box))
    page.click('.tc-to-lifts.is-back'); page.wait_for_timeout(200)
    check('and the back button brings the words back', page.is_visible('.tc-about') and page.is_hidden('.tc-liftpane'))
    page.click('.tc-back .tc-flip'); page.wait_for_timeout(450)
    check('helper lifts come after the main ones', ['Overhead Press', 'Helps'] in up and up.index(['Overhead Press', 'Helps']) > max(i for i, r in enumerate(up) if r[1] == 'Main'), str(up[-4:]))
    page.click('.tc-front .tc-flip'); page.wait_for_timeout(500)
    page.click('.tc-to-lifts:not(.is-back)'); page.wait_for_timeout(200)
    page.click('.tc-lift >> nth=0'); settle(page, 'lift')
    check('a lift on the back opens its page, with a way back to the map', 'Bench Press' in page.text_content('.heading') and page.locator('text=Back to the map').count() == 1)
    page.click('text=Back to the map'); settle(page, 'map'); page.wait_for_selector('.map-stage.is-ready'); page.wait_for_timeout(300)
    check('back on the map, the same card is waiting, still flipped', page.locator('.map-dock.is-open .tc[data-part="chest-upper"] .tc-inner.is-flipped').count() == 1)
    page.click('.tc-close'); page.wait_for_timeout(350)
    check('the close button puts the card away and clears the red', page.locator('.map-dock.is-open').count() == 0 and page.evaluate("![...document.querySelectorAll('.map-fig .mm-muscle')].some(e => e.style.getPropertyValue('--mm-fill'))"))
    page.locator('.mm-front .mm-muscle[data-part="lats"]').first.click(); page.wait_for_timeout(400)
    page.click('.map-turn'); has_turned(page, 'Back')
    check('turn around: the back, and a muscle on both sides keeps its card', page.text_content('.map-heading') == 'Back' and page.locator('.mm-back.is-shown').count() == 1 and page.locator('.tc[data-part="lats"]').count() == 1 and page.evaluate("[...document.querySelectorAll('.mm-back .mm-muscle[data-part=lats]')].every(e => e.style.getPropertyValue('--mm-fill'))"))
    page.click('.tc-close'); page.wait_for_timeout(400)   # its card would be over the glutes on this size of phone
    page.locator('.mm-back .mm-muscle[data-part="glute-max"]').first.click(); page.wait_for_timeout(400)
    page.click('.map-turn'); has_turned(page, 'Front')
    check('a muscle only on the back is put away when you turn to the front', page.text_content('.map-heading') == 'Front' and page.locator('.map-dock.is-open').count() == 0)
    box = page.locator('.map-stage').bounding_box()
    page.mouse.move(box['x'] + 40, box['y'] + 60); page.mouse.down(); page.mouse.move(box['x'] + 200, box['y'] + 70, steps=6); page.mouse.up(); page.wait_for_timeout(500)
    check('a swipe sideways turns around too', page.text_content('.map-heading') == 'Back')
    bx = page.locator('.mm-back .mm-muscle[data-part="teres-minor"]').first.bounding_box()
    tx, ty = bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2
    page.mouse.click(tx, ty); page.wait_for_timeout(100); page.mouse.click(tx, ty); page.wait_for_timeout(500)
    scale = page.evaluate("new DOMMatrix(getComputedStyle(document.querySelector('.map-fig')).transform).a")
    check('double tap: the first tap picks the muscle, the second zooms in on it', page.locator('.tc[data-part="teres-minor"]').count() == 1 and scale > 2 and page.is_visible('.map-zoomout'), str(scale))
    on = page.evaluate("""() => { const s = document.querySelector('.map-stage').getBoundingClientRect(); const c = document.querySelector('.map-dock .tc').getBoundingClientRect();
      const r = document.querySelector('.mm-back .mm-muscle[data-part="teres-minor"]').getBoundingClientRect(); const x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2;
      return x > s.left && x < s.right && y > s.top && y < c.top; }""")
    check('zoomed in, the muscle stays in sight above its card', on)
    page.click('.map-zoomout'); page.wait_for_timeout(450)
    scale = page.evaluate("new DOMMatrix(getComputedStyle(document.querySelector('.map-fig')).transform).a")
    check('the zoom-out button goes back to the whole figure', abs(scale - 1) < 0.01 and not page.is_visible('.map-zoomout'), str(scale))
    page.click('.tc-close'); page.wait_for_timeout(350)
    page.locator('.mm-back .mm-muscle[data-part="rear-delts"]').first.click(); page.wait_for_timeout(400)
    page.mouse.click(box['x'] + 30, box['y'] + 30); page.wait_for_timeout(350)
    check('tapping off the body puts the card away', page.locator('.map-dock.is-open').count() == 0)
    page.click('.map-list-btn'); page.wait_for_timeout(200)
    check('the list shows all 19 groups and 46 parts', page.is_visible('.map-listview') and page.locator('.map-group').count() == 19 and page.locator('.map-part').count() == 46 and page.text_content('.map-heading') == 'Every muscle')
    page.click('.map-part:text-is("Tibialis anterior")'); page.wait_for_timeout(400)
    page.click('.map-part:text-is("Adductor longus")'); page.wait_for_timeout(400)
    page.click('.map-part:text-is("Adductor magnus")'); page.wait_for_timeout(400)
    page.click('.map-list-btn'); page.wait_for_timeout(400)
    check('a tab for a part on the other side turns the figure to it', page.text_content('.map-heading') == 'Back' and page.locator('.tc[data-part="adductor-magnus"]').count() == 1)
    page.click('.map-list-btn'); page.wait_for_timeout(300)
    page.click('.map-part:text-is("Tibialis anterior")'); page.wait_for_timeout(400)
    check('a muscle in the list pulls the same card', page.locator('.map-dock.is-open .tc[data-part="tibialis-anterior"]').count() == 1 and page.get_attribute('.map-part[data-part="tibialis-anterior"]', 'aria-pressed') == 'true')
    page.click('.map-list-btn'); page.wait_for_timeout(500)
    check('back to the figure, it turns to the side that muscle is on', page.text_content('.map-heading') == 'Front' and page.locator('.map-fig.is-away').count() == 0)
    check('the figure is hidden from screen readers; the list is the way in', page.get_attribute('.mm-figure.mm-front', 'aria-hidden') == 'true')
    sync = page.evaluate("""() => { document.querySelector('.tc-close') && document.querySelector('.tc-close').click();
      const el = document.querySelector('.mm-front .mm-muscle[data-part="abs"]');
      const t0 = performance.now(); el.dispatchEvent(new MouseEvent('click', { bubbles: true })); const ms = performance.now() - t0;
      return [!!el.style.getPropertyValue('--mm-fill'), ms]; }""")
    check('a tapped muscle turns red straight away, before its card is built', sync[0] and sync[1] < 40, str(sync))
    # This week: each muscle shaded by its sets, with a legend
    page.evaluate("document.querySelector('.tc-close') && document.querySelector('.tc-close').click()"); page.wait_for_timeout(350)
    page.click('.map-mode:text-is("This week")'); page.wait_for_timeout(300)
    shade = page.evaluate("""() => { const f = p => { const e = document.querySelector('.mm-front .mm-muscle[data-part="' + p + '"]'); return e ? e.style.getPropertyValue('--mm-fill') : ''; };
      return { upper: f('chest-upper'), middle: f('chest-middle'), calves: f('gastroc-medial'), legend: getComputedStyle(document.querySelector('.map-legend')).display,
        hint: getComputedStyle(document.querySelector('.map-hint')).display, steps: [...document.querySelectorAll('.map-legend-step')].map(s => s.textContent) }; }""")
    check('This week: trained muscles are shaded by their sets, untrained ones are not', shade['upper'] == 'var(--heat-2)' and shade['middle'] and not shade['calves'], str(shade))
    check('This week: the legend shows the four steps in place of the hint', shade['legend'] == 'flex' and shade['hint'] == 'none' and shade['steps'] == ['1 to 3', '4 to 6', '7 to 9', '10 or more'], str(shade))
    page.evaluate("document.querySelector('.mm-front .mm-muscle[data-part=chest-upper]').dispatchEvent(new MouseEvent('click', { bubbles: true }))"); page.wait_for_timeout(400)
    picked = page.evaluate("document.querySelector('.mm-front .mm-muscle[data-part=chest-upper]').style.getPropertyValue('--mm-fill')")
    check('This week: a tapped muscle still turns red', picked == 'var(--map-red)', picked)
    page.click('.tc-close'); page.wait_for_timeout(350)
    back = page.evaluate("document.querySelector('.mm-front .mm-muscle[data-part=chest-upper]').style.getPropertyValue('--mm-fill')")
    check('This week: a muscle picked and put away goes back to its shade, not blank', back == 'var(--heat-2)', back)
    page.click('.map-list-btn'); page.wait_for_timeout(200)
    chip = page.inner_text('.map-part[data-part="chest-upper"]')
    check('This week: the list shows each muscle\'s sets', '4 sets' in chip and page.get_attribute('.map-part[data-part="chest-upper"]', 'data-heat') == '2', chip)
    page.click('.map-list-btn'); page.wait_for_timeout(200)
    page.click('.map-mode:text-is("Explore")'); page.wait_for_timeout(200)
    clear = page.evaluate("![...document.querySelectorAll('.map-fig .mm-muscle')].some(e => e.style.getPropertyValue('--mm-fill'))")
    check('Explore takes the shading off again', clear)
    check('muscle map tab: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # This week with nothing logged: the hint says so, no legend
    ctx, page, errors = open_app(browser, 390, 844)
    tab(page, 'map'); page.wait_for_selector('.map-stage.is-ready')
    page.click('.map-mode:text-is("This week")'); page.wait_for_timeout(300)
    empty = page.evaluate("[getComputedStyle(document.querySelector('.map-legend')).display, document.querySelector('.map-hint').textContent, [...document.querySelectorAll('.map-fig .mm-muscle')].some(e => e.style.getPropertyValue('--mm-fill'))]")
    check('This week, new notebook: no shading, no legend, and a note on how it fills in', empty[0] == 'none' and 'Nothing logged this week' in empty[1] and not empty[2], str(empty))
    ctx.close()

    # Every muscle on both sides: its card never covers it.
    ctx, page, errors = open_app(browser, 390, 844, reduced_motion='reduce')
    tab(page, 'map'); page.wait_for_selector('.map-stage.is-ready')
    hidden = []
    for view in ('front', 'back'):
        if view == 'back': page.click('.map-turn'); page.wait_for_timeout(100)
        parts = page.evaluate(f"[...new Set([...document.querySelectorAll('.mm-{view} .mm-muscle')].map(e => e.dataset.part))]")
        for pt in parts:
            page.evaluate(f"document.querySelector('.mm-{view} .mm-muscle[data-part=\"{pt}\"]').dispatchEvent(new MouseEvent('click', {{ bubbles: true }}))")
            page.wait_for_timeout(40)
            r = page.evaluate(f"""() => {{
              const card = document.querySelector('.map-dock .tc').getBoundingClientRect();
              const stage = document.querySelector('.map-stage').getBoundingClientRect();
              const bs = [...document.querySelectorAll('.mm-{view} .mm-muscle[data-part="{pt}"]')].map(e => e.getBoundingClientRect());
              const top = Math.min(...bs.map(b => b.top)), bottom = Math.max(...bs.map(b => b.bottom));
              return [(top + bottom) / 2 < card.top - 14, top > stage.top - 2];
            }}""")
            if not all(r): hidden.append(f'{view}:{pt}:{r}')
    check('every muscle, front and back, stays in sight above its card', not hidden, str(hidden[:6]))
    for width in (390, 360):
        page.set_viewport_size({'width': width, 'height': 800 if width == 390 else 640}); page.wait_for_timeout(200)
        cut = page.evaluate("""async () => {
          const out = [];
          for (const b of document.querySelectorAll('.map-list-btn')) b.click();
          for (const btn of document.querySelectorAll('.map-part')) {
            btn.click(); await new Promise(r => setTimeout(r, 20));
            const i = document.querySelector('.map-dock .tc-about'); const n = document.querySelector('.map-dock .tc-name'); const st = document.querySelector('.map-dock .tc-stripe');
            document.querySelector('.map-dock .tc-to-lifts').click();
            const l = document.querySelector('.map-dock .tc-lifts').getBoundingClientRect().height;
            document.querySelector('.map-dock .tc-to-lifts.is-back').click();
            if (i.scrollHeight > i.clientHeight + 1 || n.scrollWidth > st.clientWidth || l < 40) out.push(btn.dataset.part + ':' + i.scrollHeight + '>' + i.clientHeight + ',' + n.scrollWidth + '>' + st.clientWidth + ',' + Math.round(l));
          }
          for (const b of document.querySelectorAll('.map-list-btn')) b.click();
          return out; }""")
        check(f'all 46 cards at {width} px: the name fits its stripe, the back\'s writing fits, and the lift list has room', not cut, str(cut[:5]))
    check('the card is not covering: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- the tape measure ----------
    ctx, page, errors = open_app(browser)
    page.evaluate("""() => localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb' }, pages: [],
      measures: [{ site: 'arms', date: '2026-09-01', in: 16 }, { site: 'arms', date: '2026-10-05', in: 16.4 }, { site: 'arms', date: '2026-11-10', in: 16.75 }, { site: 'waist', date: '2026-11-10', in: 31.5 }, { site: 'bad' }] }))""")
    page.reload(); page.wait_for_selector('.page'); go(page, 'stats'); part(page, 'body')
    check('tape measure: the places you measure each have a line, with the latest', [t.replace('\n', ' ') for t in page.locator('.tape-row').all_inner_texts()] == ['ARMS 16.8 in', 'WAIST 31.5 in'], str(page.locator('.tape-row').all_inner_texts()))
    check('tape measure: a broken saved measurement is dropped on load', len(saved(page)['measures']) == 4)
    page.click('text=Every measurement'); check('tape measure: the rest are one tap away', page.locator('.tape-row').count() == 9)
    page.click('text=Just the ones I use'); page.click('.tape-row[data-site="arms"]')
    tape = page.inner_text('.tape')
    check('tape measure: tapping one shows the change since a month before, a chart and the last few', '+0.4 in since a month before' in tape and page.locator('.tape svg').count() == 1, tape[:300])
    page.click('.tape-row[data-site="waist"]'); page.wait_for_timeout(100)
    check('tape measure: one measurement waits for a second before its line', page.locator('.tape svg').count() == 0 and 'Measure it again another day' in page.inner_text('.tape'))
    page.click('.tape-row[data-site="arms"]'); page.fill('.tape-in', 'abc'); page.click('text=Write it down')
    check('tape measure: it needs a number', toast(page) == 'Write the measurement first.')
    page.fill('.tape-in', '17'); page.click('text=Write it down'); page.wait_for_timeout(400)
    m = saved(page)['measures']
    check('tape measure: writing one down saves it in inches for today, on the same place', m[-1] == {'site': 'arms', 'date': '2026-11-13', 'in': 17} and page.get_attribute('.tape-row[data-site="arms"]', 'aria-expanded') == 'true', str(m[-1]))
    page.fill('.tape-in', '17.25'); page.click('text=Write it down'); page.wait_for_timeout(400)
    check('tape measure: a second one the same day replaces the first', len([x for x in saved(page)['measures'] if x['site'] == 'arms' and x['date'] == '2026-11-13']) == 1)
    page.evaluate("(() => { const d = JSON.parse(localStorage.getItem('composition.app.v1')); d.settings.units = 'kg'; localStorage.setItem('composition.app.v1', JSON.stringify(d)); })()")
    page.reload(); page.wait_for_selector('.page'); go(page, 'stats'); part(page, 'body')
    check('tape measure: with kilograms it reads in centimeters', '44 cm' in page.inner_text('.tape'), page.inner_text('.tape')[:200])
    page.click('text=Every measurement'); page.click('.tape-row[data-site="neck"]'); page.wait_for_timeout(100)
    check('tape measure: a place with nothing measured shows just the note, no stray words', 'null' not in page.inner_text('.tape') and 'false' not in page.inner_text('.tape'))
    check('tape measure: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- notebook: months and find ----------
    ctx, page, errors = open_app(browser)
    page.evaluate(MONTHS); page.reload(); page.wait_for_selector('.page')
    tab(page, 'notebook')
    months = page.locator('.filed-month').all_inner_texts()
    check('notebook: pages sit under a heading for each month, with a count', len(months) == 2 and 'November' in months[0] and '5 PAGES' in months[0].upper() and 'October' in months[1] and '2 PAGES' in months[1].upper(), str(months))
    page.fill('.filed-find', 'deadlift'); page.wait_for_timeout(100)
    check('notebook: find looks through the lifts on each page', page.locator('.filed-row').count() == 3)
    page.fill('.filed-find', 'leg'); page.wait_for_timeout(100)
    check('notebook: find looks through page names', page.locator('.filed-row').count() == 4 and page.locator('.filed-month').count() == 2)
    page.fill('.filed-find', 'heavy bag'); page.wait_for_timeout(100)
    check('notebook: find looks through cardio too', page.locator('.filed-row').count() == 1)
    page.fill('.filed-find', 'curls'); page.wait_for_timeout(100)
    check('notebook: no match says so', page.locator('.filed-row').count() == 0 and 'No page matches that.' in page.inner_text('.filed-list'))
    page.fill('.filed-find', 'back'); page.click('.filed-row >> nth=0'); settle(page, 'page'); tab(page, 'notebook')
    check('notebook: the search is still there after opening a page', page.input_value('.filed-find') == 'back' and page.locator('.filed-row').count() == 3)
    check('notebook: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()
    ctx, page, errors = open_app(browser)
    page.evaluate(HISTORY); page.reload(); page.wait_for_selector('.page'); tab(page, 'notebook')
    check('notebook: five pages or fewer need no find box', page.locator('.filed-find').count() == 0)
    ctx.close()

    # ---------- progress photos ----------
    from PIL import Image as _Img
    for i, c in enumerate(['#a33', '#36a']): _Img.new('RGB', (1800, 2400), c).save(os.path.join(TMP, f'check-photo-{i}.png'))
    ctx, page, errors = open_app(browser)
    go(page, 'stats'); part(page, 'body'); page.click('.photos-open')
    page.wait_for_timeout(200); check('progress photos: a new notebook has none', 'No photos yet.' in page.inner_text('.photos'))
    page.set_input_files('.photo-pick', os.path.join(TMP, 'check-photo-0.png')); page.wait_for_selector('.photo-tile')
    check('progress photos: a picked picture is kept, with a toast', page.locator('.photo-tile').count() == 1 and toast(page) == 'Photo kept.')
    page.set_input_files('.photo-pick', os.path.join(TMP, 'check-photo-1.png')); page.wait_for_function("document.querySelectorAll('.photo-tile').length === 2")
    page.reload(); page.wait_for_selector('.page'); part(page, 'body'); page.wait_for_function("/2/.test(document.querySelector('.photos-open').textContent)")
    check('progress photos: the album stays shut until it is opened', page.is_hidden('.photos') and page.locator('.photo-tile').count() == 0)
    page.click('.photos-open'); page.wait_for_selector('.photo-tile')
    size = page.evaluate("new Promise(r => { const i = new Image(); i.onload = () => r([i.naturalWidth, i.naturalHeight]); i.src = document.querySelector('.photo-tile img').src; })")
    check('progress photos: they stay after a reload, shrunk to 1400 px on the long side', page.locator('.photo-tile').count() == 2 and size == [1050, 1400], str(size))
    page.click('.photo-tile >> nth=0'); page.wait_for_selector('.photo-view')
    page.click('text=Side by side with the first'); page.wait_for_timeout(100)
    check('progress photos: the newest opens big, and can sit beside the first', page.locator('.photo-pics.is-pair img').count() == 2 and 'First' in page.inner_text('.photo-pics'))
    page.click('.photo-view .lift-remove'); page.click('.photo-view .lift-remove')
    try: page.wait_for_function("!document.querySelector('.photo-view') && document.querySelectorAll('.photo-tile').length === 1", timeout=3000)
    except Exception: pass   # the check below says so
    check('progress photos: remove takes two taps and closes the photo', page.locator('.photo-view').count() == 0 and page.locator('.photo-tile').count() == 1)
    page.click('.photo-tile >> nth=0'); page.wait_for_selector('.photo-view')
    check('progress photos: the only photo has nothing to compare with', page.locator('text=Side by side with the first').count() == 0)
    go(page, 'today'); page.wait_for_timeout(300)
    check('progress photos: turning the page closes the photo', page.locator('.photo-view').count() == 0)
    check('progress photos: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- meet day ----------
    ctx, page, errors = open_app(browser)
    page.evaluate("""() => localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb', sex: 'men' }, pages: [],
      weighins: [{ date: '2026-11-01', w: 181 }],
      maxes: [{ id: 'm1', liftId: 'squat', w: 400, unit: 'lb', date: '2026-11-01' }, { id: 'm2', liftId: 'bench-press', w: 300, unit: 'lb', date: '2026-11-01' }, { id: 'm3', liftId: 'deadlift', w: 500, unit: 'lb', date: '2026-11-01' }] }))""")
    page.reload(); page.wait_for_selector('.page'); go(page, 'stats')
    page.click('a[href="#meet"]'); settle(page, 'meet'); page.wait_for_selector('.meet-lift')
    tries = lambda: page.evaluate("Object.fromEntries([...document.querySelectorAll('.meet-lift')].map(s => [s.dataset.lift, [...s.querySelectorAll('.meet-n')].map(n => n.textContent.trim())]))")
    t = tries()
    check('meet day: three attempts each from your maxes, rounded down to 5 lb', t == {'squat': ['360 lb', '380 lb', '400 lb'], 'bench-press': ['270 lb', '285 lb', '300 lb'], 'deadlift': ['450 lb', '480 lb', '505 lb']}, str(t))
    tot = page.inner_text('.meet-totals')
    check('meet day: the openers total and the total if every third goes, with its scores', '1080' in tot and '1205' in tot and 'Wilks' in tot, tot)
    page.click('.chip[data-plan="bold"]'); page.wait_for_timeout(100)
    check('meet day: a bolder plan raises every attempt', tries()['squat'] == ['365 lb', '390 lb', '410 lb'], str(tries()['squat']))
    page.fill('[aria-label="Bench Press max"]', '')
    page.wait_for_timeout(100)
    check('meet day: a lift with no max asks for one, and the total waits', 'Put in a max' in page.inner_text('.meet-lift[data-lift="bench-press"]') and 'Put in all three maxes' in page.inner_text('.meet-totals'))
    page.click('text=Use my numbers'); page.wait_for_timeout(100)
    check('meet day: "Use my numbers" puts your maxes back', page.input_value('[aria-label="Bench Press max"]') == '300')
    page.click('.meet-lift[data-lift="squat"] summary'); page.wait_for_timeout(100)
    warm = page.evaluate("[...document.querySelectorAll('.meet-lift[data-lift=squat] .warm-n')].map(n => n.textContent)")
    check('meet day: warm-ups up to the opener', warm[0] == '45 × 10' and len(warm) == 5, str(warm))
    # the countdown (the checks' today is Nov 13, 2026)
    count_text = lambda: page.inner_text('.meet-count')
    check('meet countdown: asks for a date when none is set', 'Set the date' in count_text() and page.locator('.meet-when .lift-remove').is_hidden())
    page.fill('.meet-date', '2026-12-05'); page.wait_for_timeout(100)
    check('meet countdown: days and weeks to go', '22 days to go' in count_text() and 'Sat · Dec 5' in count_text() and '3 weeks out' in count_text(), count_text())
    page.fill('.meet-name', 'Holiday Classic'); page.wait_for_timeout(450)
    check('meet countdown: the name shows and both are saved', 'Holiday Classic' in count_text() and saved(page)['meet'] == {'date': '2026-12-05', 'name': 'Holiday Classic'}, str(saved(page).get('meet')))
    page.screenshot(path=f'{OUT}/meet-countdown.png')
    o = overflow(page); check('meet countdown: fits the width', not o['hscroll'] and not o['doc'], json.dumps(o))
    page.reload(); page.wait_for_selector('.meet-count')
    check('meet countdown: still there after closing the app', '22 days to go' in count_text() and page.input_value('.meet-name') == 'Holiday Classic')
    go(page, 'stats')
    check('meet countdown: shown on the Meet day button in Stats', page.inner_text('a[href="#meet"]').lower() == 'meet day · 22 days', page.inner_text('a[href="#meet"]'))
    go(page, 'meet')
    page.fill('.meet-date', '2026-11-14'); page.wait_for_timeout(100)
    check('meet countdown: one day is a day, not days', '1 day to go' in count_text(), count_text())
    page.fill('.meet-date', '2026-11-13'); page.wait_for_timeout(100)
    check('meet countdown: the day itself says Today', 'Today' in count_text() and 'days' not in count_text(), count_text())
    page.fill('.meet-date', '2026-11-01'); page.wait_for_timeout(100)
    check('meet countdown: a past meet stops counting', 'in the books' in count_text(), count_text())
    page.click('.meet-when .lift-remove')
    check('meet countdown: clearing asks first', saved(page)['meet'] is not None)
    page.click('.meet-when .lift-remove'); page.wait_for_timeout(100)
    check('meet countdown: clearing takes two taps', saved(page)['meet'] is None and 'Set the date' in count_text() and page.input_value('.meet-date') == '')
    go(page, 'more')
    check('more: no version line at the bottom', page.locator('.version').count() == 1 and 'Step 6' not in page.inner_text('.page'))
    check('meet day: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()

    # ---------- the garage behind the notebook ----------
    ctx, page, errors = open_app(browser)
    room = "getComputedStyle(document.getElementById('room-wall')).backgroundImage"
    edges = "(() => { const r = document.getElementById('app').getBoundingClientRect(); return [r.top, r.left, innerWidth - r.right, innerHeight - r.bottom].map(Math.round); })()"
    page.evaluate("Promise.all(document.getAnimations().map(a => a.finished.catch(() => 0)))")
    closed = page.evaluate(edges)
    check('the room: it shows all round the closed notebook', closed[0] >= 55 and min(closed[1:]) >= 10, str(closed))
    tab(page, 'today'); page.wait_for_timeout(500)
    opened = page.evaluate(edges)
    check('the room: it still shows round the open notebook, which keeps its width', opened[0] >= 16 and 4 <= min(opened[1:]) and opened[1] <= 10, str(opened))
    pad = page.evaluate("""() => { const q = s => document.querySelector(s).getBoundingClientRect(), p = q('.pad'), t = q('.tabs'), r = q('.rings'), s = q('.stack');
      const under = parseFloat(getComputedStyle(document.querySelector('.pad'), '::before').bottom);
      return { gap: t.top - p.bottom, under: -under, over: s.top - r.top, into: r.bottom - s.top, cut: getComputedStyle(document.querySelector('.stack')).clipPath.length }; }""")
    check('the notebook: its thickness ends before the tabs start, so nothing is cast on them', 0 < pad['under'] < pad['gap'] + 1, str(pad))
    check('the notebook: the wire goes through both the page and the turned-up cover, and the corners are cut', pad['over'] > 25 and pad['into'] > 20 and pad['cut'] > 40, str(pad))
    check('the notebook: every piece of it loads, in both looks', page.evaluate("""async () => { const names = ['front', 'under', 'strip', 'rings', 'rings-open', 'name', 'mark'], ok = [];
      for (const look of ['paper', 'garage']) { const was = document.documentElement.dataset.look; document.documentElement.dataset.look = look;
        for (const n of names) { const i = new Image(); i.src = getComputedStyle(document.documentElement).getPropertyValue(`--pad-${n}`).trim().replace(/^url\\(["']?|["']?\\)$/g, '').replace(/^\\.\\.\\//, ''); await i.decode().then(() => ok.push(n), () => 0); }
        document.documentElement.dataset.look = was; }
      return ok.length; }""") == 14)
    up = page.evaluate(room)
    page.evaluate("document.documentElement.dataset.look = 'garage'")
    down = page.evaluate(room)
    check('the room: lights up for the paper look, lights down for the dim garage', 'room-rack-planks-up' in up and 'room-rack-planks-down' in down, up + ' / ' + down)
    sizes = page.evaluate("""async pics => Promise.all(pics.map(async p => { const i = new Image(); i.src = p; await i.decode(); return i.naturalWidth; }))""", [next(x for x in u.split('"') if '/room-' in x) for u in (up, down)])
    check('the room: both pictures load, sharp enough for a phone', min(sizes) >= 1000, str(sizes))
    check('the room: no errors', errors == [], str(errors))
    ctx.close()

    # ---------- the notebook comes down to the garage ----------
    gl = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--ignore-gpu-blocklist'] + GL_ARGS)
    PAD = "Math.round(document.querySelector('.ledge:not(.is-behind) .peek, .slot:not(.is-behind) .pad').getBoundingClientRect().top)"
    PEEK = "Math.round(document.querySelector('.tabs').getBoundingClientRect().top - document.querySelector('.ledge:not(.is-behind) .peek, .slot:not(.is-behind) .pad').getBoundingClientRect().top)"
    ctx, page, errors = open_app(gl, has_touch=True)
    wire_touch = ctx.new_cdp_session(page)
    def landed():   # the slide is over, however busy this computer is
        page.wait_for_timeout(120); page.wait_for_function("document.querySelector('.app').getAnimations({ subtree: true }).filter(a => /pad|peek/.test(a.effect.target.className)).length === 0", timeout=25000); page.wait_for_timeout(60)
    def finger(x1, y1, x2, y2, steps=12, rest=0):
        send = lambda kind, pts: wire_touch.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': pts})
        send('touchStart', [{'x': x1, 'y': y1}])
        for i in range(1, steps + 1): send('touchMove', [{'x': x1 + (x2 - x1) * i / steps, 'y': y1 + (y2 - y1) * i / steps}]); page.wait_for_timeout(16)
        page.wait_for_timeout(rest); send('touchEnd', []); landed()
    page.evaluate(MONTHS); page.reload(); page.wait_for_selector('.page')
    check('garage: he stands there behind the closed notebook from the first moment', page.evaluate("(() => { const h = document.getElementById('him'); return (!h.hidden && h.getBoundingClientRect().height > 300) || !!document.querySelector('.garage-view canvas'); })()"))
    tab(page, 'map'); landed()
    peek = page.evaluate(PEEK)
    check('garage: from the cover the notebook goes down closed, and its top edge peeks over the tabs', 25 < peek < 90 and page.evaluate("document.getElementById('app').dataset.page") == 'cover', str(peek))
    tab(page, 'stats'); landed()
    check('garage: another tab brings it up already open to that page, with no page turning', page.locator('.app.is-down').count() == 0 and page.evaluate("document.getElementById('app').dataset.page") == 'stats' and page.evaluate("getComputedStyle(document.querySelector('.pad')).transform") in ('none', 'matrix(1, 0, 0, 1, 0, 0)'))
    page.wait_for_timeout(300); rest_ = page.evaluate("[document.querySelector('.pad').style.transform, getComputedStyle(document.querySelector('.stack > .page')).transform, getComputedStyle(document.querySelector('.slot')).zIndex]")
    check('garage: home again, the notebook and its pages keep a transform and their place in the stack, or an iPhone paints them all again', rest_[0].startswith('translate3d(0') and rest_[1] != 'none' and rest_[2] == '1', str(rest_))
    up_at = page.evaluate(PAD)
    tab(page, 'map'); landed()
    under = page.evaluate("(() => { const u = document.getElementById('stack').querySelector('.is-under'); return u && [u.dataset.page, u.inert]; })()")
    check('garage: the page it is open to waits, out of reach', under == ['stats', True], str(under))
    y = page.evaluate(PAD) + 12
    page.mouse.click(195, y); settle(page, 'stats'); landed()
    check('garage: tapping the edge that peeks brings the same page back', page.evaluate(PAD) == up_at, str([page.evaluate(PAD), up_at]))
    finger(300, up_at + 20, 300, up_at + 60, rest=150)
    check('garage: a short pull on the rings lets go and it settles back', page.evaluate(PAD) == up_at and location_is(page, 'stats'), str(page.evaluate(PAD)))
    finger(300, up_at + 20, 300, up_at + 420, rest=150)
    check('garage: pulled far enough, it goes down to the garage', location_is(page, 'map') and page.locator('.app.is-down').count() == 1)
    y = page.evaluate(PAD) + 12
    finger(300, y, 300, y - 130, steps=5)
    check('garage: a flick up brings it back to the page it was on', location_is(page, 'stats') and page.evaluate(PAD) == up_at, str(page.evaluate(PAD)))
    finger(200, up_at + 20, 200, up_at + 140, steps=5)
    check('garage: a flick down sends it to the garage', location_is(page, 'map') and page.locator('.app.is-down').count() == 1)
    page.evaluate("location.hash = 'today'"); page.wait_for_timeout(60); page.evaluate("location.hash = 'map'"); page.wait_for_timeout(60); page.evaluate("location.hash = 'more'"); settle(page, 'more'); landed()
    check('garage: changing your mind half way ends where you last tapped, nothing left over', page.evaluate(PAD) == up_at and page.evaluate("document.getElementById('stack').querySelectorAll('.is-under').length") == 0)
    tab(page, 'map')
    page.wait_for_selector('.map-stage.is-3d', timeout=60000); page.wait_for_timeout(1200)
    if '_local' not in page.url:
        draws = page.evaluate("""async () => { const gl = document.querySelector('.garage-view canvas').getContext('webgl2'); let n = 0; const P = WebGL2RenderingContext.prototype, was = P.drawElements; P.drawElements = function (...a) { n++; return was.apply(this, a); };
          document.querySelector('.tab[data-tab=today]').click(); await new Promise(r => setTimeout(r, 900)); n = 0; await new Promise(r => setTimeout(r, 700)); P.drawElements = was; return n; }""")
        check('garage: while the notebook is up, he is not drawn over and over', draws == 0, str(draws))
    else: tab(page, 'today')
    page.reload(); page.wait_for_selector('.page')
    tab(page, 'today'); page.click('.repeat'); page.wait_for_selector('.title-input')
    page.click('.rest-btn'); page.wait_for_timeout(250)
    tab(page, 'map'); landed()
    over = page.evaluate("Math.round(document.getElementById('rest').getBoundingClientRect().top - document.querySelector('.ledge:not(.is-behind) .peek, .slot:not(.is-behind) .pad').getBoundingClientRect().top)")
    check('garage: with the rest timer running, the notebook still peeks over it', 25 < over < 90, str(over))
    page.evaluate("location.hash = 'map'"); page.reload(); page.wait_for_selector('.page'); landed()
    check('garage: opened straight to the Map, it is already down with the cover closed', page.locator('.app.is-down').count() == 1 and page.evaluate("document.getElementById('app').dataset.page") == 'cover')
    check('garage: no errors', not errors, '; '.join(errors[:4]))
    ctx.close()
    gl.close()

    # ---------- the garage on every size of screen ----------
    gl = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--ignore-gpu-blocklist'] + GL_ARGS)
    for w, h in [(360, 640), (375, 667), (430, 932), (1280, 800)]:
        ctx, page, errors = open_app(gl, w, h)
        tab(page, 'map'); page.wait_for_selector('.map-stage.is-3d', timeout=60000)
        page.wait_for_function("() => { const p = document.querySelector('.ledge:not(.is-behind) .peek, .slot:not(.is-behind) .pad'); return p && p.getBoundingClientRect().top > innerHeight * 0.6; }", timeout=20000)      # the notebook is all the way down, however busy the computer is
        page.wait_for_timeout(700)
        for look in ['paper', 'garage']:
            page.evaluate("l => { document.documentElement.dataset.look = l; }", look); page.wait_for_timeout(80)
            spot = page.evaluate("""() => { const q = s => document.querySelector(s).getBoundingClientRect(), r = q('#room'), b = ['.map-pose-btn', '.map-list-btn'].map(q), p = q('.ledge:not(.is-behind) .peek, .slot:not(.is-behind) .pad'), m = q('.map-modes');
              return { room: Math.min(-r.left, -r.top, r.right - innerWidth, r.bottom - innerHeight), side: Math.min(...b.map(x => Math.min(x.left, innerWidth - x.right))), gap: Math.min(...b.map(x => x.top)) - m.bottom, tall: Math.min(...b.map(x => x.height)), row: Math.max(...b.map(x => x.top)) - Math.min(...b.map(x => x.top)), top: m.top }; }""")
            check(f'garage {w}x{h}, {look}: the room fills the screen and the buttons sit in a row under the switch', spot['room'] >= -1 and spot['side'] >= 4 and spot['gap'] >= 0 and spot['tall'] >= 40 and spot['row'] < 2 and spot['top'] >= 4, str(spot))
        if '_local' not in page.url:
            him = page.evaluate("(async () => { const m = await import('./app/figure/map3d.js'); const rs = [...(await m.seen()).values()]; return [Math.min(...rs.map(r => r.left)), Math.max(...rs.map(r => r.right)), Math.min(...rs.map(r => r.top)), Math.max(...rs.map(r => r.bottom))].map(Math.round).concat(Math.round(document.querySelector('.map-list-btn').getBoundingClientRect().bottom), Math.round(document.querySelector('.ledge:not(.is-behind) .peek, .slot:not(.is-behind) .pad').getBoundingClientRect().top), innerHeight); })()")
            check(f'garage {w}x{h}: all of him shows, between the buttons and the notebook', him[0] >= 0 and him[1] <= w and him[2] >= him[4] - 2 and him[3] <= him[5] + 2, str(him))
            check(f'garage {w}x{h}: he stands in the middle of the screen', abs((him[2] + him[3]) / 2 - h / 2) < h * .07, str(him))
        check(f'garage {w}x{h}: no errors', not errors, '; '.join(errors[:4]))
        ctx.close()
    if '_local' not in BASE:
        # he never arrives: the Map goes back on paper, by itself
        ctx, page, errors = open_app(gl)
        page.route('**/model/figure*', lambda r: r.fulfill(status=404, body='')); page.reload(); page.wait_for_selector('.page')
        tab(page, 'map')
        try: page.wait_for_selector('#stack .page-map .map-stage.is-ready', timeout=20000); page.wait_for_timeout(900); flat = page.locator('.app.is-down').count() == 0 and page.evaluate("document.getElementById('him').hidden")
        except Exception: flat = False
        check('garage: if he cannot be loaded, the Map is a page on paper and everything on it still works', flat)
        if flat:
            page.locator('.mm-front .mm-muscle[data-part="chest-middle"]').first.click(); page.wait_for_timeout(500)
            check('garage: and a tap there still pulls a card', page.locator('.map-dock.is-open').count() == 1)
        ctx.close()
    gl.close()

    # ---------- things earned for the garage ----------
    gl = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--ignore-gpu-blocklist'] + GL_ARGS)
    ctx, page, errors = open_app(gl)
    FILL = """([n, boxed]) => {
      const pages = Array.from({ length: n }, (_, i) => ({ id: 'g' + i, date: new Date(Date.UTC(2026, 5, 1 + i)).toISOString().slice(0, 10), title: 'Day', startedAt: 0, filedAt: 1, unit: 'lb',
        lifts: [{ liftId: 'squat', sets: [{ w: '200', r: '5', rpe: '', done: true }] }], cardio: i < boxed ? [{ kindId: 'heavy-bag', values: {}, done: true }, { kindId: 'speed-bag', values: {}, done: true }] : [] }));
      localStorage.setItem('composition.app.v1', JSON.stringify({ version: 1, settings: { sound: true, units: 'lb' }, draft: null, customLifts: [], pages }));
    }"""
    def room_with(n, boxed):
        page.evaluate(FILL, [n, boxed]); page.reload(); page.wait_for_selector('.page'); tab(page, 'map')
        page.wait_for_selector('.map-stage.is-3d', timeout=60000); page.wait_for_timeout(700)
        return page.evaluate("Object.fromEntries([...document.querySelectorAll('.room-thing')].map(e => [e.dataset.thing, e.dataset.gym]))")
    def read_tag(id):
        page.evaluate("document.querySelector('.room-tag')?.remove()")
        at = page.evaluate("""id => { const b = document.querySelector(`.room-thing[data-thing="${id}"]`).getBoundingClientRect();      // a spot on it that he does not stand in front of
          return [b.left + b.width / 2, b.top + b.height / 2, b.left, b.right, b.top, b.bottom]; }""", id)
        page.mouse.click(at[0], at[1]); page.wait_for_timeout(500)
        tag_ = page.locator('.room-tag'); return (tag_.inner_text() if tag_.count() else ''), at
    loaded = "[...document.querySelectorAll('.room-thing')].filter(i => !i.complete || !i.naturalWidth).map(i => i.dataset.gym)"
    got = room_with(49, 24); mine = lambda g: {k: g.get(k) for k in ('gloves', 'photo', 'bar', 'cup')}
    check('garage: every thing has its picture', page.evaluate(loaded) == [], str(page.evaluate(loaded)))
    check('garage: one short of each number earns nothing', mine(got) == {'gloves': 'gloves', 'photo': 'photo', 'bar': 'bar', 'cup': 'cup'}, str(got))
    for _id, _says in (('gloves', 'An empty peg'), ('photo', 'An empty frame')):
        said, at = read_tag(_id)
        check(f'garage: the empty place for the {_id} is on a phone\'s screen', at[2] >= 0 and at[3] <= 390 and at[4] > 0, str(at))
        check(f'garage: tapping it says so, and what comes next', _says in said and ('25 days' in said or '50 pages' in said), said)
    page.wait_for_timeout(4200); check('garage: the tag goes away by itself', page.locator('.room-tag').count() == 0)
    # tipping the camera: everything keeps its height and its feet stay on the floor
    SIZES = "Object.fromEntries([...document.querySelectorAll('.room-thing')].map(e => { const b = e.getBoundingClientRect(); return [e.dataset.thing, [b.width / b.height, b.height, b.bottom]]; }))"
    level = page.evaluate(SIZES)
    for _way, _to in (('down', 260), ('up', -420)):
        page.mouse.move(195, 420); page.mouse.down(); page.mouse.move(195, 420 + _to, steps=8); page.mouse.up(); page.wait_for_timeout(700)
        tipped = page.evaluate(SIZES)
        off = {k: [round(tipped[k][0] / v[0], 2), round(tipped[k][1] / v[1], 2)] for k, v in level.items() if abs(tipped[k][0] / v[0] - 1) > .12 or abs(tipped[k][1] / v[1] - 1) > .12}
        check(f'garage: dragging {_way} never stretches or squashes a thing', not off and abs(tipped['bench'][2] - level['bench'][2]) > 3, f"{off} {tipped['bench']} {level['bench']}")
    got = room_with(50, 25)
    check('garage: and the earned things theirs', page.evaluate(loaded) == [], str(page.evaluate(loaded)))
    check('garage: the 25th boxing session and the 50th page earn them', got['gloves'] == 'gloves-red' and got['photo'] == 'photo-hung', str(got))
    check('garage: on that day', saved(page)['gym']['earned'].get('gloves-red') == '2026-06-25' and saved(page)['gym']['earned'].get('photo-hung') == '2026-07-20', str(saved(page)['gym']))
    for _id, _says in (('gloves', 'Red gloves'), ('photo', 'Your photograph')):
        said, at = read_tag(_id); check(f'garage: the tag on the {_id} names it and says what gold takes', _says in said and 'gold' in said.lower(), said)
    page.screenshot(path=f'{OUT}/garage-earned.png')
    # moving to every place, and picking the walls
    page.click('.map-move-btn'); page.wait_for_selector('.map-moves')
    check('move: five places and five walls, big enough to tap, each with its picture', page.locator('.map-moves .map-pose').count() == 10 and page.locator('.map-moves .map-pose').evaluate_all("els => els.every(e => e.offsetWidth >= 44 && e.offsetHeight >= 44)"))
    page.wait_for_function("[...document.querySelectorAll('.map-moves img')].every(i => i.complete && i.naturalWidth)", timeout=8000)
    for _spot, _wall, _has in (('platform', 'hall', 'floorbar'), ('cables', 'brick', 'pulldown'), ('legs', 'tin', 'legcurl'), ('iron', 'concrete', 'pecdec'), ('rack', 'planks', 'bar')):
        page.click(f'.map-moves [data-spot={_spot}]'); page.wait_for_function(f"document.getElementById('garage').dataset.spot === '{_spot}'", timeout=8000); page.wait_for_timeout(600)
        check(f'move: {_spot} has its own walls and its own things', page.evaluate("document.getElementById('garage').dataset.wall") == _wall and page.locator(f'.room-thing[data-thing={_has}]').count() == 1 and page.evaluate(loaded) == [], str(page.evaluate(loaded)))
        check(f'move: the lights are up again in {_spot}', page.evaluate("+getComputedStyle(document.getElementById('room-dip')).opacity") == 0)
        check(f'move: {_spot} has the picture of its own area, and its dot lights on the floor plan', f'room-{_spot}-{_wall}-' in page.evaluate("getComputedStyle(document.getElementById('room-wall')).backgroundImage") and page.evaluate("document.querySelector('.map-plan .is-here')?.dataset.area") == _spot)
        check(f'move: the walk ends with everything back in place in {_spot}', page.evaluate("[...document.querySelectorAll('#room-wall,#room-floor,#room-things')].every(e => !e.getAnimations().length && (getComputedStyle(e).translate === 'none' || getComputedStyle(e).translate === '0px'))"), page.evaluate("[...document.querySelectorAll('#room-wall,#room-floor,#room-things')].map(e => getComputedStyle(e).translate)"))
        page.screenshot(path=f'{OUT}/garage-{_spot}.png')
    page.click('.map-plan [data-area=platform] .plan-hit'); page.wait_for_function("document.getElementById('garage').dataset.spot === 'platform'", timeout=8000); page.wait_for_timeout(700)
    check('move: a tap on the floor plan walks him to that area', page.evaluate("document.querySelector('.map-plan .is-here')?.dataset.area") == 'platform' and saved(page)['gym']['spot'] == 'platform')
    page.click('.map-moves [data-spot=rack]'); page.wait_for_function("document.getElementById('garage').dataset.spot === 'rack'", timeout=8000); page.wait_for_timeout(700)
    page.click('.map-moves [data-wall=brick]'); page.wait_for_function("document.getElementById('garage').dataset.wall === 'brick'", timeout=8000)
    check('move: any wall goes with any place, and it is kept', saved(page)['gym']['walls'] == {'rack': 'brick'} and 'brick' in page.evaluate("getComputedStyle(document.getElementById('room-wall')).backgroundImage")[-200:] if '_local' not in BASE else True)
    page.click('.map-move-btn'); page.wait_for_function("!document.querySelector('.map-poses')", timeout=5000)
    check('move: the strip puts away', page.get_attribute('.map-move-btn', 'aria-expanded') == 'false')
    page.mouse.click(170, 270); page.wait_for_timeout(900)
    check('garage: his muscles still answer, and the tag makes way', page.locator('.map-dock.is-open').count() == 1 and page.locator('.room-tag').count() == 0)
    check('garage: no errors', not errors, str(errors[:3]))
    ctx.close(); gl.close()

    # ---------- the live 3D figure on the Map tab ----------
    gl = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--ignore-gpu-blocklist'] + GL_ARGS)
    ctx, page, errors = open_app(gl)
    loads = []
    page.on('request', lambda r: loads.append(r.url) if 'model/figure' in r.url else None)
    page.evaluate(MONTHS); loads.clear(); page.reload(); page.wait_for_selector('.page')   # he is loaded while the app opens
    tab(page, 'map')
    try:
        page.wait_for_selector('.map-stage.is-3d', timeout=60000); ok3d = True
    except Exception:
        ok3d = False
    check('3D: the figure loads on the Map tab', ok3d)
    if ok3d:
        page.wait_for_timeout(500)
        check('3D: the flat drawing steps aside, the hint says how to spin', page.locator('.map-fig').evaluate("e => getComputedStyle(e).visibility") == 'hidden' and 'spin' in page.inner_text('.map-hint'))
        check('3D: no part of the flat drawing still shows (one body, not two)', page.evaluate("[...document.querySelectorAll('.map-fig *')].every(e => getComputedStyle(e).visibility === 'hidden')"))
        covers = "(() => { const r = document.getElementById('room').getBoundingClientRect(); return [-r.left, -r.top, r.right - innerWidth, r.bottom - innerHeight].map(Math.round); })()"
        check('3D: the garage fills the screen behind him', page.locator('.garage-view .map-3d').count() + page.locator('.garage-view canvas').count() > 0 and min(page.evaluate(covers)) >= 0, str(page.evaluate(covers)))
        check('3D: the still picture of him has stepped out, so there is one of him', page.evaluate("document.getElementById('him').hidden"))
        pic = page.evaluate("async () => { const u = getComputedStyle(document.getElementById('room-wall')).backgroundImage.split(String.fromCharCode(34)).find(x => x.includes('/room-')); const i = new Image(); i.src = u; await i.decode(); return [i.naturalWidth, u]; }")
        check('3D: the garage picture loads, sharp enough for a phone', pic[0] >= 1400, str(pic)[:80])
        if '_local' not in page.url:
            show = page.evaluate("async () => (await import(new URL('app/figure/map3d.js', document.baseURI))).reach()")
            small = [p for p, n in show.items() if n < 25]
            check('3D: all 46 muscles show from some side, big enough to tap', len(show) == 46 and not small, str(small))
        st = page.locator('.map-stage').bounding_box()
        page.mouse.click(170, 270); page.wait_for_timeout(900)
        check('3D: tapping the chest pulls its card', page.locator('.map-dock.is-open').count() == 1 and 'chest' in page.inner_text('.map-dock').lower())
        check('3D: stepping back for the card, the garage still fills the screen', min(page.evaluate(covers)) >= 0, str(page.evaluate(covers)))
        check('3D: the card has Flex it', page.locator('.map-flex').count() == 1)
        try: page.wait_for_function("document.querySelector('.tabs').getBoundingClientRect().top - document.querySelector('.tc').getBoundingClientRect().bottom >= -2", timeout=5000)      # until it has landed
        except Exception: pass
        whole = page.evaluate("(() => { const c = document.querySelector('.tc').getBoundingClientRect(), t = document.querySelector('.tabs').getBoundingClientRect(), p = document.querySelector('.ledge:not(.is-behind) .peek, .slot:not(.is-behind) .pad').getBoundingClientRect(); return [c.left, innerWidth - c.right, t.top - c.bottom, p.top - t.top].map(Math.round); })()")
        check('3D: the whole card shows over the tabs, and the notebook is out of its way', min(whole) >= -2, str(whole))
        page.click('.map-flex'); page.wait_for_timeout(300)
        check('3D: Flex it starts a move', page.evaluate("document.querySelector('.map-pose-btn') !== null"))
        if '_local' not in page.url:    # the preview is one packed file, so its parts can't be asked one by one
            feet = page.evaluate("""async () => {
              const get = f => import(new URL('app/figure/' + f, document.baseURI).href);
              const [{ makeSkeleton }, { makePoser }, { POSES, GROUPS, FLEX_MOVES }, { soles }, THREE] = await Promise.all(['skeleton.js', 'poser.js', 'poses.js', 'plant.js', 'three.module.js'].map(get));
              const info = await (await fetch('model/figure.json')).json();
              const rig = makeSkeleton(info.bones);
              const poser = makePoser({ rig, flex: new Float32Array(48), posed() { rig.update(); } }, { groups: GROUPS, parts: info.parts });
              const off = [];
              const look = (name, spec) => {
                poser.snap(spec);
                for (const s of ['l', 'r']) {
                  if (spec.leg?.[s]?.air) continue;
                  let low = Infinity;
                  for (const c of soles(rig, s)) {
                    const o = c.bone * 8, m = rig.mats, r = new THREE.Vector3(m[o], m[o + 1], m[o + 2]), d = new THREE.Vector3(m[o + 4], m[o + 5], m[o + 6]);
                    const p = c.p.clone(), t = r.clone().cross(p).addScaledVector(p, m[o + 3]);
                    p.addScaledVector(r.clone().cross(t), 2).addScaledVector(d, 2 * m[o + 3]).addScaledVector(r, -2 * m[o + 7]).addScaledVector(r.clone().cross(d), 2);
                    low = Math.min(low, p.y);
                  }
                  const mm = Math.round((low - rig.floorY) * 1000);
                  if (Math.abs(mm) > 2) off.push(name + ' ' + s + ' ' + mm + ' mm');
                }
              };
              for (const p of POSES) look(p.name, p);
              for (const [name, p] of Object.entries(FLEX_MOVES)) look('Flex it: ' + name, p);
              return off;
            }""")
            check('3D: both feet are on the floor in every pose and every Flex it move', feet == [], str(feet))
            # every pose change, played through on a clock of its own: a foot on the floor must not slide
            slide = page.evaluate("""async () => {
              const get = f => import(new URL('app/figure/' + f, document.baseURI).href);
              const [{ makeSkeleton }, { makePoser }, { POSES, GROUPS }] = await Promise.all(['skeleton.js', 'poser.js', 'poses.js'].map(get));
              const info = await (await fetch('model/figure.json')).json();
              const rig = makeSkeleton(info.bones), ankles = ['l', 'r'].map(s => rig.index('foot.' + s)), toes = ['l', 'r'].map(s => rig.index('toes.' + s));
              const real = [performance.now, window.requestAnimationFrame, window.cancelAnimationFrame];
              let now = 0, due = [], last = null, slid = 0;
              const spots = () => toes.map(i => rig.posHead[i].clone());
              const fig = { rig, flex: new Float32Array(48), posed() {
                rig.update();
                const at = spots(), low = Math.min(...at.map(p => p.y));
                at.forEach((p, j) => { if (p.y < low + 0.001 && last[j].y < low + 0.002) slid += Math.hypot(p.x - last[j].x, p.z - last[j].z); });
                last = at;
              } };
              const poser = makePoser(fig, { groups: GROUPS, parts: info.parts });
              const off = [], list = POSES.filter(p => !Object.values(p.leg || {}).some(l => l.kneel || l.air));
              try {
                performance.now = () => now;
                window.requestAnimationFrame = f => due.push(f);
                window.cancelAnimationFrame = () => { due = []; };
                last = spots(); poser.snap(poser.stand);
                for (const p of [...list, poser.stand]) {
                  slid = 0; last = spots(); poser.go(p, { dur: 950 });
                  for (let i = 0; i < 200 && due.length; i++) { now += 16.7; const f = due; due = []; f.forEach(x => x(now)); }
                  if (slid > 0.02) off.push((p.name || 'standing') + ' ' + Math.round(slid * 1000) + ' mm');
                }
              } finally { [performance.now, window.requestAnimationFrame, window.cancelAnimationFrame] = real; }
              return off;
            }""")
            check('3D: he steps from pose to pose; a foot on the floor never slides', slide == [], str(slide))
        page.click('.tc-close'); page.wait_for_timeout(700)
        check('3D: with the card put away, the notebook peeks again', page.evaluate("document.querySelector('.tabs').getBoundingClientRect().top - document.querySelector('.ledge:not(.is-behind) .peek, .slot:not(.is-behind) .pad').getBoundingClientRect().top") > 25)
        page.click('.map-pose-btn'); page.wait_for_timeout(500)
        rows = page.locator('.map-pose:not(.map-lift)').all_inner_texts()
        check('3D: the pose list has Stand relaxed and all 15 poses', len(rows) == 16 and rows[0] == 'Stand relaxed' and 'Kneeling classic' in rows, str(rows))
        page.click('.map-pose:has-text("Back double biceps")'); page.wait_for_timeout(1600)
        check('3D: picking a pose turns the figure to the judges, and the strip stays for the next one', page.locator('.map-poses').count() == 1 and page.text_content('.map-heading') == 'Back', page.text_content('.map-heading'))
        check('3D: the strip marks the pose being held', page.locator('.map-pose[aria-pressed="true"]').all_inner_texts() == ['Back double biceps'])
        box = lambda sel: page.locator(sel).bounding_box()
        if '_local' not in page.url:   # the preview is one packed file, so the figure can't be asked where he is there
            him = page.evaluate("(async () => { const m = await import('./app/figure/map3d.js'); const rs = [...(await m.seen()).values()], s = document.querySelector('.map-stage').getBoundingClientRect(); return [Math.min(...rs.map(r => r.left)) + s.left, Math.max(...rs.map(r => r.right)) + s.left]; })()")
            check('3D: he stands beside the pictures of the poses, not behind them', him[0] >= box('.map-stage')['x'] and him[1] <= box('.map-poses')['x'] + 2, str([him, box('.map-poses')]))
        check('3D: every picture of a pose is big enough to tap, and off the sheet', page.locator('.map-pose:not(.map-lift)').evaluate_all("els => els.every(e => e.offsetWidth >= 44 && e.offsetHeight >= 44)") and page.evaluate("fetch('art/poses.webp').then(r => r.ok)"))
        page.click('.map-pose-btn'); page.wait_for_function("!document.querySelector('.map-poses')", timeout=5000)
        check('3D: the strip puts away', page.get_attribute('.map-pose-btn', 'aria-expanded') == 'false')
        check('3D: there is no Turn button, a finger turns him', not page.locator('.map-turn').is_visible())
        cx, cy = st['x'] + st['width'] / 2, st['y'] + st['height'] * 0.6
        page.mouse.move(cx + 80, cy); page.mouse.down(); page.mouse.move(cx - 120, cy, steps=12); page.mouse.up(); page.wait_for_timeout(300)
        check('3D: dragging spins it', page.text_content('.map-heading') in ('Front', 'Back'))
        # the ground: his feet stay on one spot, whichever way he is dragged
        room = "[...document.querySelectorAll('#room-wall, #room-floor')].map(e => getComputedStyle(e).transform).join()"
        if '_local' not in page.url:
            # the floor between his feet as it shows on the screen (across, down), and how high his lowest toes are, in mm
            feet = """(async () => { const m = await import('./app/figure/map3d.js'), { fig } = await m.figure(); fig.render(); const rig = fig.rig, c = fig.renderer.domElement;
                const at = ['foot.l', 'toes.l', 'foot.r', 'toes.r'].map(n => rig.index(n)).flatMap(i => [rig.posHead[i], rig.posTail[i]]);
                const p = at[0].clone(); p.set(at.reduce((t, a) => t + a.x / 8, 0), 0, at.reduce((t, a) => t + a.z / 8, 0)); p.project(fig.camera);
                return [(p.x + 1) / 2 * c.clientWidth, (1 - p.y) / 2 * c.clientHeight, 1000 * Math.min(...at.map(a => a.y))]; })()"""
            page.click('.map-pose-btn'); page.click('.map-pose:has-text("Stand relaxed")'); page.wait_for_timeout(1300)      # both feet flat: a pose may have him up on his toes
            page.click('.map-pose-btn'); page.wait_for_function("!document.querySelector('.map-poses')", timeout=5000)
            page.wait_for_timeout(700); f0 = page.evaluate(feet); r0 = page.evaluate(room)
            page.mouse.move(cx - 70, cy); page.mouse.down(); page.mouse.move(cx + 40, cy, steps=10); page.wait_for_timeout(120); f1 = page.evaluate(feet); r1 = page.evaluate(room); page.mouse.up(); page.wait_for_timeout(1300)
            check('3D: dragged sideways he turns on the spot, and the room keeps still', all(abs(x - y) < 3 for x, y in zip(f0, f1)) and r0 == r1, f'{f0} {f1} {r0 == r1}')
            page.mouse.move(cx, cy); page.mouse.down(); page.mouse.move(cx, cy + 90, steps=10); page.wait_for_timeout(120); f2 = page.evaluate(feet); r2 = page.evaluate(room); page.mouse.up(); page.wait_for_timeout(900)
            check('3D: dragged up or down only the camera moves: his feet stay on their spot, and the room tips with him', all(abs(x - y) < 3 for x, y in zip(f1, f2)) and r2 != r1, f'{f1} {f2} {r2 != r1}')
        page.click('.map-mode >> nth=1'); page.wait_for_timeout(300)
        check('3D: This week still works with the 3D figure', page.locator('.map-stage.is-week').count() == 1)
        page.click('.map-list-btn'); settle(page, 'list'); page.wait_for_timeout(700)
        check('3D: the list is on paper: the notebook comes up with every muscle', page.locator('.app.is-down').count() == 0 and page.locator('.map-part').count() == 46)
        check('3D: This week shades the list too, and the Map tab stays marked', page.get_attribute('.tab[data-tab=map]', 'aria-current') == 'page')
        page.click('.map-part[data-part="soleus"]'); settle(page, 'map'); page.wait_for_timeout(900)
        check('3D: a muscle picked in the list brings the notebook down with its card up', page.locator('.map-dock.is-open').count() == 1 and page.locator('.tc[data-part="soleus"]').count() == 1)
        # the card slides in: wait for it to come to rest, however busy the computer is
        page.evaluate("""async () => { let last = '', still = 0; for (let i = 0; i < 300 && still < 8; i++) { await new Promise(r => requestAnimationFrame(r)); const r = document.querySelector('.tc').getBoundingClientRect(), now = [r.left, r.top, r.width].map(v => v.toFixed(1)).join(); still = now === last ? still + 1 : 0; last = now; } }""")
        hides = page.evaluate("""async () => { const c = document.querySelector('.tc'), bad = [];
          for (const x of [-1.1, -.5, 0, .5, 1.1]) for (const y of [-1.1, 0, 1.1]) { c.style.setProperty('--x', x); c.style.setProperty('--y', y); await new Promise(r => requestAnimationFrame(r));
            for (const q of ['.tc-name', '.tc-team', '.tc-badge', '.tc-flip.on-front']) { const r = c.querySelector(q).getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); if (!e || !e.closest(q === '.tc-name' ? '.tc-stripe' : q)) bad.push([q, x, y, e && e.className]); } }
          return bad; }""")
        check('3D: the name, the group, the number and "tap to flip" show however the card leans', hides == [], str(hides[:4]))
        page.click('.tc-close'); tab(page, 'today'); tab(page, 'map'); page.wait_for_timeout(500)
        check('3D: coming back finds it at once, without loading the model again', page.locator('.map-stage.is-3d').count() == 1 and len([u for u in loads if u.endswith(('.bin', 'figure-0.txt'))]) == 1, str(loads))
        # the gym in real 3D (app/figure/gym3d.js) and the lifts done in it (app/figure/lifts.js)
        if '_local' in page.url:      # the one-file preview has no room for the gym: the pictures stay
            page.wait_for_timeout(1500)
            check('3D gym: the preview keeps the room pictures', page.locator('#garage.is-3d').count() == 0)
        else:
            try: page.wait_for_selector('#garage.is-3d', state='attached', timeout=60000); gym_in = True
            except Exception: gym_in = False
            check('3D gym: the real gym loads behind him', gym_in)
            if gym_in:
                check('3D gym: its pictures step aside, so the room shows once', page.evaluate("getComputedStyle(document.getElementById('room-wall')).visibility") == 'hidden')
                page.click('.map-pose-btn'); page.wait_for_timeout(400)
                names = [t.strip() for t in page.locator('.map-lift').all_inner_texts()]
                check('3D gym: the Pose strip has the three lifts', [n.lower() for n in names] == ['squat', 'bench press', 'deadlift'], str(names))
                # He stops only where a lift says to hold (Dec 22: the squat stopped halfway down and halfway
                # up): in every move, something is still moving except in its first and last eighth (this catches
                # both of the old stops)
                stops = page.evaluate("""async () => { const { LIFTS, phases, at } = await import(new URL('app/figure/lifts.js', document.baseURI)); const out = {};
                    for (const [id, L] of Object.entries(LIFTS)) { const bad = [];
                      for (const ph of phases(L.keys)) { if (ph.hold) continue;
                        const span = {}; for (const n of Object.keys(ph.keys[0][1])) { const v = L.keys.map(k => k[1][n]); span[n] = Math.max(...v) - Math.min(...v) || 1; }
                        const edge = (ph.t1 - ph.t0) * 0.12; for (let t = ph.t0 + edge; t <= ph.t1 - edge; t += 0.005) { const a = at(L.keys, t), b = at(L.keys, t + 0.005);
                          const v = Math.max(...Object.keys(a).map(n => Math.abs(b[n] - a[n]) / 0.005 / span[n])); if (v < 0.05) bad.push(+t.toFixed(2)); } }
                      out[id] = bad; } return out; }""")
                for lift, bad in stops.items():
                    check(f'3D gym: {lift}: he only stops where the lift holds, never partway through a move', not bad, str(bad[:5]))
                # the red and orange muscles agree everywhere: the lift he does, its written definition
                # (motion/exercises) and the lift list This week is shaded from (which may name fewer helpers)
                import tomllib
                shown = page.evaluate("""async () => { const { LIFTS } = await import(new URL('app/figure/lifts.js', document.baseURI)); const list = (await import(new URL('content/lifts.js', document.baseURI))).LIFTS;
                    const words = s => s.split(',').map(n => n.trim()); const out = {};
                    for (const [id, name] of [['squat', 'squat'], ['bench', 'bench-press'], ['deadlift', 'deadlift']]) { const l = list.find(x => x.id === name), m = LIFTS[id].muscles;
                      out[id] = { main: m.primary.map(n => n.replace('-', ' ')), helps: m.helps.map(n => n.replace('-', ' ')), listMain: words(l.works), listHelps: words(l.helps) }; }
                    return out; }""")
                for lift, m in shown.items():
                    d = tomllib.loads((pathlib.Path(__file__).resolve().parents[2] / 'motion' / 'exercises' / f'{lift}.toml').read_text(encoding='utf-8'))['muscles']
                    check(f'3D gym: {lift}: the lift, its definition and the lift list name the same main and helping muscles',
                          set(m['main']) == set(d['primary']) == set(m['listMain']) and set(m['helps']) == set(d['helps']) and set(m['listHelps']) <= set(m['helps']), str((m, d)))
                for i, lift in enumerate(['squat', 'bench', 'deadlift']):
                    page.locator('.map-lift').nth(i).scroll_into_view_if_needed(); page.locator('.map-lift').nth(i).click()
                    worst = 0
                    for _ in range(6):      # through the lift: feet on their spots, hands on the bar
                        page.wait_for_timeout(700)
                        miss = page.evaluate("(async () => (await (await import(new URL('app/figure/map3d.js', document.baseURI))).figure()).lifter.miss())()")
                        worst = max([worst] + (miss or [9]))
                    check(f'3D gym: {lift}: feet stay planted and hands stay on the bar (within 2 cm)', worst < 0.02, f'{worst:.3f} m')
                    # nothing in the gym stands between him and the camera, from any side (Dec 22: from behind, the
                    # deadlift was all black, the camera being inside the wall, and a post of the rack crossed his squat)
                    clear = page.evaluate("""async id => { const { fig, lifter: L } = await (await import(new URL('app/figure/map3d.js', document.baseURI))).figure();
                        const { gymNow } = await import(new URL('app/garage.js', document.baseURI)); const g = gymNow(), was = { ...fig.view }, src = document.querySelector('canvas.map-3d');
                        const c = document.createElement('canvas'); c.width = 200; c.height = Math.round(200 * src.height / src.width); const x = c.getContext('2d', { willReadFrequently: true });
                        const shot = () => { fig.render(); x.clearRect(0, 0, c.width, c.height); x.drawImage(src, 0, 0, c.width, c.height); return x.getImageData(0, 0, c.width, c.height).data; };
                        const l = L.LIFTS[id], end = l.keys.at(-1)[0]; let worst = [1, ''], least = 1e9;
                        for (const t of [0.3, 0.35 * end]) for (let y = 0; y < 360; y += 45) { L.sample(id, t); fig.setView({ yaw: y * Math.PI / 180, pitch: 0.07 });
                          const all = shot(), up = g.root.children.map(c => c.visible), bars = g.root.parent.children.filter(c => c.isMesh && c.renderOrder === -2);
                          g.root.children.forEach(c => { c.visible = c.visible && c.name.startsWith('lift/'); }); const used = shot();      // with only the bar and the bench he uses
                          g.root.visible = false; bars.forEach(b => { b.visible = false; }); const him = shot();      // and he alone
                          g.root.visible = true; bars.forEach(b => { b.visible = true; }); g.root.children.forEach((c, i) => { c.visible = up[i]; }); let n = 0, same = 0; const r = c.width * 4, solid = i => him[i + 3] > 250;      // (inside his outline: its edge blends with what is behind him)
                          for (let i = 0; i < him.length; i += 4) if (solid(i) && solid(i - 4) && solid(i + 4) && solid(i - r) && solid(i + r)) { n++; if (Math.abs(used[i] - all[i]) + Math.abs(used[i + 1] - all[i + 1]) + Math.abs(used[i + 2] - all[i + 2]) < 60) same++; }
                          least = Math.min(least, n); if (same / n < worst[0]) worst = [same / n, `${t.toFixed(1)} s, turned ${y}`]; }
                        fig.setView(was); fig.queue(); return { worst, least }; }""", lift)
                    check(f'3D gym: {lift}: nothing in the gym covers him, from any side', clear['least'] > 500 and clear['worst'][0] > 0.95, str(clear))
                    check(f'3D gym: {lift}: its button shows it is on', page.locator('.map-lift[aria-pressed="true"]').count() == 1)
                    # through the whole lift, a tenth of a second at a time, measured on his skin (app/figure/touch.js)
                    a = page.evaluate("""async id => { const { lifter: L } = await (await import(new URL('app/figure/map3d.js', document.baseURI))).figure();
                        let was; const long = L.LIFTS[id].keys.at(-1)[0], w = { miss: 0, off: 0, spin: 0, press: [1, -1], dent: [1, -1], palm: [1, -1], fingers: 0, held: true, body: 1, legs: 1, start: 1, knee: 0, cap: 0, shin: 0, thigh: true };
                        for (let t = 0; t < long; t += 0.1) { L.sample(id, t); const c = L.touch(); w.miss = Math.max(w.miss, ...L.miss());
                          const arms = L.arms(); for (const [i, a] of arms.entries()) { w.off = Math.max(w.off, a.off || 0); if (was) w.spin = Math.max(w.spin, 2 * Math.acos(Math.min(1, Math.abs(a.turn.reduce((s, x, j) => s + x * was[i].turn[j], 0)))) * 180 / Math.PI); } was = arms;
                          if (id === 'squat' || (id === 'bench' && t > 2.65 && t < 2.75)) { w.press = [Math.min(w.press[0], c.pressed), Math.max(w.press[1], c.pressed)]; w.dent = [Math.min(w.dent[0], c.body.gap), Math.max(w.dent[1], c.body.gap)]; }
                          w.palm = [Math.min(w.palm[0], ...c.palms), Math.max(w.palm[1], ...c.palms)]; w.fingers = Math.min(w.fingers, ...c.fingers.map(f => f.gap));
                          w.held = w.held && L.held().every(h => h.every(Boolean)); w.body = Math.min(w.body, c.body.gap); w.legs = Math.min(w.legs, c.legs.gap);
                          for (const f of L.facing()) { for (const n of ['knee', 'cap', 'shin']) w[n] = Math.max(w[n], f[n]); w.thigh = w.thigh && f.thigh; } }
                        L.sample(id, 0.3); w.start = L.touch().legs.gap;
                        if (id === 'squat') { L.sample(id, 2.6); w.depth = L.depth(); }
                        const bend = []; for (let t = 0; t < long; t += 1 / 30) { L.sample(id, t); bend.push(L.knees()); }      // frame by frame, as a video sees it
                        const go = bend.slice(1).map((x, i) => x - bend[i]); w.snap = Math.max(...go.slice(1).map((x, i) => Math.abs(x - go[i])));
                        return w; }""", lift)
                    mm = lambda x: f'{x * 1000:.1f} mm'
                    check(f'3D gym: {lift}: the bar sits in his palms, the skin touching it all the way through', -0.005 <= a['palm'][0] and a['palm'][1] <= 0.003, f"{mm(a['palm'][0])} to {mm(a['palm'][1])}")
                    check(f'3D gym: {lift}: every finger and thumb closes round the bar, none pushed into it', a['held'] and a['fingers'] >= -0.004, f"held {a['held']}, deepest {mm(a['fingers'])}")
                    check(f'3D gym: {lift}: his arms never spin: the biceps always faces the forearm', a['off'] < 25 and a['spin'] < (2 if lift == 'squat' else 20), f"biceps off by {a['off']:.0f} degrees at most, upper arm turns {a['spin']:.1f} in a tenth of a second")
                    check(f'3D gym: {lift}: his knees ease in and out, and never snap', a['snap'] < 4, f"their speed changes by {a['snap']:.1f} degrees a frame at most")
                    if lift != 'deadlift':      # he is soft: the bar sinks into his traps, and lightly into his chest, and his skin fits round it
                        lo, hi = (0.008, 0.016) if lift == 'squat' else (0.001, 0.005)
                        check(f'3D gym: {lift}: the bar presses into him, and his skin gives way to it', lo <= a['press'][0] and a['press'][1] <= hi and a['dent'][0] >= -0.001 and a['dent'][1] <= 0.0015, f"{mm(a['press'][0])} to {mm(a['press'][1])} deep, skin {mm(a['dent'][0])} to {mm(a['dent'][1])} from it")
                    check(f'3D gym: {lift}: the bar never goes into him (5 mm of squash at most)', a['body'] >= -0.005, mm(a['body']))
                    # (Dec 22: past parallel both legs of the squat were on backward, calves in front, and nothing noticed)
                    check(f'3D gym: {lift}: his knees, kneecaps and shins face the way his toes do, all the way through (within 25 degrees)', max(a['knee'], a['cap'], a['shin']) <= 25 and a['thigh'], f"knee {a['knee']:.0f}, kneecap {a['cap']:.0f}, shin {a['shin']:.0f}, thigh the right way round {a['thigh']}")
                    if lift == 'deadlift':
                        check('3D gym: deadlift: the bar touches his shins at the start and never crosses his legs', a['legs'] >= -0.005 and a['start'] <= 0.005, f"start {mm(a['start'])}, deepest {mm(a['legs'])}")
                    if lift == 'squat':
                        d = a['depth']
                        check('3D gym: squat: at the bottom the top of his thigh at the hip is 2.5 to 4.5 cm below the top of his knee', 0.025 <= d['knee'] - d['thigh'] <= 0.045, f"{(d['knee'] - d['thigh']) * 100:.1f} cm")
                    if i == 0:      # and its words can be read on it (the light words on the deep color)
                        ratio = page.evaluate("""() => { const b = document.querySelector('.map-lift[aria-pressed="true"]'), cs = getComputedStyle(b);
                            const lum = c => { const v = c.match(/[\\d.]+/g).slice(0, 3).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
                            const a = lum(cs.color), c = lum(cs.backgroundColor); return (Math.max(a, c) + .05) / (Math.min(a, c) + .05); }""")
                        check('3D gym: the lift he is doing reads clearly on its button', ratio >= 4.5, f'{ratio:.1f} to 1')
                page.click('.map-pose:has-text("Side chest")'); page.wait_for_timeout(400)
                check('3D gym: a pose ends the lift', page.evaluate("(async () => (await (await import(new URL('app/figure/map3d.js', document.baseURI))).figure()).lifter.playing())()") is None)
                # his trunks (Dec 22: they used to open up at the hips, 345 to 3138 square millimeters of holes, worst at the bottom of the lifts)
                fit = page.evaluate("""async () => { const { fig, lifter: L, poser } = await (await import(new URL('app/figure/map3d.js', document.baseURI))).figure();
                    const { POSES, FLEX_MOVES } = await import(new URL('app/figure/poses.js', document.baseURI));
                    const sides = [[0, 0], [45, 0], [90, 0], [135, 0], [180, 0], [270, 0], [0, -60], [180, -60], [270, -60], [90, -30], [0, 45], [180, 45]], out = [];
                    const look = name => { let holes = 0, cloth = 0; for (const [y, p] of sides) { const f = fig.fit(y, p); holes = Math.max(holes, f.holes); cloth = Math.max(cloth, f.cloth); } out.push([name, Math.round(holes), Math.round(cloth)]); };
                    for (const [id, l] of Object.entries(L.LIFTS)) for (let t = 0.3; t < l.keys.at(-1)[0]; t += 0.6) { L.sample(id, t); look(id + ' at ' + t.toFixed(1) + ' s'); }
                    for (const p of POSES) { poser.snap(p); look(p.id); }
                    for (const [id, m] of Object.entries(FLEX_MOVES)) { poser.snap({ ...m, flex: { [id]: 1 } }); look('squeezing ' + id); }
                    poser.snap(POSES.find(p => p.id === 'side-chest')); return out; }""")
                worst = max(fit, key=lambda f: f[1])
                check('3D gym: his trunks have no holes, in any lift, pose or squeeze, from any side', len(fit) > 30 and worst[1] <= 400, f'{len(fit)} looks, worst {worst[0]}: {worst[1]} square mm')
                check('3D gym: his trunks are on him in every one of them', min(f[2] for f in fit) > 8000, str(min(fit, key=lambda f: f[2])))
                page.click('.map-pose-btn'); page.wait_for_timeout(300)
    check('3D: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()
    ctx, page, errors = open_app(gl, reduced_motion='reduce')
    tab(page, 'map')
    try:
        page.wait_for_selector('.map-stage.is-3d', timeout=60000); page.wait_for_timeout(300)
        left = "document.getElementById('room').getBoundingClientRect().left"
        before = page.evaluate(left); s = page.locator('.map-stage').bounding_box()
        check('3D, reduced motion: the notebook is simply down, with no slide', page.evaluate("document.querySelector('.pad').getAnimations().every(a => a.effect.getKeyframes().every(k => !k.transform))") and page.locator('.app.is-down').count() == 1)
        page.mouse.move(s['x'] + 200, s['y'] + 400); page.mouse.down(); page.mouse.move(s['x'] + 130, s['y'] + 400, steps=6); page.mouse.up(); page.wait_for_timeout(200)
        check('3D, reduced motion: the garage stays still while he turns', abs(page.evaluate(left) - before) < 0.5)
        page.click('.map-pose-btn'); page.click('.map-pose:has-text("Side chest")'); page.wait_for_timeout(150)
        check('3D, reduced motion: a pose is struck at once', page.locator('.map-pose[aria-pressed="true"]').inner_text().strip() == 'Side chest' and page.evaluate("getComputedStyle(document.querySelector('.map-poses')).animationName") == 'none')
    except Exception as e:
        check('3D, reduced motion: a pose is struck at once', False, str(e)[:120])
    check('3D, reduced motion: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()
    gl.close()

    # ---------- reduced motion and keyboard ----------
    ctx, page, errors = open_app(browser, reduced_motion='reduce')
    tab(page, 'today'); check('reduced motion: no flip, page still changes', page.locator('.sheet').count() == 0)
    tab(page, 'more'); page.locator('.page button[aria-pressed="false"]').first.click(); page.wait_for_timeout(30)
    check('reduced motion: a switch changes with no sliding highlight', page.locator('.glide-pill').count() == 0)
    tab(page, 'cover'); check('reduced motion: no console errors', not errors)
    ctx.close()

    # ---------- the feel: switches, tabs, buttons, find boxes ----------
    ctx, page, errors = open_app(browser)
    page.evaluate(MONTHS); page.reload(); page.wait_for_selector('.page')
    tab(page, 'more')
    sw = page.locator('.page button[aria-pressed="false"]').first
    sw.click(); page.wait_for_timeout(60)
    check('feel: a switch highlight slides to the new choice', page.locator('.glide-pill').count() == 1)
    page.wait_for_timeout(600)
    check('feel: the slide cleans up after itself', page.locator('.glide-pill').count() == 0 and page.locator('.is-gliding').count() == 0)
    mark = lambda: page.evaluate("getComputedStyle(document.querySelector('.tab-mark')).getPropertyValue('--tab').trim()")
    check('feel: the tab highlighter sits under the open tab', mark() == '4' and page.locator('.tab-mark.is-off').count() == 0, mark())
    tab(page, 'today'); page.wait_for_timeout(500)
    check('feel: and slides when another tab opens', mark() == '1', mark())
    tab(page, 'cover'); page.wait_for_timeout(400)
    check('feel: the highlighter hides on the cover', page.locator('.tab-mark.is-off').count() == 1)
    tab(page, 'more'); part(page, 'backup')
    found = page.locator('button', has_text='Save it as a file')
    if found.count():
        btn = found.element_handle()      # its words change, so hold on to the button itself
        btn.click(); page.wait_for_timeout(400)
        check('feel: a button that saved shows a check, then goes back', '✓' in btn.inner_text())
        page.wait_for_timeout(1700)
        check('feel: and goes back to itself', '✓' not in btn.inner_text())
    else:
        check('feel: backup file button found', False)
    tab(page, 'notebook')
    wid = lambda: page.locator('.filed-find-box').bounding_box()['width']
    check('feel: an empty find box is a small button', wid() < 160, str(wid()))
    page.click('.filed-find-box'); page.wait_for_timeout(600)
    check('feel: tapping it opens it, ready to type', wid() > 180 and page.evaluate("document.activeElement.classList.contains('filed-find')"), str(wid()))
    page.keyboard.type('leg'); page.locator('.divided-part:not([hidden]) .kicker').first.click(); page.wait_for_timeout(600)
    check('feel: with words in it, it stays open', wid() > 180)
    check('feel: no console errors', not errors, '; '.join(errors[:4]))
    ctx.close()
    ctx, page, errors = open_app(browser, 1280, 800)
    page.evaluate(SEED); page.reload(); page.wait_for_selector('.page')
    page.focus('.tab[data-tab=today]'); page.keyboard.press('Enter'); settle(page, 'today')
    page.focus('.repeat'); page.keyboard.press('Enter'); page.wait_for_selector('.title-input')
    page.focus('.set-row input'); page.keyboard.type('200'); page.keyboard.press('Tab'); page.keyboard.type('3'); page.keyboard.press('Tab'); page.keyboard.press('Space')
    s = saved(page)['draft']['lifts'][0]['sets'][0]
    check('keyboard: type, tab and space log a set', s['w'] == '200' and s['r'] == '3' and s['done'] is True, str(s))
    ctx.close()
    browser.close()

fails = [r for r in results if not r[1]]
print(f"\n{len(results) - len(fails)} passed, {len(fails)} failed")
sys.exit(1 if fails else 0)
