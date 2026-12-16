"""src/book_build.py: the PHYS 115 book, book/ (called by build.py). Moved from astro-labs planetarium/tools/guide/
(2026-12-15; history there up to commit 3e1e8be). In this repository: sources pages/book/, figures pages/book/figs/, the
chapters' interactive figures book/ix/, and the shared kit at the root (guide.js, bodies.js, guide.css).

  book/index.html   both semesters' chapters
  book/<id>.html    one chapter: pages/book/<id>.html (a header comment, then <section id> blocks each starting
                          with an <h2>) when written, else an outline; then, from the schedule, the chapter's place in the
                          course: its classes, homework pages, planetarium labs and guides, sims, what is due, the reading.
THE STANDARD for a chapter (shape, length, accuracy, notation, figures) is pages/book/BOOK.md. In short, each chapter
owns three things, so writers working at the same time never edit the same file:
  pages/book/<id>.html       the text
  pages/book/figs/<id>.py    its still figures (optional): writes figs/<id>-<name>.svg.html with bookfig.py; the
                                   build runs it when it is newer than its figures
  book/ix/<id>.js            its interactive figures (optional): define('<id>-<name>', {...}) with ./ix/kit.js; the
                                   build loads it on that chapter only, with a version on its URL
Shared and frozen (writers do not edit): this file, book/ix/kit.js, pages/book/figs/bookfig.py, guide.css,
bodies.*, guide.js, tags.py.

In a chapter source:
  <!--FIG:<id>-name-->                 a still figure from the chapter's own script (figs/<id>-name.svg.html); a lab
                                       guide's figure (tools/guide/<name>.svg.html) may be reused by its name
  <figure class="ix" data-ix="<id>-name">  an interactive figure from book/ix/<id>.js (or a lab guide's, from guide.js)
  <aside class="dig" data-title="...">  a "Dig deeper" fold, right after what it belongs to (as in the lab guides: the
                                       build's dig_layout puts it in the side column on a wide screen)
  <a href="os:19.2">...</a>            a link to an OpenStax Astronomy 2e section (the build writes the address)
  \\( ... \\), \\[ ... \\]                 equations in LaTeX (MathJax), as on the homework pages
  <section id="check">                 Check yourself: prompts to explain or predict, no answers
  <section id="memorize">              Memorize me (as on the homework pages)
  <!--SIM:folder-->, <!--VIDEO:id|title-->   a sim card, a video (tags.py)
  Older forms still built: <details class="deeper"> (a fold in the text column), <details class="check"> (a question with its
  answer folded: not used in new chapters), <!--OPENSTAX:4.5|Subsection--> (OpenStax's page in a frame: not used in new
  chapters; links only).
The header comment's line "question: ..." (the big question the chapter serves) is shown under the title.
Lint (written chapters only; warnings, not errors): main-column words over 1,100; a ÷; a dash next to a number; an
interactive or figure that does not exist; an interactive named without its chapter's prefix; no Check yourself or
Memorize me; a check question with an answer; an embedded OpenStax page.
Public site: no quiz or test questions, no lab answers. The text is original; OpenStax is linked, never copied (its terms
forbid feeding it to generative AI).
"""
import glob, hashlib, html, os, re, subprocess, sys
from book_data import CHAPTERS, SIMS
from mwf_plan import SEMESTERS
from schedule import TUTH
import tags, common as S

OPENSTAX = 'https://openstax.org/books/astronomy-2e/pages/1-introduction'
esc = html.escape
WORDS_MAX = 1100


def run_figs(here, cid):
    """Run pages/book/figs/<cid>.py when it, the helper or the kit is newer than the newest of its figures."""
    figs = os.path.join(S.PAGES, 'book', 'figs')
    script = os.path.join(figs, cid + '.py')
    if not os.path.exists(script): return
    outs = glob.glob(os.path.join(figs, cid + '-*.svg.html'))
    deps = [script, os.path.join(figs, 'bookfig.py'), os.path.join(here, 'bodies.py'), os.path.join(here, 'chartkit.py'),
            os.path.join(S.ROOT, 'bodies.js')]
    if outs and max(os.path.getmtime(d) for d in deps if os.path.exists(d)) <= max(os.path.getmtime(o) for o in outs): return
    r = subprocess.run([sys.executable, script], cwd=figs, capture_output=True, text=True)
    if r.returncode: print(f'  warning: book {cid}: figs/{cid}.py failed: ' + (r.stderr.strip().splitlines() or ['?'])[-1])


