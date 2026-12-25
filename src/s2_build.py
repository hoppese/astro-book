"""src/s2_build.py: the DRAFT second semester (Astronomy 2, Spring 2028), called by build.py.

The same builders as semester 1 (bridge_build, course_build, plan_build) are loaded a second time with schedule_s2.py in
the place of schedule.py, and with the names below in common.py, so a change to a builder reaches both semesters and
nothing is written twice. Output, all beside semester 1's pages:

  s2-draft.html                                     the draft calendar (the way in; nothing on the site links to it)
  bridge/s2-NN.html, bridge/s2-index.html           from pages/bridge/s2-NN.html (an outline until written)
  class/s2-NN.html, plan/s2-NN.html, plan/s2-index.html
  project/s2-<id>.html, project/s2-index.html
  activity/s2-<id>.html                             student guides, from pages/activity/
  book-s2/                                          the same book under this course's name, menu and calendar: made from the
                                                    finished pages of book/ (book_copy below), so book_build.py knows nothing of it

Until Seth approves the course every page says it is a draft, asks search engines to stay away, and is linked only from
other draft pages. To publish it as the current course: DRAFT = '' and new INDEX names, or make schedule_s2 the schedule.
"""
import glob, importlib, os, re, shutil, sys
import common as S
import schedule_s2, book_s2

CALENDAR = 's2-draft.html'
NAMES = dict(SID='s2', COURSE=schedule_s2.TUTH['course'], COURSE_NAME=schedule_s2.TUTH['course_name'], PROJ_PREFIX='s2-',
             INDEX={'calendar': CALENDAR, 'bridges': 'bridge/s2-index.html', 'projects': 'project/s2-index.html', 'plans': 'plan/s2-index.html'},
             NAV=[('calendar', 'Calendar', ''), ('bridges', 'Bridges', 'bridge/index.html'), ('projects', 'Projects', 'project/index.html'),
                  ('book', 'Book', 'book-s2/index.html')],      # no Sprints yet: semester 1's are not this course's
             DRAFT='<p class="draftbar" role="note" style="margin:0;max-width:none;padding:7px 16px;background:#fff3cd;color:#5c4400;border-bottom:1px solid #e0c46c;'
                   'font:600 15px/1.4 \'Source Sans 3\',system-ui,sans-serif;text-align:center">Draft for Spring 2028. Dates and contents may change.</p>')
# Units 6 and 7: site.css has colors for five units, all that semester 1 needs. Blue-green for 6, wine red for 7, light and dark.
DARK = '--u5:#7fd0d8;--u5bg:#0c2428;--u6:#ee9fc4;--u6bg:#2c1222'
UNIT_COLORS = ('<style>:root{--u5:#1d6a73;--u5bg:#e9f4f5;--u6:#8e2f5f;--u6bg:#faedf3}@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){' + DARK + '}}'
               ':root[data-theme="dark"]{' + DARK + '}.u5{--u:var(--u5);--ubg:var(--u5bg)}.u6{--u:var(--u6);--ubg:var(--u6bg)}'
               # a step's button names stay in their sentence (guide.css puts a leading <b> on its own line); a "What did you see?" card keeps the left edge of the others
               'ol.steps>li>b:first-child{display:inline;margin:0}ol li.rc-li{margin-left:0}'
               # a phone: the links at the end of a page stand clear of the round calculator button, wherever one has scrolled to
               '@media(max-width:640px){.pc-has .bnav,.pc-has .daynav{padding-right:62px;flex-wrap:wrap}}</style>')
MODS = ('bridge_build', 'course_build', 'plan_build')

def modules():
    """The three builders as they are for semester 2 (their own copies). Use inside `with term():` only."""
    return [importlib.import_module(m) for m in MODS]

class term:
    """While it is open, `schedule` is schedule_s2 and common.py has semester 2's names; then all is put back."""
    def __enter__(self):
        self.mods = {m: sys.modules.pop(m, None) for m in ('schedule',) + MODS}
        self.names = {k: getattr(S, k) for k in NAMES}
        sys.modules['schedule'] = schedule_s2
        for k, v in NAMES.items(): setattr(S, k, v)
        write, self.names['write'] = S.write, S.write
        S.write = lambda rel, text: write(rel, tables(BOOK_LINK.sub(r'\1book-s2/', text)).replace('</head>', UNIT_COLORS + '</head>', 1))      # a chapter opened from this course keeps its menu
        return self
    def __exit__(self, *a):
        for m, old in self.mods.items():
            sys.modules.pop(m, None)
            if old is not None: sys.modules[m] = old
        for k, v in self.names.items(): setattr(S, k, v)

