"""tools/check_tuth.py: Spring 2027 is Tuesday/Thursday, 28 classes, everywhere a student or Seth looks.

    python3 tools/check_tuth.py          (after python3 build.py; exits 1 and lists the problems if any)

Checks (added 2026-12-20, when the last leftovers of the old Monday/Wednesday/Friday plan were cleared):
- the map src/schedule.py TUTH: 28 classes, every date a Tuesday or Thursday, Jan 26 to May 6, none in spring break
  (Mar 6 to 14), the midterm on Tue Mar 30 (class 17), dates in order;
- the built pages: class/s1-01 to s1-28 each say "Class n of 28" and the class's own weekday and date; bridge/s1-01 to
  s1-27 each say they are due at the start of class n+1, on that class's date; the calendar shows all 28 dates;
- no built student page (index, class/, bridge/, project/, book/, sprints/) carries a phrase of the old plan: MWF,
  Monday/Wednesday/Friday, 50-minute classes, 41 classes, class numbers past 28, homework numbers, Jan 25 or May 7 as a
  class day, or a Monday/Wednesday/Friday named as a class day. Allowed: the Weekly Sprint's "Friday 5 p.m." window,
  the Moon and tides' "about 50 minutes later each day" (astronomy, not the class length), and src/mwf_plan.py (the
  frozen old plan, read only as a source).
- if ../astro-labs is there: the project guides of this term (astro-labs planetarium/guide/, the guides listed in
  src/schedule.py PROJECTS) name no Monday, Wednesday or Friday of Spring 2027 as a class day, and no 50-minute class;
  astro-labs tools/guide/tuth_map.py (its copy of the map) still matches TUTH; every old MWF class page (course/s1-NN) and
  homework page (homework/s1-NN) carries its old-plan note; the Fall 2027 and Spring 2028 pages say their meeting days
  are not set.
"""
import datetime as D, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'src'))
from schedule import TUTH, PROJECTS

WD = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
day = lambda d: f'{WD[d.weekday()]}, {d.strftime("%B")} {d.day}'
short = lambda d: f'{WD[d.weekday()][:3]} {d.strftime("%b")} {d.day}'
bad = []

# ---- the map
dates, classes = TUTH['dates'], TUTH['classes']
if len(dates) != 28 or len(classes) != 28: bad.append(f'TUTH: {len(dates)} dates and {len(classes)} classes, not 28')
for i, d in enumerate(dates, 1):
    if d.weekday() not in (1, 3): bad.append(f'TUTH class {i}: {d} is a {WD[d.weekday()]}')
    if D.date(2027, 3, 6) <= d <= D.date(2027, 3, 14): bad.append(f'TUTH class {i}: {d} is in spring break')
if dates != sorted(dates) or len(set(dates)) != len(dates): bad.append('TUTH: dates out of order or repeated')
if dates[0] != D.date(2027, 1, 26) or dates[-1] != D.date(2027, 5, 6): bad.append(f'TUTH: runs {dates[0]} to {dates[-1]}, not Jan 26 to May 6')
if dates[16] != D.date(2027, 3, 30) or classes[16][0][0][0] != 'test': bad.append('TUTH: the midterm is not class 17 on Tue Mar 30')

# ---- built pages
def text(p):
    t = open(p, encoding='utf8').read()
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)).replace('&nbsp;', ' ')

for n in range(1, 29):
    p = os.path.join(ROOT, 'class', f's1-{n:02d}.html')
    if not os.path.exists(p): bad.append(f'class/s1-{n:02d}.html missing'); continue
    t = text(p)
    if f'Class {n} of 28' not in t: bad.append(f'class/s1-{n:02d}.html: no "Class {n} of 28"')
    if day(dates[n - 1]) not in t: bad.append(f'class/s1-{n:02d}.html: no "{day(dates[n - 1])}"')
for n in range(1, 28):
    p = os.path.join(ROOT, 'bridge', f's1-{n:02d}.html')
    if not os.path.exists(p): bad.append(f'bridge/s1-{n:02d}.html missing'); continue
    raw = open(p, encoding='utf8').read()
    m = re.search(r'<dt>Due</dt><dd><b>(.*?)</b>', raw)
    if not m or not m.group(1).startswith(day(dates[n]) + ', at the start of class'):
        bad.append(f'bridge/s1-{n:02d}.html: due "{m.group(1) if m else "?"}", not {day(dates[n])} at the start of class {n + 1}')
if os.path.exists(os.path.join(ROOT, 'bridge', 's1-28.html')): bad.append('bridge/s1-28.html exists: there are 27 Bridges')
cal = text(os.path.join(ROOT, 'index.html'))
for i, d in enumerate(dates, 1):
    if short(d) not in cal: bad.append(f'index.html: class {i} date "{short(d)}" not on the calendar')

# ---- old-plan phrases in student pages
SPRING = range(1, 6)
MONTHS = {m: i for i, m in enumerate(['January', 'February', 'March', 'April', 'May'], 1)}
OLD = [r'\bMWF\b', r'Monday,? Wednesday,? (and )?Friday', r'\bM/W/F\b', r'\b50[- ]minute class', r'\bfifty[- ]minute', r'\b41 class',
       r'\bclass(es)? (29|3\d|4[01])\b', r'\bof 41\b', r'\bHomework \d+\b', r'\b(January|Jan) 25\b[^.]{0,40}\bclass', r'\bclass[^.]{0,40}\bMay 7\b',
       r'\b(Monday|Wednesday|Friday)\b[^.]{0,25}\b(class|lab day|in class)\b(?! ?Sprint)', r'\b(next|this|on|by) (Monday|Wednesday|Friday)\b[^.]{0,25}\bclass\b']
