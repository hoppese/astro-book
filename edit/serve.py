"""edit/serve.py: the PHYS 115 course site on this Mac, with an Edit switch on the Bridges, the class pages and the book.

    python3 edit/serve.py [PORT]         (default 8137; or double-click "Edit the course site.command" in this folder)

It serves this folder at http://localhost:PORT/astro-book/ and astro-labs beside it at /astro-labs/ (as GitHub Pages does,
so the planetarium, the lab guides and the sims work), and adds the editor to every page that has a source:
  Bridge        bridge/s1-NN.html   from pages/bridge/s1-NN.html (a Bridge still an outline has no source: Claude writes it first)
  class page    class/s1-NN.html    from pages/class/s1-NN.html, the "More for this class" part (made on the first Save)
  book chapter  book/<id>.html      from pages/book/<id>.html
  lesson plan   plan/s1-NN.html     from pages/plan/s1-NN.html (a plan not yet written has no source: Claude writes it first)
The editor is added HERE, never by the build, so the public site carries no Edit switch. Each Save rewrites the source,
rebuilds the site (python3 build.py), and makes ONE COMMIT holding only that page (its source, its built page, pictures).
The commit is pushed only when this repository has a GitHub remote (as the Physics 1 editor does); with none, it stays on
this Mac. A page's History is the list of commits that changed its source (Restore saves an earlier version again as a
new commit). If the source changed on disk while it was being edited, Save combines both sets of changes, or refuses if
they overlap. The lab guides are edited in astro-labs (its own editor).

editor.js and editor.css are copies of physics1-book/edit/ (the same editor serves every course): change them there, then copy.
Adapted from astro-labs planetarium/tools/guide/edit/serve.py (2026-12-15).
"""
import base64, json, os, re, subprocess, sys, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)                                     # astro-book
LABS = os.path.abspath(os.path.join(REPO, '..', 'astro-labs'))
PAGES = os.path.join(REPO, 'pages')
IMG = os.path.join(PAGES, 'img')
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8137
MARK = 'Saved from the page editor.'
KEY = r'(bridge|class|book|plan)/([\w-]+)'
sys.path.insert(0, os.path.join(REPO, 'src'))
CSS_VARS = ':root { --acc: var(--accent); --acc-soft: var(--accent-soft); --good: #2e7d4f; --know: var(--warn); --know-line: var(--warn-line); }\n'
INJECT = '<script>window.__EDIT = %s;</script><link rel="stylesheet" href="/_edit/editor.css"><script defer src="/_edit/editor.js"></script></body>'
last_pull = 0

def git(*a, timeout=20):
    try:
        r = subprocess.run(['git', *a], capture_output=True, text=True, cwd=REPO, timeout=timeout)
        return r.returncode == 0, r.stdout
    except subprocess.TimeoutExpired:
        return False, ''

def remote(): return bool(git('remote')[1].strip())
def src_path(kind, pid): return os.path.join(PAGES, kind, pid + '.html')
def built_path(kind, pid): return os.path.join(REPO, kind, pid + '.html')
def rel(path): return os.path.relpath(path, REPO)

def starter(kind, pid):
    """A class page has no source until its first Save: the editor starts from the empty "More for this class" part."""
    if kind == 'class' and re.match(r'^s1-\d\d$', pid) and os.path.exists(built_path(kind, pid)):
        import course_build
        return course_build.EMPTY
    return None

def pull(force=False):
    global last_pull
    if not remote() or (not force and time.time() - last_pull < 60): return
    last_pull = time.time()
    if not git('pull', '--rebase', '--autostash', '-q', timeout=12)[0]: git('rebase', '--abort')

def publish():
    """Push the editor's own saves, when there is a GitHub copy; never somebody else's unfinished work."""
    if not remote(): return False, 'Saved on this Mac (this repository has no GitHub copy yet, so nothing was uploaded).'
    ok, out = git('log', '@{u}..HEAD', '--format=%H%x1f%b%x1e')
    recs = [r.strip('\n').split('\x1f', 1) for r in out.split('\x1e') if r.strip()] if ok else []
    if not recs: return True, ''
    if not all(len(r) > 1 and MARK in r[1] for r in recs):
        return False, 'Saved on this Mac, but NOT published: other unpublished work is waiting in this repository. Tell Claude, who will sort it out.'
    if git('push', '-q', timeout=25)[0]: return True, ''
    pull(force=True)
    if git('push', '-q', timeout=25)[0]: return True, ''
    return False, 'Saved on this Mac, but it could not be uploaded (no internet?). It will go up with your next save.'

def versions(kind, pid):
    ok, out = git('log', '--format=%H%x1f%ct%x1f%an%x1f%s%x1f%b%x1e', '--', rel(src_path(kind, pid)))
    not_up = set(git('rev-list', '@{u}..HEAD')[1].split()) if remote() else None
    vs = []
    for r in out.split('\x1e'):
        f = r.strip('\n').split('\x1f')
        if len(f) < 5: continue
        who = 'You' if MARK in f[4] else 'Claude' if 'Claude' in f[4] else f[2]
        vs.append({'id': f[0][:12], 'when': int(f[1]), 'who': who, 'what': f[3], 'uploaded': bool(not_up is not None and f[0] not in not_up)})
    return vs

