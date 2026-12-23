"""build.py: builds the whole PHYS 115 course site from its sources. One command, from this folder:

    python3 build.py

  index.html          the calendar (front page)         src/course_build.py, from src/schedule.py
  class/              a page for each of the 28 classes  src/course_build.py (+ pages/class/s1-NN.html when written)
  plan/               the instructor's lesson plans     src/plan_build.py, from pages/plan/s1-NN.html (not linked from student pages)
  bridge/             the 27 Bridges and their list      src/bridge_build.py, from pages/bridge/
  book/               the book's chapters and index     src/book_build.py, from pages/book/
  s2-draft.html, */s2-*   the DRAFT second semester, Spring 2028: same builders, src/schedule_s2.py, src/s2_build.py
  project/, sprints/  the Projects and Sprints pages     src/course_build.py (no Labs page since 2026-12-16)
Everything is written in place: GitHub Pages serves this folder (branch main, the root) as https://hoppese.github.io/astro-book/.
Links into astro-labs (the planetarium, its lab guides, the sims) use /astro-labs/... (see src/common.py; preview with
python3 tools/preview.py). Then run python3 tools/linkcheck.py.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
sys.path.insert(0, SRC)
import common, bridge_build, book_build, course_build, plan_build, s2_build

open(os.path.join(HERE, '.nojekyll'), 'w').close()
n, w = bridge_build.build(SRC)
print(f'bridges: {n} pages, {w} written; the rest are outlines')
w = book_build.build(SRC)
print(f'book: {len(book_build.CHAPTERS)} chapters, {w} written')
extra = course_build.build()
print(f'calendar, {course_build.N} class pages ({extra} with a hand-written part), projects, sprints')
w = plan_build.build()
print(f'lesson plans: {w} of {course_build.N} classes written (80 minutes each; plan/index.html lists them)')
print('--- the draft second semester, not linked from any page of the site (src/schedule_s2.py): ' + s2_build.CALENDAR)
print(s2_build.build(SRC))
print(f'links into astro-labs: {common.LABS} (lab list from {"astro-labs" if os.path.exists(os.path.join(common.LABS_DIR, "planetarium", "guide", "labs.json")) else "src/labs.json"})')
