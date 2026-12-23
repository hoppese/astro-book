"""The DRAFT schedule of the second semester ("Astronomy 2": stars, galaxies and the universe) for Spring 2028, in the same
shape as schedule.py's TUTH, so the same builders make its pages (src/s2_build.py). Seth has not approved it: the plan,
the reasons and his open decisions are in intro-astronomy/PLAN-SPRING-2028.md.

TO PUT IN THE REAL DATES: edit START, NO_CLASS and BREAK (three lines) and run python3 build.py. The term's first and last
days, the break and Earlham Day are from the registrar's published 2027-28 calendar (mwf_plan.py has the source). What is
PROVISIONAL is that the class meets on Tuesdays and Thursdays from 2:30 to 3:50, as in Spring 2027.
"""
import datetime as _D
from schedule import _tuth

START = _D.date(2028, 1, 25)                                    # the first class (a Tuesday or Thursday)
NO_CLASS = {'2028-03-07', '2028-03-09'}                         # class days with no class
BREAK = ('2028-03-07', 'Spring break (Mar 4-12)', 'Mar 4 to 12')   # the first missed day, and how the calendar says it

# As TUTH: (blocks, src). src = the class numbers of the old 41-class Monday/Wednesday/Friday plan of semester 2
# (mwf_plan.SEMESTERS[1]) each class draws on: their labs, book chapters and 50-minute lesson plans.
TUTH = dict(id='s2', term='Spring 2028', time='2:30 p.m.', plan=1, draft=True, course='Astronomy 2', course_name='Stars, galaxies and the universe',
            hours='2:30 to 3:50 p.m.', dates=_tuth(START, 28, NO_CLASS), breaks={BREAK[0]: BREAK[1]}, break_days=BREAK[2], exam_week='May 8 to 11', classes=[
  # ---- 1. What can light tell us about a star?
  ([('lec', 'Welcome back: all we know of a star comes in as light', 'The five clues in starlight'), ('sky', 'A star cluster through two filters', 'Skynet accounts, and the first request')], [1]),
  ([('lec', 'What light is', 'Waves, the spectrum and photons'), ('lab', 'The speed of light from Io', 'Rømer’s measurement of 1676')], [2, 3]),
  ([('lec', 'Hotter is bluer', 'Blackbodies and Wien’s law'), ('lab', 'The colors of the stars', 'Temperatures of seven stars, from two filters')], [4, 6]),
  ([('lec', 'How much light a star gives off', 'Temperature to the fourth power, and size'), ('sky', 'Your star cluster: from colors to temperatures', '')], [5]),
  ([('lec', 'Reading a spectrum', 'Atoms and their lines'), ('lab', 'Sorting the stars by their spectra', 'What Annie Jump Cannon did')], [7, 9]),
  ([('lec', 'The Doppler effect, and telescopes', ''), ('sky', 'A picture in three colors', 'Red, green and blue from black and white')], [8]),
  # ---- 2. What is the Sun?
  ([('lec', 'The Sun’s surface, and what holds the Sun up', ''), ('act', 'How fast does the Sun turn?', 'Real sunspots on the planetarium’s screen, traced on paper')], [10, 11]),
  ([('lec', 'What powers the Sun', 'Fusion and neutrinos'), ('sky', 'Your team’s own star cluster', 'Send the request; then practice in pairs')], [12]),
  # ---- 3. How far, how bright, how big?
  ([('lec', 'How far are the stars? Parallax', ''), ('out', 'Parallax outdoors', 'Your own baseline, your own “pardegree”. Rain or snow: the same work indoors, on three made-up photos')], [13, 14]),
  ([('lec', 'The parsec, and the nearest stars', ''), ('act', 'The parallax of Alpha Centauri', 'Three pictures made for this activity, from the real stars at their real places')], [15]),
  ([('lec', 'Bright or just near? The inverse square law', 'Magnitudes without logarithms'), ('act', 'Measuring a star’s brightness', 'Astro Stack: the circle, the ring and a comparison star')], [16]),
  ([('lec', 'The H-R diagram', ''), ('lab', 'Build the H-R diagram', 'From stars you measure')], [17, 19]),
  ([('lec', 'How big are the stars?', 'The Sun, Sirius and Betelgeuse'), ('act', 'A cluster’s H-R diagram', 'A sample cluster, made up for this course; your own cluster in class 14')], [18]),
  ([('rev', 'Midterm review', ''), ('sky', 'Two jobs in each team', 'Ask for two nebulae; your own cluster’s H-R diagram')], [20]),
  ([('test', 'Midterm exam', 'The full 80 minutes')], [21]),
  # ---- 4. How do stars live and die?
  ([('lec', 'Weighing the stars: binaries', ''), ('lab', 'Weighing a double star', 'Two eclipses of Algol, in the planetarium. At the end you meet your group for the observing project')], [22, 23]),
  ([('lec', 'How stars are born and live', ''), ('sky', 'A cloud where stars are born', 'A made-up sample first, then your own Carina Nebula')], [24, 25]),
  ([('lec', 'Star clusters and their ages', ''), ('act', 'How old is your cluster?', 'Four real clusters and one clock')], [26, 27]),
  ([('lec', 'How stars like the Sun die', 'Giants and white dwarfs'), ('sky', 'A star that has died', 'A made-up sample first, then your own Eight-Burst Nebula')], [28]),
  ([('lec', 'How heavy stars die', 'Supernovae, neutron stars and pulsars'), ('act', 'Observing project: work time', 'Check the images that have come back; ask again if needed')], [29]),
  # ---- 5. How far can we measure?
  ([('lec', 'Standard candles: the stars that pulse', ''), ('act', 'A star that pulses: a light curve and a distance', 'Sample images, made up for this course; then a look at the class’s own week of Omega Centauri')], [30]),
  ([('lec', 'Standard candles: exploding stars', 'Type Ia supernovae'), ('act', 'How far is that supernova?', 'Real light curves, one laid on the other')], [35]),
  # ---- 6. Where does gravity win?
  ([('lec', 'Relativity', 'One speed of light for everyone; gravity bends space and time'), ('act', 'Observing project: work time', 'Edit your image and measure something in it')], [32, 33]),
  ([('lec', 'Black holes and gravitational waves', ''), ('act', 'Observing project: work time', 'The history: who observed it first, and who was involved')], [34]),
  # ---- 7. How big is the universe, and where did it come from?
  ([('lec', 'The Milky Way, other galaxies and dark matter', ''), ('sky', 'Two galaxies: M83, and our own', 'How wide is one (your pictures), how fast does the other turn (made-up signals, measured speeds)?')], [36, 37]),
  ([('lec', 'The expanding universe', 'Redshift and distance'), ('act', 'How fast is the universe growing?', 'Your own supernovae and their galaxies’ redshifts: the Hubble constant, and an age')], [38]),
  ([('lec', 'The Big Bang, and the whole ladder', ''), ('rev', 'Review for the final', 'Seven units, seven tasks, notes closed')], [39]),
  ([('act', 'Observing project presentations', 'Each group: its own image, how they edited it, what they measured in it, and its history')], [40]),
])
MIDTERM = 15
assert len(TUTH['classes']) == len(TUTH['dates']) == 28 and TUTH['classes'][MIDTERM - 1][0][0][0] == 'test'
assert all(d.weekday() in (1, 3) for d in TUTH['dates'])