def at(kind, pid, rev):
    ok, out = git('show', f'{rev}:{rel(src_path(kind, pid))}')
    return out if ok else ''

def merge(mine, base, theirs):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        ps = []
        for n, t in (('yours', mine), ('before', base), ('theirs', theirs)):
            ps.append(os.path.join(d, n)); open(ps[-1], 'w', encoding='utf8', newline='').write(t)
        r = subprocess.run(['git', 'merge-file', '-p', *ps], capture_output=True, text=True)
        return r.stdout, r.returncode == 0

CONFLICT = ('Not saved: while you were editing, this page was also changed somewhere else (by Claude, or in another window), '
            'in the same places you changed. Your edits are still here on the screen. Tell Claude, who can combine the two.')

def build():
    r = subprocess.run([sys.executable, os.path.join(REPO, 'build.py')], capture_output=True, text=True, cwd=REPO)
    return r.stdout + r.stderr

def config(kind, pid, page):
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', page, re.S)
    name = re.sub(r'<[^>]+>', '', h1.group(1)).strip() if h1 else pid
    if kind == 'bridge':
        return {'key': f'bridge/{pid}', 'label': name, 'end': 'p.bnav', 'q': {'cls': 'bigq', 'before': 'header.btop span.qslot'},
                'keyClass': 'knowlist', 'math': True, 'supsub': True, 'calc': False, 'dig': 'aside'}
    if kind == 'class':
        n = int(pid.split('-')[1])
        return {'key': f'class/{pid}', 'label': f'Class {n}', 'end': '#after', 'q': None, 'keyClass': 'knowlist', 'math': False,
                'supsub': True, 'calc': False, 'dig': None, 'skip': ['vid', 'key', 'fig', 'deeper']}
    if kind == 'plan':
        n = int(pid.split('-')[1])
        return {'key': f'plan/{pid}', 'label': f'Lesson plan {n}', 'end': 'p.daynav', 'q': None, 'keyClass': 'knowlist', 'math': False,
                'supsub': True, 'calc': False, 'dig': None, 'skip': ['vid', 'key', 'fig', 'deeper']}
    return {'key': f'book/{pid}', 'label': 'Book: ' + name, 'end': 'p.daynav', 'q': None, 'keyClass': 'knowlist', 'math': True,
            'supsub': True, 'calc': False, 'figs': ['/astro-book/pages/book/figs/'], 'dig': 'aside'}

