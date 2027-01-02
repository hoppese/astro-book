"""src/bridge_build.py: the PHYS 115 Bridges, bridge/ (called by build.py). Moved from astro-labs
planetarium/tools/guide/bridge_build.py on 2026-12-15 (its history is there, up to commit 3e1e8be).

  bridge/s1-NN.html   Bridge NN: after class NN of the Tuesday/Thursday schedule (course_data.TUTH), due at the start
                            of class NN+1 (2:30 p.m.). The same model as the Physics 1 Bridges (physics1-book/build.py,
                            Seth 2026-12-14/15): a header with After / Before / Due and the big question; two zones,
                            "Look back: Practice" (the class just held) and "Look ahead: Prepare" (the next class), with
                            the ovals "↑ Previous class" and "Next class ↓" between them; then "Memorize me".
  bridge/index.html         every Bridge of the term.
Pilot (2026-12-15): Bridges 1 to 3 are written; the rest are outlines from the schedule. The old MWF homework pages
are in the private course repository, archive/old-mwf-plan: they are the source for Bridges 4 to 27.

Source: pages/bridge/s1-NN.html, sections back, ahead, memorize (each opening with an <h2>; "Practice: topic",
"Prep: topic", "Memorize me"). House style (Seth): concise, never more than 2 sentences in a row before a list, a figure, a
sim or an equation (the build warns); extras in Dig deeper. Tags:
  <!--QUESTION:…-->            the big question, shown at the top
  <!--INSTEAD:on--> … <!--/INSTEAD-->   right after a VIDEO tag: a passage in place of that video; off brings the video's box back
                                (bridge_steps.passages; STEPS.md)
  <figure class="ix" data-ix="name">    an interactive figure: a book chapter's (book/ix/) or a Bridge's own (pages/bridge/ix.js)
  <!--SIM:folder?query-->       an astro-labs sim (the folder at the root of astro-labs, common.LABS). It loads by itself as the reader scrolls
                                to it, and its frame takes the sim's own height (same site), so nothing is cut off. The sims
                                carry their own name, so the frame has no title bar. An <ol class="steps"> right after it
                                sits beside it on a wide screen ("Try this"), under it otherwise.
  <!--FIG:name-->               a still drawing (goes in a <figure> with a <figcaption>): pages/bridge/figs/name.svg.html, or the
                                book's own pages/book/figs/name.svg.html
  <!--VIDEO:youtube-id|title-->  a video, loaded on request; 'todo' shows a marked "Video to come" space
  <!--OPENSTAX:2.1-->           a link (only a link) to that OpenStax Astronomy 2e section, set like Dig deeper
  <!--BOOK:id-->                a link to that chapter of the course's own book (book_data.CHAPTERS), set the same way
  <!--WRITTEN:NN-->             the week's written homework (bridge/written/s1-NN.html), at the end of Look back
                                NOT USED in astronomy (Seth, 2026-12-15): no weekly paper to grade; Bridges are the planetarium,
                                sims and auto-graded questions only, and the tests are the paper work. Kept in case that changes.
  <aside class="dig" data-title="…">…</aside>   Dig deeper, as in the lab guides (build.py dig_layout): in the right
                                margin on a wide screen, an ordinary fold on a phone.
Stepped Bridges (Seth, 2026-12-20; Bridges 1 to 7 so far): a <!--CHECKS ... --> block and <!--STEP:title--> markers make
the Bridge come one step at a time, with ungraded fill-in-the-blank reading checks (src/bridge_steps.py, bridge/steps.js;
the rules are in pages/bridge/STEPS.md).
Links to the planetarium and its lab guides are written as their public paths, "/astro-labs/planetarium/..." (common.fix_links).
The look: guide.css (the astronomy pages' colors, fonts and dark theme) plus bridge/bridge.css (the Bridge layout; its
source is pages/bridge/bridge.css).
"""
import hashlib, html, json, os, re, shutil
import tags, common as S
import bridge_steps, feedback
from schedule import TUTH
from mwf_plan import SEMESTERS
from book_data import CHAPTERS, SIMS
# Bridges that are study only: nothing is due and nothing counts. Bridge 16 would be due as the midterm starts (Seth, 2027-01-01).
# Keep as `graded: false` in intro-astronomy questions/bridges/.
def study_only(k): return S.SID == 's1' and k in (16,)

