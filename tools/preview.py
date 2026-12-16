"""tools/preview.py: look at the built site on this computer exactly as GitHub Pages will serve it.

    python3 tools/preview.py [PORT]        (default 8112), then open http://localhost:PORT/astro-book/

It serves this folder at /astro-book/ and the astro-labs folder beside it at /astro-labs/ (the planetarium, the lab guides
and the sims), which is how both appear on https://hoppese.github.io/, so the cross-site links and the sims in their frames
work as they will when published. Only this computer can reach it (127.0.0.1).
"""
import os, sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABS = os.path.abspath(os.environ.get('ASTRO_LABS_DIR', os.path.join(ROOT, '..', 'astro-labs')))
MOUNTS = {'/astro-book/': ROOT, '/astro-labs/': LABS}

class H(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()
    def translate_path(self, path):
        p = path.split('?', 1)[0].split('#', 1)[0]
        for pre, d in MOUNTS.items():
            if p.startswith(pre) or p + '/' == pre:
                self.directory = d
                return super().translate_path('/' + p[len(pre):])
        return os.path.join(ROOT, '__none__')
    def do_GET(self):
        p = self.path.split('?', 1)[0]
        if p in ('/', '/astro-book', '/astro-labs'):
            self.send_response(302); self.send_header('Location', (p if p != '/' else '/astro-book') + '/'); self.end_headers(); return
        return super().do_GET()

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8112
    print(f'PHYS 115 site: http://localhost:{port}/astro-book/   (astro-labs at /astro-labs/)')
    ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