ALLOW = [r'Sprint', r'5 p\.m\.', r'evening']
pages = ['index.html'] + [os.path.join(d, f) for d in ('class', 'bridge', 'project', 'book', 'sprints')
                          if os.path.isdir(os.path.join(ROOT, d)) for f in sorted(os.listdir(os.path.join(ROOT, d))) if f.endswith('.html')]
for p in pages:
    t = text(os.path.join(ROOT, p))
    for pat in OLD:
        for m in re.finditer(pat, t, flags=re.I):
            ctx = t[max(0, m.start() - 60):m.end() + 60]
            if any(re.search(a, ctx) for a in ALLOW): continue
            bad.append(f'{p}: old-plan phrase "{m.group(0)}" in "…{ctx.strip()}…"')

# ---- this term's project guides in astro-labs
LABS = os.path.join(ROOT, '..', 'astro-labs', 'planetarium', 'guide')
guides = sorted({g for p in PROJECTS for g in p['guides']})
checked = 0
if os.path.isdir(LABS):
    MO = r'(Jan|Feb|Mar|Apr|May)[a-z]*'
    pat = re.compile(r'\b(Mon|Wed|Fri)(?:day)?\.?,? (\d{1,2}) ' + MO + r'\b|\b(Mon|Wed|Fri)(?:day)?\.?,? ' + MO + r' (\d{1,2})\b')
    for g in guides:
        p = os.path.join(LABS, g + '.html')
        if not os.path.exists(p): bad.append(f'astro-labs guide {g}.html missing'); continue
        checked += 1
        t = text(p)
        for m in pat.finditer(t):
            dd, mm = (int(m.group(2)), m.group(3)) if m.group(1) else (int(m.group(6)), m.group(5))
            dt = D.date(2027, [m_[:3] for m_ in MONTHS].index(mm[:3]) + 1, dd)
            ctx = t[max(0, m.start() - 40):m.end() + 40]
            if dt.weekday() in (0, 2, 4) and not re.search(r'evening|by eye|Sprint', ctx):
                bad.append(f'astro-labs {g}.html: "{m.group(0)}" ({dt}) looks like a class on an old MWF day: "…{ctx.strip()}…"')
        for m in re.finditer(r'\b50 minutes at 2:30|\b50[- ]minute class', t):
            bad.append(f'astro-labs {g}.html: "{m.group(0)}": this term the classes are 80 minutes')

    # the old pages there: the copy of the map they use, and the note at the top of each
    sys.path.insert(0, os.path.join(LABS, '..', 'tools', 'guide'))
    try:
        import tuth_map as TM
        want = [(i, d.isoformat(), '; '.join(b[1] for b in c[0])) for i, (c, d) in enumerate(zip(classes, dates), 1)]
        if [tuple(x) for x in TM.CLASSES] != want: bad.append('astro-labs tools/guide/tuth_map.py CLASSES no longer match src/schedule.py TUTH')
        draws = {}
        for i, (c, d) in enumerate(zip(classes, dates), 1):
            for x in c[1]:
                if isinstance(x, int): draws.setdefault(x, []).append(i)
        if TM.DRAWS != dict(sorted(draws.items())): bad.append('astro-labs tools/guide/tuth_map.py DRAWS no longer match the src lists of TUTH')
    except ImportError: bad.append('astro-labs tools/guide/tuth_map.py missing')
    for n in range(1, 42):
        p = os.path.join(LABS, 'course', f's1-{n:02d}.html')
        if os.path.exists(p) and 'Old plan, not the Spring 2027 schedule' not in open(p, encoding='utf8').read(): bad.append(f'astro-labs course/s1-{n:02d}.html: no old-plan note')
    for n in range(1, 41):
        p = os.path.join(LABS, 'homework', f's1-{n:02d}.html')
        if os.path.exists(p) and 'Old plan: not an assignment' not in open(p, encoding='utf8').read(): bad.append(f'astro-labs homework/s1-{n:02d}.html: no old-plan note')
    for f in sorted(os.listdir(os.path.join(LABS, 'course'))):
        if re.match(r's(1f|2)(-\d\d)?\.html$', f) and 'meeting days are not set' not in open(os.path.join(LABS, 'course', f), encoding='utf8').read():
            bad.append(f'astro-labs course/{f}: not marked as a later term with meeting days not set')

print(f'TUTH: {len(dates)} classes, {sum(1 for d in dates if d.weekday() == 1)} Tuesdays and {sum(1 for d in dates if d.weekday() == 3)} Thursdays; '
      f'{len(pages)} built pages scanned; {checked} astro-labs project guides scanned')
if bad:
    print(f'{len(bad)} problem(s):'); print('\n'.join('  ' + b for b in bad)); sys.exit(1)
print('OK: Spring 2027 is Tuesday/Thursday everywhere checked')
