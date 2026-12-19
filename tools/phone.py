"""Shows the app on your phone, over the Wi-Fi at home.

From the repository root:  python tools/phone.py
Then open the address it prints on the phone (same Wi-Fi). Ctrl+C stops it.
Add a port to use another one:  python tools/phone.py 8790

Only the app's own files are shared, not the notes or the git history.
"""
import http.server, os, socket, sys


REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8780
SHARED = {'', 'index.html', 'manifest.webmanifest', 'sw.js', 'app', 'art', 'content', 'styles', 'model'}


class App(http.server.SimpleHTTPRequestHandler):
    # Windows can have its own ideas about these, and a phone refuses scripts sent as plain text
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript',
                      '.css': 'text/css', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json'}

    def __init__(self, *a, **kw): super().__init__(*a, directory=REPO, **kw)

    def send_head(self):
        path = os.path.relpath(self.translate_path(self.path), REPO).replace(os.sep, '/')
        top = '' if path == '.' else path.split('/')[0]
        if top not in SHARED or os.path.isdir(os.path.join(REPO, path)) and path != '.':
            self.send_error(404); return None
        return super().send_head()

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')   # a change shows on the next reload
        super().end_headers()


if __name__ == '__main__':
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(('192.0.2.1', 9)); here = s.getsockname()[0]   # sends nothing; just asks which address is in use
    print(f'On your phone, open  http://{here}:{PORT}', flush=True)
    http.server.ThreadingHTTPServer(('0.0.0.0', PORT), App).serve_forever()
