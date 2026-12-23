"""src/book_s2.py: how book-s2/ (the book in Astronomy 2's copy) differs from book/, chapter by chapter. Semester 1's sources and pages
stay as they are; s2_build.book_copy() calls chapter() on each finished page.

  EDITS     whole elements replaced: (tag, the words it begins with, its new HTML). Exactly one element must match, or the build stops.
            Or 'ex': a piece of text, 'exre': a pattern (each found exactly once), 'all': a pattern found anywhere.
  MEMO      "Memorize me" of each chapter of this course: lines of the Bridges' own lists, word for word, read from pages/bridge/s2-NN.html
            as (Bridge, line). So a chapter can never ask for more than the Bridges, and a changed Bridge changes the chapter.
  LEVEL     no logarithms, no trigonometry, formulas in words. What goes beyond that stands in a "Dig deeper", which in these chapters
            says "not on the exams".
intro-astronomy/questions/s2/check_course.py checks the finished pages (lists, promises, level).
"""
import html, os, re
import common as S

def dig(title, body): return f'<details class="dig"><summary><span class="dig-k">Dig deeper</span> <span class="dig-t">{title}</span></summary><div class="dig-body">{body}</div></details>'
R = r'\[ %s \]'
EDITS = {
 'sun': [('ex', 'after N steps it is only about √N steps from where it began', 'after 10,000 steps it is only about 100 steps from where it began')],
 'light': [
  ('p', 'Both methods need the size', '<p>Both methods need the size of the Earth’s orbit, the astronomical unit. In class 2 you repeat the first one, with Io, in the planetarium. So this chapter does not give the answer.</p>'),
 ],
 'spectra': [
  ('ex', 'You will sort real stars this way, and check the order against their colors, in the', 'In class 5 you sort seven real stars this way, and check the order against their colors, in the'),
 ],
 'star-distances': [
  ('ex', 'the small-angle rule from semester 1', 'the small-angle rule'),
  ('ex', 'You measure parallax twice, the same way each time:', 'You measure parallax twice, in classes 9 and 10, the same way each time:'),
  ('ex', '<b>With real stars.</b>', '<b>For a real star.</b>'),
  ('ex', 'Finding those stars’ distances is the point of the activities, so this chapter does not give them.', 'Finding that star’s distance is the point of class 10, so this chapter does not give it.'),
 ],
 'brightness': [
  ('p', 'This is the inverse square law. In symbols', '<p>This is the <b>inverse square law</b>: 2 times as far, a quarter as bright; 3 times as far, a ninth. You will use it in words, to compare two stars.</p>'),
  ('p', '\\[ F = ', ''),
  ('p', 'where \\(4\\pi d^2\\) is the area', ''),
  ('p', '\\[ \\dfrac{L_1}', ''),
  ('p', 'For example, two stars look equally bright', '<p>For example, two stars look equally bright, but one is 10 times as far away. The far one must give out 10 × 10 = 100 times as much light.</p>'
        + dig('The law in symbols', '<p>A star of luminosity \\(L\\) at a distance \\(d\\) spreads its light over a sphere of area \\(4\\pi d^2\\):</p><p>' + R % r'F = \dfrac{L}{4\pi d^2}' + '</p>')),
  ('p', 'An example of the second direction', '<p>An example of the second direction. A star has the same luminosity as the Sun, but it looks 400 times fainter than the Sun would from 10 parsecs. 20 × 20 is 400, so it is 20 times as far: 200 parsecs.</p>'),
  ('p', 'In class you will use both directions', '<p>You do both in class. In class 11 you find how many times as far one of two equal stars is (in a made-up cluster). In class 12 you go the other way, and find the luminosity of real stars from their brightness and distance.</p>'),
  ('p', 'A star closer than 10 pc looks brighter', '<p>A star closer than 10 parsecs looks brighter than its absolute magnitude; a star farther away looks fainter. Every factor of 10 in distance is a factor of 100 in brightness: 5 magnitudes.</p>'),
  ('ex', '(2 million)<sup>2</sup>: about 4 trillion times', '2 million times 2 million: about 4 trillion times'),
 ],
 'hr': [
  ('li', 'Both axes are logarithmic.', '<li><b>The scales go in factors, not in equal steps.</b> Each line up is ten (or a hundred) times more luminous than the one below, because stars range from a ten-thousandth of the Sun’s luminosity to a million times it.</li>'),
  ('p', 'A star’s luminosity is its area times', '<p>A star’s luminosity is its area times the light from each square meter. A star twice as hot gives 2 × 2 × 2 × 2 = 16 times the light from each square meter. So compare a star with the Sun in three steps: how many times as hot, so how much light from each square meter; so how much area it needs for its luminosity; so how wide it is.</p>'),
  ('p', '\\[ \\dfrac{L}{L_\\odot} =', ''),
  ('p', 'Turned round, this gives a star’s radius', ''),
  ('p', '\\[ \\dfrac{R}{R_\\odot} =', ''),
  ('p', 'For example, a star with the Sun’s temperature', '<p>For example, a star with the Sun’s temperature but 100 times its luminosity must have 100 times the Sun’s area. 10 × 10 is 100, so it is 10 times as wide. A star twice as hot as the Sun with the same luminosity needs only 1/16 of the area: it is a quarter as wide.</p>'),
  ('ex', 'Find the places where it stays the Sun’s size.', 'Find the places where it stays the Sun’s size. (Read the number at the end of the last line. You do not need the formula before it.)'),
  ('exre', r'You will work out real stars’ sizes this way in class and in the <a [^>]*>.*?</a>\.', 'You work out sizes this way in class 13. Before that, in class 12, you measure where real stars stand: <a href="../activity/s2-hr-stars.html">Build the H–R diagram</a>.'),
  ('details', 'Dig deeper Why the lines of equal size are straight', dig('The rule in symbols', '<p>With \\(R_\\odot\\), \\(T_\\odot\\) and \\(L_\\odot\\) for the Sun’s radius, temperature and luminosity:</p><p>' + R % r'\dfrac{L}{L_\odot} = \left(\dfrac{R}{R_\odot}\right)^2 \times \left(\dfrac{T}{T_\odot}\right)^4' + '</p>')),
  ('ex', 'both axes are logarithmic', 'each line up is a factor'),
 ],
 'binaries': [
  ('ex', 'In semester 1 you weighed the Sun with the Earth’s orbit, and Jupiter with its moons.', 'The Sun is weighed with the Earth’s orbit, and Jupiter with its moons.'),
  ('p', 'The rule is a ratio, like a seesaw', '<p>The rule is a ratio, like a seesaw. If one star moves 4 times as fast as the other, its circle is 4 times as wide, and it has a quarter of the other’s mass.</p>'),
  ('p', '\\[ \\dfrac{M_1}{M_2}', ''),
  ('p', 'where \\(a_1\\) and', '<p>So measure which star moves more, and you know which is heavier, and by how much.</p>'),
  ('p', 'The ratio splits the mass', '<p>The ratio shares the mass out between the two stars. The total comes from Kepler’s third law with masses. In words: multiply distance × distance × distance (between the stars, in au). Divide by the time for one turn, in years, and divide by it again. That is the mass of both, in Suns.</p>'),
  ('p', '\\[ M_1 + M_2 =', ''),
  ('p', 'For the Earth and the Sun, \\(a = 1\\)', '<p>For the Earth and the Sun, everything is 1: one Sun. Now a made-up pair, 10 au apart, that goes around once in 20 years. 10 × 10 × 10 is 1,000. Divided by 20, and by 20 again: <b>2.5 Suns</b>. If the first star moves 4 times as fast as the second, it gets one part of five, and the second gets four: 0.5 and 2.0 Suns.</p>'),
  ('ex', 'which is why the simple form worked in semester 1.', 'so nobody notices the planet’s share.</p><p>In symbols, with both masses in Suns, the distance \\(a\\) in au and the time \\(T\\) in years: \\(M_1 + M_2 = \\dfrac{a^3}{T^2}\\).'),
  ('exre', r'In the <a href="[^"]*lab=binaries">binaries activity</a> you time a real eclipsing binary and weigh a real spectroscopic one\.', 'In class 16 you time two eclipses of a real pair, Algol, in the <a href="../activity/s2-algol.html">planetarium</a>, and weigh it. (The speeds of its two stars are given.)'),
 ],
 'star-birth': [
  ('ex', 'on a logarithmic scale from', 'on a scale that goes in factors, from'),
  ('ex', 'roughly in proportion to its mass \\(M\\). It burns that fuel at a rate set by its luminosity \\(L\\). So', 'roughly in proportion to its mass. It burns that fuel at a rate set by its luminosity. So its lifetime is its fuel divided by how fast it burns it: mass divided by luminosity.'),
  ('p', '\\[ \\text{lifetime}', ''),
 ],
 'clusters': [
  ('exre', r'You will read the turnoffs of real clusters in the <a href="[^"]*lab=clusters">clusters activity</a> and in your own telescope images\.', 'In class 18 you read the turnoffs of <a href="../activity/s2-cluster-age.html">four real clusters</a>.'),
  ('ex', 'You will make such diagrams in class and in the activities.', 'You make such diagrams in class 13, of a made-up cluster, and in class 14, of your team’s own.'),
 ],
 'candles': [
  ('ex', 'The light from a source spreads over a sphere of area \\(4\\pi d^2\\). Twice as far', 'The light from a source spreads over a sphere. Twice as far'),
  ('ex', 'the reading gives back the distance.', 'the reading gives back the distance. (You do not need the formula in it.)'),
  ('p', 'Turned round, the inverse-square law gives the distance:', '<p>Turned round, the law gives the distance. A candle that looks 100 times as faint as its twin is 10 times as far away, because 10 × 10 is 100. The hard part is never this step. It is knowing that the two are twins.</p>'),
  ('p', '\\[ d = \\sqrt', ''),
  ('p', 'where \\(L\\) is the luminosity and', ''),
  ('ex', 'gives the distance:</p>', 'gives the distance.</p>'),
  ('p', '\\[ m - M', ''),
  ('ex', 'You will do the whole recipe yourself in the Cepheid activity, so this chapter does not give the law’s numbers.', 'You do not need the law’s numbers. In class 21 you use a simpler candle, the next one.'),
  ('ex', ' You will repeat his measurement in an activity.', ''),
  ('ex', 'You will tell the two kinds apart by their light curves in the supernova activity.', 'In class 22 you tell the two kinds apart by their light curves.'),
  ('ex', 'ranges rough; logarithmic scale', 'ranges rough; the scale goes in factors'),
 ],
 'relativity': [
  ('ex', 'What happens as the speed gets close to \\(c\\)?', 'What happens as the speed gets close to \\(c\\)? (γ, “gamma”, is only a name for “how many times as long”.)'),
  ('p', 'For Bob, the light’s path is a longer diagonal', '<p>For Bob, the light’s path is a longer diagonal, but the light goes no faster. So each tick takes longer: Bob sees Alice’s clock running slow. This is <b>time dilation</b>. At 0.6 of the speed of light each tick takes 1.25 times as long, at 0.8 it takes 1.67 times as long.</p>'),
  ('p', '\\[ \\gamma', ''),
  ('ex', 'At everyday speeds \\(\\gamma\\) is so close to 1', 'At everyday speeds the factor is so close to 1'),
  ('p', 'As the speed gets close to \\(c\\), γ grows', '<p>The rule behind the table: \\(\\gamma = \\dfrac{1}{\\sqrt{1 - v^2/c^2}}\\). As the speed gets close to \\(c\\), γ grows without limit. Nothing with mass can reach \\(c\\): it would take an infinite amount of energy.</p>'),
  ('details', 'Dig deeper The twins', ''),
  ('p', 'Moving objects are also shorter', '<p>Moving objects are also shorter along their direction of motion, by the same factor: <b>length contraction</b>. From the muon’s point of view, its life is as short as ever, but the atmosphere rushing toward it is squashed thin.</p><p><b>The twins.</b> One twin flies to a star at nearly the speed of light and back; the other stays home. The traveler comes back <b>younger</b>. It is not a contradiction, because the two are not alike: only the traveler turns round, changing speed and direction. Particle accelerators and atomic clocks flown in aircraft have both confirmed the effect.</p>'),
  ('ex', 'You will see why it needed an eclipse in class.', 'In class 23 you see why it needed an eclipse.'),
 ],
 'black-holes': [
  ('figure', 'Try it. Squeeze the Sun.', '<p><b>Try it.</b> Squeeze the Sun. How small must it be before even light cannot escape?</p><figure><div data-s2cos="squeeze">This figure needs JavaScript. In words: at the size of the Earth you need about 6,400 km/s, at a radius of 10 km more than half the speed of light, at 3 km all of it.</div></figure><script type="module" src="../activity/s2-cosmos.js"></script>'),
  ('ex', 'You will weigh it in class. Nearly every', 'You weigh it in class 24, from the orbit of one star. Nearly every'),
  ('ex', 'weigh it with Kepler’s third law, from the visible star’s orbit.', 'weigh it from the visible star’s orbit, as in class 16.'),
 ],
 'universe': [
  ('p', '\\[ v = H_0', '<p>\\[ v = H \\times d \\]</p>'),
  ('p', 'This is the Hubble law, and', '<p>In words: twice as far, twice as fast. This is the <b>Hubble law</b>, and \\(H\\) is the <b>Hubble constant</b>: how many km/s faster a galaxy recedes for every million parsecs farther away it is. You measure it in class 26. So the text of this chapter does not give its value. The sim at the end does: open it after class 26.</p>'),
  ('p', 'The Hubble law gives its date.', '<p>The Hubble law gives its date. A galaxy has taken a time to get where it is: its distance divided by its speed. A galaxy twice as far moves twice as fast, so that time is the same for every galaxy. It is roughly the age of the universe.</p>'),
  ('p', '\\[ \\text{age}', ''),
  ('p', 'You will turn your own Hubble constant into an age', '<p>In class 26 you turn your own Hubble constant into an age.</p>'),
  ('details', 'Dig deeper Today’s accepted age', dig('Today’s accepted age (read this after class 26)', '<p>From detailed maps of the cosmic background, the universe is about <b>13.8 billion years</b> old. That the simple division comes out close to it is partly luck: the expansion first slowed down, then sped up (<a href="#dark-energy">Speeding up</a>).</p>')),
  ('ex', 'You will work out in class how much the universe has stretched since it was released.', 'In class 27 you work out how much the universe has stretched since it was released.'),
  ('li', 'Explain why \\(\\dfrac{1}{H_0}\\)', '<li>Explain why distance divided by speed is the same for every galaxy, and roughly the age of the universe. Would a bigger Hubble constant mean an older or a younger universe?</li>'),
  ('ex', '<h3 id="course-sims">Sims</h3>', '<h3 id="course-sims">Sim, for after class 26</h3><p>It opens with today’s accepted value of the Hubble constant and the age that goes with it, on the screen. Measure both yourself first, in class 26. Then compare.</p>'),
  ('all', r', about 13\.8 billion years ago(?=\.")', ''),
 ],
}
L = lambda b, *n: [(b, k) for k in (n or range(1, 9))]
MEMO = {      # (Bridge, line of its list, counted from 1)
 'light': L(1) + L(2, 1, 2),
 'blackbodies': L(2, 3, 4, 5) + L(3) + L(4, 3),
 'spectra': L(4, 1, 2) + L(5, 1, 2, 3, 4) + L(6, 1) + L(14, 1),
 'telescopes': L(5, 5),
 'sun': L(6, 2, 3, 4, 5) + L(7) + L(8, 1, 2),
 'star-distances': L(8, 3, 4, 5) + L(9) + L(10, 1),
 'brightness': L(10, 2, 3, 4, 5) + L(11, 1) + L(14, 2),
 'hr': L(11, 2, 3, 4) + L(12, 1, 2, 3, 4) + L(13, 1) + L(14, 3),
 'binaries': L(15) + L(16, 1, 2),
 'star-birth': L(13, 3, 4, 5) + L(16, 3, 4, 5) + L(17, 1, 2),
 'clusters': L(12, 5) + L(13, 2) + L(17, 3, 4, 5) + L(18, 4),
 'star-death': L(18, 1, 2, 3) + L(19) + L(20, 1),
 'candles': L(20, 2, 3, 4) + L(21) + L(27, 2),
 'relativity': L(22),
 'black-holes': L(23),
 'milky-way': L(24) + L(25, 1),
 'universe': L(25, 2, 3, 4) + L(26) + L(27, 1),
}
def lines(n):
    """The lines of Bridge n's "Memorize me" list, as written."""
    t = open(os.path.join(S.PAGES, 'bridge', f's2-{n:02d}.html'), encoding='utf8').read()
    return [re.sub(r'\s+', ' ', x).strip() for x in re.findall(r'<li>(.*?)</li>', t[t.index('<section id="memorize"'):], re.S)]
