"""src/course_build.py: the course pages built from the schedule (schedule.py, TUTH), called by build.py.

  index.html          the front page: the Tuesday/Thursday calendar (student view). A click on a class shows a summary card
                      beside the calendar (under the week on a phone) with an Open button to the class page; a Bridge chip
                      goes straight to that Bridge. Without JavaScript every class is a plain link to its page.
  class/s1-NN.html    one page per class, lighter than a Bridge: what the class is about, the two blocks, what to bring, the
                      links needed in class (lab guides, sims, the planetarium) and the Bridges before and after it. A
                      hand-written pages/class/s1-NN.html (any HTML: links, a note), when there is one, fills the marked
                      "More links" place.
  labs/index.html     the lab guides, by the class they belong to (the guides themselves stay in astro-labs).
  sprints/index.html  the astronomy games for the Weekly Sprint, with Play links and this week's Sprint line.
The old Monday/Wednesday/Friday plan (mwf_plan.py) is read only for what each class draws on: its labs and the book chapter.
The lesson plans stay in astro-labs, unlinked from student pages.
"""
import html, json, os, re
import common as S
from schedule import TUTH, UNITS, FINAL, BRING, NOT_THIS_TERM
from mwf_plan import SEMESTERS
from book_data import CHAPTERS, SIMS
import bridge_build

esc = html.escape
C, D = TUTH['classes'], TUTH['dates']
N = len(C)
OLD = SEMESTERS[0]['days']
CH_OF_DAY = {d: c for c in CHAPTERS if c['sem'] == 's1' for d in c['days']}
KIND = {'lec': 'Talk', 'lab': 'Planetarium lab', 'sky': 'Your telescope images', 'act': 'Activity', 'out': 'Outside',
        'flex': 'Flex time', 'test': 'Exam', 'rev': 'Review'}
TIME = '2:30 to 3:50 p.m.'

def unit_of(n): return next(i for i, (a, b, _) in enumerate(UNITS) if a <= n <= b)
def title_of(blocks): return '; '.join(b[1] for b in blocks if b[0] != 'flex')
def is_test(n): return any(b[0] == 'test' for b in C[n - 1][0])
def is_project(n): return any('presentations' in b[1].lower() for b in C[n - 1][0])
def bridge_written(k): return os.path.exists(os.path.join(S.PAGES, 'bridge', f's1-{k:02d}.html'))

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

