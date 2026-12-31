"""src/bridge_steps.py: a Bridge in steps, with reading checks (Seth, 2026-12-20: "astronomy bridges will also get the
staged completion"). The same idea as the Physics 1 pilot (intro-physics-i afterclass/build.py place_checks, make_steps,
rc_panel and engine/steps.js, 2026-12-18), adapted to the astronomy Bridge sources. The conventions are in
pages/bridge/STEPS.md.

A Bridge source with a <!--CHECKS ... --> block is a stepped Bridge; every other Bridge builds exactly as before.
  - The block lists the reading checks (never graded): fill-in-the-blank checks that quote the page's own words, and
    try-it checks under a sim's or a box's "Try this" list. The build stops (STEPS/CHECKS: ...) when quoted words are not
    found exactly once, so an edit to the text never drops a check silently.
  - <!--STEP:title--> at the top level of a section starts a new step there. Without any, each section is one step:
    Practice, Prep, Memorize me (always the last step). Every step but the last needs at least one check.
All the content stays in the HTML (the blanked words stay in their sentence, the check panels are `hidden`): without
JavaScript the page is the ordinary scrolling Bridge. bridge/steps.js does the rest in the browser.
"""
import html, re
import common as S

esc = html.escape

class StepsError(SystemExit):
    pass

def fail(k, msg):
    raise StepsError(f'STEPS/CHECKS: bridge {k}: {msg}')

def fnv(s):
    """FNV-1a, 32 bits, as 8 hex digits: the right choice of a check is stored as fnv(id + '|' + index) (bridge/steps.js
    has the same function), so it is not written in plain sight in the page source."""
    h = 0x811c9dc5
    for b in s.encode('utf8'):
        h ^= b; h = (h * 0x01000193) & 0xffffffff
    return f'{h:08x}'

# ------------------------------------------------------------------ the CHECKS block
HEAD = re.compile(r'^([\w-]+)\s*:\s*(back|ahead|memorize)\s*\|\s*(.*)$')
def passages(body, k):
    """The switch between a video and a passage (Seth, 2026-12-29: a cut video's place holds a short text with a figure; the
    video can come back). In the source the passage stands right after its video's tag:

        <!--VIDEO:todo|Title (Seth, 3 minutes or less)-->
        <!--INSTEAD:on-->  the passage, with its own <!--CHECKS ... --> and <!--STEP:title-->  <!--/INSTEAD-->

    on: the page shows the passage, and its checks join the Bridge's own. off: the page shows the video's box as before, and
    the passage and its checks are left out. -> (body, [titles of the videos a passage stands in for])"""
    cut, mine = [], []
    def one(m):
        if m.group(3) == 'off': return m.group(1)
        inside = m.group(4)
        mine.extend(re.findall(r'<!--CHECKS[^\n]*\n(.*?)-->', inside, re.S))
        inside = re.sub(r'<!--CHECKS\b.*?-->\s*', '', inside, flags=re.S)
        if not re.match(r'\s*<!--STEP:', inside): fail(k, f'the passage in place of "{m.group(2)}" must open with its <!--STEP:title-->')
        cut.append(m.group(2)); return inside.strip()
    body = re.sub(r'(<!--VIDEO:[\w-]+\|([^>]*?)-->)\s*<!--INSTEAD:(on|off)-->(.*?)<!--/INSTEAD-->', one, body, flags=re.S)
    if 'INSTEAD' in body: fail(k, 'an <!--INSTEAD:on--> (or off) must follow its <!--VIDEO:...--> tag and end with <!--/INSTEAD-->')
    if mine:
        m = re.search(r'<!--CHECKS\b.*?(?=-->)', body, re.S)
        if not m: fail(k, 'a passage has checks but the Bridge has no <!--CHECKS block')
        body = body[:m.end()].rstrip('\n') + '\n' + '\n'.join(x.strip('\n') for x in mine) + '\n' + body[m.end():]
    return body, cut

