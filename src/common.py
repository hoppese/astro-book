"""src/common.py: what every page of the course site shares: the page head, the flat top bar, the Dig deeper layout, and
the addresses of things that live in astro-labs (the planetarium, its lab guides, the sims).

Addresses
  Pages of this site link to each other with relative links, so the site works wherever it is served.
  The planetarium, the lab guides and the sims live in the astro-labs repository, published on the same origin
  (https://hoppese.github.io/astro-labs/). They are reached by absolute path, LABS + 'planetarium/...'. LABS is
  '/astro-labs/' unless the environment variable ASTRO_LABS says otherwise, e.g.
      ASTRO_LABS=https://hoppese.github.io/astro-labs/ python3 build.py      (a copy that works from any address)
  For a local preview, tools/preview.py serves this folder at /astro-book/ and the astro-labs folder beside it at
  /astro-labs/, which is exactly how GitHub Pages serves them, so the default build works there unchanged.

The list of planetarium labs and their guides comes from astro-labs (planetarium/guide/labs.json, written by its build).
When astro-labs is next to this folder its list is used and copied to src/labs.json; otherwise src/labs.json is used.
"""
import hashlib, html, json, os, re, shutil

esc = html.escape
SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)                                     # astro-book/ (the built site is served from here)
PAGES = os.path.join(ROOT, 'pages')                             # the hand-written sources
LABS = os.environ.get('ASTRO_LABS', '/astro-labs/')
if not LABS.endswith('/'): LABS += '/'
LABS_DIR = os.path.abspath(os.environ.get('ASTRO_LABS_DIR', os.path.join(ROOT, '..', 'astro-labs')))
SIMS_SITE = 'https://hoppese.github.io/Intro-physics-sims/'
COURSE = 'PHYS 115'
COURSE_NAME = 'Encounters with the Cosmos'
# Which semester's pages are being built (src/s2_build.py changes these while it builds the draft second semester):
SID = 's1'                                                      # the pages' names: class/s1-NN.html, bridge/s1-NN.html, ...
INDEX = {'calendar': 'index.html', 'bridges': 'bridge/index.html', 'projects': 'project/index.html', 'plans': 'plan/index.html'}
PROJ_PREFIX = ''                                                # project/<prefix><id>.html
DRAFT = ''                                                      # HTML shown under the top bar of every page (a draft term's banner)

def planetarium(query=''): return LABS + 'planetarium/' + query
def guide_url(path): return LABS + 'planetarium/guide/' + path       # path: 'parallax.html#proxima'
def sim_url(sid, query=''): return LABS + sid + '/' + query
GUIDE_INDEX = LABS + 'planetarium/guide/index.html'

# ------------------------------------------------------------------ the planetarium labs and their guides
def _labs():
    live, snap = os.path.join(LABS_DIR, 'planetarium', 'guide', 'labs.json'), os.path.join(SRC, 'labs.json')
    if os.path.exists(live):
        if not os.path.exists(snap) or open(live, 'rb').read() != open(snap, 'rb').read(): shutil.copy(live, snap)
        return json.load(open(live, encoding='utf8'))
    return json.load(open(snap, encoding='utf8'))
LABDATA = _labs()
BY_LAB = {l['id']: l for l in LABDATA['labs']}

def lab_title(lid): return BY_LAB[lid]['title'] if lid in BY_LAB else lid.replace('-', ' ')
def lab_guide(lid):
    """The address of a lab's guide (its own page, or the section of another guide that covers it), or None."""
    g = BY_LAB.get(lid, {}).get('guide')
    return guide_url(g) if g else None
def lab_in_planetarium(lid):
    """The planetarium opened on that lab, or None for a lab that is not in the planetarium (telescope, daylight)."""
    l = BY_LAB.get(lid)
    return planetarium(f'?lab={lid}') if l and not l.get('scope') else None

