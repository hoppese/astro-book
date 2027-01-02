"""src/course_build.py: the course pages built from the schedule (schedule.py, TUTH), called by build.py.

  index.html          the front page: the Tuesday/Thursday calendar (student view). A click on a class shows a summary card
                      beside the calendar (under the week on a phone) with an Open button to the class page; a Bridge chip
                      goes straight to that Bridge. Without JavaScript every class is a plain link to its page.
  class/s1-NN.html    one page per class, lighter than a Bridge: what the class is about, the two blocks, what to bring, the
                      links needed in class (activity and project guides, sims, the planetarium) and the Bridges before and after it. A
                      hand-written pages/class/s1-NN.html (any HTML: links, a note), when there is one, fills the marked
                      "More links" place.
  sprints/index.html  the astronomy games for the Weekly Sprint, with Play links and this week's Sprint line.
The old Monday/Wednesday/Friday plan (mwf_plan.py) is read only for what each class draws on: its labs and the book chapter.
The old lesson plans are in the private course repository, archive/old-mwf-plan, and the 80-minute ones are built in plan/ (plan_build.py); both are unlinked from student pages.
"""
import html, json, os, re
import common as S
from schedule import TUTH, UNITS, FINAL, BRING, NOT_THIS_TERM, IDEAS, MINUTES, PROJECTS
from mwf_plan import SEMESTERS
from book_data import CHAPTERS, SIMS
import bridge_build
import schedule as _SCH
BRING_FOR = getattr(_SCH, 'BRING_FOR', {})          # class -> its own 'Bring' lines, in place of the ones by kind of block (draft semester)
MINUTES_FOR = getattr(_SCH, 'MINUTES_FOR', {})      # class -> its own (ideas, project) minutes

esc = html.escape
C, D = TUTH['classes'], TUTH['dates']
N = len(C)
OLD = SEMESTERS[TUTH.get('plan', 0)]['days']
CH_OF_DAY = {d: c for c in CHAPTERS if c['sem'] == S.SID for d in c['days']}
KIND = {'lec': 'Talk', 'lab': 'Planetarium activity', 'sky': 'Your telescope images', 'act': 'Activity', 'out': 'Outside',
        'flex': 'Flex time', 'test': 'Exam', 'rev': 'Review'}
TIME = TUTH.get('hours', '2:30 to 3:50 p.m.')
TERM = TUTH['term']
IDX = {k: v.split('/')[-1] for k, v in S.INDEX.items()}     # the index pages' names, seen from their own folder

def unit_of(n): return next(i for i, (a, b, _) in enumerate(UNITS) if a <= n <= b)
def title_of(blocks): return '; '.join(b[1] for b in blocks if b[0] != 'flex')
def is_test(n): return any(b[0] == 'test' for b in C[n - 1][0])
def is_project(n): return any('presentations' in b[1].lower() for b in C[n - 1][0])
def bridge_written(k): return os.path.exists(os.path.join(S.PAGES, 'bridge', f'{S.SID}-{k:02d}.html'))

# ------------------------------------------------------------------ the two parts of a class, and the long projects
MARK_DONE = {'Check'}
ACT_H = lambda il: 'Today’s activity' if len(il) == 1 else 'Today’s activities'
def parts_of(n):
    """(Today's ideas blocks, Project time blocks): a test is all one part (returned as ideas)."""
    blocks = C[n - 1][0]
    k = len(blocks) if is_test(n) else IDEAS.get(n, 1)
    return blocks[:k], blocks[k:]
def span(p): return min(x[0] for x in p['steps']), max(x[0] for x in p['steps'])
def steps_on(n): return [(p, st) for p in PROJECTS for st in p['steps'] if st[0] == n]
def running(n): return [p for p in PROJECTS if span(p)[0] <= n <= span(p)[1]]
def lanes():
    """A row for each project's bar, the same in every week: the first free row when the project starts."""
    out, busy = {}, []
    for p in sorted(PROJECTS, key=lambda p: (span(p)[0], -span(p)[1])):
        a, b = span(p)
        i = next((i for i, e in enumerate(busy) if e < a), len(busy))
        if i == len(busy): busy.append(b)
        else: busy[i] = b
        out[p['id']] = i
    return out
LANE = lanes()
PCOL = {p['id']: i for i, p in enumerate(PROJECTS)}
def proj_guides(p): return [l for l in p['guides'] if l not in NOT_THIS_TERM]
def own_items(gs, n=None):
    """The draft semester's own guides (pages/activity): (id, title[, classes that link it]); on a class page only that class's."""
    return ''.join(f'<li><a href="../activity/{g[0]}.html">{esc(g[1])}</a></li>' for g in gs if n is None or len(g) < 3 or n in g[2])
