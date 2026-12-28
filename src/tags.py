"""src/tags.py: the content tags of the book (book_build.py) and the Bridges (bridge_build.py). Copied from astro-labs
planetarium/tools/guide/tags.py (2026-12-15); sims are reached in astro-labs by absolute path (common.sim_url).
  <!--FIG:name-->                      a static figure, tools/guide/<name>.svg.html
  <!--DRILL:scaling|graphs-->          an optional streak drill (hosted on the physics sims site)
  <!--SIM:folder-->                    an astro-labs sim, loaded into the page on request (guide/book/book.js)
  <!--OPENSTAX:4.5|Subsection title--> a folded "Read it in the textbook" box: openstax.org in a frame at that subsection
  \\( ... \\) and \\[ ... \\]             equations in LaTeX, drawn by MathJax (in a line, or centered on their own line)
  <!--VIDEO:youtube-id|title-->        a video, loaded on request; an id of 'todo' shows a marked "Video to come" space and is listed as wanted
"""
import html, json, os, re
from book_data import SIMS
import common as S
import videospaces

OPENSTAX = 'https://openstax.org/books/astronomy-2e/pages/1-introduction'
MATHJAX = ('<script>window.MathJax={tex:{inlineMath:[[\'\\\\(\',\'\\\\)\']]},options:{menuOptions:{settings:{inTabOrder:false}}},startup:{pageReady:function(){return MathJax.startup.defaultPageReady().then(function(){if(!window.ResizeObserver)return;var o=new ResizeObserver(function(l){l.forEach(function(e){var c=e.target;if(c.scrollWidth>c.clientWidth+1)c.setAttribute(\'tabindex\',\'0\');else c.removeAttribute(\'tabindex\')})});document.querySelectorAll(\'mjx-container[display="true"],mjx-container.m-wide\').forEach(function(c){o.observe(c)})})}}};</script>'
           '<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>')      # equations written as LaTeX: \\( ... \\) in a line, \\[ ... \\] on their own
esc = html.escape
_TOC = None

def toc(here):
    global _TOC
    if _TOC is None:
        f = os.path.join(here, 'openstax_toc.json')
        _TOC = json.load(open(f, encoding='utf8')) if os.path.exists(f) else {'book': 'astronomy-2e', 'sections': {}}
    return _TOC

def sim_card(sid, query=''):
    t = esc(SIMS.get(sid, sid))
    u = S.sim_url(sid, query)
    return (f'<figure class="sim" data-sim="{esc(u)}"><div class="sim-head"><b>{t}</b><span class="sp"></span>'
            f'<a href="{esc(u)}" target="_blank" rel="noopener">Open full size ↗</a></div>'
            f'<div class="sim-slot"><button type="button" class="ix-btn sim-load">Load the sim here</button></div></figure>')

def drill_card(name):
    # a streak drill from the physics sims site (optional "go for gold" practice)
    title = {'scaling': 'Drill: by what factor? (scaling)', 'graphs': 'Drill: reading graphs'}.get(name, 'Drill: ' + name)
    u = f'https://hoppese.github.io/Intro-physics-sims/drills/{name}/'
    return (f'<figure class="sim" data-sim="{u}"><div class="sim-head"><b>{esc(title)}</b><span class="sp"></span>'
            f'<a href="{u}" target="_blank" rel="noopener">Open full size ↗</a></div>'
            f'<div class="sim-slot"><button type="button" class="ix-btn sim-load">Load the drill here</button></div></figure>')

def os_url(here, sec, part=None):
    T = toc(here)
    e = T['sections'].get(sec)
    if not e: return OPENSTAX, None
    u = f'https://openstax.org/books/{T["book"]}/pages/{e["slug"]}'
    a = e['parts'].get(part) if part else None
    if part and not a: print(f'  OpenStax §{sec}: no subsection "{part}" (the frame opens at the top)')
    return (u + (f'#{a}' if a else '')), e['title']