def fix_links(body):
    """In a book or Bridge source: href="<lab id>.html" (a lab guide, as the sources were written beside the guides)
    -> that guide in astro-labs, or the lab in the planetarium when it has no guide yet; "/astro-labs/..." -> LABS."""
    def sub(m):
        name, frag = m.group(1), m.group(2) or ''
        if name in BY_LAB:
            g = BY_LAB[name].get('guide')
            if g: return f'href="{guide_url(g.split("#")[0] + (frag or ("#" + g.split("#")[1] if "#" in g else "")))}"'
            return f'href="{planetarium("?lab=" + name)}" target="_blank" rel="noopener"'
        return m.group(0)
    body = re.sub(r'href="([a-z0-9-]+)\.html(#[\w-]+)?"', sub, body)
    return body.replace('href="/astro-labs/', f'href="{LABS}').replace('src="/astro-labs/', f'src="{LABS}')

# ------------------------------------------------------------------ the page head and the top bar
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@600&family=Source+Sans+3:ital,wght@0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@600&display=swap" rel="stylesheet">')
MATHJAX = ('<script>window.MathJax={tex:{inlineMath:[[\'\\\\(\',\'\\\\)\']]},options:{menuOptions:{settings:{inTabOrder:false}}},startup:{pageReady:function(){return MathJax.startup.defaultPageReady().then(function(){if(!window.ResizeObserver)return;var o=new ResizeObserver(function(l){l.forEach(function(e){var c=e.target;if(c.scrollWidth>c.clientWidth+1)c.setAttribute(\'tabindex\',\'0\');else c.removeAttribute(\'tabindex\')})});document.querySelectorAll(\'mjx-container[display="true"],mjx-container.m-wide\').forEach(function(c){o.observe(c)})})}}};</script>'
           '<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>')
# equations not yet set are small gray bars, never raw code (mathwait.js, the same file as in physics1-book)
MATHJAX = '<script>' + re.sub(r'^/\*.*?\*/\n', '', open(os.path.join(SRC, 'mathwait.js'), encoding='utf8').read(), flags=re.S) + '</script>' + MATHJAX

# a number and its unit stay on one line (unitjoin.js, the same file as in physics1-book)
UNITJOIN = '<script>' + re.sub(r'^/\*.*?\*/\n', '', open(os.path.join(SRC, 'unitjoin.js'), encoding='utf8').read(), flags=re.S) + '</script>'

def ver(rel):
    """A short version of a file of the site, put on its URL so a cached copy never hides an edit."""
    return hashlib.md5(open(os.path.join(ROOT, rel), 'rb').read()).hexdigest()[:8]

ROBOTS = '<meta name="robots" content="noindex">'
def head(title, desc, depth=1, css=(), body_class='', math=False):
    """depth: how many folders below the site root the page is (0 for index.html)."""
    up = '../' * depth
    links = f'<link rel="stylesheet" href="{up}guide.css?v={ver("guide.css")}">' + ''.join(f'<link rel="stylesheet" href="{up}{c}?v={ver(c)}">' for c in css)
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">{ROBOTS if DRAFT else ""}{FONTS}{links}{MATHJAX if math else ""}{UNITJOIN}</head>'
            f'<body{f" class={chr(34)}{body_class}{chr(34)}" if body_class else ""}>')

NAV = [('calendar', 'Calendar', ''), ('bridges', 'Bridges', 'bridge/index.html'), ('projects', 'Projects', 'project/index.html'),
       ('book', 'Book', 'book/index.html'), ('sprints', 'Sprints', 'sprints/index.html')]

def topbar(depth, active=''):
    """The flat bar on every page: Calendar · Bridges · Projects · Book · Sprints · Planetarium (no breadcrumbs). No Labs tab since
    2026-12-16 (Seth: "it's all in the bridges"): activities are reached from their class page and Bridge, project guides from
    the project's page."""
    up = '../' * depth
    here = lambda k, h: INDEX[k] if SID != 's1' and k in INDEX else h
    a = lambda k, t, h: f'<a href="{(up + here(k, h)) or "./"}"' + (' aria-current="page"' if k == active else '') + f'>{t}</a>'
    return ('<nav class="band topnav" aria-label="Course"><div class="in">'
            f'<a class="brand" href="{(up + ("" if SID == "s1" else INDEX["calendar"])) or "./"}">{COURSE}</a><span class="sp"></span>'
            + ''.join(a(*x) for x in NAV)
            + f'<a href="{planetarium()}">Planetarium</a></div></nav>' + DRAFT)