PROJ_LABS = {l for p in PROJECTS for l in p['guides']}

def labs_of(n):
    """The labs a class uses: those of the old MWF classes it draws on, and any daylight guide it names."""
    out = []
    for x in C[n - 1][1]:
        ids = OLD[x - 1][4] if isinstance(x, int) else [x]
        for l in ids:
            if not l.startswith('new:') and l not in out and l not in NOT_THIS_TERM: out.append(l)
    return out

def chapters_of(n):
    out = []
    for x in C[n - 1][1]:
        c = CH_OF_DAY.get(x) if isinstance(x, int) else None
        if c and c not in out: out.append(c)
    return out

def sims_of(n): return list(dict.fromkeys(s for c in chapters_of(n) for s in c['sims']))

# The one activity to do in class when several are linked (the time each takes was measured by working through them: see
# astro-labs planetarium/AUDIT-2026-12-22-labs.md). The others are marked optional. Seth's to change: class -> lab id.
MAIN = {2: 'polaris-latitude', 4: 'months', 8: 'eclipse-timing', 9: 'half-moon', 10: 'obliquity', 11: 'retrograde', 13: 'elongation', 14: 'kepler-mars', 20: 'mars-parallax'}
FROM_FRONT = getattr(_SCH, 'FROM_FRONT', {})         # class -> the activities the class does together, from the front
EXTRA_LABS = getattr(_SCH, 'EXTRA_LABS', set())      # class days whose planetarium activities are extras, listed at the end of the page
# What only the draft semester says on its class pages (empty for the first semester, whose pages stay as they are):
KICKOFFS = getattr(_SCH, 'KICKOFFS', {})             # class -> 'open 2:30 to 2:45 p.m.', a line under "Before class"
NO_PLANETARIUM = getattr(_SCH, 'NO_PLANETARIUM', set())      # class days that do not use the planetarium: no link without a word
SIM_AFTER = getattr(_SCH, 'SIM_AFTER', {})           # class -> what to say about its sims after class, in place of the list before it
HANDIN = getattr(_SCH, 'HANDIN', {})                 # project -> its points and the class it is due at (first semester)
OBS_HANDIN = getattr(_SCH, 'OBSERVING_HANDIN', [])
GO = getattr(_SCH, 'GO', {})                         # class -> the guide of its activity, for a button on the activity's box
ALSO = getattr(_SCH, 'ALSO', ': look at your observation page.')
if S.SID != 's1': from schedule import MAIN       # (the draft semester keeps its own in schedule_s2.py)
LONG = {'kepler-earth', 'kepler-orbit', 'venus-transit-1769'}      # 90 minutes and more: longer than any class
def main_first(n, il): m = MAIN.get(n); return ([m] + [l for l in il if l != m]) if m in il else il
def lab_list(n, il):
    il = sorted(main_first(n, il), key=lambda l: l in LONG); two = len(il) > 1 and MAIN.get(n) in il
    front = FROM_FRONT.get(n, set()) if S.SID == 's1' else set()
    o = '<ul class="links">' + ''.join(lab_item(l, 'together, from the front' if l in front else '' if not two else 'do this one' if l == MAIN[n] else 'a project: longer than a class' if l in LONG else 'optional, if you have time') for l in il) + '</ul>'
    return o + ('<p class="soft">To record numbers, start from the guide: its button opens the planetarium with the <b>Send to guide</b> buttons.</p>' if 'open it in the planetarium' in o else '')

def lab_item(lid, mark=''):
    g, p = S.lab_guide(lid), S.lab_in_planetarium(lid)
    t = esc(S.lab_title(lid))
    main = f'<a href="{esc(g)}">{t}</a>' if g else t
    return (f'<li>{main}' + (f'<span class="act-mark{" main" if mark.startswith("do") else ""}">{mark}</span>' if mark else '') + (f'<span class="lk-more"> · <a href="{esc(p)}" target="_blank" rel="noopener">open it in the planetarium ↗</a>, to look around</span>' if p else '') + '</li>')