def parse_checks(body, k):
    """-> (body without the block, [check], or None when the Bridge has no block). The block's format (STEPS.md):

        id: back | words quoted from the page | the blank (optional: all of the quoted words)
        id: ahead | try | words quoted from a step of a Try-this list
          ? the question (try-it checks only)
          + the right choice  :: optional words shown after it
          - a wrong choice  :: the reason shown after it ("Not quite." and this)
    """
    blocks = list(re.finditer(r'<!--CHECKS\b(.*?)-->\s*', body, re.S))
    if not blocks: return body, None
    if len(blocks) > 1: fail(k, 'more than one <!--CHECKS block')
    lines = blocks[0].group(1).split('\n')[1:]       # the first line is the block's own title
    body = body[:blocks[0].start()] + body[blocks[0].end():]
    checks, seen = [], set()
    for n, raw in enumerate(lines, 1):
        ln = raw.strip()
        if not ln or ln.startswith('#'): continue
        m = HEAD.match(ln)
        if m:
            cid, sec, rest = m.groups()
            if cid in seen: fail(k, f'two checks are called {cid}')
            seen.add(cid)
            parts = [p.strip() for p in re.split(r'\s\|(?:\s|$)', rest)]
            c = {'id': cid, 'in': sec, 'choices': [], 'ask': ''}
            if parts[0] == 'try':
                if len(parts) != 2 or not parts[1]: fail(k, f'check {cid}: write "{cid}: {sec} | try | words from a Try-this step"')
                c['tryit'] = True; c['at'] = parts[1]
            else:
                if len(parts) > 2 or not parts[0]: fail(k, f'check {cid}: write "{cid}: {sec} | quoted words | the blank"')
                c['at'] = parts[0]; c['blank'] = parts[1] if len(parts) > 1 and parts[1] else parts[0]
            checks.append(c); continue
        if not checks: fail(k, f'CHECKS line {n}: a check must start with "id: back | ...": {ln[:60]}')
        c = checks[-1]
        if ln[0] == '?': c['ask'] = ln[1:].strip()
        elif ln[0] in '+-':
            text, _, why = ln[1:].partition('::')
            c['choices'].append([text.strip(), ln[0] == '+', why.strip()])
        else: fail(k, f'CHECKS line {n}: a line must start with "id:", "?", "+" or "-": {ln[:60]}')
    for c in checks:
        ch = c['choices']
        if not 2 <= len(ch) <= 3 or sum(1 for x in ch if x[1]) != 1: fail(k, f'check {c["id"]}: 2 or 3 choices, exactly one of them right (+)')
        if any(not x[0] for x in ch): fail(k, f'check {c["id"]}: an empty choice')
        if any(not x[1] and not x[2] for x in ch): fail(k, f'check {c["id"]}: every wrong choice needs its reason ("- choice :: why")')
        if c.get('tryit') and not c['ask']: fail(k, f'check {c["id"]}: a try-it check needs its question (a line "? ...")')
        if not c.get('tryit') and c['ask']: fail(k, f'check {c["id"]}: only a try-it check has a question; a blank is its own question')
    if not checks: fail(k, 'the CHECKS block is empty')
    return body, checks

# ------------------------------------------------------------------ placing the checks in the text
def _in_tag_or_comment(text, pos):
    """Is the text at pos inside a comment, or inside a tag's < ... > (an attribute, say)? Words that start with a tag
    ("<b>Waxing</b> means") are judged by the character before them."""
    c = text.rfind('<!--', 0, pos + 1)
    if c >= 0 and text.find('-->', c) >= pos: return True
    q = pos - 1 if text.startswith('<', pos) else pos
    lt, gt = text.rfind('<', 0, q + 1), text.rfind('>', 0, q + 1)
    return lt > gt and not text.startswith('<!--', lt)

def _balanced(t):
    stack = []
    for close, name, selfclose in re.findall(r'<(/?)([a-zA-Z][\w-]*)[^>]*?(/?)>', t):
        if selfclose or name.lower() in ('br', 'img', 'wbr', 'hr'): continue
        if not close: stack.append(name.lower())
        elif not stack or stack.pop() != name.lower(): return False
    return not stack

def _section(body, k, sid):
    m = re.search(rf'<section id="{sid}">.*?</section>', body, re.S)
    if not m: fail(k, f'no <section id="{sid}">')
    return m.start(), m.end()

