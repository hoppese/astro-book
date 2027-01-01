"""tools/master.py: Seth's MASTER calendar for PHYS 115 (not for students), written into the private course repository.

    python3 tools/master.py [OUT]       (default ../intro-astronomy/schedule/master.html)

The same Tuesday/Thursday schedule as the public calendar (src/schedule.py), with what is behind it: for each class its
two blocks (flex blocks marked), the old Monday/Wednesday/Friday classes it draws on with their lesson plans and notes,
its 80-minute lesson plan when written (pages/plan/), its lab guides and their hand-in sections, and the Bridge after it with the old homework pages it draws on. Everything it
shows is public, except the old lesson plans and homework pages: they are beside it, in ../archive/old-mwf-plan (since 2026-12-26).
Links point at the published sites (https://hoppese.github.io/); set SITE=http://localhost:8112 to use the local preview.
"""
import html, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'src'))
import common as S, course_build as CB
from schedule import TUTH, UNITS, FINAL
from mwf_plan import SEMESTERS

esc = html.escape
SITE = os.environ.get('SITE', 'https://hoppese.github.io').rstrip('/')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '..', 'intro-astronomy', 'schedule', 'master.html')
OLD = SEMESTERS[0]['days']
GUIDES = os.path.join(S.LABS_DIR, 'planetarium', 'guide')
OLDPLAN = os.path.join(ROOT, '..', 'intro-astronomy', 'archive', 'old-mwf-plan')      # private; linked relative to schedule/master.html
C, D, N = TUTH['classes'], TUTH['dates'], len(TUTH['classes'])
labs = lambda p: f'{SITE}/astro-labs/{p}'
book = lambda p: f'{SITE}/astro-book/{p}'
KIND = dict(CB.KIND, flex='FLEX')

def plan(n):
    """An old MWF class n: its title, whether its lesson plan / homework page was written, and their links."""
    t = OLD[n - 1]
    lp = os.path.exists(os.path.join(OLDPLAN, 'source', 'course', f's1-{n:02d}.html'))
    hw = os.path.exists(os.path.join(OLDPLAN, 'source', 'homework', f's1-{n:02d}.html'))
    return t, lp, hw

def handin(lid):
    """The guide's hand-in section, when it has one."""
    g = S.BY_LAB.get(lid, {}).get('guide')
    if not g: return None
    f = os.path.join(GUIDES, g.split('#')[0])
    if os.path.exists(f) and 'id="handin"' in open(f, encoding='utf8').read(): return labs('planetarium/guide/' + g.split('#')[0] + '#handin')
    return None

rows = ''
for n in range(1, N + 1):
    blocks, srcs = C[n - 1]
    d = D[n - 1]
    if n > 1 and (d - D[n - 2]).days > 7: rows += '<tr class="brk"><td colspan="5">Spring break, Mar 6 to 14</td></tr>'
    u = UNITS[CB.unit_of(n)][2]
    bl = ''.join(f'<div class="blk{" flex" if k == "flex" else ""}{" test" if k == "test" else ""}"><span class="k">{KIND[k]}</span> <b>{esc(t)}</b>'
                 + (f'<br><small>{esc(note)}</small>' if note else '') + '</div>' for k, t, note in blocks)
    draws = ''
    for x in srcs:
        if isinstance(x, int):
            (typ, title, rd, decks, lb, note), lp, hw = plan(x)
            draws += (f'<div class="src"><a href="{f"../archive/old-mwf-plan/pages/course/s1-{x:02d}.html"}">MWF {x}: {esc(title)}</a>'
                      f' <span class="tag{"" if lp else " no"}">{"plan" if lp else "no plan"}</span>'
                      + (f' <a class="tag" href="{f"../archive/old-mwf-plan/pages/homework/s1-{x:02d}.html"}">homework{"" if hw else " (outline)"}</a>' if x < len(OLD) else '')
                      + (f'<br><small>Readings {", ".join(rd)}{" · decks " + ", ".join(decks) if decks else ""}</small>' if rd or decks else '')
                      + (f'<br><small class="nt">{esc(note)}</small>' if note else '') + '</div>')
        else:
            draws += f'<div class="src">Daylight guide: <a href="{labs("planetarium/guide/" + x + ".html")}">{esc(S.lab_title(x))}</a></div>'
    lab = ''
    for l in CB.labs_of(n):
        g, h = S.lab_guide(l), handin(l)
        href = (SITE + g if g.startswith('/') else g) if g else None
        lab += ('<div>' + (f'<a href="{href}">{esc(S.lab_title(l))}</a>' if href else esc(S.lab_title(l)))
                + (f' · <a href="{h}">hand-in</a>' if h else '') + '</div>')
    br = ''
    if n < N:
        ok = CB.bridge_written(n)
        back = [x for x in srcs if isinstance(x, int)]
        ahead = [x for x in C[n][1] if isinstance(x, int)]
        br = (f'<a href="{book(f"bridge/s1-{n:02d}.html")}"><b>Bridge {n}</b></a> <span class="tag{"" if ok else " no"}">{"written" if ok else "outline"}</span>'
              f'<br><small>Due {S.short(D[n])}. Look back draws on homework {", ".join(map(str, back)) or "nothing old"}; look ahead on MWF {", ".join(map(str, ahead)) or "nothing old"}.</small>')
    else:
        br = f'<small>{esc(FINAL)}</small>'
    # The 80-minute lesson plan: pages/plan/s1-NN.html, built to plan/s1-NN.html (src/plan_build.py). Driven by whether the
    # source exists, so each class flips to its plan as soon as one is written; the old MWF plans stay listed as source material.
    test = all(k == 'test' for k, _, _ in blocks)
    if test: plan80 = ''
    elif os.path.exists(os.path.join(ROOT, '..', 'intro-astronomy', 'class-plans', f'plan-{n:02d}.html')):
        plan80 = (f'<div class="src"><a href="../class-plans/plan-{n:02d}.html"><b>80-minute class plan</b></a> (<a href="../class-plans/long/s1-{n:02d}.html">long version</a>) <span class="tag ok">written</span>'
                  ' <small>regrouped from the old plans below (source material, written for 50-minute classes)</small></div>')
    else:
        plan80 = '<div class="src"><span class="tag no">80-minute plan not written</span> <small>the old plans below are source material, written for 50-minute classes</small></div>'
    rows += (f'<tr class="u{CB.unit_of(n)}"><td class="d"><b>{n}</b><br>{S.short(d)}<br><small>{esc(u)}</small><br><a href="{book(f"class/s1-{n:02d}.html")}">class page</a></td>'
             f'<td>{bl}</td><td>{plan80}{draws or "<small>new material</small>"}</td><td>{lab or "<small>none</small>"}</td><td>{br}</td></tr>')