BOOK_LINK = re.compile(r'(?<=")((?:\.\./|/astro-book/)*)book/(?=[\w-]*(?:\.html|"))')

def tables(text):
    """<table class="fill">: a table with lines, to fill in or to read from, on any page of this course."""
    return text.replace('</head>', FILL + '</head>', 1) if ('class="fill"' in text or 'class="menu"' in text) and '.fill{' not in text else text

def classes_of(cid):
    """The classes of this course that draw on a chapter of the book (course_build.chapters, the way the class pages do it)."""
    from book_data import CHAPTERS
    days = next(c['days'] for c in CHAPTERS if c['id'] == cid)
    return [n for n, (b, src) in enumerate(schedule_s2.TUTH['classes'], 1) if set(src) & set(days)]

# What this course does in its own way, in the book's words -> in book-s2/'s words (the book itself is today's course's too).
OWN = {
  'href="/astro-labs/planetarium/guide/star-colors.html"': 'href="../activity/s2-star-colors.html"',       # its Part 2 gives away class 5's order
  'href="/astro-labs/planetarium/guide/skynet-alpha-cen.html"': 'href="../activity/s2-alpha-cen.html"',
  'href="/astro-labs/planetarium/guide/parallax.html"': 'href="../activity/s2-parallax-outdoors.html"',
  'In the planetarium and in archive telescope images, a nearby star': 'In three pictures made for the activity from real star positions, a nearby star',
  '>Milky Way</span>’s own rotation, and weigh it and Andromeda, with a radio telescope in the projects.': '>Milky Way</span>’s own rotation in class 25, in radio signals that a program drew at speeds astronomers have measured, and weigh it.',
  '<li><a href="/astro-labs/planetarium/guide/skynet-milky-way-rotation.html">The Milky Way’s rotation, from your own radio spectra</a></li>': '<li><a href="../activity/s2-galaxy.html">Two galaxies: M83, and our own (its radio signals are drawn by a program, at measured speeds)</a></li>',
  '<li><a href="/astro-labs/planetarium/guide/skynet-spiral-galaxies.html">Your spiral galaxies: how big, and what color where?</a></li>': '',
  '<li><a href="/astro-labs/planetarium/guide/skynet-galaxy-mass.html">Weighing Andromeda, and the Milky Way, with radio spectra</a></li>': '',
  'The distance to Alpha Centauri, from three archive images': 'How far is Alpha Centauri? Three pictures made from real star positions',
}

def book_copy():
    """book/ -> book-s2/: this course's name over every page, its own menu, and each chapter's place in this course. Scripts,
    figures and styles are the ones in book/. Links between chapters, the contents, the index and the search stay inside."""
    from book_data import CHAPTERS
    sem = {c['id']: c['sem'] for c in CHAPTERS}
    src, out, n = os.path.join(S.ROOT, 'book'), os.path.join(S.ROOT, 'book-s2'), 0
    os.makedirs(out, exist_ok=True)
    bar = S.topbar(1, 'book')
    def once(pat, new, t, where, flags=re.S):
        t, k = re.subn(pat, lambda m: new, t, count=1, flags=flags)
        assert k == 1, (where, pat)
        return t
    seen = {k: 0 for k in OWN}
    for p in sorted(glob.glob(os.path.join(src, '*.html'))):
        f = os.path.basename(p); cid = f[:-5]; t = open(p, encoding='utf8').read()
        t = once(r'<nav class="band topnav".*?</nav>', bar, t, f)
        t = once(r'<meta name="description"', S.ROBOTS + '<meta name="description"', t, f) if 'name="robots"' not in t else t
        t = re.sub(r'((?:href|src)=")(?=(?:find\.(?:css|js)|book\.js|ix/))', r'\1../book/', t).replace('"./ix/kit.js": "./ix/kit.js', '"../book/ix/kit.js": "../book/ix/kit.js')
        t = t.replace('PHYS 115 · Encounters with the Cosmos', f'{S.COURSE} · {S.COURSE_NAME}').replace('PHYS 115', S.COURSE)
        if cid in sem:
            if sem[cid] == 's1': t = once(r'<h3[^>]*>Classes</h3><ul class="bk-days">.*?</ul>', '<p class="sketch-note">This chapter belongs to the first semester, the solar system. It is here to look things up in.</p>', t, f)
            else:
                ns = classes_of(cid)
                li = ''.join(f'<li><a href="../class/s2-{k:02d}.html">Class {k}, {S.short(schedule_s2.TUTH["dates"][k - 1])}: {"; ".join(b[1] for b in schedule_s2.TUTH["classes"][k - 1][0] if b[0] != "flex")}</a></li>' for k in ns)
                t = once(r'<p class="sketch-note">This chapter belongs to the second semester.*?</p>', f'<h3>Classes</h3><ul class="bk-days">{li}</ul>', t, f)
        for k, new in OWN.items():
            if k in t: seen[k] += 1; t = t.replace(k, new)
        if sem.get(cid) == 's2': t = book_s2.chapter(cid, t)      # level, promises and "Memorize me" of this course
        open(os.path.join(out, f), 'w', encoding='utf8').write(t); n += 1
    assert all(seen.values()), ('book_copy: words of the book that are no longer there', seen)
    shutil.copyfile(os.path.join(src, 'search.json'), os.path.join(out, 'search.json'))
    return n

