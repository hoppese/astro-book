"""src/s2_build.py: the DRAFT second semester (Astronomy 2, Spring 2028), called by build.py.

The same builders as semester 1 (bridge_build, course_build, plan_build) are loaded a second time with schedule_s2.py in
the place of schedule.py, and with the names below in common.py, so a change to a builder reaches both semesters and
nothing is written twice. Output, all beside semester 1's pages:

  s2-draft.html                                     the draft calendar (the way in; nothing on the site links to it)
  bridge/s2-NN.html, bridge/s2-index.html           from pages/bridge/s2-NN.html (an outline until written)
  class/s2-NN.html, plan/s2-NN.html, plan/s2-index.html
  project/s2-<id>.html, project/s2-index.html

Until Seth approves the course every page says it is a draft, asks search engines to stay away, and is linked only from
other draft pages. To publish it as the current course: DRAFT = '' and new INDEX names, or make schedule_s2 the schedule.
"""
import importlib, sys
import common as S
import schedule_s2

CALENDAR = 's2-draft.html'
NAMES = dict(SID='s2', COURSE=schedule_s2.TUTH['course'], COURSE_NAME=schedule_s2.TUTH['course_name'], PROJ_PREFIX='s2-',
             INDEX={'calendar': CALENDAR, 'bridges': 'bridge/s2-index.html', 'projects': 'project/s2-index.html', 'plans': 'plan/s2-index.html'},
             DRAFT='<p class="draftbar" role="note" style="margin:0;padding:7px 16px;background:#fff3cd;color:#5c4400;border-bottom:1px solid #e0c46c;'
                   'font:600 15px/1.4 \'Source Sans 3\',system-ui,sans-serif;text-align:center">Draft for Spring 2028. Dates and contents may change.</p>')
MODS = ('bridge_build', 'course_build', 'plan_build')

def modules():
    """The three builders as they are for semester 2 (their own copies). Use inside `with term():` only."""
    return [importlib.import_module(m) for m in MODS]

class term:
    """While it is open, `schedule` is schedule_s2 and common.py has semester 2's names; then all is put back."""
    def __enter__(self):
        self.mods = {m: sys.modules.pop(m, None) for m in ('schedule',) + MODS}
        self.names = {k: getattr(S, k) for k in NAMES}
        sys.modules['schedule'] = schedule_s2
        for k, v in NAMES.items(): setattr(S, k, v)
        return self
    def __exit__(self, *a):
        for m, old in self.mods.items():
            sys.modules.pop(m, None)
            if old is not None: sys.modules[m] = old
        for k, v in self.names.items(): setattr(S, k, v)

def build(src):
    with term():
        bridges, course, plans = modules()
        n, w = bridges.build(src)
        extra = course.build()
        p = plans.build()
        return f'    {w} of {n} Bridges, {p} of {course.N} lesson plans written; {course.N} class pages ({extra} with a hand-written part)'