flex = [n for n in range(1, N + 1) if any(b[0] == 'flex' for b in C[n - 1][0])]
written = sum(os.path.exists(os.path.join(ROOT, '..', 'intro-astronomy', 'class-plans', 'long', f's1-{n:02d}.html')) for n in range(1, N + 1))
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>PHYS 115 master calendar · Spring 2027</title><style>
:root{{--bg:#f6f5f1;--card:#fff;--ink:#1d232b;--soft:#5d6874;--line:#e2ddd2;--link:#1f5fa8;--no:#a23b2a;--ok:#2e7d4f;--flex:#fff4d6;--test:#fdecec}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0b0f15;--card:#121a25;--ink:#e4ebf3;--soft:#94a3b5;--line:#223044;--link:#8fc0ff;--no:#ff9b8f;--ok:#7fd49b;--flex:#2a2210;--test:#3a1414}}}}
body{{margin:0;padding:20px;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,-apple-system,sans-serif}} a{{color:var(--link)}}
h1{{margin:0 0 4px;font-size:24px}} p.sub{{margin:0 0 14px;color:var(--soft)}}
table{{border-collapse:collapse;width:100%;background:var(--card)}} th,td{{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}}
th{{position:sticky;top:0;background:var(--card);font-size:13px;color:var(--soft)}} td.d{{white-space:nowrap}} small{{color:var(--soft)}} small.nt{{font-style:italic}}
.blk{{margin:0 0 6px}} .blk.flex{{background:var(--flex);padding:2px 6px;border-radius:5px}} .blk.test{{background:var(--test);padding:2px 6px;border-radius:5px}}
.k{{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--soft)}} .src{{margin:0 0 6px}}
.tag{{font-size:11px;border:1px solid var(--line);border-radius:999px;padding:0 6px;color:var(--soft);text-decoration:none}} .tag.no{{color:var(--no)}} .tag.ok{{color:var(--ok)}}
tr.brk td{{text-align:center;font-style:italic;color:var(--soft)}}
@media (max-width:760px){{table,tbody,tr,td{{display:block;width:auto}} thead{{display:none}} tr{{margin:0 0 10px;border:1px solid var(--line)}} td{{border:0;border-bottom:1px solid var(--line)}}}}
</style></head><body>
<h1>PHYS 115 · Spring 2027 · master calendar</h1>
<p class="sub">Private (intro-astronomy). Built by astro-book/tools/master.py from astro-book/src/schedule.py; rebuild after changing the schedule.
Tuesdays and Thursdays, 2:30 to 3:50 p.m. Flex blocks: classes {", ".join(map(str, flex))}. Midterm: class 17 ({S.short(D[16])}).
Public calendar: <a href="{book("")}">{book("")}</a>. Lesson plans: <a href="../class-plans/index.html">{written} of {N - 1} written</a> (the exam needs none).</p>
<table><thead><tr><th>Class</th><th>Blocks</th><th>Lesson plan; source material (old MWF lesson plans for 50-minute classes, homework, notes)</th><th>Guides and hand-ins</th><th>Bridge after it</th></tr></thead><tbody>
{rows}</tbody></table></body></html>
'''
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf8').write(page)
print(f'wrote {os.path.relpath(OUT)} ({N} classes, flex {flex}; lesson plans written: {written})')