def main_words(body):
    """The words a student reads in the main column: not the Dig deeper folds, the figures' no-JavaScript text, Check
    yourself or Memorize me."""
    b = re.sub(r'<aside class="dig".*?</aside>', ' ', body, flags=re.S)
    b = re.sub(r'<details class="deeper".*?</details>', ' ', b, flags=re.S)
    b = re.sub(r'<div class="ix-fallback">.*?</div>', ' ', b, flags=re.S)
    b = re.sub(r'<section id="(check|memorize)">.*?</section>', ' ', b, flags=re.S)
    b = re.sub(r'<!--.*?-->', ' ', b, flags=re.S)
    b = re.sub(r'\\\[.*?\\\]', ' eq ', b, flags=re.S)
    b = html.unescape(re.sub(r'<[^>]+>', ' ', b))
    return len(re.findall(r'[^\s]*\w[^\s]*', b))


def lint(cid, body, ix_names, fig_ok):
    out = []
    w = main_words(body)
    if w > WORDS_MAX: out.append(f'{w} words in the main column (the standard: 600 to 1,000; move extras into Dig deeper folds)')
    text = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<!--.*?-->', ' ', body, flags=re.S)))
    if '÷' in text: out.append('a ÷ sign (fractions are stacked: \\dfrac{a}{b})')
    m = re.search(r'\d\s*—|—\s*[\d−]', text)
    if m: out.append(f'a dash next to a number: "…{text[max(0, m.start() - 20):m.end() + 12].strip()}…"')
    for n in re.findall(r'data-ix="([^"]+)"', body):
        if n not in ix_names: out.append(f'interactive "{n}": not defined (book/ix/{cid}.js or guide.js)')
    for n in re.findall(r'<!--FIG:([\w-]+)-->', body):
        if not fig_ok(n): out.append(f'figure "{n}": no pages/book/figs/{n}.svg.html (nor a lab guide figure of that name)')
    if 'id="check"' not in body: out.append('no Check yourself section (<section id="check">)')
    if 'id="memorize"' not in body: out.append('no Memorize me section (<section id="memorize">)')
    if '<details class="check"' in body: out.append('a <details class="check"> question with its answer: Check yourself gives no answers')
    if '<!--OPENSTAX:' in body: out.append('an embedded OpenStax page: link instead (<a href="os:19.2">)')
    return out