IDEAS = {28: 0}
MINUTES = ('about 35 minutes', 'about 40 minutes')
MINUTES_FOR = {**{n: ('about 30 minutes', 'about 50 minutes') for n in (2, 3, 4, 5, 6, 10, 11, 12, 13, 16, 26)},      # as in the lesson plans
               14: ('about 45 minutes', 'about 35 minutes'), 8: ('about 40 minutes', 'about 40 minutes'), 9: ('about 25 minutes', 'about 55 minutes, with the walk')}

KICKOFFS = {n: 'open from 2:30 to 2:45 p.m.' for n in range(2, 29) if n != MIDTERM}
NO_PLANETARIUM = {4, 6, 8, 13, 14, 17, 19, 20, 23, 24, 26, 27, 28}      # neither the guide nor the lesson plan of these days uses it
SIM_AFTER = {26: 'to play with after you have your own number. (It opens with one on the screen.)'}
GO = {5: 's2-sort-spectra', 7: 's2-sun-spin', 12: 's2-hr-stars', 22: 's2-supernova', 26: 's2-hubble', 27: 's2-review-final'}
ALSO = ': has the telescope sent anything? In Skynet, open My Observatory, Optical Observing.'

PROJECTS = [
  dict(id='star-colors', title='The colors of a star cluster', short='Star colors', kind='scope', guides=['skynet-star-colors'], own=[('s2-request-cluster', 'Ask for a star cluster through two filters (class 1)'), ('s2-cluster-colors', 'From two pictures to the temperatures of the stars (class 4)'), ('s2-cluster-own', 'Your own cluster, M67 (when your pictures are back)')],
       about='You ask a robotic telescope for a star cluster through a blue and a visual filter. A star’s light through one, divided by its light through the other, gives its temperature.',
       steps=[(1, 'Request', 'Your cluster through two filters', 1), (2, 'Check', 'Look at your observation page: has anything come back?', None), (4, 'Measure', 'From colors to temperatures', 1)]),
  dict(id='three-colors', title='A picture in three colors', short='Three colors', kind='scope', guides=['skynet-color-images'], own=[('s2-three-colors', 'A picture in three colors (request after class 3; picture in class 6)')],
       about='Telescope cameras see only black and white. You take one object through several filters and build the color picture yourself.',
       steps=[(3, 'Request', 'One nebula through three filters', None), (6, 'Make', 'The color picture', 1)]),
  dict(id='cluster', title='The life story of a star cluster', short='Star cluster', kind='scope', guides=['skynet-cluster-hr', 'skynet-cluster-ages'], own=[('s2-request-team-cluster', 'Ask for your team’s own star cluster (class 8)'), ('s2-cluster-hr', 'Your cluster’s H-R diagram (class 13)'), ('s2-cluster-age', 'How old is your cluster? (class 18)', [18])],
       about='Your team takes its own star clusters, plots every star’s color against its brightness, and reads off how old each cluster is.',
       steps=[(8, 'Request', 'Each team asks for its own cluster', 1), (11, 'Check', 'Is every filter back? Ask again if not', None),
              (13, 'Practice', 'A sample cluster’s H-R diagram', 1), (14, 'Measure', 'Your own cluster’s H-R diagram', 1), (18, 'Measure', 'How old is your cluster?', 1)]),
  dict(id='parallax', title='How far is a star?', short='Parallax', kind='day', guides=['parallax', 'skynet-alpha-cen'], own=[('s2-parallax-outdoors', 'Parallax outdoors: how far is the cone? (class 9)', [9]), ('s2-parallax-indoors', 'Rain or snow: the same work on three made-up photos (class 9)', [9]), ('s2-alpha-cen', 'How far is Alpha Centauri? (class 10)', [10])],
       about='First you measure a distance across campus with your own two viewpoints. Then you do the same for the nearest star system, with the Earth’s orbit in place of your steps. Its three pictures are drawn by a program from the real stars’ places and motions; they are not photographs.',
       steps=[(9, 'Outdoors', 'Your own baseline and your own “pardegree”', 1), (10, 'Measure', 'Alpha Centauri, from three pictures made from real star positions', 1)]),
  dict(id='nebulae', title='Where stars are born, and how they die', short='Two nebulae', kind='scope', guides=['skynet-nebula-color'], own=[('s2-request-nebulae', 'Ask for two nebulae (class 14)', [14]), ('s2-nebula-birth', 'A cloud where stars are born (class 17)', [17]), ('s2-nebula-death', 'A star that has died (class 19)', [19])],
       about='Two glowing clouds, each through several filters: one where stars are being born, one thrown off by a dying star.',
       steps=[(14, 'Request', 'Your two nebulae, for the dark of the Moon', 1), (17, 'Make', 'A cloud where stars are born', 1), (19, 'Make', 'A star that has died', 1)]),
  dict(id='rr-lyrae', title='Stars that pulse', short='RR Lyrae', kind='scope', guides=['skynet-rr-lyrae'], own=[('s2-request-rr-lyrae', 'Ask for a week of pulsing stars (after class 16)', [16]), ('s2-light-curve', 'A star that pulses: its period and its distance (class 21)', [21])],
       about='One star cluster photographed again and again for a week. Some of its stars brighten and fade in half a day, and that tells how far away they are.',
       steps=[(16, 'Request', 'After class: each team asks for one night, a picture every hour', None), (18, 'Check', 'How many pictures have come back?', None), (21, 'Measure', 'A light curve and a distance', 1)]),
  dict(id='galaxies', title='Galaxies, and how the Milky Way turns', short='Galaxies', kind='scope', guides=['skynet-spiral-galaxies', 'skynet-milky-way-rotation', 'skynet-galaxy-mass'], own=[('s2-request-galaxy', 'Ask for a galaxy, M83 (after class 22)', [22]), ('s2-galaxy', 'Two galaxies: M83, and our own (class 25)', [25])],
       about='A spiral galaxy in your own picture, and our own galaxy as a radio telescope hears it. (Its signals are made up by a program, from measured speeds.) How fast a galaxy turns says how much matter it holds, seen and unseen.',
       steps=[(22, 'Request', 'After class: each team asks for a spiral galaxy', None), (25, 'Measure', 'How wide is M83, and how fast does the Milky Way turn?', 1)]),
  dict(id='observing', title='The observing project', short='Observing project', kind='scope', guides=['skynet-observing-project'], own=[('s2-observing-project', 'The observing project: dates, menu, proposal, points')],
       about='Each group observes something the class has not observed, and presents its image, how it was edited, what was measured in it, and its history and the people involved.',
       steps=[(16, 'Start', 'You meet your group and choose something the class has not observed', None), (17, 'Due', 'The proposal, in Moodle at the start of class', None), (18, 'Request', 'After class, before 8 in the evening: each group sends its request', None),
              (20, 'Work time', 'Check the images that have come back; ask again if needed', 1), (23, 'Work time', 'Edit your image and measure something in it. No image yet: the history first', 1),
              (24, 'Work time', 'The history: who observed it first, and who was involved. No image yet: a stand-in', 1), (28, 'Present', 'Each group presents', 0)]),
]
for _p in PROJECTS:
    for _n, _m, _t, _b in _p['steps']: assert _b is None or _b < len(TUTH['classes'][_n - 1][0]), (_p['id'], _n)