esc = html.escape
WD = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
ZONE = {'back': 'Look back: Practice', 'ahead': 'Look ahead: Prepare', 'memorize': 'Memorize me'}
BOOK_OF_DAY = {c_day: c for c in CHAPTERS if c['sem'] == S.SID for c_day in c['days']}   # MWF class number -> chapter
SIMS_SITE = S.SIMS_SITE

# Weekly Sprint. The board (board.sethhopper.com) runs a separate sprint for each course; the banner asks for the
# astronomy one (?course=astro), so it shows whenever astronomy has a sprint this week (or last week's can be practiced),
# whatever Physics 1 is doing. Play links to the drill when its address is known here; ?course=astro on it tells the
# drill which course's sprint to join (scaling is in both courses). ?board=http://localhost:PORT asks a local board on
# a local preview.
BOARD = 'https://board.sethhopper.com'
SPRINT_COURSE = 'astro'
# The astronomy games (the board's drill registry, intro-physics-i/board/src/drills.js, course 'astro'), with one line each
# for the Sprints page; scaling and graphs are shared with Physics 1.
DRILLS = [('moonphases', 'Moon phases', 'Where the Moon is for each phase, and when it is up in the sky.'),
          ('skymotion', 'Which way do the stars move?', 'Looking north, east, south or west: which way the stars turn through the night.'),
          ('astroformulas', 'Know your equations', 'Build the equations you know by heart, and name each one.'),
          ('constellations', 'Sky quiz: constellations', 'Name the constellation from its stars.'),
          ('brightstars', 'Sky quiz: bright stars', 'Name the brightest stars and find them in their constellations.'),
          ('starhop', 'Sky quiz: finding your way', 'Follow the signposts: from the Big Dipper, Cassiopeia or Orion to the star they point to.'),
          ('skyangles', 'Angles in the sky', 'Angles in the sky with a finger, a fist and a spread hand at arm’s length.'),
          ('sunpath', 'The Sun’s path through the year', 'The Sun’s path across the sky from Richmond, and how it moves through the year.'),
          ('planets', 'The planets', 'The planets in order, rocky and giant, and which ones can look like a crescent.'),
          ('ladder', 'The distance ladder', 'The rungs of the distance ladder in order: each one needs the ones below it.'),
          ('powersoften', 'Powers of ten', 'How big things are in powers of ten, from a person to the nearest star.'),
          ('astroratios', 'Ratios in the solar system', 'By what factor? Angles, parallax, light and gravity as the distance changes.')]
# Only games that are already on the public sims site get a Play link; the others say "coming soon" (the twelve new
# astronomy games were built on 2026-12-15 and wait for Seth's word to be published). Add an id here when its game is live.
LIVE_GAMES = {'scaling', 'graphs', 'moonphases', 'skymotion', 'astroformulas', 'constellations', 'brightstars', 'starhop',
              'skyangles', 'sunpath', 'planets', 'ladder', 'powersoften', 'astroratios'}   # the twelve astronomy games went public on 2026-12-15
ASTRO_SPRINTS = {d: SIMS_SITE + 'drills/' + d + '/?course=' + SPRINT_COURSE
                 for d in ['scaling', 'graphs'] + [x[0] for x in DRILLS] if d in LIVE_GAMES}

def day(d): return f'{WD[d.weekday()]}, {d.strftime("%B")} {d.day}'
def short(d): return f'{WD[d.weekday()][:3]} {d.strftime("%b")} {d.day}'
def title_of(blocks): return '; '.join(b[1] for b in blocks if b[0] != 'flex')

def still(here, name, k):
    """A still drawing (<!--FIG:name-->), from the Bridges' figs folder or the book's."""
    for d in ('bridge', 'book'):
        p = os.path.join(here, '..', 'pages', d, 'figs', name + '.svg.html')
        if os.path.exists(p): return open(p, encoding='utf8').read().strip()
    raise SystemExit(f'bridge {k}: no drawing named {name} in pages/bridge/figs or pages/book/figs')

def sim(sid, q=''):
    u = S.sim_url(sid, q)
    name = esc(SIMS.get(sid, sid))
    return (f'<figure class="card simf" data-src="{esc(u)}" data-title="{name}" style="--h:{FIT.get(sid + q, FIT.get(sid, 760))}px">'
            f'<div class="slot"><button type="button" class="load">Load {name}</button></div></figure>')

