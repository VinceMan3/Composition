"""Runs every check, on the app and on the preview, several at a time.

From the repository root:  python tools/check-all.py

It builds the preview, serves both to itself, then runs each section of
tools/test/run.py (the "# ---------- name" lines) as its own job, several at a
time. Nothing is skipped, and a section that stops early counts as a failure.
To run the checks in one go instead, see tools/README.md.

While building, words after it run only the sections with those words in their
names:  python tools/check-all.py stickers "3D"
"""
import ast, http.server, os, re, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

TOOLS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TOOLS)
RUN = os.path.join(TOOLS, 'test', 'run.py')
AT_ONCE = max(8, min(14, (os.cpu_count() or 8) * 2 // 3))   # more on a bigger computer, never all of it
SOURCE = open(RUN, encoding='utf-8').read()
HEADS = [(i + 1, l.strip('# -')) for i, l in enumerate(SOURCE.split('\n')) if l.startswith('    # ---------- ')]


def section_source(want):
    """run.py with one section only, plus the shared bits that sections lean on."""
    tree = ast.parse(SOURCE)
    block = next(n for n in tree.body if isinstance(n, ast.With))
    section = lambda n: sum(line <= n.lineno for line, _ in HEADS) - 1   # -1: before the first one
    def shared(n):
        if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef)): return True
        if not isinstance(n, ast.Assign) or not isinstance(n.targets[0], ast.Name): return False
        return n.targets[0].id.isupper() or n.targets[0].id == 'part_group'
    last = block.body[-1]   # browser.close()
    block.body = [n for n in block.body if section(n) in (-1, want) or shared(n) or n is last]
    if want or os.environ.get('ONE_SIZE', 'phone') != 'phone':   # the checks on the files themselves, before the browser opens, run once
        is_check = lambda n: isinstance(n, ast.Expr) and getattr(getattr(n.value, 'func', None), 'id', '') == 'check'
        tree.body = [n for n in tree.body if n.lineno >= block.lineno or not (isinstance(n, ast.For) or is_check(n))]
    return tree


if sys.argv[1:2] == ['--section']:
    want = int(sys.argv[2])
    sys.argv = [RUN] + sys.argv[3:]
    exec(compile(section_source(want), RUN, 'exec'), {'__name__': '__main__', '__file__': RUN})
    sys.exit(0)


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 128   # many browsers knock at once; the usual 5 turns some away
    daemon_threads = True
    def handle_error(self, *a): pass   # a browser that closes mid-download is no news


# The real site is not at the top of its address but in a folder, /Composition/. The checks
# serve it the same way, and nothing above that folder, so a picture asked for one folder
# too high is missing here too.
HOME = '/Composition'

def serve(folder):
    class Files(http.server.SimpleHTTPRequestHandler):
        # Windows can have its own ideas about these two, and a browser is strict about them
        extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.css': 'text/css'}
        def __init__(self, *a, **kw): super().__init__(*a, directory=folder, **kw)
        def log_message(self, *a): pass
        def send_head(self):
            if not self.path.startswith(HOME + '/'): self.send_error(404); return None
            self.path = self.path[len(HOME):]; return super().send_head()
    server = Server(('127.0.0.1', 0), Files)   # 0: any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{server.server_address[1]}{HOME}'


env = {**os.environ, 'PYTHONUTF8': '1'}
subprocess.run([sys.executable, os.path.join(TOOLS, 'build-preview.py')], check=True, env=env, stdout=subprocess.DEVNULL)
targets = {'app': serve(REPO) + '/index.html', 'preview': serve(os.path.join(TOOLS, 'preview')) + '/_local.html'}
logs = tempfile.mkdtemp(prefix='composition-logs-')


def run(job):
    name, k, size = job
    began = time.time()
    out = subprocess.run([sys.executable, os.path.abspath(__file__), '--section', str(k), targets[name], os.path.join(TOOLS, 'test', f'shots-{name}')],
                         env={**env, 'ONE_SIZE': size} if size else env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8', errors='replace').stdout
    open(os.path.join(logs, f'{name}-{k:02}{size}.txt'), 'w', encoding='utf-8').write(out)
    return name, HEADS[k][1] + (f' ({size})' if size else ''), out, time.time() - began


start, bad = time.time(), 0
count, times = {n: [0, 0] for n in targets}, []
# the long ones first, and the three sizes of the first section side by side
long = lambda k: '3D' in HEADS[k][1] or HEADS[k][1] == 'the muscle map tab'
order = [(0, size) for size in ('phone', 'small', 'desktop')] + [(k, '') for k in sorted(range(1, len(HEADS)), key=lambda k: not long(k))]
if sys.argv[1:]: order = [(k, size) for k, size in order if any(word.lower() in HEADS[k][1].lower() for word in sys.argv[1:])]
jobs = [(n, *k) for k in order for n in targets]
alone = [j for j in jobs if 'alone' in HEADS[j[1]][1]]   # these measure speed, so they run last, one at a time
def results():
    with ThreadPoolExecutor(AT_ONCE) as pool:
        yield from pool.map(run, [j for j in jobs if j not in alone])
    yield from map(run, alone)
if jobs:
    for name, what, out, took in results():
        times.append((took, name, what))
        count[name][0] += len(re.findall(r'^PASS ', out, re.M))
        for line in re.findall(r'^FAIL .*', out, re.M): count[name][1] += 1; print(f'{name}: {line[:600]}')
        if not re.search(r'^\d+ passed, \d+ failed', out, re.M):
            bad += 1; print(f'{name}: "{what}" stopped early:\n{out[-1500:]}')
for name, (ok, no) in count.items():
    bad += no; print(f'{name}: {ok} passed, {no} failed')
print(f'{time.time() - start:.0f} seconds (slowest: ' + ', '.join(f'{t:.0f}s {w} on the {n}' for t, n, w in sorted(times, reverse=True)[:3]) + f'). Full logs in {logs}')
sys.exit(1 if bad else 0)