UNITS = [(1, 6, 'What can light tell us about a star?'), (7, 8, 'What is the Sun?'), (9, 15, 'How far, how bright, how big?'),
         (16, 20, 'How do stars live and die?'), (21, 22, 'How far can we measure?'), (23, 24, 'Where does gravity win?'),
         (25, 28, 'How big is the universe, and where did it come from?')]
FINAL = 'Final exam in exam week (May 8, 10 or 11; the day and time are set by the registrar)'
BRING = {'lab': 'A laptop: the planetarium runs in the browser.', 'sky': 'A laptop, and your Skynet login.',
         'out': 'Clothes for outside.', 'test': 'A pencil and a calculator.', 'act': 'A laptop.'}
BRING_FOR = {     # in place of BRING, for classes that need more
  28: ['Your slides are already in Moodle, your log too by the end of today. A pencil, for a question to each group.'],
  27: ['A laptop, a calculator, and the two things that you find hardest.'],
  26: ['A laptop, a calculator, and your table of supernovae from class 22.'],
  25: ['A laptop, your Skynet login, a ruler and a calculator.'],
  24: ['A laptop and a calculator, and your group’s log.'],
  23: ['A laptop, a ruler and a calculator, and your group’s log.'],
  11: ['A laptop and a calculator.'],
  12: ['A laptop (the planetarium runs in the browser) and a calculator. Each pair needs two laptops.'],
  13: ['A laptop and a calculator.'],
  7: ['A laptop, a ruler and a pencil. (Your teacher has the tracing paper and the graph paper.)'],
  9: ['A charged phone, a ruler, and a laptop to measure your photos on.', 'Clothes for the weather: we are outside for about half an hour.'],
  14: ['A laptop, your Skynet login, a calculator, and the two questions that you found hardest.'],
  22: ['A laptop and a calculator.'],
  21: ['A laptop, your Skynet login and a calculator.'],
  20: ['A laptop, your Skynet login, and your group’s log.'],
  19: ['A laptop, your Skynet login, a ruler and a calculator.'],
  18: ['A laptop, a calculator, and your cluster’s plot from class 14.'],
  17: ['A laptop, your Skynet login, a ruler and a calculator.'],
  16: ['A laptop (the planetarium runs in the browser) and a calculator.'],
  10: ['A laptop and a ruler. (Your teacher has the graph paper.)'],
}
assert UNITS[0][0] == 1 and UNITS[-1][1] == len(TUTH['classes']) and all(a[1] + 1 == b[0] for a, b in zip(UNITS, UNITS[1:]))
NOT_THIS_TERM = {'clusters', 'skynet-cluster-ages', 'binaries', 'skynet-nebula-color', 'skynet-rr-lyrae', 'skynet-observing-project', 'hr-diagram', 'skynet-cluster-hr', 'star-spectra', 'star-colors', 'proxima-parallax', 'barnard-parallax'}      # classes 12 and 13 have guides of their own (activity/s2-hr-stars, s2-cluster-hr): the planetarium's use logarithms; the two parallax ones are extras, linked where they are offered (plan 10); class 3 has a guide of its own (activity/s2-star-colors), because Part 2 of the planetarium's gives away class 5's order; class 5 sorts unlabeled spectra on its own page (activity/s2-sort-spectra) and meets the letters after that
EXTRA_LABS = {21, 22, 23, 24, 25, 26, 27}      # the planetarium's activities on these days are extras: the class's activity is a guide of its own (pages/activity)
MAIN = {2: 'romer'}            # class -> the one planetarium activity to do, when several are linked (course_build.MAIN for semester 1)