FILL = ('<style>.menu{border-collapse:collapse;width:100%}.menu th,.menu td{text-align:left;border-bottom:1px solid #d9d4c6;padding:7px 12px}.menu th[colspan]{padding-top:18px}.menu-m{font-weight:400}@media(max-width:640px){.menu th,.menu td{padding:6px 5px;font-size:15px}}.fill{border-collapse:collapse;margin:14px 0}.fill th,.fill td{border:1px solid #c9c4b6;padding:6px 14px;text-align:left}.fill td{background:var(--paper,#fff)}@media(max-width:640px){.fill{display:block;overflow-x:auto;max-width:100%}.fill th,.fill td{padding:6px 9px}}.digd{margin:14px 0}.digd summary{cursor:pointer;font-weight:600}</style>')

def activities():
    """pages/activity/s2-<id>.html -> activity/s2-<id>.html: this semester's own student guides (the planetarium activities'
    guides stay in astro-labs). They are here, not there, because astro-labs lists every guide it has for today's students."""
    folder, n = os.path.join(S.PAGES, 'activity'), 0
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not re.fullmatch(r's2-[\w-]+\.html', f): continue
        src = open(os.path.join(folder, f), encoding='utf8').read()
        meta = dict(re.findall(r'^(\w+): (.*)$', re.match(r'\s*<!--(.*?)-->', src, re.S).group(1), re.M))
        body = S.fix_links(src[src.index('-->') + 3:]).replace('<section', '<section class="sec"').replace('<table>', '<table class="fill">')
        body = re.sub(r'<aside class="dig" data-title="([^"]*)">(.*?)</aside>', r'<details class="digd"><summary>Dig deeper: \1</summary>\2</details>', body, flags=re.S)
        toc = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in re.findall(r'<section[^>]* id="([\w-]+)">\s*<h2>(.*?)</h2>', body))
        o = S.head(f'{meta["title"]} · {S.COURSE}', meta['about'], 1, css=('site.css',), body_class='listpage') + S.topbar(1, 'projects')
        o += (f'<div class="wrap one"><header class="lab"><div class="eyebrow">{meta["kind"]}</div><h1>{meta["title"]}</h1><p class="lede">{meta["about"]}</p></header>'
              f'{FILL}<main class="guide"><ul class="links">{toc}</ul>{body}</main></div></body></html>\n')
        S.write(f'activity/{f}', S.glossary(o, f'activity {f}')); n += 1
    return n

def build(src):
    with term():
        bridges, course, plans = modules()
        n, w = bridges.build(src)
        extra = course.build()
        p = plans.build()
        g = activities()
        b = book_copy()
        return f'    {w} of {n} Bridges, {p} of {course.N} lesson plans written; {course.N} class pages ({extra} with a hand-written part), {g} activity guides, {b} pages of the book under this course’s name'