# a sim's height in px at a frame about 900 px wide, for the first paint only: the page then measures the sim itself
FIT = {'celestial-sphere': 670, 'moon-phases': 760}

def video(vid, title):
    u = f'https://www.youtube-nocookie.com/embed/{vid}'
    return (f'<figure class="card vidf" data-src="{esc(u)}" data-title="{esc(title)}"><div class="card-head"><b>▶ {esc(title)}</b><span class="sp"></span>'
            f'<a href="https://www.youtube.com/watch?v={esc(vid)}" target="_blank" rel="noopener">YouTube ↗</a></div>'
            '<div class="slot"><button type="button" class="load">Play the video here</button></div></figure>')

def video_todo(title):
    return (f'<figure class="card vidf vid-todo"><div class="card-head"><b>▶ {esc(title)}</b></div>'
            '<div class="slot"><span>Video to come</span></div></figure>')

def openstax(here, sec):
    u, t = tags.os_url(here, sec)
    return (f'<a class="txt" href="{esc(u)}" target="_blank" rel="noopener"><span class="dig-k">Textbook</span> '
            f'<span class="dig-t">OpenStax §{esc(sec)}{(" " + esc(t)) if t else ""}</span></a>')

def book(cid):
    c = next((c for c in CHAPTERS if c['id'] == cid), None)
    if not c: raise SystemExit(f'bridge: <!--BOOK:{cid}-->: no such chapter in book_data.py')
    return (f'<a class="txt" href="../book/{cid}.html"><span class="dig-k">The book</span> <span class="dig-t">{esc(c["title"])}</span></a>')

HOWTO = ('<aside class="dig" data-title="How to write these up"><p>For every problem: a sketch where it helps (with directions marked), '
         'the idea or equation you start from, the numbers with their units, and one line at the end saying why your answer is reasonable.</p></aside>')

def written_set(here, k, nn):
    """<!--WRITTEN:NN--> -> the week's written homework (bridge/written/s1-NN.html): the whole set on every Bridge of the
    week, as cards, one column for each class day; a click opens that problem under the cards. On Bridge k the column for
    a class not yet held is grayed, but its cards still open. Without the page's script every problem shows in full.
    Problems only: no solutions on this public site. (physics1-book build.py, written_set; Seth 2026-12-15.)"""
    f = os.path.join(here, 'bridge', 'written', f'{S.SID}-{nn}.html')
    if not os.path.exists(f): raise SystemExit(f'bridge {k}: <!--WRITTEN:{nn}-->: no file {f}')
    t = re.sub(r'^\s*<!--.*?-->', '', open(f, encoding='utf8').read(), flags=re.S).strip()
    m = re.match(r'<div class="written" data-set="(\d+)" data-due="([^"]*)" data-points="(\d*)">', t)
    cols, views, later = '', '', []
    for b, dname, rest in re.findall(r'<div class="wpart" data-bridge="(\d+)" data-day="(\w+)">(.*?)(?=<div class="wpart"|</div>\s*</div>\s*$)', t, re.S):
        late = int(b) > k
        if late: later.append(dname)
        cols += f'<div class="wcol{" later" if late else ""}"><p class="wcol-h"><b>After {dname}’s class</b>{" <span>not yet</span>" if late else ""}</p>'
        for body in re.findall(r'<article class="wprob">(.*?)</article>', rest, re.S):
            h = re.search(r'<h4>Problem (\d+)\.\s*(.*?)\s*(?:<span>(.*?)</span>)?</h4>', body, re.S)
            n, title, pp = h.group(1), h.group(2), h.group(3) or ''
            cols += (f'<button type="button" class="wcard" data-p="{n}" aria-expanded="false" aria-controls="wp-{n}"><small>Problem {n}</small>'
                     f'<b>{title}</b>{f"<span>{pp}</span>" if pp else ""}</button>')
            note = f'<p class="wnote">This one is for after {dname}’s class. You can start it now if you like.</p>' if late else ''
            views += f'<article class="wprob" id="wp-{n}">{body.strip()}{note}</article>'
        cols += '</div>'
    note = (' The grayed problems are for after ' + ' and '.join(f'{x}’s' for x in later) + ' class.' if later else ' Every problem is open now.')
    pts = f': {m.group(3)} points for the whole set' if m.group(3) else ''
    return (f'<div class="written"><h3 id="written">Written homework {m.group(1)}</h3><p class="moodle-note">Due <b>{esc(m.group(2))}</b>, on paper or as a PDF{pts}. '
            f'Choose a problem to read it.{note}</p>{HOWTO}<div class="wgrid">{cols}</div><div class="wview">{views}</div></div>')