def lab_item(lid):
    g, p = S.lab_guide(lid), S.lab_in_planetarium(lid)
    t = esc(S.lab_title(lid))
    main = f'<a href="{esc(g)}">{t}</a>' if g else t
    return (f'<li>{main}' + (f'<span class="lk-more"> · <a href="{esc(p)}" target="_blank" rel="noopener">open it in the planetarium ↗</a></span>' if p else '') + '</li>')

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
        o = S.head(f'Class {n}: {title} · PHYS 115', f'{S.day(d)}: {title}.', 1, css=('site.css',), body_class=f'classpage u{unit_of(n)}') + S.topbar(1, 'calendar')
        o += ('<div class="wrap one"><header class="lab"><div class="eyebrow">' f'Class {n} of {N} · {S.day(d)} · {TIME}</div>'
              f'<h1>{esc(title)}</h1><p class="unitline"><span class="unit-dot"></span>{esc(u[2])}</p></header><main>')
        # in class: the blocks
        o += '<div class="sec" id="inclass"><h2>In class</h2><ol class="blocks">'
        for k, t, note in blocks:
            o += f'<li class="blk k-{k}"><span class="blk-k">{KIND[k]}</span><b>{esc(t)}</b>' + (f'<span class="blk-n">{esc(note)}</span>' if note else '') + '</li>'
        o += '</ol></div>'
        # before and what to bring
        bring = list(dict.fromkeys(BRING[k] for k, _, _ in blocks if k in BRING))
        o += '<div class="sec" id="before"><h2>Before class</h2><ul class="plain">'
        o += (f'<li><a href="../bridge/s1-{n - 1:02d}.html">Bridge {n - 1}</a> is due at the start of class.</li>' if n > 1 else '<li>Nothing: this is the first class.</li>')
        o += ''.join(f'<li><b>Bring:</b> {esc(b)}</li>' for b in bring) + '</ul></div>'
        # links for class
        labs, sims, chs = labs_of(n), sims_of(n), chapters_of(n)
        o += '<div class="sec" id="links"><h2>Links for class</h2>'
        if labs: o += '<h3>Lab guides</h3><ul class="links">' + ''.join(lab_item(l) for l in labs) + '</ul>'
        if sims: o += '<h3>Sims</h3><ul class="links">' + ''.join(f'<li><a href="{esc(S.sim_url(s))}" target="_blank" rel="noopener">{esc(SIMS.get(s, s))} ↗</a></li>' for s in sims) + '</ul>'
        o += f'<h3>The planetarium</h3><ul class="links"><li><a href="{esc(S.planetarium())}" target="_blank" rel="noopener">Open the planetarium ↗</a></li></ul>'
        if chs: o += '<h3>Background reading</h3><ul class="links">' + ''.join(f'<li><a href="../book/{c["id"]}.html">{esc(c["title"])}</a> (the book)</li>' for c in chs) + '</ul>'
        o += '</div>'
        # the marked place for what Seth adds: the sections of pages/class/s1-NN.html (the editor writes that file), or an
        # empty one saying so. They are the only <section>s of the page, which is what the editor replaces while editing.
        src = os.path.join(S.PAGES, 'class', f's1-{n:02d}.html')
        if os.path.exists(src):
            extra += 1
            o += S.fix_links(re.sub(r'^\s*<!--.*?-->', '', open(src, encoding='utf8').read(), flags=re.S)).replace('<section', '<section class="morelinks"')
        else:
            o += EMPTY.replace('<section', '<section class="morelinks empty"')
        # after
        o += '<div class="sec" id="after"><h2>After class</h2><ul class="plain">'
        if n < N: o += (f'<li><a href="../bridge/s1-{n:02d}.html">Bridge {n}</a>, due at the start of class {n + 1} ({S.day(D[n])})'
                        + ('' if bridge_written(n) else ' <span class="nyw">not written yet</span>') + '.</li>')
        else: o += f'<li>{esc(FINAL)}.</li>'
        o += '</ul></div>'
        nav = ((f'<a href="s1-{n - 1:02d}.html">‹ Class {n - 1}</a>' if n > 1 else '<span></span>') + f'<a href="../index.html#c{n}">Calendar</a>'
               + (f'<a href="s1-{n + 1:02d}.html">Class {n + 1} ›</a>' if n < N else '<span></span>'))
        o += f'<p class="daynav">{nav}</p></main></div></body></html>\n'
        S.write(f'class/s1-{n:02d}.html', S.glossary(o, f'class {n}'))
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
                       blocks=[[KIND[k], t, note] for k, t, note in blocks],
                       before=(n - 1 if n > 1 else 0), after=(n if n < N else 0),
                       beforeOk=bridge_written(n - 1) if n > 1 else True, afterOk=bridge_written(n) if n < N else True,
                       iso=D[n - 1].isoformat())
    o = S.head('PHYS 115 · Spring 2027 calendar', 'PHYS 115, Encounters with the Cosmos: the Spring 2027 calendar, with a page for every class and a Bridge between each pair of classes.',
               0, css=('site.css',), body_class='cal') + S.topbar(0, 'calendar')
    o += ('<div class="cal-wrap"><header class="cal-head"><h1>PHYS 115 <span class="soft">· Spring 2027</span></h1>'
          f'<p class="sub">{S.COURSE_NAME} · Tuesdays and Thursdays, {TIME}</p><p class="legend">'
          + ''.join(f'<span class="lg u{i}"><i></i>{esc(u[2])}</span>' for i, u in enumerate(UNITS))
          + '<span class="lg test"><i></i>Exam</span><span class="lg br"><i></i>Bridge: the page between two classes</span></p>'
          '<p class="hint">Choose a class for a summary of it; a Bridge opens straight away.</p></header><div class="cal-grid"><div class="weeks" id="weeks">')
    W = weeks()
    for wi, w in enumerate(W, 1):
        d0 = D[w[0] - 1]
        if wi > 1 and (d0 - D[W[wi - 2][-1] - 1]).days > 7:
            o += f'<div class="week brk"><div class="wk"><small>Mar 6 to 14</small><b>Spring break</b></div><div class="nocls">No class</div></div>'
        u = UNITS[unit_of(w[0])]
        rng = f'{d0.strftime("%b")} {d0.day}' + (f' and {D[w[-1] - 1].day}' if len(w) > 1 and D[w[-1] - 1].month == d0.month else (f' and {D[w[-1] - 1].strftime("%b")} {D[w[-1] - 1].day}' if len(w) > 1 else ''))
        o += f'<div class="week u{unit_of(w[0])}" id="w{wi}"><div class="wk"><small>Week {wi}</small><b>{esc(u[2])}</b><span>{rng}</span></div>'
        for n in w:
            blocks = C[n - 1][0]
            cls = 'cell u%d' % unit_of(n) + (' test' if is_test(n) else '') + (' proj' if is_project(n) else '')
            lines = ''.join(f'<span class="ln{" fx" if k == "flex" else ""}">{esc(t)}</span>' for k, t, _ in blocks if k != 'flex')
            o += (f'<a class="{cls}" id="c{n}" href="class/s1-{n:02d}.html" data-sel="{n}"><span class="meta"><span>{S.short(D[n - 1])}</span><span>Class {n}</span></span>'
                  f'{lines}</a>')
            if n < N:
                o += (f'<a class="gap{"" if bridge_written(n) else " todo"}" href="bridge/s1-{n:02d}.html" title="Bridge {n}: after class {n}, due {S.short(D[n])}">'
                      f'<small>Bridge</small><b>{n} →</b></a>')
            else:
                o += '<span class="gap end"></span>'
        o += '</div>'
    o += f'<div class="week brk"><div class="wk"><small>May 10 to 13</small><b>Exam week</b></div><div class="nocls">{esc(FINAL)}</div></div>'
    o += ('</div><aside class="side" id="side" aria-live="polite"><div class="hd"><h2 tabindex="-1">Choose a class</h2></div>'
          '<div class="bd"><p class="small">The card shows what happens in that class and its Bridges. Open goes to the class page.</p></div></aside></div></div>')
    o += '<script>window.CLASSES = ' + json.dumps(data, ensure_ascii=False) + ';</script>' + CAL_JS + '</body></html>\n'
    S.write('index.html', o)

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
      '<button type="button" class="close" aria-label="Close the card">Close</button></div><div class="bd"><h3>In class</h3>';
    c.blocks.forEach(function (b) { h += '<div class="item"><span class="k">' + esc(b[0]) + '</span><b>' + esc(b[1]) + '</b>' + (b[2] ? '<span class="nt">' + esc(b[2]) + '</span>' : '') + '</div>'; });
    h += '<a class="openb" href="class/s1-' + pad(n) + '.html">Open the class page →</a><h3>Bridges</h3>';
    if (c.before) h += '<a class="bref" href="bridge/s1-' + pad(c.before) + '.html"><small>Due at the start of this class</small>Bridge ' + c.before + ' →' + (c.beforeOk ? '' : '<em>not written yet</em>') + '</a>';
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