def memo(cid): return [x for b, k in MEMO[cid] for x in lines(b)[k - 1:k]]

plain = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).replace(' .', '.').replace(' ,', ',').strip()
def chapter(cid, t):
    """One chapter of this course, from the finished page t of book/."""
    for tag, words, new in EDITS.get(cid, []):
        where = f'book_s2.EDITS, {cid}: "{words[:60]}"'
        if tag == 'all': t, k = re.subn(words, lambda m: new, t); assert k, where
        elif tag in ('ex', 'exre'):
            pat = words if tag == 'exre' else r'(?:<span class="term"[^>]*>|</span>)?'.join(re.escape(w) for w in re.split(r'(?<= )|(?= )|(?=[.,;:’”)<])', words) if w)      # the build marks glossary words
            k = len(re.findall(pat, t)); assert k == 1, (where, k); t = re.sub(pat, lambda m: new, t)
        else:
            hits = [m for m in re.finditer(rf'<{tag}\b[^>]*>.*?</{tag}>', t, re.S) if plain(m[0]).startswith(plain(words))]; assert len(hits) == 1, (where, len(hits))
            t = t[:hits[0].start()] + new + t[hits[0].end():]
    a = t.index('<section id="memorize"'); b = t.index('</section>', a)
    t = (t[:a] + '<section id="memorize">\n  <h2>Memorize me</h2>\n  <p class="sketch-note">The same lines as in your Bridges: what the exams expect you to know by heart. The rest of the chapter helps you to understand them.</p>\n  <ul>\n'
         + ''.join(f'    <li>{x}</li>\n' for x in memo(cid)) + '  </ul>\n' + t[b:])
    t = t.replace('<span class="dig-k">Dig deeper</span>', '<span class="dig-k">Dig deeper · not on the exams</span>')
    return re.sub(r'(<h3 id="course-(?:in-the-planetarium|with-the-telescopes)">.*?</h3>)', r'\1<p class="sketch-note">Extra, unless your class page sends you here. Some of these use formulas that this course does not need.</p>', t)