def lint(k, body):
    """Seth's rule: never more than 2 sentences in a row before a list, a figure, a sim or an equation (4 inside Dig
    deeper); every page ends with Memorize me."""
    out = []
    def check(text, most, where):
        for m in re.finditer(r'<p(?: class="[^"]*")?>(.*?)</p>', text, re.S):
            for run in re.split(r'\\\(.*?\\\)|\\\[.*?\\\]', m.group(1), flags=re.S):
                n = len(re.findall(r'[.?!](?:\s|$)', re.sub(r'<[^>]+>', '', run)))
                if n > most: out.append(f'  bridge {k}: {n} sentences in a row{where}: "{re.sub("<[^>]+>", "", run).strip()[:70]}…"')
    dig = re.compile(r'<aside class="dig"[^>]*>(.*?)</aside>', re.S)
    check(dig.sub('', body), 2, '')
    for d in dig.finditer(body): check(d.group(1), 4, ' (in Dig deeper)')
    if 'id="memorize"' not in body: out.append(f'  bridge {k}: no Memorize me section')
    if re.search(r'\bover\b', re.sub(r'<[^>]+>', ' ', body)): out.append(f'  bridge {k}: "over" (say "divided by" for a ratio): check each use')
    if '÷' in body: out.append(f'  bridge {k}: a ÷ sign (write a stacked fraction)')
    return out

PREFIX = re.compile(r'^\s*(Look back|Look ahead)?\s*:?\s*(Practice|Prepare|Prep|Memorize me)\s*:?\s*', re.I)
def topic(t):
    t = PREFIX.sub('', t).strip()
    return t[:1].upper() + t[1:]

def zones(body, labels):
    """Each zone opens with its name, large, and which class it is about; under it the section's heading is the topic only."""
    def one(m):
        z, t = m.group(2), topic(m.group(3))
        return (m.group(1) + f'<p class="zone-k"><b>{ZONE[z]}</b> <span>{esc(labels[z])}</span></p>'
                + (f'<h2>{t}</h2>' if t else f'<h2 class="vh">{ZONE[z]}</h2>'))
    return re.sub(r'(<section id="(back|ahead|memorize)">)\s*<h2>(.*?)</h2>', one, body, flags=re.S)

def toc_html(toc):
    rows = ''
    for a, t in toc:
        z = ZONE.get(a)
        rows += (f'<a class="toc-z z-{a}" href="#{a}"><b>{z}</b><span>{topic(t) or "Know these by heart"}</span></a>' if z else f'<a href="#{a}">{t}</a>')
    return f'<nav class="btoc" aria-label="On this page"><b class="btoc-h">On this page</b>{rows}</nav>'