def rc_panel(c, n=0):
    """A check's panel (bridge/steps.js makes it work): the choices as buttons, a feedback line, each choice's words.
    n is not used here since 2026-12-31: steps.js numbers the blanks of one paragraph and gives them one pool of words."""
    right = [i for i, ch in enumerate(c['choices']) if ch[1]][0]
    opts = ''.join(f'<button type="button" class="rc-opt" data-k="{i}">{ch[0]}</button>' for i, ch in enumerate(c['choices']))
    whys = ''.join(f'<span class="rc-why" data-k="{i}" hidden>{ch[2]}</span>' for i, ch in enumerate(c['choices']) if ch[2])
    label = 'What did you see?' if c.get('tryit') else 'Drag into the blank'
    return (f'<span class="rc{" rc-try" if c.get("tryit") else ""}" data-rc="{esc(c["id"])}" data-v="{fnv(c["id"] + "|" + str(right))}" '
            f'role="group" aria-label="{label} (not graded)" hidden>'
            f'<span class="rc-head"><span class="rc-k">{label}</span> <span class="rc-ng">not graded</span></span>'
            + (f'<span class="rc-ask">{c["ask"]}</span>' if c.get('ask') else '')
            + f'<span class="rc-opts">{opts}</span><span class="rc-fb" aria-live="polite"></span>{whys}</span>')

BLOCKS = ('li', 'p', 'figcaption', 'dd', 'td', 'th')
def place_checks(body, checks, k):
    """Put each check into the raw source (before sims, videos and folds are built). A text check: `at` must be found
    exactly once in its section, outside tags and comments; `blank` (part of `at`) is wrapped in <span class="rc-ans">,
    and the panel goes at the end of the list item or paragraph it is in (before a list or box inside it). A try-it check:
    `at` must be found exactly once in its section, inside an <ol class="steps"> (a sim's Try this) or <ol class="hw-steps">
    (a Try it box); the panel becomes the last step of that list."""
    edits, texts = [], []
    maths = [(m.start(), m.end()) for m in re.finditer(r'\\\(.*?\\\)|\\\[.*?\\\]', body, re.S)]
    tree = S._Tree(body)
    def chain(a, b):
        out = []
        def walk(n):
            for kid in n['kids']:
                if kid['start'] <= a and kid.get('end', 0) >= b and 'close_start' in kid:
                    out.append(kid); walk(kid)
        walk(tree.root)
        return out
    for c in checks:
        cid, at = c['id'], c['at']
        lo, hi = _section(body, k, c['in'])
        hits = [p for p in (m.start() for m in re.finditer(re.escape(at), body)) if lo <= p and p + len(at) <= hi and not _in_tag_or_comment(body, p)]
        if len(hits) != 1:
            fail(k, f'check {cid}: the words "{at}" are in section {c["in"]} {len(hits)} times; they must be there exactly once. '
                    'The text was probably edited: quote its new words in the CHECKS block.')
        p0 = hits[0]
        if c.get('tryit'):
            ols = [n for n in chain(p0, p0 + len(at)) if n['tag'] == 'ol' and set((n['attrs'].get('class') or '').split()) & {'steps', 'hw-steps'}]
            if not ols: fail(k, f'check {cid}: a try-it check quotes words of a Try-this list (<ol class="steps"> or <ol class="hw-steps">); "{at}" is not in one')
            ol = ols[-1]
            edits.append((ol['close_start'], ol['close_start'], '<li class="rc-li">' + rc_panel(c) + '</li>', len(edits)))
            continue
        blank = c['blank']
        i = at.find(blank)
        if i < 0 or at.find(blank, i + 1) >= 0: fail(k, f'check {cid}: the blank "{blank}" must be in "{at}" exactly once')
        a, b = p0 + i, p0 + i + len(blank)
        if any(s < a < e or s < b < e for s, e in maths if not (a <= s and e <= b)): fail(k, f'check {cid}: the blank cuts through a formula; make the blank the whole \\( ... \\)')
        if not _balanced(blank): fail(k, f'check {cid}: the blank "{blank}" must not cut through a tag')
        hosts = [n for n in chain(a, b) if n['tag'] in BLOCKS]
        if not hosts: fail(k, f'check {cid}: "{at}" is not inside a list item or a paragraph')
        host = hosts[-1]
        stop = next((kk['start'] for kk in host['kids'] if kk['tag'] in ('ul', 'ol', 'div', 'figure', 'table') and kk['start'] >= b), host['close_start'])
        texts.append((stop, a, b, c))
    # a paragraph with more than one blank: its panels in the order of the blanks, and the blanks numbered (steps.js gives them one pool of words)
    for stop, a, b, c in texts:
        same = sorted(t[1] for t in texts if t[0] == stop)
        n = same.index(a) + 1 if len(same) > 1 else 0
        edits += [(a, a, f'<span class="rc-ans" data-rc="{esc(c["id"])}"{f" data-n=\"{n}\"" if n else ""}>', 0), (b, b, '</span>', 0), (stop, stop, rc_panel(c, n), a)]
    # from the end, so earlier positions stay right; at one position: the end of a blank, then the panels (in the order of
    # their blanks), then a blank's start
    order = lambda t: 0 if t == '</span>' else 2 if t.startswith('<span class="rc-ans"') else 1
    for s, e, text, _ in sorted(edits, key=lambda x: (x[0], order(x[2]), x[3]), reverse=True):
        body = body[:s] + text + body[e:]
    return body