# ------------------------------------------------------------------ the class pages
# what a class page's own source starts as (the editor offers it when there is none yet)
EMPTY = '<section id="more">\n  <h2>More for this class</h2>\n  <p>Nothing else yet. Links for this class will be added here.</p>\n</section>\n'
def class_pages():
    os.makedirs(os.path.join(S.ROOT, 'class'), exist_ok=True)
    extra = 0
    for n in range(1, N + 1):
        blocks, d = C[n - 1][0], D[n - 1]
        u = UNITS[unit_of(n)]
        title = title_of(blocks)
        o = S.head(f'Class {n}: {title} · {S.COURSE}', f'{S.day(d)}: {title}.', 1, css=('site.css',), body_class=f'classpage u{unit_of(n)}') + S.topbar(1, 'calendar')
        o += ('<div class="wrap one"><header class="lab"><div class="eyebrow">' f'Class {n} of {N} · {S.day(d)} · {TIME}</div>'
              f'<h1>{esc(title)}</h1><p class="unitline"><span class="unit-dot"></span>{esc(u[2])}</p></header><main>')
        ideas, proj = parts_of(n)
        labs, sims, chs = labs_of(n), sims_of(n), chapters_of(n)
        steps = steps_on(n)
        blk = lambda k, t, note, extra='': (f'<li class="blk k-{k}"><span class="blk-k">{KIND[k]}</span><b>{esc(t)}</b>'
                                             + (f'<span class="blk-n">{esc(note)}</span>' if note else '') + extra + '</li>')
        # before and what to bring
        bring = BRING_FOR.get(n) or list(dict.fromkeys(BRING[k] for k, _, _ in blocks if k in BRING))
        mins = MINUTES_FOR.get(n, MINUTES if proj or steps else ('most of the class', 'the last 15 to 20 minutes'))      # no project block: as in the lesson plans
        if n == 1 and BRING_FOR.get(1) is None: bring = ['A laptop. You set up your Skynet account in class.' if 'Skynet login' in b else b for b in bring]
        o += '<div class="sec" id="before"><h2>Before class</h2><ul class="plain">'
        o += (f'<li><a href="../bridge/{S.SID}-{n - 1:02d}.html">Bridge {n - 1}</a> {"is study for today. It is not graded, and nothing is due" if bridge_build.study_only(n - 1) else "is due at the start of class"}.</li>' if n > 1 else '<li>Nothing: this is the first class.</li>')
        if S.SID == 's1' and n == 6: o += f'<li><b>Your group’s Moon:</b> one night, put together by one member, as <a href="../bridge/s1-05.html">Bridge 5</a> says. Not graded.</li>'
        o += ''.join(f'<li><b>Due at the start of class:</b> <a href="../project/{p["id"]}.html#handin">your write-up of {esc(PHRASE.get(p["id"], p["title"]))}</a>, {HANDIN[p["id"]]["points"]} points, uploaded in Moodle.</li>'
                     for p in PROJECTS if HANDIN.get(p['id'], {}).get('due') == n)
        o += ''.join(f'<li><b>{"Due at the start of class" if i == 0 else "Today"}:</b> <a href="../project/observing.html#handin">the observing project: {esc(t[0].lower() + t[1:])}</a>, {pts} points.</li>'
                     for i, (t, pts, c, _, _) in enumerate(OBS_HANDIN) if c == n)
        o += ''.join(f'<li><b>Bring:</b> {esc(b)}</li>' for b in bring) + (f'<li><b>Kickoff {n}</b> is in Moodle, {esc(KICKOFFS[n])}</li>' if n in KICKOFFS else '') + '</ul></div>'
        whole = is_test(n) or not proj and not steps and n == N
        # part 1: Today's ideas
        if ideas:
            o += ('<div class="part ideas" id="ideas"><p class="part-k">'
                  + ('<b>In class</b>' if whole else f'<span class="part-n">Part 1</span><b>Today’s ideas</b><span>{mins[0]}</span>') + '</p><ol class="blocks">')
            o += ''.join(blk(*x) for x in ideas) + '</ol>'
            # the day's activities (one sitting in the planetarium or a sim): listed in the part whose block is the activity
            # (Project time when the planetarium block is there, else here). Students never see the word "lab".
            il = [l for l in labs if l not in PROJ_LABS]
            act_here = not any(k == 'lab' for k, _, _ in proj) or whole
            if il and act_here and n not in EXTRA_LABS: o += f'<h3>{ACT_H(il)}</h3>' + lab_list(n, il)
            if sims and n not in SIM_AFTER: o += '<h3>Sims</h3><ul class="links">' + ''.join(f'<li><a href="{esc(S.sim_url(s))}" target="_blank" rel="noopener">{esc(SIMS.get(s, s))} ↗</a></li>' for s in sims) + '</ul>'
            if n not in NO_PLANETARIUM: o += f'<h3>The planetarium</h3><ul class="links"><li><a href="{esc(S.planetarium())}" target="_blank" rel="noopener">Open the planetarium ↗</a></li></ul>'
            if chs: o += '<h3>Background reading</h3><ul class="links">' + ''.join(f'<li><a href="../book/{c["id"]}.html">{esc(c["title"])}</a> (the book)</li>' for c in chs) + '</ul>'
            o += '</div>'
        # part 2: Project time
        if not whole:
            k0 = len(ideas)
            by_blk = {st[3]: (p, st) for p, st in steps if st[3] is not None}
            o += ('<div class="part proj" id="project"><p class="part-k"><span class="part-n">' + ('Part 2' if ideas else 'All class') + '</span><b>Project time</b>'
                  f'<span>{mins[1] if ideas else "the whole class"}</span></p><ol class="blocks">')
            chip = lambda p, st: f'<a class="pchip p{PCOL[p["id"]]} {p["kind"]}" href="../project/{S.PROJ_PREFIX}{p["id"]}.html">{esc(p["short"])} · {esc(st[1])} →</a>'
            for i, (k, t, note) in enumerate(proj):
                ps = by_blk.get(k0 + i)
                o += blk(k, t, note, chip(*ps) if ps else f'<a class="pchip" style="background:#1d3a63;color:#fff" href="../activity/{GO[n]}.html">Open the guide →</a>' if n in GO and k in ('lab', 'rev', 'act') else '')
            shown = {p['id'] for p, st in steps}
            for p, st in steps:
                if st[3] is None:
                    o += f'<li class="blk step"><span class="blk-k">{esc(st[1])}</span><b>{esc(st[2])}</b>{chip(p, st)}</li>'
            if not proj and not steps: o += '<li class="blk none"><b>Look at your telescope requests</b><span class="blk-n">No project step is due today.</span></li>'
            o += '</ol>'
            pl = [l for l in labs if l in PROJ_LABS]
            for p, st in steps:
                for l in proj_guides(p):
                    if l not in pl and S.lab_guide(l): pl.append(l)
            pl = [l for l in pl if not any(l in p['guides'] and p.get('own') for p, _ in steps)]    # a project with guides of its own shows those
            mine = [g for p, _ in steps for g in p.get('own', [])]
            mine = [g for g in mine if len(g) < 3 or n in g[2]]
            if pl or mine: o += '<h3>Project guides</h3><ul class="links">' + own_items(mine, n) + ''.join(lab_item(l) for l in pl) + '</ul>'
            il = [l for l in labs if l not in PROJ_LABS]
            if il and any(k == 'lab' for k, _, _ in proj) and n not in EXTRA_LABS: o += f'<h3>{ACT_H(il)}</h3>' + lab_list(n, il)
            also = [p for p in running(n) if p['id'] not in shown]
            if also:
                o += '<h3>Also running</h3><ul class="links running">' + ''.join(
                    f'<li><a href="../project/{S.PROJ_PREFIX}{p["id"]}.html">{esc(p["title"])}</a>' + (ALSO if p['kind'] == 'scope' else '') + '</li>' for p in also) + '</ul>'
            o += '</div>'
        # the marked place for what Seth adds: the sections of pages/class/s1-NN.html (the editor writes that file), or an
        # empty one saying so. They are the only <section>s of the page, which is what the editor replaces while editing.
        src = os.path.join(S.PAGES, 'class', f'{S.SID}-{n:02d}.html')
        if os.path.exists(src):
            extra += 1
            o += S.fix_links(re.sub(r'^\s*<!--.*?-->', '', open(src, encoding='utf8').read(), flags=re.S)).replace('<section', '<section class="morelinks"')
        else:
            o += EMPTY.replace('<section', '<section class="morelinks empty"')
        il = [l for l in labs if l not in PROJ_LABS] if n in EXTRA_LABS else []
        if il: o += '<section class="morelinks" id="extra"><h2>Extra, not needed for class</h2><p>More to try in the planetarium, whenever you like. Nothing in the course asks for it.</p><ul class="links">' + ''.join(lab_item(l) for l in sorted(il)) + '</ul></section>'
        # after
        o += '<div class="sec" id="after"><h2>After class</h2><ul class="plain">'
        if n < N: o += (f'<li><a href="../bridge/{S.SID}-{n:02d}.html">Bridge {n}</a>, ' + ('study for the midterm: not graded, nothing is due' if bridge_build.study_only(n) else f'due at the start of class {n + 1} ({S.day(D[n])})')
                        + ('' if bridge_written(n) else ' <span class="nyw">not written yet</span>') + '.</li>')
        else: o += f'<li>{esc(FINAL)}.</li>'
        if n in SIM_AFTER: o += ''.join(f'<li><a href="{esc(S.sim_url(s))}" target="_blank" rel="noopener">{esc(SIMS.get(s, s))} ↗</a>: {esc(SIM_AFTER[n])}</li>' for s in sims)
        o += '</ul></div>'
        nav = ((f'<a href="{S.SID}-{n - 1:02d}.html">‹ Class {n - 1}</a>' if n > 1 else '<span></span>') + f'<a href="../{S.INDEX["calendar"]}#c{n}">Calendar</a>'
               + (f'<a href="{S.SID}-{n + 1:02d}.html">Class {n + 1} ›</a>' if n < N else '<span></span>'))
        o += f'<p class="daynav">{nav}</p></main></div></body></html>\n'
        S.write(f'class/{S.SID}-{n:02d}.html', S.glossary(o, f'class {n}'))
    return extra

