"""tools/linkcheck.py: checks every link of the built site against the folders on this computer.

    python3 tools/linkcheck.py            the course site (this folder's built pages)
    python3 tools/linkcheck.py --labs     also astro-labs' pages under planetarium/guide/ (the lab guides, the old pages)

Every href, src, data-src and data-sim that points inside this site (relative, or /astro-book/...) or into astro-labs
(/astro-labs/...) must name a file that exists; a #fragment on an HTML page must name an id (or a name) on that page.
Links to other sites are not fetched. The sources (pages/, src/, edit/, tools/) are not pages and are not checked.
Exit status 1 if anything is broken.
"""
import html, json, os, re, sys
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABS = os.path.abspath(os.environ.get('ASTRO_LABS_DIR', os.path.join(ROOT, '..', 'astro-labs')))
STACK = os.path.abspath(os.environ.get('ASTRO_STACK_DIR', os.path.join(ROOT, '..', 'astro-stack')))      # not on the web yet: only the Spring 2028 draft links to it
SITES = {'/astro-book/': ROOT, '/astro-labs/': LABS, '/astro-stack/': STACK}
SKIP = {'pages', 'src', 'edit', 'tools', '.git', 'node_modules'}
ATTR = re.compile(r'\b(href|src|data-src|data-sim)="([^"]*)"')
_ids = {}

def ids(path):
    if path not in _ids:
        t = open(path, encoding='utf8', errors='replace').read()
        _ids[path] = set(re.findall(r'\bid="([^"]+)"', t)) | set(re.findall(r'\bname="([^"]+)"', t))
        for m in re.findall(r'\bdata-(?:old|moved)="([^"]*)"', t):      # a stepped guide: section addresses its script still understands
            try: _ids[path] |= set(json.loads(html.unescape(m)))
            except ValueError: pass
    return _ids[path]

def pages(base, sub=''):
    for d, dirs, files in os.walk(os.path.join(base, sub)):
        dirs[:] = [x for x in dirs if x not in SKIP and not (base == LABS and d == LABS and x != 'planetarium')]
        for f in files:
            if f.endswith('.html'): yield os.path.join(d, f)

def resolve(page, url):
    u = html.unescape(url)
    if re.match(r'^[a-z][a-z0-9+.-]*:', u, re.I) or u.startswith('//'): return None      # another site, mailto:, javascript:
    path, _, frag = u.partition('#')
    path = unquote(path.split('?', 1)[0])
    if path.startswith('/'):
        pre = next((p for p in SITES if path.startswith(p)), None)
        if not pre: return ('?', frag)
        target = os.path.join(SITES[pre], path[len(pre):])
    elif path == '':
        target = page
    else:
        target = os.path.normpath(os.path.join(os.path.dirname(page), path))
    if os.path.isdir(target): target = os.path.join(target, 'index.html')
    return target, frag

def check(files):
    bad, n = [], 0
    for page in files:
        text = open(page, encoding='utf8', errors='replace').read()
        text = re.sub(r'<script\b(?![^>]*type="importmap")[^>]*>.*?</script>', '', text, flags=re.S)   # links built by scripts are not checked here
        for attr, url in ATTR.findall(text):
            r = resolve(page, url)
            if r is None: continue
            n += 1
            target, frag = r
            if target == '?' or not os.path.exists(target): bad.append((page, url, 'no such file')); continue
            if frag and target.endswith('.html') and frag not in ids(target): bad.append((page, url, f'no #{frag} there'))
    return n, bad

if __name__ == '__main__':
    files = list(pages(ROOT))
    if '--labs' in sys.argv: files += list(pages(LABS, os.path.join('planetarium', 'guide')))
    n, bad = check(files)
    for page, url, why in bad: print(f'BROKEN {os.path.relpath(page, os.path.dirname(ROOT))}: {url} ({why})')
    print(f'{len(files)} pages, {n} links into this site or astro-labs checked, {len(bad)} broken')
    sys.exit(1 if bad else 0)
