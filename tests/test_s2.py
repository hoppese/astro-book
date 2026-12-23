"""The draft second semester (Spring 2028): all of it builds, says it is a draft, and stays out of today's students' way."""
import glob, os, re, unittest, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
import schedule_s2 as S

def pages(): return sorted(p for f in ('', 'bridge', 'class', 'plan', 'project', 'activity') for p in glob.glob(os.path.join(ROOT, f, 's2-*.html'))) + sorted(glob.glob(os.path.join(ROOT, 'book-s2', '*.html')))
def read(p):
    with open(p, encoding='utf8') as f: return f.read()

class Draft(unittest.TestCase):
    def test_there_are_pages(self):
        self.assertEqual(len(glob.glob(os.path.join(ROOT, 'class', 's2-[0-9][0-9].html'))), 28)
        for folder in ('bridge', 'plan', 'activity'):
            for src in glob.glob(os.path.join(ROOT, 'pages', folder, 's2-*.html')):
                self.assertTrue(os.path.exists(os.path.join(ROOT, folder, os.path.basename(src))), src)
    def test_banner_and_noindex(self):
        for p in pages():
            t = read(p)
            self.assertIn('Draft for Spring 2028', t, p); self.assertRegex(t, r'<meta name="robots" content="[^"]*noindex', p)
    def test_nothing_of_today_links_here(self):
        mine = set(pages())
        for p in glob.glob(os.path.join(ROOT, '*.html')) + [q for f in ('bridge', 'class', 'plan', 'project', 'book', 'sprint') for q in glob.glob(os.path.join(ROOT, f, '*.html'))]:
            if p in mine: continue
            self.assertNotRegex(read(p), r'href="[^"]*(?:(?:bridge|class|plan|project|activity)/s2-|s2-draft|book-s2)', p)
    def test_the_book_wears_this_courses_name(self):
        """a chapter opened from a draft page has this course's heading and menu, and no draft page opens semester 1's copy"""
        self.assertEqual({os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'book', '*.html'))}, {os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'book-s2', '*.html'))})
        for p in pages():
            t = read(p); self.assertNotIn('PHYS 115', t, p); self.assertNotRegex(t, r'href="[^"]*(?:/book/[\w-]*\.html|/book/"|(?<!project)(?<!s2)/s1-)', p)
            if 'book-s2' in p: self.assertIn('href="../s2-draft.html"', t, p); self.assertNotIn('sprints/', t, p)
    def test_dates(self):
        d = S.TUTH['dates']
        self.assertEqual(len(d), 28); self.assertTrue(all(x.weekday() in (1, 3) for x in d)); self.assertEqual(d, sorted(set(d)))
        self.assertFalse({x.isoformat() for x in d} & S.NO_CLASS)
    def test_every_project_step_is_on_a_class(self):
        for p in S.PROJECTS:
            n = [s[0] for s in p['steps']]; self.assertEqual(n, sorted(n), p['id']); self.assertTrue(all(1 <= k <= 28 for k in n))
    def test_american_spelling(self):
        for p in glob.glob(os.path.join(ROOT, 'pages', '*', 's2-*')):
            self.assertIsNone(re.search(r'\b(colour|centre|grey|metre|kilometre|favour|analyse)', read(p)), p)
    def test_guides_give_no_answers(self):
        """a guide may show a table to read from, never a finished one: every row a student fills in is empty"""
        t = read(os.path.join(ROOT, 'pages', 'activity', 's2-cluster-colors.html'))
        for star in ('X', 'Y', 'Z', 'yours, bright'): self.assertRegex(t, r'<td>%s</td>(<td></td>){4}' % star)

if __name__ == '__main__': unittest.main()