def calculator(depth=1):
    """The calculator and unit converter at the bottom right (calc.js, calc.css; Seth, 2026-12-21): on every Bridge and every
    page of the book. Goes into the page's <head>."""
    up = '../' * depth
    return f'<link rel="stylesheet" href="{up}calc.css?v={ver("calc.css")}"><script defer src="{up}calc.js?v={ver("calc.js")}" data-mount></script></head>'

def write(rel, text):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf8').write(text)

# ------------------------------------------------------------------ Dig deeper (copied from astro-labs planetarium/tools/guide/build.py)
from html.parser import HTMLParser
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
class _Tree(HTMLParser):
    """Element spans (start and end offsets in the text) with their children, enough to find an aside's previous sibling."""
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text, self.lines = text, [0]
        for ln in text.split('\n')[:-1]: self.lines.append(self.lines[-1] + len(ln) + 1)
        self.root = dict(tag='', attrs={}, kids=[]); self.stack = [self.root]
        self.feed(text); self.close()
    def _at(self): l, c = self.getpos(); return self.lines[l - 1] + c
    def handle_starttag(self, tag, attrs):
        a = self._at(); n = dict(tag=tag, attrs=dict(attrs), start=a, open_end=a + len(self.get_starttag_text()), kids=[])
        if tag in VOID: n['end'] = n['open_end']; self.stack[-1]['kids'].append(n)
        else: self.stack.append(n)
    def handle_startendtag(self, tag, attrs):
        a = self._at(); self.stack[-1]['kids'].append(dict(tag=tag, attrs=dict(attrs), start=a, end=a + len(self.get_starttag_text()), kids=[]))
    def handle_endtag(self, tag):
        if not any(n['tag'] == tag for n in self.stack[1:]): return
        a = self._at(); close = self.text.index('>', a) + 1
        while True:
            n = self.stack.pop(); n['close_start'], n['end'] = (a, close) if n['tag'] == tag else (n.get('close_start', a), a)
            self.stack[-1]['kids'].append(n)
            if n['tag'] == tag: break

def dig_layout(body, where):
    """<aside class="dig" data-title="..."> after an element -> <div class="dig-pair"><details class="dig">...</details>element</div>.
    The details come first so that on a wide screen they float into the right-hand column level with the element's top;
    on a narrow screen the pair is a flex column that shows them after it (guide.css, "dig deeper")."""
    tree = _Tree(body)
    def is_dig(n): return n['tag'] == 'aside' and 'dig' in (n['attrs'].get('class') or '').split()
    groups = []
    def walk(n):
        kids = n['kids']; i = 0
        while i < len(kids):
            if is_dig(kids[i]):
                j = i
                while j < len(kids) and is_dig(kids[j]): j += 1
                groups.append((kids[i - 1] if i else None, kids[i:j])); i = j
            else: walk(kids[i]); i += 1
    walk(tree.root)
    for prev, digs in sorted(groups, key=lambda g: -g[1][0]['start']):
        out = wide = ''
        for d in digs:
            t = d['attrs'].get('data-title')
            if not t: print(f'warning: {where}: an <aside class="dig"> with no data-title')
            inner = body[d["open_end"]:d["close_start"]]
            big = bool(re.search(r'data-ix=|class="ix\b|<canvas|<input|<select|<button', inner))
            big = big or any(float(w) >= 500 for w in re.findall(r'<svg[^>]*viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ', inner))
            one = (f'<details class="dig{" dig-wide" if big else ""}"><summary><span class="dig-k">Dig deeper</span> <span class="dig-t">{t or "More"}</span></summary>'
                   f'<div class="dig-body">{inner}</div></details>')
            if big: wide += one
            else: out += one
        a = prev['start'] if prev else digs[0]['start']
        keep = body[prev['start']:prev['end']] if prev else ''
        body = body[:a] + '<div class="dig-pair">' + out + keep + wide + '</div>' + body[digs[-1]['end']:]
    return body

# ------------------------------------------------------------------ dates
WD = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
def day(d): return f'{WD[d.weekday()]}, {d.strftime("%B")} {d.day}'
def short(d): return f'{WD[d.weekday()][:3]} {d.strftime("%b")} {d.day}'

from glossary import glossary, WARN as GLOSSARY_WARN, COUNT as GLOSSARY_COUNT    # clickable terms (src/glossary.py)