# ------------------------------------------------------------------ the calendar
def weeks():
    """The class numbers, grouped by week (Tuesday and Thursday of one week)."""
    out = []
    for n in range(1, N + 1):
        d = D[n - 1]; wk = d.isocalendar()[1]
        if out and out[-1][0] == wk: out[-1][1].append(n)
        else: out.append((wk, [n]))
    return [w for _, w in out]

def calendar():
    data = {}
    for n in range(1, N + 1):
        blocks = C[n - 1][0]
        data[n] = dict(date=S.day(D[n - 1]), title=title_of(blocks), unit=UNITS[unit_of(n)][2], u=unit_of(n), test=is_test(n),
                       ideas=[[KIND[k], t, note] for k, t, note in parts_of(n)[0]], proj=[[KIND[k], t, note] for k, t, note in parts_of(n)[1]],
                       steps=[[p['short'], st[1], st[2], p['id'], PCOL[p['id']]] for p, st in steps_on(n) if st[3] is None], whole=is_test(n),
                       running=[[p['short'], p['id'], PCOL[p['id']]] for p in running(n)],
                       before=(n - 1 if n > 1 else 0), study=bridge_build.study_only(n - 1), after=(n if n < N else 0),
                       beforeOk=bridge_written(n - 1) if n > 1 else True, afterOk=bridge_written(n) if n < N else True,
                       iso=D[n - 1].isoformat())
    o = S.head(f'{S.COURSE} · {TERM} calendar', f'{S.COURSE}, {S.COURSE_NAME}: the {TERM} calendar, with a page for every class and a Bridge between each pair of classes.',
               0, css=('site.css',), body_class='cal') + S.topbar(0, 'calendar')
    o += ('<div class="cal-wrap"><header class="cal-head"><h1>' + S.COURSE + f' <span class="soft">· {TERM}</span></h1>'
          f'<p class="sub">{S.COURSE_NAME} · Tuesdays and Thursdays, {TIME}</p>'
          '</header><div class="cal-grid"><div class="weeks" id="weeks">')
    W = weeks()
    for wi, w in enumerate(W, 1):
        d0 = D[w[0] - 1]
        if wi > 1 and (d0 - D[W[wi - 2][-1] - 1]).days > 7:
            o += f'<div class="week brk"><div class="wk"><small>{TUTH.get("break_days", "Mar 6 to 14")}</small><b>Spring break</b></div><div class="nocls">No class</div></div>'
        u = UNITS[unit_of(w[0])]
        rng = f'{d0.strftime("%b")} {d0.day}' + (f' and {D[w[-1] - 1].day}' if len(w) > 1 and D[w[-1] - 1].month == d0.month else (f' and {D[w[-1] - 1].strftime("%b")} {D[w[-1] - 1].day}' if len(w) > 1 else ''))
        # the project bars of this week: one per project running in it, from its first class of the week to its last;
        # an end that goes on into another week is cut square
        bars = ''
        act = sorted((p for p in PROJECTS if span(p)[0] <= w[-1] and span(p)[1] >= w[0]), key=lambda p: LANE[p['id']])
        for row, p in enumerate(act, 1):
            a, b = span(p)
            i0, i1 = (0 if a <= w[0] else 1), (len(w) - 1 if b >= w[-1] else 0)
            c0, c1 = 1 + 2 * i0, (2 + 2 * i1 if b <= w[-1] else 5)
            here = [st for st in p['steps'] if st[0] in w and st[1] not in MARK_DONE]
            what = ', '.join(dict.fromkeys(st[1].lower() for st in here))
            bars += (f'<a class="pbar p{PCOL[p["id"]]} {p["kind"]}{" from" if a < w[0] else ""}{" on" if b > w[-1] else ""}" style="grid-column:{c0}/{c1};grid-row:{row}" '
                     f'href="project/{S.PROJ_PREFIX}{p["id"]}.html" title="{esc(p["title"])}: class {a} to class {b}"><b>{esc(p["short"])}</b>' + (f'<span>{esc(what)}</span>' if what else '') + '</a>')
        o += (f'<div class="week u{unit_of(w[0])}{" hasbars" if bars else ""}" id="w{wi}"><div class="wk"><small>Week {wi}</small><b>{esc(u[2])}</b><span>{rng}</span></div>'
              + (f'<div class="bars">{bars}</div>' if bars else ''))
        for n in w:
            blocks = C[n - 1][0]
            cls = 'cell u%d' % unit_of(n) + (' test' if is_test(n) else '') + (' proj' if is_project(n) else '')
            ideas, proj = parts_of(n)
            lines = (''.join(f'<span class="ln">{esc(t)}</span>' for k, t, _ in ideas if k != 'flex')
                     + ''.join(f'<span class="ln pt">{esc(t)}</span>' for k, t, _ in proj if k != 'flex'))
            o += (f'<a class="{cls}" id="c{n}" href="class/{S.SID}-{n:02d}.html" data-sel="{n}"><span class="meta"><span>{S.short(D[n - 1])}</span><span>Class {n}</span></span>'
                  f'{lines}</a>')
            if n < N:
                o += (f'<a class="gap{"" if bridge_written(n) else " todo"}" href="bridge/{S.SID}-{n:02d}.html" title="Bridge {n}: after class {n}, {"study, not graded" if bridge_build.study_only(n) else "due " + S.short(D[n])}">'
                      f'<small>Bridge</small><b>{n} →</b></a>')
            else:
                o += '<span class="gap end"></span>'
        o += '</div>'
    o += f'<div class="week brk"><div class="wk"><small>{TUTH.get("exam_week", "May 10 to 13")}</small><b>Exam week</b></div><div class="nocls">{esc(FINAL)}</div></div>'
    o += ('</div><aside class="side" id="side" aria-live="polite"><div class="hd"><h2 tabindex="-1">Choose a class</h2></div>'
          '<div class="bd"><p class="small">The card shows what happens in that class and its Bridges. Open goes to the class page.</p></div></aside></div></div>')
    o += '<script>window.CLASSES = ' + json.dumps(data, ensure_ascii=False) + ';</script>' + CAL_JS.replace('/s1-', f'/{S.SID}-').replace('project/\' + r[1]', f'project/{S.PROJ_PREFIX}\' + r[1]') + '</body></html>\n'
    S.write(S.INDEX['calendar'], o)