def build(here):
    """here: src/ (the OpenStax table of contents, the figure kit). Writes book/."""
    src_dir, out = os.path.join(S.PAGES, 'book'), os.path.join(S.ROOT, 'book')
    figs_dir, ix_dir = os.path.join(src_dir, 'figs'), os.path.join(out, 'ix')
    os.makedirs(out, exist_ok=True)
    sem = {x['id']: x for x in SEMESTERS}
    page_head = lambda t, d: S.head(t, d, 1, math=True)
    band = S.topbar(1, 'book')
    sim_card = tags.sim_card
    os_url = lambda sec, part=None: tags.os_url(here, sec, part)
    # this term's classes (schedule.TUTH) that draw on each class of the old MWF plan of semester 1
    T_OF = {}
    for n, (blocks, srcs) in enumerate(TUTH['classes'], 1):
        for x in srcs:
            if isinstance(x, int): T_OF.setdefault(x, []).append(n)

    def lab_li(lid):
        t = esc(S.lab_title(lid)); g = S.lab_guide(lid); p = S.lab_in_planetarium(lid)
        if p: return f'<li><a href="{esc(p)}" target="_blank" rel="noopener">{t}</a>' + (f' · <a href="{esc(g)}">guide</a>' if g else '') + '</li>'
        return f'<li><a href="{esc(g)}">{t}</a></li>' if g else f'<li>{t}</li>'

    # Versions on the scripts' URLs, so an edit is never hidden by a cached copy (see the import map).
    v = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
    JSV = v(os.path.join(out, 'book.js'))
    IMAP = ('<script type="importmap">{"imports": {' + f'"../guide.js": "../guide.js?v={v(os.path.join(S.ROOT, "guide.js"))}", '
            f'"../bodies.js": "../bodies.js?v={v(os.path.join(S.ROOT, "bodies.js"))}", "./ix/kit.js": "./ix/kit.js?v={v(os.path.join(ix_dir, "kit.js"))}"' + '}}</script>')
    GUIDE_W = set(re.findall(r"W\['([\w-]+)'\]", open(os.path.join(S.ROOT, 'guide.js'), encoding='utf8').read()))
    fig_ok = lambda n: os.path.exists(os.path.join(figs_dir, n + '.svg.html'))
    ids = {x['id'] for x in CHAPTERS}

    def links(body):
        """Chapter links stay; any other "<name>.html" is a lab guide in astro-labs (common.fix_links)."""
        keep = {}
        def hide(m):
            if m.group(1) in ids or m.group(1) == 'index': keep[f'\0{len(keep)}\0'] = m.group(0); return f'\0{len(keep) - 1}\0'
            return m.group(0)
        body = re.sub(r'href="([a-z0-9-]+)\.html(#[\w-]+)?"', hide, body)
        body = S.fix_links(body)
        for k_, v_ in keep.items(): body = body.replace(k_, v_)
        return body

    chs = list(CHAPTERS)
    written, wanted, counts, first = 0, [], [], {}
    for k, c in enumerate(chs):
        s = sem[c['sem']]
        n_in_sem = [x['id'] for x in chs if x['sem'] == c['sem']].index(c['id']) + 1
        src = os.path.join(src_dir, c['id'] + '.html')
        body, meta = '', {}
        if os.path.exists(src):
            raw = open(src, encoding='utf8').read()
            if raw.lstrip().startswith('<!--'):
                meta = dict(re.findall(r'^\s*(\w+):\s*(.+)$', raw[raw.index('<!--') + 4:raw.index('-->')], re.M))
                body = raw[raw.index('-->') + 3:]
            else: body = raw
            written += 1
            run_figs(here, c['id'])
        mod = os.path.join(ix_dir, c['id'] + '.js')
        mod_src = open(mod, encoding='utf8').read() if os.path.exists(mod) else ''
        defined = set(re.findall(r"define\(\s*'([\w-]+)'", mod_src))
        if body:
            for n in sorted(defined):
                if not n.startswith(c['id'] + '-'): print(f'  warning: book {c["id"]}: interactive "{n}" in ix/{c["id"]}.js must be named "{c["id"]}-…"')
                elif n in GUIDE_W: print(f'  warning: book {c["id"]}: interactive "{n}" has the name of a lab guide widget')
            for w_ in lint(c['id'], body, defined | GUIDE_W, fig_ok): print(f'  warning: book {c["id"]}: {w_}')
            counts.append(f'{c["id"]} {main_words(body)}')
        def fig(m):
            n = m.group(1); p = os.path.join(figs_dir, n + '.svg.html')
            if os.path.exists(p): return open(p, encoding='utf8').read()
            return f'<p class="sketch-note">[figure {esc(n)} to come]</p>'
        body = re.sub(r'<!--FIG:([\w-]+)-->', fig, body)
        body = tags.expand(here, body, c['id'], wanted)
        body = links(body)
        body = re.sub(r'<a href="os:([\d.]+)"', lambda m: f'<a href="{esc(os_url(m.group(1))[0])}" target="_blank" rel="noopener" class="os"', body)
        if not body:
            body = ('<section id="outline"><h2>This chapter is not written yet</h2>'
                    f'<p class="sketch-note">Its question: {esc(c["lede"])} Until it is written, use the classes, labs, sims and reading below.</p></section>')
        dig = 'class="dig"' in body
        if dig: body = S.dig_layout(body, 'book ' + c['id'])

        # the chapter in the course
        old = [s['days'][d - 1] for d in c['days']]
        labs = [l for o in old for l in o[4] if not l.startswith('new:')]
        parts = ['<section id="course"><h2>This chapter in the course</h2>']
        if c['sem'] == 's1':
            ns = sorted({n for d in c['days'] for n in T_OF.get(d, [])})
            if ns: first[c['id']] = TUTH['dates'][ns[0] - 1]
            parts.append('<h3>Classes</h3><ul class="bk-days">' + (''.join(
                f'<li><a href="../class/s1-{n:02d}.html">Class {n}, {S.short(TUTH["dates"][n - 1])}: {esc(title_of(TUTH["classes"][n - 1][0]))}</a></li>' for n in ns)
                or '<li>Not on this term’s calendar.</li>') + '</ul>')
        else:
            parts.append(f'<p class="sketch-note">This chapter belongs to the second semester, {esc(s["name"].split(": ")[-1].lower())} ({esc(s["term"])}).</p>')
        pl = [l for l in dict.fromkeys(labs) if not S.BY_LAB.get(l, {}).get('scope')]
        if pl: parts.append('<h3>In the planetarium</h3><ul class="bk-labs">' + ''.join(lab_li(l) for l in pl) + '</ul>')
        tel = [l for l in dict.fromkeys(labs) if S.BY_LAB.get(l, {}).get('scope')]
        if tel: parts.append('<h3>With the telescopes</h3><ul class="bk-labs">' + ''.join(lab_li(l) for l in tel) + '</ul>')
        if c['sims'] and 'data-sim=' not in body:
            parts.append('<h3>Sims</h3>' + ''.join(sim_card(x) for x in c['sims']))
        elif c['sims']:
            rest = [x for x in c['sims'] if f'data-sim="{esc(S.sim_url(x))}"' not in body]
            if rest: parts.append('<h3>More sims</h3>' + ''.join(sim_card(x) for x in rest))
        def os_link(o):
            if not o[0].isdigit(): return esc(o)
            u, t = os_url(o.split('-')[0])
            return f'<a href="{esc(u)}" target="_blank" rel="noopener">§{esc(o)}</a>' + (f' ({esc(t)}{", …" if "-" in o else ""})' if t else '')
        parts.append('<h3>Read more</h3><p>OpenStax <i>Astronomy 2e</i> (free online): ' + ', '.join(os_link(o) for o in c['os']) + '.</p>')
        parts.append('</section>')
        body += ''.join(parts)

        toc = re.findall(r'<section id="([^"]+)">\s*<h2>(.*?)</h2>', body)
        prev_, next_ = (chs[k - 1] if k > 0 else None), (chs[k + 1] if k + 1 < len(chs) else None)
        nav = ((f'<a href="{prev_["id"]}.html">‹ {esc(prev_["title"])}</a>' if prev_ else '<span></span>') + '<a href="index.html">All chapters</a>' +
               (f'<a href="{next_["id"]}.html">{esc(next_["title"])} ›</a>' if next_ else '<span></span>'))
        js = IMAP + f'<script type="module" src="book.js?v={JSV}"></script>'
        if mod_src: js += f'<script type="module" src="ix/{c["id"]}.js?v={v(mod)}"></script>'
        o = page_head(f'{c["title"]} · PHYS 115 book', c['lede']) + band
        o += '<div class="wrap has-dig">' if dig else '<div class="wrap">'
        q = meta.get('question', '').strip()
        o += (f'<header class="lab"><div class="eyebrow">{esc(s["name"].split(":")[0])} · chapter {n_in_sem}</div><h1>{esc(c["title"])}</h1>'
              f'<p class="lede">{esc(c["lede"])}</p>' + (f'<p class="bk-q"><b>The big question</b> {esc(q)}</p>' if q else '') + '</header>')
        o += '<nav class="toc" aria-label="On this page"><b>On this page</b><ol>' + ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc) + '</ol></nav>'
        o += f'<main>{body}<p class="daynav">{nav}</p></main></div>{js}</body></html>\n'
        open(os.path.join(out, c['id'] + '.html'), 'w', encoding='utf8').write(S.glossary(o, 'book ' + c['id']))

    # the index
    o = page_head('Book · PHYS 115', 'The chapters of PHYS 115, with interactive figures, the planetarium labs and the sims.') + band
    o += ('<div class="wrap one"><header class="lab"><div class="eyebrow">PHYS 115 · Encounters with the Cosmos</div><h1>The book</h1>'
          '<p class="lede">Background reading for the course, one chapter for each topic, in the order of the classes. '
          'Each Bridge links the chapter it draws on.</p></header><main>')
    for x in SEMESTERS:
        label = 'this term' if x['id'] == 's1' else 'the second semester'
        o += f'<section id="{x["id"]}"><h2>{esc(x["name"])} <small class="bk-term">{label}</small></h2><ol class="bk-list">'
        for c in [y for y in chs if y['sem'] == x['id']]:
            ok = os.path.exists(os.path.join(src_dir, c['id'] + '.html'))
            f = first.get(c['id'])
            o += (f'<li><a href="{c["id"]}.html"><b>{esc(c["title"])}</b>{"" if ok else " <span class=sketch>not written yet</span>"}'
                  f'<span>{esc(c["lede"])}</span>' + (f'<small>from {f.strftime("%b")} {f.day}</small>' if f else '') + '</a></li>')
        o += '</ol></section>'
    o += ('<p class="bk-credit">Text and figures: written for PHYS 115 from the course’s lectures. The reading for each chapter is in '
          f'<a href="{OPENSTAX}" target="_blank" rel="noopener">OpenStax <i>Astronomy 2e</i></a> (Fraknoi, Morrison and Wolff; free online), linked, not reproduced.</p>')
    o += '</main></div></body></html>\n'
    open(os.path.join(out, 'index.html'), 'w', encoding='utf8').write(o)
    if counts and os.environ.get('BOOK_WORDS'): print('  book, main-column words: ' + ', '.join(counts))
    if wanted: print('  book videos wanted: ' + '; '.join(wanted))
    return written


def title_of(blocks): return '; '.join(b[1] for b in blocks if b[0] != 'flex')