JS = r'''<script>
// Written homework: the problems are cards; a click opens that problem under the cards, another click closes it.
document.querySelectorAll('.written').forEach((w) => {
  w.classList.add('js');
  w.addEventListener('click', (e) => {
    const c = e.target.closest('.wcard'); if (!c) return;
    const was = c.getAttribute('aria-expanded') === 'true';
    w.querySelectorAll('.wcard').forEach((x) => x.setAttribute('aria-expanded', 'false'));
    w.querySelectorAll('.wprob').forEach((x) => x.classList.remove('open'));
    if (was) return;
    c.setAttribute('aria-expanded', 'true');
    const a = w.querySelector('#wp-' + c.dataset.p); a.classList.add('open');
    if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([a]).catch(() => {});
    const r = a.getBoundingClientRect(); if (r.top > innerHeight * 0.7) a.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  });
});
document.addEventListener('click', (e) => {
  const b = e.target.closest('button.load'); if (!b) return;
  const f = b.closest('figure.card'), ifr = document.createElement('iframe');
  ifr.src = f.dataset.src; ifr.title = f.dataset.title || ''; ifr.allowFullscreen = true;
  if (f.classList.contains('simf')) ifr.addEventListener('load', () => fit(f, ifr));
  f.querySelector('.slot').replaceChildren(ifr);
});
// A sim's frame takes the height of the sim's own card (same site only), so nothing is cut off and no empty band is left;
// the sims rearrange and get taller when narrow, so it is measured again whenever the sim changes size.
function fit(fig, ifr) {
  const measure = () => {
    let d; try { d = ifr.contentDocument; } catch (e) { return; } if (!d || !d.body) return;
    const W = ifr.clientWidth;
    const cards = [...d.body.querySelectorAll('div')].filter((e) => parseFloat(getComputedStyle(e).borderTopLeftRadius) >= 10 && e.getBoundingClientRect().width > W * 0.6);
    const r = (cards.length ? cards.map((e) => e.getBoundingClientRect()).sort((a, b) => b.width * b.height - a.width * a.height)[0] : d.body.getBoundingClientRect());
    fig.style.setProperty('--h', Math.ceil(r.bottom + Math.max(r.top, 0)) + 'px');
  };
  measure(); setTimeout(measure, 800);
  try { new ResizeObserver(measure).observe(ifr.contentDocument.body); } catch (e) {}
}
// a sim loads by itself a little before it scrolls into view, one at a time as the reader gets there
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return; io.unobserve(e.target);
    const b = e.target.querySelector('button.load'); if (b) b.click();
  }), { rootMargin: '500px 0px' });
  document.querySelectorAll('figure.card.simf').forEach((f) => io.observe(f));
}
// a formula wider than the text (a phone) is set a little smaller, down to 80%; if it is still too wide it scrolls in a box
// of its own, and says so, so the page itself never slides sideways. Measured again when a step opens or the phone turns.
function fitMaths() {
  if (window.mjwOpen) mjwOpen();      // out of the gray loading bars first: a bar is narrow, and is not the room there is
  document.querySelectorAll('main mjx-container').forEach((c) => {
    let p = c.parentElement; while (p && /^inline/.test(getComputedStyle(p).display)) p = p.parentElement;
    const cs = p && getComputedStyle(p), room = p ? p.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) : 0, m = c.querySelector('mjx-math');
    if (!m || room <= 0) return;      // in a step that is not open
    const own = c.dataset.pct || (c.dataset.pct = parseFloat(c.style.fontSize) || 100), width = () => m.getBoundingClientRect().width;
    c.style.fontSize = own + '%';
    if (width() > room + 0.5) c.style.fontSize = Math.round(own * Math.max(0.8, room / width() * 0.99)) + '%';
    const wide = width() > room + 0.5, cue = c.nextElementSibling && c.nextElementSibling.classList.contains('m-cue') ? c.nextElementSibling : null;
    c.classList.toggle('m-wide', wide);
    if (wide && !cue) { const s = document.createElement('span'); s.className = 'm-cue'; s.setAttribute('aria-hidden', 'true'); s.textContent = 'swipe the formula for the rest ↔'; c.after(s); }
    else if (!wide && cue) cue.remove();
  });
}
addEventListener('load', () => {
  const ready = window.MathJax && MathJax.startup && MathJax.startup.promise; if (!ready) return;
  ready.then(() => { let t = 0; fitMaths(); try { new ResizeObserver(() => { clearTimeout(t); t = setTimeout(fitMaths, 60); }).observe(document.querySelector('main')); document.fonts.addEventListener('loadingdone', fitMaths); } catch (e) {} });
});
</script>'''

