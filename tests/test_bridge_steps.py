"""tests/test_bridge_steps.py: the build side of stepped Bridges (src/bridge_steps.py). Run from the repository:

    python3 -m unittest discover tests
"""
import os, re, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
import bridge_steps as B

PAGE = '''<!--QUESTION:Why?-->
<!--CHECKS (test)
far: back | A <b>light-year is a distance</b> | distance
  + distance
  - time :: It is how far light goes.
try-sky: back | try | Press <b>Turn the sky</b>.
  ? The stars move…
  - east to west :: no
  + west to east
math: ahead | \\( d = \\dfrac{s}{\\theta} \\) |
  + \\( d = \\dfrac{s}{\\theta} \\)
  - \\( d = s\\,\\theta \\) :: Upside down.
-->
<section id="back">
  <h2>Practice: the scale of space</h2>
  <ul class="knowlist"><li>A <b>light-year is a distance</b>: how far light travels in a year.</li></ul>
  <!--STEP:the sim-->
  <!--SIM:celestial-sphere-->
  <ol class="steps"><li>Press <b>Turn the sky</b>.</li></ol>
</section>
<section id="ahead">
  <h2>Prep: angles</h2>
  <p>The rule: \\( d = \\dfrac{s}{\\theta} \\), turned around.</p>
</section>
<section id="memorize">
  <h2>Memorize me</h2>
  <ul><li>A light-year is a distance.</li></ul>
</section>
'''

def run(page=PAGE):
    body, checks = B.parse_checks(page, 99)
    body = B.place_checks(body, checks, 99)
    return B.make_steps(body, 99), checks

class Parse(unittest.TestCase):
    def test_parse(self):
        body, checks = B.parse_checks(PAGE, 1)
        self.assertNotIn('<!--CHECKS', body)
        self.assertEqual([c['id'] for c in checks], ['far', 'try-sky', 'math'])
        self.assertEqual(checks[0]['blank'], 'distance')
        self.assertTrue(checks[1]['tryit']); self.assertEqual(checks[1]['ask'], 'The stars move…')
        self.assertEqual(checks[1]['choices'][1], ['west to east', True, ''])
        self.assertEqual(checks[2]['blank'], checks[2]['at'])          # an empty blank means all of the quoted words
    def test_no_block(self):
        self.assertEqual(B.parse_checks('<section id="back"></section>', 1)[1], None)
    def test_bad_blocks(self):
        for bad, why in [('x: back | a | a\n  + a\n', '2 or 3 choices'), ('x: back | a | a\n  + a\n  + b :: c\n', 'exactly one'),
                         ('x: back | try | a\n  + a\n  - b :: c\n', 'needs its question'), ('x: back | a\n  ? q\n  + a\n  - b :: c\n', 'only a try-it'),
                         ('x: back | a\n  + a\n  - b :: c\nx: back | b\n  + a\n  - b :: c\n', 'two checks'), ('  + a\n', 'must start'),
                         ('x: back | a\n  * a\n', 'must start with'), ('x: back | a\n  + a\n  - b\n', 'needs its reason')]:
            with self.assertRaises(SystemExit) as e: B.parse_checks('<!--CHECKS t\n' + bad + '-->', 3)
            self.assertIn(why, str(e.exception)); self.assertIn('STEPS/CHECKS: bridge 3', str(e.exception))

