"""src/feedback.py: "Your feedback on this module", the last step of two Bridges (Seth, 2026-12-23: "a two part question.
More of what? Less of what? And then open ended. Last full bridge before each test."). Ungraded, optional, anonymous.

Where: the last Bridge before the midterm and the last Bridge before the final, found from the schedule (a class with a
'test' block; the final comes after the last class). In Spring 2027: Bridges 16 and 27.
How: bridge/feedback.js (source pages/bridge/feedback.js) is an exact copy of intro-physics-i afterclass/engine/feedback.js;
change one, copy it to the other. It posts to the grade service (intro-physics-i grades/src/feedback.js), which stores the
answers with the course, the module and the date only; Seth reads them at https://grades.sethhopper.com/feedback.
PARTS and MODULES must be the same as 'phys115-s27' in intro-physics-i grades/src/feedback-list.js (tests/test_feedback.py).
Only the live semester (COURSE's schedule id) has it: the draft second semester does not."""
import html, json

COURSE, SCHEDULE = 'phys115-s27', 's1'
URL = 'https://grades.sethhopper.com/api/feedback'
MODULES = [['first-half', 'First half'], ['second-half', 'Second half']]
PARTS = [['videos', 'Videos'], ['practice', 'Bridge questions'], ['planetarium', 'Planetarium activities'], ['sims', 'Sims'],
         ['telescope', 'Telescope images'], ['outside', 'Outdoor projects'], ['explaining', 'Explanations in class'],
         ['together', 'Working in pairs or groups'], ['kickoffs', 'Kickoffs'], ['sprint', 'Weekly Sprint'], ['book', 'The book']]

def places(tuth):
    """{Bridge number: [module id, name]}: Bridge k comes after class k, so the last one before a test in class t is t - 1."""
    if tuth['id'] != SCHEDULE: return {}
    n = len(tuth['classes'])
    tests = [k for k, (blocks, _) in enumerate(tuth['classes'], 1) if any(b[0] == 'test' for b in blocks)]
    ends = [t - 1 for t in tests] + [n - 1]          # the last Bridge of the course is the one before the last class
    if len(ends) != len(MODULES): raise SystemExit(f'src/feedback.py: {len(ends)} tests in the schedule, {len(MODULES)} modules here')
    return dict(zip(ends, MODULES))

def section(tuth, k, step):
    """The feedback step (number `step`) of Bridge k, or ''."""
    m = places(tuth).get(k)
    if not m: return ''
    title = 'Your feedback on this module: ' + m[1].lower() + ' of the course'
    data = json.dumps({'course': COURSE, 'module': m[0], 'name': m[1], 'url': URL, 'parts': PARTS}, ensure_ascii=False)
    return (f'<section id="feedback"><h2>{title}</h2><div class="st-step" id="st-{step}" data-title="Your feedback on this module">'
            f'<div class="fbk" data-fb="{html.escape(data)}"></div></div></section>')

def script(ver):
    """Nothing is sent from the teacher view or a copy on this computer (there, ?feedback=http://localhost:8853 tries it
    against intro-physics-i grades/scripts/feedback-demo.mjs)."""
    return ('<script type="module">import { mountFeedback } from "./feedback.js?v=' + ver + '";\n'
            "const q = new URLSearchParams(location.search), here = /^(localhost|127\\.0\\.0\\.1)$/.test(location.hostname), to = here && /^http:\\/\\/localhost:\\d+$/.test(q.get('feedback') || '') ? q.get('feedback') + '/api/feedback' : null;\n"
            "mountFeedback({ preview: q.get('preview') === 'teacher' || (here && !to), url: to });</script>")
