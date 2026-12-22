# After cut.py: lists every picture in art/ (and its folders) for the offline cache in sw.js. Run from the top folder.
python - <<'PY'
import os
s = open('sw.js', encoding='utf-8').read()
a = s.index('const ART = [\n') + len('const ART = [\n'); b = s.index('];', a)
files = sorted(os.path.relpath(os.path.join(d, f), 'art').replace(os.sep, '/') for d, _, fs in os.walk('art') for f in fs)
s = s[:a] + ''.join(f"  './art/{f}',\n" for f in files) + s[b:]
open('sw.js', 'w', encoding='utf-8', newline='\n').write(s)
PY
