"""tests/test_feedback.py: the module's feedback step (src/feedback.py). python3 -m unittest discover tests"""
import json, os, subprocess, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(ROOT, 'src'))
import feedback as F
from schedule import TUTH
P1 = os.path.join(ROOT, '..', 'intro-physics-i')
read = lambda *p: open(os.path.join(*p), encoding='utf8').read()

class Feedback(unittest.TestCase):
    def test_places(self):
        self.assertEqual(F.places(TUTH), {16: F.MODULES[0], 27: F.MODULES[1]})
        self.assertEqual(F.places({**TUTH, 'id': 's2'}), {})
    def test_built_pages(self):
        for k in range(1, 28):
            page = read(ROOT, 'bridge', f's1-{k:02d}.html')
            self.assertEqual(page.count('class="fbk"'), 1 if k in (16, 27) else 0, k)
            if k in (16, 27): self.assertGreater(page.index('<section id="feedback">'), page.index('<section id="memorize">'))
        self.assertFalse(any('class="fbk"' in read(ROOT, 'bridge', f) for f in os.listdir(os.path.join(ROOT, 'bridge')) if f.startswith('s2-')))
        self.assertEqual(read(ROOT, 'bridge', 'feedback.js'), read(ROOT, 'pages', 'bridge', 'feedback.js'))
    @unittest.skipUnless(os.path.exists(os.path.join(P1, 'grades', 'src', 'feedback-list.js')), 'intro-physics-i is not here')
    def test_same_as_the_service(self):
        self.assertEqual(read(ROOT, 'pages', 'bridge', 'feedback.js'), read(P1, 'afterclass', 'engine', 'feedback.js'))
        r = subprocess.run(['node', '--input-type=module', '-e', 'const { FEEDBACK } = await import(process.argv[1]); console.log(JSON.stringify(FEEDBACK[process.argv[2]]))',
                            'file://' + os.path.abspath(os.path.join(P1, 'grades', 'src', 'feedback-list.js')), F.COURSE], capture_output=True, text=True, check=True)
        c = json.loads(r.stdout)
        self.assertEqual([c['modules'], c['parts']], [F.MODULES, F.PARTS])

if __name__ == '__main__': unittest.main()
