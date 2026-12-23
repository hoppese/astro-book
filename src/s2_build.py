"""src/s2_build.py: the DRAFT second semester (Astronomy 2, Spring 2028), called by build.py.

The same builders as semester 1 (bridge_build, course_build, plan_build) are loaded a second time with schedule_s2.py in
the place of schedule.py, and with the names below in common.py, so a change to a builder reaches both semesters and
nothing is written twice. Output, all beside semester 1's pages:

  s2-draft.html                                     the draft calendar (the way in; nothing on the site links to it)
  bridge/s2-NN.html, bridge/s2-index.html           from pages/bridge/s2-NN.html (an outline until written)
  class/s2-NN.html, plan/s2-NN.html, plan/s2-index.html
  project/s2-<id>.html, project/s2-index.html
  activity/s2-<id>.html                             student guides, from pages/activity/

Until Seth approves the course every page says it is a draft, asks search engines to stay away, and is linked only from
other draft pages. To publish it as the current course: DRAFT = '' and new INDEX names, or make schedule_s2 the schedule.
"""
import importlib, os, re, sys
import common as S
import schedule_s2

CALENDAR = 's2-draft.html'
NAMES = dict(SID='s2', COURSE=schedule_s2.TUTH['course'], COURSE_NAME=schedule_s2.TUTH['course_name'], PROJ_PREFIX='s2-',
             INDEX={'calendar': CALENDAR, 'bridges': 'bridge/s2-index.html', 'projects': 'project/s2-index.html', 'plans': 'plan/s2-index.html'},
             DRAFT='<p class="draftbar" role="note" style="margin:0;max-width:none;padding:7px 16px;background:#fff3cd;color:#5c4400;border-bottom:1px solid #e0c46c;'
                   'font:600 15px/1.4 \'Source Sans 3\',system-ui,sans-serif;text-align:center">Draft for Spring 2028. Dates and contents may change.</p>')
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
        return self
    def __exit__(self, *a):
        for m, old in self.mods.items():
            sys.modules.pop(m, None)
            if old is not None: sys.modules[m] = old
        for k, v in self.names.items(): setattr(S, k, v)

FILL = ('<style>.fill{border-collapse:collapse;margin:14px 0}.fill th,.fill td{border:1px solid #c9c4b6;padding:6px 14px;text-align:left}.fill td{background:#fff}.digd{margin:14px 0}.digd summary{cursor:pointer;font-weight:600}</style>')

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
        return f'    {w} of {n} Bridges, {p} of {course.N} lesson plans written; {course.N} class pages ({extra} with a hand-written part), {g} activity guides'