class Place(unittest.TestCase):
    def test_placed(self):
        (body, titles), checks = run()
        self.assertIn('<b>light-year is a <span class="rc-ans" data-rc="far">distance</span></b>', body)
        self.assertIn('<li class="rc-li"><span class="rc rc-try" data-rc="try-sky"', body)
        self.assertIn('<span class="rc-ans" data-rc="math">\\( d = \\dfrac{s}{\\theta} \\)</span>', body)
        # the right choice is stored as a hash, never as a plain index
        self.assertNotIn('data-ok', body)
        self.assertIn(f'data-v="{B.fnv("try-sky|1")}"', body)
        self.assertEqual(B.fnv('a|0'), '574cc640')
    def test_words_must_be_there_once(self):
        for old, new in [('A <b>light-year is a distance</b>: how', 'A <b>light-year is a length</b>: how'),     # edited away
                         ('<h2>Prep: angles</h2>', '<h2>Prep: angles</h2><p>\\( d = \\dfrac{s}{\\theta} \\)</p>')]:  # twice
            with self.assertRaises(SystemExit) as e: run(PAGE.replace(old, new))
            self.assertIn('exactly once', str(e.exception))
    def test_only_in_its_section(self):
        # the Memorize me line has the same words, but the check looks in section back only
        (body, _), _ = run()
        self.assertEqual(body.count('class="rc-ans"'), 2)
    def test_not_in_a_comment_or_tag(self):
        page = PAGE.replace('<!--SIM:celestial-sphere-->', '<!-- A light-year is a distance -->\n  <!--SIM:celestial-sphere-->')
        run(page)   # the comment is not a second hit
    def test_try_needs_a_list(self):
        page = PAGE.replace('try-sky: back | try | Press <b>Turn the sky</b>.', 'try-sky: back | try | how far light travels')
        with self.assertRaises(SystemExit) as e: run(page)
        self.assertIn('Try-this list', str(e.exception))
    def test_blank_cannot_cut_math(self):
        page = PAGE.replace('math: ahead | \\( d = \\dfrac{s}{\\theta} \\) |', 'math: ahead | \\( d = \\dfrac{s}{\\theta} \\) | d =')
        with self.assertRaises(SystemExit) as e: run(page)
        self.assertIn('formula', str(e.exception))

class Steps(unittest.TestCase):
    def test_steps(self):
        (body, titles), _ = run()
        self.assertEqual(titles, ['Practice: the scale of space', 'Practice: the sim', 'Prep: angles', 'Memorize me'])
        self.assertEqual(len(re.findall(r'<div class="st-step"', body)), 4)
        self.assertNotIn('<!--STEP', body)
        # the section's heading stays outside the steps
        self.assertRegex(body, r'<section id="back">\s*<h2>Practice: the scale of space</h2>\s*<div class="st-step" id="st-1"')
    def test_a_step_needs_a_check(self):
        page = PAGE.replace('<p>The rule:', '<!--STEP:more-->\n  <p>No check here.</p>\n  <p>The rule:')
        page = page.replace('<!--STEP:more-->\n  <p>No check here.</p>\n  <p>The rule:', '<p>No check here.</p>\n  <!--STEP:more-->\n  <p>The rule:')
        with self.assertRaises(SystemExit) as e: run(page)
        self.assertIn('has no check', str(e.exception))
    def test_marker_at_top_level(self):
        page = PAGE.replace('<ul class="knowlist"><li>A', '<ul class="knowlist"><li><!--STEP:x-->A')
        with self.assertRaises(SystemExit) as e: run(page)
        self.assertIn('top level', str(e.exception))
    def test_every_try_list_needs_a_check(self):
        page = PAGE.replace('<p>The rule:', '<div class="hw-try"><ol class="hw-steps"><li>Open the planetarium.</li></ol></div>\n  <p>The rule:')
        with self.assertRaises(SystemExit) as e: run(page)
        self.assertIn('no try-it check', str(e.exception))
    def test_marker_after_h2_names_the_first_step(self):
        (body, titles), _ = run(PAGE.replace('<h2>Prep: angles</h2>', '<h2>Prep: angles</h2>\n  <!--STEP:the rule-->'))
        self.assertEqual(titles[2], 'Prep: the rule')