CAL_JS = r'''<script>
(function () {
  var D = window.CLASSES, side = document.getElementById('side'), weeks = document.getElementById('weeks'), sel = 0;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function wide() { return window.matchMedia('(min-width: 1100px)').matches; }
  function place() {
    // beside the calendar when there is room; otherwise right under the week that holds the chosen class
    var cell = sel && document.getElementById('c' + sel), wk = cell && cell.closest('.week');
    if (wide() || !wk) { if (side.parentNode !== weeks.parentNode) weeks.parentNode.appendChild(side); side.classList.remove('inline'); }
    else { wk.after(side); side.classList.add('inline'); }
  }
  function show(n, focus) {
    var c = D[n]; if (!c) return;
    document.querySelectorAll('.cell.sel').forEach(function (e) { e.classList.remove('sel'); e.removeAttribute('aria-current'); });
    var cell = document.getElementById('c' + n); cell.classList.add('sel'); cell.setAttribute('aria-current', 'true');
    sel = n;
    var h = '<div class="hd u' + c.u + (c.test ? ' test' : '') + '"><small>' + esc(c.date) + ' · 2:30 p.m. · Class ' + n + '</small>' +
      '<h2 tabindex="-1">' + esc(c.title) + '</h2><span class="unit">' + esc(c.unit) + '</span>' +
      '<button type="button" class="close" aria-label="Close the card">Close</button></div><div class="bd">';
    function item(b) { return '<div class="item"><span class="k">' + esc(b[0]) + '</span><b>' + esc(b[1]) + '</b>' + (b[2] ? '<span class="nt">' + esc(b[2]) + '</span>' : '') + '</div>'; }
    if (c.ideas.length) { h += '<h3>' + (c.whole ? 'In class' : 'Today’s ideas') + '</h3>'; c.ideas.forEach(function (b) { h += item(b); }); }
    if (c.proj.length || c.steps.length) {
      h += '<h3>Project time</h3>'; c.proj.forEach(function (b) { h += item(b); });
      c.steps.forEach(function (s) { h += '<div class="item"><span class="k">' + esc(s[0]) + ' · ' + esc(s[1]) + '</span><b>' + esc(s[2]) + '</b></div>'; });
    }
    if (c.running.length) { h += '<p class="runs">' + c.running.map(function (r) { return '<a class="pchip p' + r[2] + '" href="project/' + r[1] + '.html">' + esc(r[0]) + '</a>'; }).join(' ') + '</p>'; }
    h += '<a class="openb" href="class/s1-' + pad(n) + '.html">Open the class page →</a><h3>Bridges</h3>';
    if (c.before) h += '<a class="bref" href="bridge/s1-' + pad(c.before) + '.html"><small>' + (c.study ? 'Study for today, not graded' : 'Due at the start of this class') + '</small>Bridge ' + c.before + ' →' + (c.beforeOk ? '' : '<em>not written yet</em>') + '</a>';
    if (c.after) h += '<a class="bref" href="bridge/s1-' + pad(c.after) + '.html"><small>After this class</small>Bridge ' + c.after + ' →' + (c.afterOk ? '' : '<em>not written yet</em>') + '</a>';
    if (!c.before && !c.after) h += '<p class="small">None.</p>';
    side.innerHTML = h + '</div>';
    side.classList.add('on');
    place();
    try { history.replaceState(null, '', '#c' + n); } catch (e) {}
    if (focus) side.querySelector('h2').focus({ preventScroll: !wide() ? false : true });
    if (!wide()) side.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }
  function close() {
    var n = sel; sel = 0; side.classList.remove('on');
    document.querySelectorAll('.cell.sel').forEach(function (e) { e.classList.remove('sel'); e.removeAttribute('aria-current'); });
    side.innerHTML = '<div class="hd"><h2 tabindex="-1">Choose a class</h2></div><div class="bd"><p class="small">The card shows what happens in that class and its Bridges. Open goes to the class page.</p></div>';
    place(); try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {}
    var c = n && document.getElementById('c' + n); if (c) c.focus();
  }
  weeks.addEventListener('click', function (e) {
    var a = e.target.closest('a.cell'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
    e.preventDefault(); show(+a.dataset.sel, true);
  });
  side.addEventListener('click', function (e) { if (e.target.closest('.close')) close(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && sel) close(); });
  window.addEventListener('resize', place);
  // the next class gets a "Next" tag
  var today = new Date(), iso = today.getFullYear() + '-' + pad(today.getMonth() + 1) + '-' + pad(today.getDate());
  for (var n = 1; D[n]; n++) if (D[n].iso >= iso) { var m = document.querySelector('#c' + n + ' .meta span'); if (m) m.insertAdjacentHTML('afterbegin', '<em class="next">Next</em>'); break; }
  var h = /^#c(\d+)$/.exec(location.hash); if (h && D[+h[1]]) { show(+h[1], false); document.getElementById('c' + h[1]).scrollIntoView({ block: 'center' }); }
})();
</script>'''

