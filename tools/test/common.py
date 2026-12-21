"""Step 1 checks. Run: python3 test/run.py [base_url] [out_dir]"""
import sys, os, re, json, time, tempfile
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8770/index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), 'shots')
os.makedirs(OUT, exist_ok=True)
TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(TOOLS)
# Google Chrome where the cloud keeps it; anywhere else, the Chromium that Playwright installs.
CHROME = next((c for c in ['/usr/bin/google-chrome'] if os.path.exists(c)), None)
# The cloud has no graphics card, so it draws the 3D figure in software; Windows uses the real card.
GL_ARGS = ['--use-angle=d3d11'] if sys.platform == 'win32' else ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']
# A folder of its own for files the checks save, so two runs at once never mix.
TMP = tempfile.mkdtemp(prefix='composition-checks-')
FONTS = os.path.join(TOOLS, 'node_modules/@fontsource')
FACES = [('Shrikhand', 400, 'shrikhand/files/shrikhand-latin-400-normal.woff2'),
         ('Bowlby One', 400, 'bowlby-one/files/bowlby-one-latin-400-normal.woff2'),
         ('Archivo Narrow', 600, 'archivo-narrow/files/archivo-narrow-latin-600-normal.woff2'),
         ('Archivo Narrow', 700, 'archivo-narrow/files/archivo-narrow-latin-700-normal.woff2'),
         ('Special Elite', 400, 'special-elite/files/special-elite-latin-400-normal.woff2'),
         ('Handlee', 400, 'handlee/files/handlee-latin-400-normal.woff2')]
CSS = ''.join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url('/__fonts/{p}') format('woff2')}}" for n, w, p in FACES)

# The tabs that are not open lie drawn under the open page (app/router.js). The
# checks are about the page you can see, so every selector and every
# document.querySelectorAll skips the pile. window.pile() and pile(page) look at it.
# The same goes for the page the notebook is open to while it is down (is-under).
from playwright.sync_api import Page
OPEN = 'internal:and=' + json.dumps('css=:not(.is-parked):not(.is-parked *):not(.is-under):not(.is-under *)')
def _scoped(sel):
    first, *rest = sel.split(' >> ')
    return ' >> '.join([first, OPEN, *rest])
def _scope(name):
    real = getattr(Page, name)
    setattr(Page, name, lambda self, selector, *a, **kw: real(self, _scoped(selector), *a, **kw))
for _name in ['click', 'fill', 'focus', 'hover', 'locator', 'press', 'get_attribute', 'inner_text', 'input_value', 'is_hidden',
              'is_visible', 'set_input_files', 'text_content', 'wait_for_selector']: _scope(_name)
# Reloading cuts off any picture still on its way. That is the check's doing, not
# the app's, so a request the browser drops during a reload is not an error. A
# picture that is missing, or dropped at any other time, still is.
_reload = Page.reload
def _quiet_reload(self, *a, **kw):
    self._reloading = True
    try: out = _reload(self, *a, **kw)
    finally: self._reloading = False
    _opened(self)
    return out
# The app gets everything ready behind a cover screen first (app/opening.js).
def _opened(page): page.wait_for_function("!document.querySelector('#opening:not(.is-done)')", timeout=20000, polling=30)
_goto = Page.goto
def _goto_opened(self, *a, opened=True, **kw):
    out = _goto(self, *a, **kw)
    if opened: _opened(self)
    return out
Page.goto = _goto_opened
Page.reload = _quiet_reload
SKIP_PILE = """(() => {
  const D = Document.prototype, all = D.querySelectorAll, open = e => !e.closest('.is-parked, .is-under');
  window.pile = () => [...all.call(document, '.page.is-parked')];
  D.querySelectorAll = function (s) { return [...all.call(this, s)].filter(open); };
  D.querySelector = function (s) { return this.querySelectorAll(s)[0] || null; };
  const images = Object.getOwnPropertyDescriptor(D, 'images').get;
  Object.defineProperty(D, 'images', { get() { return [...images.call(this)].filter(open); } });
})()"""

results = []
def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail else ''))

def wire(page, errors):
    page.add_init_script(SKIP_PILE)
    page.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=CSS))
    page.route('**/__fonts/**', lambda r: r.fulfill(status=200, content_type='font/woff2',
               body=open(os.path.join(FONTS, r.request.url.split('/__fonts/')[1]), 'rb').read()))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errors.append(str(e)))
    # a reload cuts off what is loading, and so does turning the lights down while the gym's pictures come in (each asks for its dark one instead); a missing picture says 404
    cut_off = lambda r: (getattr(page, '_reloading', False) or '/art/gym-' in r.url) and re.search('ERR_ABORTED|cancelled', r.failure or '')
    page.on('requestfailed', lambda r: None if cut_off(r) else errors.append('requestfailed ' + r.url + ' ' + (r.failure or '')))

def settle(page, name=None):
    name = {'library': 'notebook', 'gym': 'more'}.get(name, name)   # these two live behind a divider
    # the address changes a beat after the click, so wait for the named page to be the only one
    if name is None:
        page.wait_for_timeout(80)
        name = page.evaluate("(location.hash.slice(1) || 'cover')")
        if name not in ['cover', 'today', 'notebook', 'stats', 'more']: name = 'cover'
    page.wait_for_function("n => document.querySelectorAll('.page').length === 1 && !document.querySelector('.shade') && document.querySelector('.page').dataset.page === n", arg=name, timeout=9000)

def overflow(page):
    return page.evaluate("""() => {
      const app = document.querySelector('.app').getBoundingClientRect();
      const bad = [];
      for (const el of document.querySelectorAll('.page *, .tabs *, .strip *')) {
        const r = el.getBoundingClientRect();
        if (!r.width) continue;
        if (r.right > app.right + 1 || r.left < app.left - 1) bad.push(el.className || el.tagName);
      }
      const pg = document.querySelector('.page');
      return {bad, hscroll: pg.scrollWidth > pg.clientWidth + 1, doc: document.documentElement.scrollWidth > innerWidth};
    }""")