# ------------------------------------------------------------------ Labs and Sprints
def labs_page():
    o = S.head('Labs · PHYS 115', 'The lab guides of PHYS 115, by the class they belong to.', 1, css=('site.css',), body_class='listpage') + S.topbar(1, 'labs')
    o += ('<div class="wrap one"><header class="lab"><div class="eyebrow">PHYS 115 · Spring 2027</div><h1>Labs</h1>'
          '<p class="lede">The guide for each lab, by the class it belongs to. Each Bridge before a lab links its guide too.</p></header><main><ol class="labclasses">')
    for n in range(1, N + 1):
        labs = [l for l in labs_of(n) if S.lab_guide(l)]
        if not labs: continue
        o += (f'<li><p class="lc-h"><a href="../class/s1-{n:02d}.html"><b>Class {n}</b> <span>{S.short(D[n - 1])}</span></a> {esc(title_of(C[n - 1][0]))}</p>'
              f'<ul class="links">' + ''.join(lab_item(l) for l in labs) + '</ul></li>')
    o += (f'</ol><p class="allguides">Every lab guide, including the second semester’s, is in <a href="{esc(S.GUIDE_INDEX)}">the planetarium’s list of lab guides</a>.</p>'
          '</main></div></body></html>\n')
    S.write('labs/index.html', o)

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

def build():
    calendar()
    extra = class_pages()
    labs_page()
    sprints_page()
    return extra