SPRINT_JS = r'''<script>
(function () {
  var B = %s, PLAY = %s, COURSE = %s;
  try { var q = new URLSearchParams(location.search).get('board');
    if (q && /^(localhost|127\.0\.0\.1)$/.test(location.hostname) && /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(q)) B = q; } catch (e) {}
  var banner = document.getElementById('sprint-banner'); if (!banner) return;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function closes(iso) {
    var d = new Date(iso), f = function (o) { return new Intl.DateTimeFormat('en-US', Object.assign({ timeZone: 'America/New_York' }, o)).format(d); };
    var h = +f({ hour: 'numeric', hour12: false }) %% 24, m = +f({ minute: 'numeric' });
    return f({ weekday: 'long' }) + ' ' + (h %% 12 || 12) + (m ? ':' + (m < 10 ? '0' : '') + m : '') + (h < 12 ? ' a.m.' : ' p.m.');
  }
  var ctl = window.AbortController ? new AbortController() : null;
  setTimeout(function () { if (ctl) ctl.abort(); }, 4000);
  fetch(B + '/api/now?course=' + encodeURIComponent(COURSE), ctl ? { signal: ctl.signal } : {}).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
    if (!d || !d.event || !(d.open || d.practice) || !d.event.title) return;
    if (d.event.course !== COURSE) return;   // (a board from before courses sends no course: its sprint is Physics 1's)
    var e = d.event, open = !!d.open, when = open && e.closes ? 'closes ' + closes(e.closes) : '', play = PLAY[e.drill];
    banner.innerHTML = '<span>This week’s Weekly Sprint: <b>' + esc(e.title) + '</b>' + (open ? (when ? ' · ' + when : '') : ' closed. Practice it any time') + (open && when ? '' : '.') + '</span>' +
      (play ? ' <a href="' + esc(play) + '" target="_blank" rel="noopener">Play</a>' : '');
    banner.hidden = false;
  }).catch(function () {});
})();
</script>''' % (json.dumps(BOARD), json.dumps(ASTRO_SPRINTS), json.dumps(SPRINT_COURSE))

def ix_scripts(page, k):
    """The interactive figures of a Bridge (<figure class="ix" data-ix="name">): the module that defines each name, a chapter's of
    the book (book/ix/) or the Bridges' own (pages/bridge/ix.js, copied to bridge/ix.js; names 'bridge-...'), loaded on that page only."""
    names = set(re.findall(r'data-ix="([\w-]+)"', page))
    if not names: return page
    mods = {'../book/ix/' + f: os.path.join(S.ROOT, 'book', 'ix', f) for f in sorted(os.listdir(os.path.join(S.ROOT, 'book', 'ix'))) if f != 'kit.js'}
    mods['ix.js'] = os.path.join(S.PAGES, 'bridge', 'ix.js')
    need = []
    for n in sorted(names):
        hit = [u for u, p in mods.items() if re.search(r"define\(\s*'" + re.escape(n) + "'", open(p, encoding='utf8').read())]
        if len(hit) != 1: raise SystemExit(f'bridge {k}: the interactive figure "{n}" is defined in {len(hit)} modules (needs 1)')
        if hit[0] not in need: need.append(hit[0])
    v = lambda p: hashlib.md5(open(os.path.join(S.ROOT, p), 'rb').read()).hexdigest()[:8]
    imap = json.dumps({'imports': {f'../{p}': f'../{p}?v={v(p)}' for p in ('guide.js', 'bodies.js', 'book/ix/kit.js')}})
    tags_ = ''.join(f'<script type="module" src="{u}?v={hashlib.md5(open(mods[u], "rb").read()).hexdigest()[:8]}"></script>' for u in need)
    return page.replace('</head>', f'<script type="importmap">{imap}</script></head>', 1).replace('</body>', tags_ + '</body>', 1)