class TheBridges(unittest.TestCase):
    """The real stepped Bridges build, and keep their promises."""
    def test_real_bridges(self):
        root = os.path.join(HERE, '..', 'pages', 'bridge')
        n = 0
        for f in sorted(os.listdir(root)):
            if not re.fullmatch(r's[12]-\d\d\.html', f): continue
            with open(os.path.join(root, f), encoding='utf8') as fh: src = fh.read()
            body, checks = B.parse_checks(B.passages(src, f)[0], f)
            if not checks: continue
            n += 1
            self.assertEqual([c['id'] for c in checks if len(c['choices']) != 3 and not c.get('tryit')], [], f'{f}: a blank has three choices (Seth, 2026-12-31)')
            body = B.place_checks(body, checks, f)
            body, titles = B.make_steps(body, f)
            self.assertEqual(titles[-1], 'Memorize me')
            self.assertGreaterEqual(len(titles), 3)
            rights = [[x[1] for x in c['choices']].index(True) for c in checks]
            self.assertTrue(0 in rights and 1 in rights, f'{f}: the right choice is always in the same place')
        self.assertGreaterEqual(n, 7)

class VideoOrPassage(unittest.TestCase):
    PAGE = '''<!--CHECKS
a: back | first thing | first
  + first
  - other :: no
-->
<section id="back"><h2>Practice: x</h2><p>The first thing.</p>
<!--VIDEO:todo|A title (Seth, 3 minutes or less)-->
<!--INSTEAD:%s-->
<!--STEP:the passage-->
<!--CHECKS
b: back | second thing | second
  - other :: no
  + second
-->
<p>The second thing.</p>
<!--/INSTEAD-->
</section>'''
    def test_on(self):
        body, cut = B.passages(self.PAGE % 'on', 1)
        self.assertEqual(cut, ['A title (Seth, 3 minutes or less)']); self.assertNotIn('VIDEO:', body); self.assertIn('The second thing.', body)
        self.assertEqual([c['id'] for c in B.parse_checks(body, 1)[1]], ['a', 'b'])
    def test_off(self):
        body, cut = B.passages(self.PAGE % 'off', 1)
        self.assertEqual(cut, []); self.assertIn('VIDEO:todo', body); self.assertNotIn('second', body); self.assertNotIn('STEP', body)
        self.assertEqual([c['id'] for c in B.parse_checks(body, 1)[1]], ['a'])
    def test_mistakes_stop_the_build(self):
        with self.assertRaises(SystemExit): B.passages(self.PAGE % 'maybe', 1)
        with self.assertRaises(SystemExit): B.passages((self.PAGE % 'on').replace('<!--/INSTEAD-->', ''), 1)
        with self.assertRaises(SystemExit): B.passages((self.PAGE % 'on').replace('<!--STEP:the passage-->', ''), 1)
    def test_every_passage_can_be_switched_off(self):
        root = os.path.join(HERE, '..', 'pages', 'bridge')
        for f in sorted(os.listdir(root)):
            if not re.fullmatch(r's1-\d\d\.html', f): continue
            with open(os.path.join(root, f), encoding='utf8') as fh: src = fh.read()
            if '<!--INSTEAD:' not in src: continue
            for one in ('on', 'off'):
                body, checks = B.parse_checks(B.passages(re.sub('INSTEAD:(on|off)', 'INSTEAD:' + one, src), f)[0], f)
                B.make_steps(B.place_checks(body, checks, f), f)

class TwoBlanks(unittest.TestCase):
    def test_panels_in_the_order_of_the_blanks_and_numbered(self):
        page = '''<!--CHECKS
b: back | second thing | second
  + second
  - other :: no
a: back | first thing | first
  + first
  - other :: no
-->
<section id="back"><h2>Practice: x</h2><p>The first thing and the second thing.</p></section>'''
        body, checks = B.parse_checks(page, 1)
        out = B.place_checks(body, checks, 1)
        self.assertLess(out.index('class="rc" data-rc="a"'), out.index('class="rc" data-rc="b"'))
        self.assertIn('data-rc="a" data-n="1"', out); self.assertIn('data-rc="b" data-n="2"', out)
        self.assertEqual(out.count('<span class="rc-k">Drag into the blank</span>'), 2)     # steps.js gives the two one pool of words

if __name__ == '__main__':
    unittest.main()