# ------------------------------------------------------------------ Sprints
def sprints_page():
    o = S.head('Sprints · PHYS 115', 'The astronomy games of the Weekly Sprint.', 1, css=('site.css',), body_class='listpage') + S.topbar(1, 'sprints')
    o += ('<div class="wrap one"><header class="lab"><div class="eyebrow">PHYS 115 · Spring 2027</div><h1>Sprints</h1>'
          '<p class="lede">Short games for the things worth knowing by heart. Each week one of them is the Weekly Sprint; any of them can be played for practice at any time.</p>'
          '<p class="sprint-banner" id="sprint-banner" hidden></p></header><main><ul class="drills">')
    for d, t, line in bridge_build.DRILLS:
        u = bridge_build.ASTRO_SPRINTS.get(d)
        o += (f'<li><div><b>{esc(t)}</b><span>{esc(line)}</span></div>'
              + (f'<a class="play" href="{esc(u)}" target="_blank" rel="noopener">Play <span aria-hidden="true">↗</span><span class="vh"> {esc(t)}</span></a>' if u
                 else '<span class="play soon">Coming soon</span>') + '</li>')
    o += '</ul></main></div>' + bridge_build.SPRINT_JS + '</body></html>\n'
    S.write('sprints/index.html', o)

PHRASE = {'first-images': 'your first telescope images', 'moon': 'the Moon project', 'venus': 'the Venus project', 'noon': 'the noon project',
          'eratosthenes': 'spring-break Eratosthenes', 'jupiter-moons': 'Jupiter’s moons', 'asteroid': 'the asteroid project'}
