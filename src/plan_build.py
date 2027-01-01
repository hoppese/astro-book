"""src/plan_build.py: the instructor's 80-minute lesson plans, called by build.py (added 2026-12-20).

  plan/s1-NN.html     the lesson plan of class NN, built from pages/plan/s1-NN.html when that source exists
  plan/index.html     the list of the 28 classes and which have a plan

A plan source is an HTML fragment of <section id="..."> blocks (the same convention as the old 50-minute plans,
now in the private course repository, archive/old-mwf-plan), with the run of the class in one <table class="plan-flow">. The template and
its conventions are in pages/plan/PLAN-TEMPLATE.md; tools/check_tuth.py checks every written plan (clock times from 2:30 to
3:50 with no gap, both parts, a Kickoff, an exit ticket, mini-lectures of 10 minutes or less, the four labels in every
segment). The builder adds what comes from the schedule (src/schedule.py), so it cannot drift: the date, the title, the
unit, the Bridges before and after, the project steps of the day and the old plans it draws on.

The Spring 2027 plans (s1) moved to the private course repository on 2026-12-31 (intro-astronomy/class-plans/long), because
they told the answers. What this builds for s1 is only the list.

These pages are for the instructor. They are public (as the old plans were) but not linked from any student page: the
master calendar (tools/master.py) and plan/index.html link them. Public, so: Kickoffs by topic only, never the questions;
exit tickets as prompts with no model answers; never the numbers an activity or project asks students to find.
"""
import html, os, re
import common as S
from schedule import TUTH, UNITS, PROJECTS
from mwf_plan import SEMESTERS
import course_build as CB

esc = html.escape
C, D = TUTH['classes'], TUTH['dates']
N = len(C)
OLD = SEMESTERS[TUTH.get('plan', 0)]['days']
TIME = TUTH.get('hours', '2:30 to 3:50 p.m.')

def src_path(n): return os.path.join(S.PAGES, 'plan', f'{S.SID}-{n:02d}.html')
def written(n): return os.path.exists(src_path(n))

def old_links(n):
    """The old 50-minute plans (and daylight guides) a class draws on, as links."""
    out = []
    for x in C[n - 1][1]:
        if isinstance(x, int):
            out.append(f'<a href="{S.LABS}planetarium/guide/course/{S.SID}-{x:02d}.html">{S.SID}-{x:02d}</a> ({esc(OLD[x - 1][1])})')
        else:
            g = S.lab_guide(x)
            out.append((f'<a href="{esc(g)}">' if g else '') + f'{esc(S.lab_title(x))}' + ('</a>' if g else '') + ' (daylight guide)')
    return out

def steps_line(n):
    st = CB.steps_on(n)
    if not st: return 'none in the schedule today'
    return '; '.join(f'<a href="../project/{S.PROJ_PREFIX}{p["id"]}.html">{esc(p["short"])}</a> ({esc(s[1])}): {esc(s[2])}' for p, s in st)

def page(n):
    blocks, d = C[n - 1][0], D[n - 1]
    title = CB.title_of(blocks)
    u = CB.unit_of(n)
    o = S.head(f'Lesson plan, class {n}: {title} · {S.COURSE}', f'The instructor’s 80-minute plan for class {n}, {S.day(d)}.', 1,
               css=('site.css',), body_class=f'classpage planpage u{u}') + S.topbar(1, 'calendar')
    o += ('<div class="wrap one"><header class="lab"><div class="eyebrow">'
          f'Lesson plan · Class {n} of {N} · {S.day(d)} · {TIME}</div><h1>{esc(title)}</h1>'
          f'<p class="unitline"><span class="unit-dot"></span>{esc(UNITS[u][2])}</p></header><main>')
    ideas, proj = CB.parts_of(n)
    before = f'<a href="../bridge/{S.SID}-{n - 1:02d}.html">Bridge {n - 1}</a> (its Prep is what today’s Kickoff is on)' if n > 1 else 'none: this is the first class'
    after = f'<a href="../bridge/{S.SID}-{n:02d}.html">Bridge {n}</a>, due at the start of class {n + 1} ({S.short(D[n])})' if n < N else 'the final exam'
    o += ('<div class="sec planmeta"><p class="pm-note">For the instructor. Students see <a href="../class/%s-%02d.html">the class page</a>.</p><dl class="pm">' % (S.SID, n)
          + f'<dt>Today’s ideas</dt><dd>{esc("; ".join(b[1] for b in ideas)) or "none"}</dd>'
          + f'<dt>Project time</dt><dd>{esc("; ".join(b[1] for b in proj)) or "no block of its own (see the run of the class)"}</dd>'
          + f'<dt>Project steps</dt><dd>{steps_line(n)}</dd>'
          + f'<dt>Bridge before</dt><dd>{before}</dd><dt>Bridge after</dt><dd>{after}</dd>'
          + f'<dt>Draws on old plans</dt><dd>{"; ".join(old_links(n)) or "new material"} <span class="pm-soft">(written for shorter classes; source material only)</span></dd>'
          + '</dl></div>')
    src = open(src_path(n), encoding='utf8').read()
    o += S.fix_links(re.sub(r'^\s*<!--.*?-->', '', src, flags=re.S))
    nav = ((f'<a href="{S.SID}-{n - 1:02d}.html">‹ Class {n - 1}</a>' if n > 1 and written(n - 1) else '<span></span>') + '<a href="' + S.INDEX['plans'].split('/')[-1] + '">All lesson plans</a>'
           + (f'<a href="{S.SID}-{n + 1:02d}.html">Class {n + 1} ›</a>' if n < N and written(n + 1) else '<span></span>'))
    o += f'<p class="daynav">{nav}</p></main></div></body></html>\n'
    return o

def index():
    o = S.head(f'Lesson plans · {S.COURSE}', f'The instructor’s 80-minute lesson plans for the 28 classes of {TUTH["term"]}.', 1, css=('site.css',),
               body_class='listpage planpage') + S.topbar(1, 'calendar')
    o += ('<div class="wrap one"><header class="lab"><div class="eyebrow">For the instructor · ' + TUTH['term'] + ' · Tuesdays and Thursdays, '
          f'{TIME}</div><h1>Lesson plans</h1></header><main><p>One plan for each 80-minute class: Today’s ideas, then Project time. '
          'Students do not need these pages: their class pages are on <a href="../' + S.INDEX['calendar'] + '">the calendar</a>.</p><ul class="labclasses">')
    for n in range(1, N + 1):
        t = CB.title_of(C[n - 1][0])
        test = CB.is_test(n)
        st = (f'<a href="{S.SID}-{n:02d}.html">{esc(t)}</a>' if written(n) else esc(t))
        tag = '' if written(n) else (' <span class="nyw">exam: no plan needed</span>' if test else ' <span class="nyw">kept in the private course repository</span>')
        o += f'<li><p class="lc-h"><b>Class {n}</b> · {S.short(D[n - 1])} · {st}{tag}</p></li>'
    o += '</ul></main></div></body></html>\n'
    return o

def build():
    w = 0
    for n in range(1, N + 1):
        if written(n):
            S.write(f'plan/{S.SID}-{n:02d}.html', page(n)); w += 1
    S.write(S.INDEX['plans'], index())
    return w
