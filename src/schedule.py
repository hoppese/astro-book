"""The PHYS 115 schedule for Spring 2027: Tuesday and Thursday, 2:30 to 3:50 p.m., 28 classes. THE LIVE SCHEDULE: the
calendar (index.html), the class pages (class/), the Bridges (bridge/) and the Labs page are all built from it.
Moved here from astro-labs planetarium/tools/guide/course_data.py on 2026-12-15.
"""
import datetime as _D

# ---------------------------------------------------------------------------------------------------------------------
# Spring 2027 as it will really run: Tuesday and Thursday, 2:30 to 3:50 p.m. (80 minutes), 28 classes, Jan 26 to May 6,
# spring break Mar 6-14, midterm Tue Mar 30 (class 17). Seth approved this map "for now" on 2026-12-14 (he may adjust it);
# it was drawn that day as two blocks per class from the 41 MWF lesson plans above. Flex blocks: before the midterm and
# before the final (and three more in the solar-system weeks, as drawn). Only the Bridges (bridge_build.py) read it so
# far: the schedule, the lesson plans and the old homework pages above are still the MWF version.
# 2026-12-15 (Seth): the observing project stays. Groups observe something the class has not observed, and present
# their image, how they edited it, what they measured in it, and its history and the people involved; it needs
# in-class work time. So the last weeks carry project work blocks (two former flex blocks among them) and class 27 is
# the presentations (it had been drawn as an 'evidence day' on the class's own data).
#
# A class:  (blocks, src)
#   blocks  one or two (kind, title, note): kind lec talk, lab planetarium lab, sky your own telescope images (Skynet),
#           act short activity, out outside, flex flex block, test, rev review
#   src     the MWF class numbers of semester 1 (SEMESTERS[0]['days'], 1-based) whose lesson plans and homework pages it
#           draws on; 'day-…' names a daylight guide (build.py DAYLIGHT); [] means new material
def _tuth(a, n, off):
    d, out = a, []
    while len(out) < n:
        if d.weekday() in (1, 3) and d.isoformat() not in off: out.append(d)
        d += _D.timedelta(1)
    return out