def handin_box(p):
    """What to hand in, the points and the due date (schedule.py HANDIN); the list itself is the hand-in sheet at the end of the guide."""
    if p['id'] == 'observing' and OBS_HANDIN:
        g = S.lab_guide('skynet-observing-project')
        return ('<div class="sec" id="handin"><h2>What to hand in</h2><ul class="plain">' + ''.join(
            f'<li><b>{esc(t)}: {pts} points, {"due" if i == 0 else "given"} {S.day(D[c - 1])}{", at the start of class (2:30 p.m.)" if i == 0 else ""}.</b> {esc(what)} <a href="{esc(g)}#{a}">What it must have</a></li>'
            for i, (t, pts, c, what, a) in enumerate(OBS_HANDIN)) + '</ul></div>')
    h = HANDIN.get(p['id'])
    if not h: return ''
    gs = [l for l in h.get('guides') or proj_guides(p) if S.lab_guide(l)]
    links = ' and '.join(f'<a href="{esc(S.lab_guide(l))}#handin">{"part %d" % (i + 2) if len(gs) > 1 else "the guide"}</a>' for i, l in enumerate(gs))
    return (f'<div class="sec" id="handin"><h2>What to hand in</h2><p><b>{h["points"]} points. Due {S.day(D[h["due"] - 1])}, at the start of class (2:30 p.m.).</b></p>'
            f'<p>Upload the hand-in sheet{"s" if len(gs) > 1 else ""} at the end of {links} to Moodle, as a PDF. Each of you hands in your own, with your own name first and then the people you measured with.' + (f' {h["note"]}' if h.get('note') else '') + '</p></div>')