class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=REPO, **k)
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()
    def translate_path(self, path):
        q = path.split('?', 1)[0].split('#', 1)[0]
        if q.startswith('/astro-labs/'): self.directory = LABS; return super().translate_path(path[len('/astro-labs'):])
        if q.startswith('/astro-book/'): return super().translate_path(path[len('/astro-book'):])
        return os.path.join(REPO, '__none__')

    def send(self, body, ctype='application/json', code=200):
        if not isinstance(body, bytes): body = (json.dumps(body) if ctype == 'application/json' else body).encode('utf8')
        self.send_response(code); self.send_header('Content-Type', ctype + '; charset=utf-8'); self.send_header('Content-Length', str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def local(self):
        host = (self.headers.get('Host') or '').split(':')[0]
        origin = self.headers.get('Origin')
        return host in ('localhost', '127.0.0.1') and (origin is None or re.match(r'^http://(localhost|127\.0\.0\.1):%d$' % PORT, origin))

    def do_GET(self):
        p = self.path.split('?')[0]
        if not self.local(): return self.send({'error': 'local only'}, code=403)
        if p in ('/', '/astro-book'):
            self.send_response(302); self.send_header('Location', '/astro-book/'); self.end_headers(); return
        if p == '/_edit/editor.js': return self.send(open(os.path.join(HERE, 'editor.js'), 'rb').read(), 'text/javascript')
        if p == '/_edit/editor.css': return self.send(CSS_VARS + open(os.path.join(HERE, 'editor.css'), encoding='utf8').read(), 'text/css')
        m = re.match(r'^/_edit/(source|history)/%s$' % KEY, p)
        if m:
            what, kind, pid = m.groups(); f = src_path(kind, pid)
            if what == 'source':
                before = open(f, encoding='utf8').read() if os.path.exists(f) else None
                pull()
                if os.path.exists(f) and open(f, encoding='utf8').read() != before: build()
                if not os.path.exists(f):
                    s = starter(kind, pid)
                    return self.send({'source': s} if s else {'error': 'This page has not been written yet.'})
                return self.send({'source': open(f, encoding='utf8').read()})
            return self.send({'versions': versions(kind, pid)})
        m = re.match(r'^/_edit/version/%s/([0-9a-f]{7,40})$' % KEY, p)
        if m:
            kind, pid, rev = m.groups(); src = at(kind, pid, rev)
            return self.send({'source': src, 'before': at(kind, pid, rev + '^')} if src else {'error': 'That version could not be read.'})
        m = re.match(r'^/astro-book/(bridge|class|book|plan)/([\w-]+)\.html$', p)
        if m and m.group(2) != 'index' and os.path.isfile(built_path(*m.groups())) and (os.path.exists(src_path(*m.groups())) or starter(*m.groups())):
            page = open(built_path(*m.groups()), encoding='utf8').read()
            return self.send(page.replace('</body>', INJECT % json.dumps(config(*m.groups(), page))), 'text/html')
        return super().do_GET()

    def do_POST(self):
        if not self.local() or self.headers.get('X-Homework-Edit') != '1': return self.send({'error': 'local only'}, code=403)
        data = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0)).decode('utf8'))
        m = re.match(r'^/_edit/(save|upload)/%s$' % KEY, self.path)
        if not m: return self.send({'error': 'unknown'}, code=404)
        what, kind, pid = m.groups()
        if what == 'save':
            f = src_path(kind, pid); src = data['source']
            if not (os.path.exists(f) or starter(kind, pid)) or '<section' not in src: return self.send({'error': 'Nothing saved: the page came through empty.'}, code=400)
            if not os.path.exists(f) and src == starter(kind, pid):         # a class page saved without a change: no file, no commit
                return self.send({'ok': True, 'changed': False, 'uploaded': True, 'note': '', 'warnings': []})
            pull()
            disk = open(f, encoding='utf8').read() if os.path.exists(f) else starter(kind, pid)
            base, merged = data.get('base'), None
            if base is not None and disk != base and src != disk:
                merged, clean = merge(src, base, disk)
                if not clean or '<section' not in merged: return self.send({'error': CONFLICT, 'conflict': True}, code=409)
                src = merged
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, 'w', encoding='utf8').write(src)
            out = build()
            warns = [l.strip() for l in out.splitlines() if (f' {pid}' in l and ('sentences in a row' in l or 'warning' in l.lower())) or 'Traceback' in l or 'Error' in l]
            paths = [rel(f), rel(built_path(kind, pid)), 'video-spaces.json'] + ([rel(IMG)] if os.path.isdir(IMG) else [])
            if kind == 'book': paths += [f'book/{x}' for x in ('index.html', 'book-index.html', 'search.json')]      # its contents, index and search, rebuilt with it
            git('add', '--', *[x for x in paths if os.path.exists(os.path.join(REPO, x))])
            if git('diff', '--cached', '--quiet', '--', rel(f), *([rel(IMG)] if os.path.isdir(IMG) else []))[0]:
                git('reset', '-q', '--', *[x for x in paths if os.path.exists(os.path.join(REPO, x))])
            changed = not git('diff', '--cached', '--quiet')[0]
            if changed:
                msg = re.sub(r'\s+', ' ', data.get('summary') or '').strip()[:200] or f'{pid}: edited'
                if not git('commit', '-q', '-m', msg, '-m', MARK)[0]:
                    return self.send({'error': 'The page was written but could not be recorded in the history. Tell Claude.'})
            up, note = publish() if (changed or remote()) else (True, '')
            return self.send({'ok': True, 'changed': changed, 'uploaded': up, 'note': note, 'warnings': warns, **({'merged': merged} if merged else {})})
        if kind in ('class', 'plan'): return self.send({'error': 'Pictures cannot be added to this page here yet.'}, code=400)
        name = re.sub(r'[^a-z0-9]+', '-', os.path.splitext(data.get('name') or 'figure')[0].lower()).strip('-')[:40] or 'figure'
        ext = {'image/png': 'png', 'image/jpeg': 'jpg', 'image/gif': 'gif', 'image/svg+xml': 'svg', 'image/webp': 'webp'}.get(data.get('type'))
        if not ext: return self.send({'error': 'That file is not a picture (use PNG, JPEG, GIF, SVG or WebP).'}, code=400)
        os.makedirs(IMG, exist_ok=True)
        fn, i = f'{pid}-{name}.{ext}', 1
        while os.path.exists(os.path.join(IMG, fn)): i += 1; fn = f'{pid}-{name}-{i}.{ext}'
        open(os.path.join(IMG, fn), 'wb').write(base64.b64decode(data['data']))
        if ext in ('png', 'jpg'):
            dims = [int(x) for x in re.findall(r'pixel(?:Width|Height): (\d+)', subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', os.path.join(IMG, fn)], capture_output=True, text=True).stdout)]
            if dims and max(dims) > 1800: subprocess.run(['sips', '-Z', '1800', os.path.join(IMG, fn)], capture_output=True)
        return self.send({'ok': True, 'src': '../pages/img/' + fn})          # bridge/ and book/ sit one folder below the root

if __name__ == '__main__':
    pull(force=True)
    print(build().strip().splitlines()[-1])
    print(f'\nThe PHYS 115 course site, with the Edit switch: http://localhost:{PORT}/astro-book/\n(Leave this window open while you edit. Close it to stop.)')
    ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