def os_embed(here, sec, part, lead='Read it in the textbook', after='The full textbook is more than this course asks; the <b>Know it</b> list above is what to take from it.'):
    u, t = os_url(here, sec, part or None)
    name = f'§{sec} {t}' if t else f'§{sec}'
    return (f'<details class="deeper osx"><summary>{lead}: OpenStax <i>Astronomy 2e</i> {esc(name)}{(" · " + esc(part)) if part else ""}</summary><div>'
            f'<figure class="sim" data-os="{esc(u)}"><div class="sim-head"><b>OpenStax <i>Astronomy 2e</i>, {esc(name)}</b><span class="sp"></span>'
            f'<a href="{esc(u)}" target="_blank" rel="noopener">Open in OpenStax ↗</a></div><div class="sim-slot"><span class="sketch-note">Loading the textbook…</span></div></figure>'
            '<p class="bk-credit">Shown from openstax.org: <i>Astronomy 2e</i> by Andrew Fraknoi, David Morrison and Sidney C. Wolff, OpenStax, '
            '<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" target="_blank" rel="noopener">CC BY-NC-SA 4.0</a>. '
            f'Access for free at <a href="{OPENSTAX}" target="_blank" rel="noopener">openstax.org</a>. {after}</p>'
            '</div></details>')

# the videos that are on YouTube: {"title": {"yt": id}}, written by the recording studio (intro-physics-ii/videos/studio), never by hand
_V = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'videos.json')
VIDEOS = json.load(open(_V, encoding='utf8')) if os.path.exists(_V) else {}
SPACES = None
def spaces():
    """The lasting id of every video place (videospaces.py), and which have their video: read once a build, written again if a title was reworded."""
    global SPACES
    if SPACES is None:
        SPACES = videospaces.Spaces(os.path.dirname(_V), 'a', write=True)
        for t in SPACES.said: print('  video places: ' + t)
    return SPACES
def video_place(page, title, todo, card):
    """A place marked 'todo': the page itself asks for its video when it opens (video-list.json, video-list.js), so publishing one needs no new page."""
    t = videospaces.clean(title); old = (VIDEOS.get(t) or {}).get('yt'); v = spaces().video(page, title) or old and {'yt': old}
    return videospaces.wrap(spaces().id(page, title), t, todo, lambda y: card(y, t), v and {'yt': v.get('book') or v['yt']})
def watch(o, up='../'):
    """The script that asks, on a page that has such a place."""
    from common import ver
    return o.replace('</head>', f'<script defer src="{up}video-list.js?v={ver("video-list.js")}"></script></head>', 1) if 'class="vspace"' in o else o

def video(vid, title):
    return (f'<figure class="sim vid" data-video="{esc(vid)}"><div class="sim-head"><b>▶ {esc(title)}</b><span class="sp"></span>'
            f'<a href="https://www.youtube.com/watch?v={esc(vid)}" target="_blank" rel="noopener">YouTube ↗</a></div>'
            f'<div class="sim-slot"><button type="button" class="ix-btn vid-load">Play the video here</button></div></figure>')

def expand(here, body, where, wanted, os_after=None, os_lead=None):
    """Replace the tags in body. where names the page for the list of wanted videos."""
    body = re.sub(r'<!--FIG:([\w-]+)-->', lambda m: open(os.path.join(here, m.group(1) + '.svg.html'), encoding='utf8').read(), body)
    body = re.sub(r'<!--SIM:([\w-]+)(\?[^>]*?)?-->', lambda m: sim_card(m.group(1), m.group(2) or ''), body)
    body = re.sub(r'<!--DRILL:([\w-]+)-->', lambda m: drill_card(m.group(1)), body)
    kw = {} if os_after is None else {'after': os_after}
    if os_lead: kw['lead'] = os_lead
    body = re.sub(r'<!--OPENSTAX:([\d.]+)(?:\|([^>]*?))?-->', lambda m: os_embed(here, m.group(1), (m.group(2) or '').strip(), **kw), body)
    for vid, vt in re.findall(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->', body):
        if vid == 'todo': wanted.append(f'{where}: {vt}')
    return re.sub(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->', lambda m: video_todo(m.group(2)) if m.group(1) == 'todo' else video(m.group(1), m.group(2)), body)

def video_todo(title):
    # a video Seth still has to make: a marked space, so the page reads the way it will once the video is in
    return (f'<figure class="sim vid vid-todo"><div class="sim-head"><b>▶ {esc(title)}</b></div>'
            '<div class="sim-slot"><span>Video to come</span></div></figure>')