TUTH = dict(id='s1', term='Spring 2027', time='2:30 p.m.', dates=_tuth(_D.date(2027, 1, 26), 28, {'2027-03-09', '2027-03-11'}),
            breaks={'2027-03-09': 'Spring break (Mar 6-14)'}, classes=[
  ([('lec', 'Welcome: how far away is everything?', 'Powers of ten and ratios'), ('sky', 'Skynet accounts and your first image requests', 'Your first telescope images, part A')], [1, 5]),
  ([('lec', 'The celestial sphere', ''), ('lab', 'Where on Earth are you?', 'Planetarium lab: latitude from the pole star')], [2, 3]),
  ([('lec', 'Races across the sky', 'The solar and the sidereal day'), ('sky', 'Your first telescope images', 'Measure Jupiter and the Moon')], [4, 5]),
  ([('lec', 'Phases of the Moon', 'Drawing day'), ('act', 'The Moon’s motion: two kinds of month', 'Planetarium, 15 minutes')], [6, 7]),
  ([('lec', 'Seasons and the Sun’s path', ''), ('out', 'Noon project: build the pinhole gnomon', 'Outside; the lunchtime rota is set')], [8, 'day-noon']),
  ([('lec', 'Eclipses', ''), ('lec', 'Precession, and your Moon images so far', '')], [9, 10]),
  ([('lec', 'The ancient distance ladder', ''), ('lab', 'How big is the Earth?', 'Planetarium lab (Eratosthenes)')], [11, 12]),
  ([('lec', 'Angles and the small-angle rule', ''), ('lab', 'The Earth’s shadow: the Moon’s size and distance', 'Planetarium lab, then your own image')], [14, 13, 15]),
  ([('sky', 'Does the Moon change size?', 'The class’s first month of Moon images'), ('lec', 'Aristarchus and the half Moon', '')], [15, 16]),
  ([('lec', 'The year, the tilt and the oval orbit', ''), ('act', 'Noon project: first look', 'Longitude from noon times; the Sun’s climb')], [17, 18, 'day-sun-climb']),
  ([('lec', 'The wanderers: Ptolemy and Copernicus', ''), ('lab', 'The wandering planets', 'Planetarium lab, with the class’s Mars and Jupiter marks')], [19, 20]),
  ([('lec', 'Venus and Galileo', 'Predict Venus in the planetarium'), ('flex', 'Flex block', 'Practice questions on the first half if not needed')], [21]),
  ([('sky', 'Your Venus images', 'Seven weeks of Venus'), ('lec', 'Kepler’s laws', '')], [22, 23]),
  ([('lab', 'Kepler’s triangulation of Mars', 'Planetarium lab'), ('act', 'Spring-break Eratosthenes: the results', '')], [24, 'day-eratosthenes']),
  ([('lec', 'Newton’s gravity and the ratio method', ''), ('flex', 'Flex block', 'Practice in pairs if not needed')], [25]),
  ([('lec', 'Kepler’s third law weighs the Sun', ''), ('rev', 'Midterm review', '')], [26, 27]),
  ([('test', 'Midterm exam', 'The full 80 minutes')], [28]),
  ([('sky', 'Weighing Jupiter with your 14 nights', ''), ('lec', 'Matter in motion', 'Observing project begins: groups form and choose something the class has not observed')], [30, 29]),
  ([('lec', 'Tides, and the Moon project’s second look', ''), ('lec', 'How big is the solar system? The astronomical unit', '')], [31, 32]),
  ([('sky', 'The astronomical unit in km from your asteroid', 'Chile and North America'), ('act', 'The whole ladder so far, in one picture', 'Observing project: groups send their image requests today')], [33]),
  ([('lec', 'A tour of the solar system', ''), ('lec', 'How the solar system formed', '')], [34, 35]),
  ([('lec', 'The terrestrial planets', ''), ('act', 'Observing project: work time', 'Check the images that have come back; ask again if needed')], [36]),
  ([('lec', 'The giant planets and their moons', ''), ('flex', 'Flex block', 'An activity on the giant planets if not needed')], [37]),
  ([('lec', 'Comets, asteroids, meteors', 'Blink the class’s asteroid frames'), ('act', 'Observing project: work time', 'Edit your image and measure something in it')], [38]),
  ([('lec', 'Other solar systems: exoplanets', 'Transit sim'), ('act', 'Observing project: work time', 'The history: who observed it first, and who was involved')], [39]),
  ([('act', 'Noon project wrap-up: tilt and latitude', ''), ('act', 'Observing project: work time', 'Put the presentation together')], ['day-sun-climb', 'day-latitude']),
  ([('act', 'Observing project presentations', 'Each group: its own image of something the class has not observed, how they edited it, what they measured in it, and its history and the people involved')], [40]),
  ([('rev', 'Review for the final', '')], [41]),
])
assert len(TUTH['classes']) == len(TUTH['dates']) == 28 and TUTH['dates'][16].isoformat() == '2027-03-30' and TUTH['dates'][-1].isoformat() == '2027-05-06'

# The calendar's units: runs of classes on one theme, each its own color (my grouping of the approved map, 2026-12-15;
# change freely). (first class, last class, name)
UNITS = [(1, 6, 'The sky'), (7, 10, 'The ancient distance ladder'), (11, 17, 'The planets and Kepler'),
         (18, 20, 'Gravity and the size of the solar system'), (21, 28, 'The solar system and the observing project')]
FINAL = 'Final exam in exam week (May 10 to 13; the day and time are set by the registrar)'
# what to bring to class, by the kind of block (the class page shows the kinds of that day's blocks); a class's own page
# source (pages/class/s1-NN.html) can say more
BRING = {'lab': 'A laptop: the planetarium runs in the browser.', 'sky': 'A laptop, and your Skynet login.',
         'out': 'Clothes for outside.', 'test': 'A pencil.', 'act': 'A laptop or tablet, if you have one.'}
assert UNITS[0][0] == 1 and UNITS[-1][1] == len(TUTH['classes']) and all(a[1] + 1 == b[0] for a, b in zip(UNITS, UNITS[1:]))

# Labs the old plan had that are NOT part of Spring 2027 (Seth, 2026-12-15): the color pictures from red, green and blue
# images wait for Spring 2028. This term every science image is black and white; a project group that wants a color
# picture can learn to make one as part of its project. Left out of the class pages, the Labs page and the master calendar.
NOT_THIS_TERM = {'skynet-color-images'}