def project_pages():
    os.makedirs(os.path.join(S.ROOT, 'project'), exist_ok=True)
    for p in PROJECTS:
        a, b = span(p)
        o = S.head(f'{p["title"]} · {S.COURSE}', p['about'], 1, css=('site.css',), body_class=f'listpage projpage p{PCOL[p["id"]]}') + S.topbar(1, 'projects')
        o += (f'<div class="wrap one"><header class="lab"><div class="eyebrow">Project · class {a} to class {b} · {S.short(D[a - 1])} to {S.short(D[b - 1])}</div>'
              f'<h1>{esc(p["title"])}</h1><p class="lede">{esc(p["about"])}</p></header><main>')
        o += '<div class="sec"><h2>In class</h2><ol class="ptl">'
        for n, mark, text, _ in p['steps']:
            o += (f'<li><a href="../class/{S.SID}-{n:02d}.html"><span class="ptl-d">{S.short(D[n - 1])} · Class {n}</span></a>'
                  f'<span class="ptl-m">{esc(mark)}</span><span class="ptl-t">{esc(text)}</span></li>')
        o += '</ol><p class="small">Each step is done in Project time, the second part of that class.</p></div>'
        o += handin_box(p)
        gs = [l for l in proj_guides(p) if S.lab_guide(l)] if not p.get('own') else []
        if gs or p.get('own'): o += '<div class="sec"><h2>Guides</h2><ul class="links">' + own_items(p.get('own', [])) + ''.join(lab_item(l) for l in gs) + '</ul></div>'
        o += '<p class="daynav"><span></span><a href="' + IDX["projects"] + '">All projects</a><a href="../' + S.INDEX["calendar"] + '">Calendar</a></p></main></div></body></html>\n'
        S.write(f'project/{S.PROJ_PREFIX}{p["id"]}.html', S.glossary(o, f'project {p["id"]}'))
    o = S.head(f'Projects · {S.COURSE}', f'The long projects of {S.COURSE}: what each is, and the classes it runs through.', 1, css=('site.css',), body_class='listpage') + S.topbar(1, 'projects')
    o += ('<div class="wrap one"><header class="lab"><div class="eyebrow">' + f'{S.COURSE} · {TERM}' + '</div><h1>Projects</h1>'
          '<p class="lede">The work that runs over weeks. Each has a bar on the calendar; its steps are done in Project time, the second part of class.</p></header><main><ul class="projlist">')
    for p in sorted(PROJECTS, key=lambda p: span(p)):
        a, b = span(p)
        o += (f'<li class="p{PCOL[p["id"]]} {p["kind"]}"><a href="{S.PROJ_PREFIX}{p["id"]}.html"><b>{esc(p["title"])}</b></a><span class="pl-d">{S.short(D[a - 1])} to {S.short(D[b - 1])} · classes {a} to {b}</span>'
              f'<span class="pl-a">{esc(p["about"])}</span></li>')
    o += (f'</ul><p class="allguides">Every guide, the activities’ too, is in <a href="{esc(S.GUIDE_INDEX)}">the planetarium’s list of guides</a>.</p>'
          '</main></div></body></html>\n')
    S.write(S.INDEX['projects'], o)

def build():
    calendar()
    project_pages()
    extra = class_pages()
    if S.SID == 's1': sprints_page()          # (one Sprints page: the games are shared)
    return extra