def build(here, moodle=None):
    """here: the folder of the tags' data (src/). Sources: pages/bridge/; output: bridge/."""
    src_dir, out = os.path.join(S.PAGES, 'bridge'), os.path.join(S.ROOT, 'bridge')
    os.makedirs(out, exist_ok=True)
    moodle = moodle or {}
    shutil.copy(os.path.join(src_dir, 'bridge.css'), os.path.join(out, 'bridge.css'))
    for f in ('steps.js', 'feedback.js', 'ix.js'): shutil.copy(os.path.join(src_dir, f), os.path.join(out, f))
    dig_layout = S.dig_layout
    def page_head(t, d): return S.head(t, d, 1, css=('bridge/bridge.css',), body_class='bridge', math=True).replace('</head>', S.calculator(), 1)
    band = S.topbar(1, 'bridges')
    C, D = TUTH['classes'], TUTH['dates']
    n_br, written, warns, wanted, later, step_report = len(C) - 1, 0, [], [], [], []
    old = SEMESTERS[TUTH.get('plan', 0)]['days']
    for i in range(n_br):
        k = i + 1
        (blk, srcs), (nblk, nsrcs), d, nd = C[i], C[i + 1], D[i], D[i + 1]
        src = os.path.join(src_dir, f'{S.SID}-{k:02d}.html')
        question, stepped, fb = '', None, ''
        if os.path.exists(src):
            body = open(src, encoding='utf8').read(); written += 1
            qm = re.search(r'<!--QUESTION:(.*?)-->', body, re.S); question = qm.group(1).strip() if qm else ''
            body = re.sub(r'<!--QUESTION:.*?-->', '', body, flags=re.S)
            if body.lstrip().startswith('<!--') and not re.match(r'\s*<!--\s*(SIM|VIDEO|OPENSTAX|BOOK|WRITTEN)', body): body = body[body.index('-->') + 3:]
            body, cut = bridge_steps.passages(body, k); later.extend(f'Bridge {k}: {t}' for t in cut)
            body, checks = bridge_steps.parse_checks(body, k)
            warns.extend(lint(k, body))
            if checks:   # a stepped Bridge (pages/bridge/STEPS.md): the checks into the text, then the steps
                body = bridge_steps.place_checks(body, checks, k)
                body, titles = bridge_steps.make_steps(body, k)
                stepped = (len(titles), len(checks), sum(1 for c in checks if c.get('tryit')))
                step_report.append(f'bridge {k}: {len(titles)} steps, {len(checks)} checks ({stepped[2]} try-it)')
            else: body = re.sub(r'<!--STEP:.*?-->\s*', '', body, flags=re.S)
            body = S.fix_links(body)
            body = re.sub(r'<!--WRITTEN:(\d\d)-->', lambda m: written_set(here, k, m.group(1)), body)
            body = re.sub(r'<!--FIG:([\w-]+)-->', lambda m: still(here, m.group(1), k), body)
            body = re.sub(r'<!--SIM:([\w-]+)(\?[^>]*?)?-->', lambda m: sim(m.group(1), m.group(2) or ''), body)
            body = re.sub(r'(<figure class="card simf".*?</figure>)\s*(<ol class="steps">.*?</ol>)',
                          lambda m: '<div class="sim-pair">' + m.group(1) + '<div class="sim-steps"><b class="dig-k">Try this</b>' + m.group(2).replace('<ol class="steps">', '<ol>', 1) + '</div></div>', body, flags=re.S)
            body = re.sub(r'<!--OPENSTAX:([\d.]+)-->', lambda m: openstax(here, m.group(1)), body)
            body = re.sub(r'<!--BOOK:([\w-]+)-->', lambda m: book(m.group(1)), body)
            for vid, vt in re.findall(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->', body):
                if vid == 'todo': wanted.append(f'Bridge {k}: {vt}')
            body = re.sub(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->', lambda m: tags.video_place(f'{S.SID}-{k:02d}', m.group(2), video_todo(m.group(2)), video) if m.group(1) == 'todo' else video(m.group(1), m.group(2)), body)
            if 'class="dig"' in body: body = dig_layout(body, f'bridge {k}')
            toc = re.findall(r'<section id="([^"]+)">\s*<h2>(.*?)</h2>', body)
            body = zones(body, {'back': f'what we did in class {k}, {day(d)}', 'ahead': f'for class {k + 1}, {day(nd)}', 'memorize': 'know these by heart'})
            if stepped:   # the last Bridge before the midterm and before the final: the module's feedback, a last step of its own (src/feedback.py)
                fb = feedback.section(TUTH, k, stepped[0] + 1)
                if fb: body = body.rstrip() + fb
        else:
            # an outline from the schedule until the Bridge is written: what class k+1 is, and where to read ahead
            chs = []
            for s in nsrcs:
                c = BOOK_OF_DAY.get(s) if isinstance(s, int) else None
                if c and c not in chs: chs.append(c)
            rd = []
            for s in nsrcs:
                if isinstance(s, int):
                    for r in old[s - 1][2]:
                        if r[0].isdigit() and r not in rd: rd.append(r)
            body = ('<section id="outline"><div class="outline-note"><b>This Bridge is not written yet.</b> '
                    'Until it is, here is what the next class is about.</div><ul class="outline-list">'
                    + ''.join(f'<li>Next class: <b>{esc(b[1])}</b>{(" (" + esc(b[2]) + ")") if b[2] else ""}</li>' for b in nblk if b[0] != 'flex')
                    + f'<li>The class page: <a href="../class/{S.SID}-{k + 1:02d}.html">Class {k + 1}, {day(nd)}</a></li>'
                    + ''.join(f'<li>The book: <a href="../book/{c["id"]}.html">{esc(c["title"])}</a></li>' for c in chs)
                    + (('<li>OpenStax <i>Astronomy 2e</i>: ' + ', '.join(f'<a href="{esc(tags.os_url(here, r.split("-")[0])[0])}" target="_blank" rel="noopener">§{esc(r)}</a>' for r in rd) + '</li>') if rd else '')
                    + '</ul></section>')
            toc = []
        cm = moodle.get(f's1-bridge{k:02d}')
        go = f'<a class="hw-go" href="{esc(cm)}" target="_blank" rel="noopener">Open the Bridge {k} quiz on Moodle ↗</a>' if cm else ''
        prev_ = f'<a href="{S.SID}-{k - 1:02d}.html">‹ Bridge {k - 1}</a>' if k > 1 else '<span></span>'
        next_ = f'<a href="{S.SID}-{k + 1:02d}.html">Bridge {k + 1} ›</a>' if k < n_br else '<span></span>'
        o = page_head(f'Bridge {k} · {S.COURSE}', f'After {title_of(blk)}, before {title_of(nblk)}.') + band
        o += ('<header class="btop"><div class="in"><div class="eyebrow">' + S.COURSE + ' · ' + esc(TUTH['term']) + '</div>'
              f'<h1>Bridge {k}</h1><dl class="facts"><dt>After</dt><dd><a href="../class/{S.SID}-{k:02d}.html">{esc(title_of(blk))}</a> ({day(d)})</dd>'
              f'<dt>Before</dt><dd><a href="../class/{S.SID}-{k + 1:02d}.html">{esc(title_of(nblk))}</a></dd>' + (f'<dt>Graded?</dt><dd><b>No. Study for the midterm: nothing is due.</b></dd></dl>' if study_only(k) else f'<dt>Due</dt><dd><b>{day(nd)}, at the start of class ({TUTH["time"]})</b></dd></dl>')
              + (f'<p class="bigq"><b>The question</b> {question}</p>' if question else '') + f'<span class="qslot"></span>{go}</div></header>')
        o += (f'<main class="in"{f" data-steps=\"{S.SID}-{k:02d}\"" if stepped else ""}><p class="sprint-banner" id="sprint-banner" hidden></p>' + (toc_html(toc) if toc else ''))
        o += body + f'<p class="bnav">{prev_}<a href="{S.INDEX["bridges"].split("/")[-1]}">All Bridges</a>{next_}</p></main>{JS}{SPRINT_JS}'
        o += (f'<script src="steps.js?v={S.ver("bridge/steps.js")}"></script>' if stepped else '') + (feedback.script(S.ver('bridge/feedback.js')) if fb else '') + '</body></html>\n'
        S.write(f'bridge/{S.SID}-{k:02d}.html', S.glossary(tags.watch(ix_scripts(o, k)), f'Bridge {k}'))
    # the list of Bridges
    o = page_head(f'Bridges · {S.COURSE}', f'{S.COURSE} Bridges, one between each pair of classes.') + band
    o += ('<header class="btop"><div class="in"><div class="eyebrow">' + S.COURSE + ' · ' + esc(TUTH['term']) + '</div><h1>Bridges</h1>'
          '<p class="muted">One Bridge between each pair of classes, due at the start of the next one (Tuesdays and Thursdays, 2:30 p.m.).</p></div></header><main class="in"><ol class="blist">')
    for i in range(n_br):
        k = i + 1; ok = os.path.exists(os.path.join(src_dir, f'{S.SID}-{k:02d}.html'))
        o += (f'<li><a href="{S.SID}-{k:02d}.html"><b>Bridge {k}</b> <span>after {esc(title_of(C[i][0]))}</span> '
              f'<small>{"study, not graded" if study_only(k) else "due " + short(D[i + 1])}{"" if ok else " · not written yet"}</small></a></li>')
    o += '</ol></main></body></html>\n'
    S.write(S.INDEX['bridges'], o)
    if step_report: print('  stepped Bridges (pages/bridge/STEPS.md):\n    ' + '\n    '.join(step_report))
    if wanted: print('  bridge videos wanted:\n    ' + '\n    '.join(wanted))
    if later: print('  videos kept for later, a passage in their place (<!--INSTEAD:on-->):\n    ' + '\n    '.join(later))
    if warns: print('  BRIDGE STYLE:\n' + '\n'.join(warns))
    return n_br, written