# ------------------------------------------------------------------ steps
ZN = {'back': 'Practice', 'ahead': 'Prep'}
def _text(t): return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t))).strip()

def make_steps(body, k):
    """Wrap each section's content (after its <h2>, which stays as the section's heading) in steps:
    <div class="st-step" data-title="...">. A new step at each <!--STEP:title--> at the top level of a section. Titles:
    the zone and the section's topic for its first step ("Prep: races across the sky"), or the zone and the title of a
    marker right after the <h2>; the zone and the marker's title for the others ("Prep: the noon project"); "Memorize me". Every step but the last must hold a check.
    -> (body, [titles])"""
    tree = S._Tree(body)
    secs = [n for n in tree.root['kids'] if n['tag'] == 'section']
    if [n['attrs'].get('id') for n in secs] != ['back', 'ahead', 'memorize']:
        fail(k, 'a stepped Bridge has exactly three sections, back, ahead and memorize, in that order')
    edits, titles = [], []
    for sec in secs:
        sid = sec['attrs']['id']
        h2 = sec['kids'][0] if sec['kids'] and sec['kids'][0]['tag'] == 'h2' else None
        if not h2: fail(k, f'section {sid} must open with its <h2>')
        a, z = h2['end'], sec['close_start']
        cuts = [m for m in re.finditer(r'<!--STEP:(.*?)-->', body[a:z])]
        for m in cuts:
            p = a + m.start()
            if any(kid['start'] < p < kid['end'] for kid in sec['kids']):
                fail(k, f'<!--STEP:{m.group(1)}--> must be at the top level of section {sid}, not inside a list or a box')
        h2t = re.sub(r'^\s*(Practice|Prep|Prepare)\s*:\s*', '', _text(body[h2['open_end']:h2['close_start']]))
        bounds = [(a, None)] + [(a + m.start(), m.group(1).strip()) for m in cuts]
        if cuts and not body[a:a + cuts[0].start()].strip(): bounds = bounds[1:]   # a marker right after the <h2> names the first step
        for i, (s, t) in enumerate(bounds):
            e = bounds[i + 1][0] if i + 1 < len(bounds) else z
            if sid == 'memorize': title = 'Memorize me'
            else: title = ZN[sid] + ': ' + (t or h2t)
            chunk = body[s:e]
            if not _balanced(re.sub(r'<!--.*?-->', '', chunk, flags=re.S)): fail(k, f'step "{title}" does not hold whole elements')
            if not re.sub(r'<!--STEP:.*?-->', '', chunk).strip(): fail(k, f'step "{title}" is empty')
            edits.append((s, e, title))
            titles.append(title)
    for n, (s, e, title) in enumerate(edits):
        if n < len(edits) - 1 and 'data-rc="' not in body[s:e]:
            fail(k, f'step {n + 1} ("{title}") has no check: give it one, or join it to the next step (remove its <!--STEP-->)')
    for n, (s, e, title) in reversed(list(enumerate(edits))):
        chunk = re.sub(r'^\s*<!--STEP:.*?-->', '', body[s:e], flags=re.S)
        body = body[:s] + f'<div class="st-step" id="st-{n + 1}" data-title="{esc(title)}">' + chunk + '</div>' + body[e:]
    # every sim's Try this and every Try it box in a stepped Bridge needs a try-it check: that is how "used" is checked
    for m in re.finditer(r'<ol class="(steps|hw-steps)">(.*?)</ol>', body, re.S):
        if 'class="rc-li"' not in m.group(2):
            first = _text(re.search(r'<li>(.*?)</li>', m.group(2), re.S).group(1))[:60] if '<li>' in m.group(2) else ''
            fail(k, f'the Try-this list starting "{first}…" has no try-it check: in a stepped Bridge every sim and Try it box gets one')
    return body, titles
