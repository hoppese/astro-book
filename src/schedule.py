"""The PHYS 115 schedule for Spring 2027: Tuesday and Thursday, 2:30 to 3:50 p.m., 28 classes. THE LIVE SCHEDULE: the
calendar (index.html), the class pages (class/), the Bridges (bridge/) and the project pages (project/) are all built from it.
Moved here from astro-labs planetarium/tools/guide/course_data.py on 2026-12-15.
"""
import datetime as _D

# ---------------------------------------------------------------------------------------------------------------------
# Spring 2027 as it will really run: Tuesday and Thursday, 2:30 to 3:50 p.m. (80 minutes), 28 classes, Jan 26 to May 6,
# spring break Mar 6-14, midterm Tue Mar 30 (class 17). Seth approved this map "for now" on 2026-12-14 (he may adjust it);
# it was drawn that day as two blocks per class from the 41 MWF lesson plans (mwf_plan.py). Flex blocks: before the midterm
# and before the final (and three more in the solar-system weeks, as drawn). Everything students see for Spring 2027 is
# built from it (calendar, class pages, Bridges, projects; the astro-labs project guides carry its dates). The 41 old MWF
# lesson plans and 40 homework pages are source material only (private course repository, archive/old-mwf-plan); no 80-minute lesson plans are written yet (intro-astronomy/schedule/TUTH-AUDIT.md, 2026-12-20).
# tools/check_tuth.py checks this map and the built pages.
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
  ([('lec', 'Welcome: how far away is everything?', 'How many times farther?'), ('sky', 'Skynet accounts and your first image requests', 'Your first telescope images, part A')], [1, 5]),
  ([('lec', 'The celestial sphere', ''), ('lab', 'Where on Earth are you?', 'Latitude from the pole star')], [2, 3]),
  ([('lec', 'Races across the sky', 'The solar and the sidereal day'), ('sky', 'Your first telescope images', 'Measure Jupiter and the Moon')], [4, 5]),
  ([('lec', 'Phases of the Moon', 'Drawing day'), ('act', 'The Moon’s motion: two kinds of month', 'Planetarium, 15 minutes')], [6, 7]),
  ([('lec', 'Seasons and the Sun’s path', ''), ('out', 'Noon project: the afternoon marks', 'Outside: check the pinhole board and mark the Sun’s spot. We choose who marks it at lunchtime, and when')], [8, 'day-noon']),
  ([('lec', 'Eclipses', ''), ('lec', 'Precession', ''), ('sky', 'Your Moon images so far', '')], [9, 10]),
  ([('lec', 'The ancient distance ladder', ''), ('lab', 'How big is the Earth?', 'Eratosthenes’ measurement')], [11, 12]),
  ([('lec', 'Angles and the small-angle rule', ''), ('lab', 'The Earth’s shadow: the Moon’s size and distance', '')], [14, 13, 15]),
  ([('lec', 'Aristarchus and the half Moon', ''), ('sky', 'Does the Moon change size?', 'The class’s first month of Moon images')], [15, 16]),
  ([('lec', 'The year, the tilt and the oval orbit', ''), ('act', 'Noon project: first look', 'Longitude from noon times; the Sun’s climb')], [17, 18, 'day-sun-climb']),
  ([('lec', 'The wanderers: Ptolemy and Copernicus', ''), ('lab', 'The wandering planets', 'With the class’s Mars and Jupiter marks')], [19, 20]),
  ([('lec', 'Venus and Galileo', 'Predict Venus in the planetarium'), ('flex', 'Catch-up time', 'Finish your projects, or practice questions on the first half')], [21]),
  ([('lec', 'Kepler’s laws', ''), ('sky', 'Your Venus images', 'Seven weeks of Venus')], [22, 23]),
  ([('lab', 'Kepler’s laws at work', ''), ('act', 'Spring-break Eratosthenes: the results', '')], [24, 'day-eratosthenes']),
  ([('lec', 'Newton’s gravity and the ratio method', ''), ('flex', 'Catch-up time', 'Finish your projects, or practice in pairs')], [25]),
  ([('lec', 'Kepler’s third law weighs the Sun', ''), ('rev', 'Midterm review', '')], [26, 27]),
  ([('test', 'Midterm exam', 'The full 80 minutes')], [28]),
  ([('lec', 'Matter in motion', ''), ('sky', 'Weighing Jupiter with your 14 nights', '')], [30, 29]),
  ([('lec', 'Tides', ''), ('lec', 'How big is the solar system? The astronomical unit', ''), ('sky', 'The Moon project’s second look', 'Two months of Moon images')], [31, 32]),
  ([('act', 'The whole ladder so far, in one picture', ''), ('sky', 'The astronomical unit in km from your asteroid', 'Chile and North America')], [33]),
  ([('lec', 'A tour of the solar system', ''), ('lec', 'How the solar system formed', '')], [34, 35]),
  ([('lec', 'The terrestrial planets', ''), ('act', 'Observing project: work time', 'Check the images that have come back; ask again if needed')], [36]),
  ([('lec', 'The giant planets and their moons', ''), ('flex', 'Catch-up time', 'Finish your projects, or an activity on the giant planets')], [37]),
  ([('lec', 'Comets, asteroids, meteors', 'Blink the class’s asteroid frames'), ('act', 'Observing project: work time', 'Edit your image and measure something in it')], [38]),
  ([('lec', 'Other solar systems: exoplanets', 'Transit sim'), ('act', 'Observing project: work time', 'The history: who observed it first, and who was involved')], [39]),
  ([('act', 'Noon project wrap-up: tilt and latitude', ''), ('act', 'Observing project: work time', 'Put the presentation together')], ['day-sun-climb', 'day-latitude']),
  ([('act', 'Observing project presentations', 'Each group: its own image of something the class has not observed, how they edited it, what they measured in it, and its history and the people involved')], [40]),
  ([('rev', 'Review for the final', '')], [41]),
])
assert len(TUTH['classes']) == len(TUTH['dates']) == 28 and TUTH['dates'][16].isoformat() == '2027-03-30' and TUTH['dates'][-1].isoformat() == '2027-05-06'

# ---------------------------------------------------------------------------------------------------------------------
# The two parts of a class (Seth, 2026-12-16): "Today's ideas" first (about 35 minutes: the day's own topic, fed by the
# Bridge), then "Project time" (about 40 minutes: hands-on work, on a long project when one has a step that day, else a
# one-sitting activity). A class's blocks are in that order; IDEAS says how many of them are Today's ideas (default 1). A test
# is the whole class.
IDEAS = {4: 2, 6: 2, 16: 2, 19: 2, 21: 2, 26: 0, 27: 0, 28: 1}
MINUTES = ('about 35 minutes', 'about 40 minutes')

# The long projects: the bars over the calendar, each with its own page (project/<id>.html). First drawn 2026-12-16 from
# the blocks above and the lab guides' dates (my reading; Seth to adjust).
#   kind   'scope' a telescope project (requests, waiting, measuring), 'day' done by eye or in daylight (a thin bar)
#   guides lab ids whose guides belong to it
#   steps  (class, mark, what happens, block): block is the index of that class's block the step is (None: a short step
#          with no block of its own, such as sending a request). The bar runs from the first step to the last.
PROJECTS = [
  dict(id='first-images', title='Your first telescope images', short='First images', kind='scope', guides=['skynet-first-images'],
       about='You ask a robotic telescope for pictures of Jupiter, Venus and the Moon, watch the requests, and a week later measure what came back.',
       steps=[(1, 'Request', 'Set up your Skynet account and ask for your first images', 1), (2, 'Check', 'Look at your observation pages: has anything come back?', None),
              (3, 'Measure', 'Measure Jupiter and the Moon in your own images', 1)]),
  dict(id='moon', title='The Moon project: does the Moon change size?', short='Moon project', kind='scope', guides=['skynet-moon-size'],
       about='Two months of Moon images, shared out between the groups. The class measures the Moon’s width night after night and asks whether it changes.',
       steps=[(1, 'Request', 'One member of each group asks for the first Moon', None), (4, 'Check', 'The class table: agree on its columns and units, and look at your group’s nights', None), (6, 'Check', 'Your Moon images so far', 2),
              (9, 'Measure', 'The class’s first month of Moon images', 1), (19, 'Wrap up', 'The second look: two months of Moon images', 2)]),
  dict(id='venus', title='Venus, every two weeks', short='Venus', kind='scope', guides=['skynet-venus-phases'],
       about='Each of you asks for Venus every two weeks for seven weeks, 3 pictures each time, then sees how its shape and size changed.',
       steps=[(1, 'Request', 'Your first Venus request', None), (5, 'Request', 'Ask for Venus again', None), (9, 'Request', 'Ask for Venus again', None),
              (12, 'Request', 'The last Venus request, before the break', None), (13, 'Measure', 'Seven weeks of Venus: measure your images', 1)]),
  dict(id='noon', title='The noon project', short='Noon project', kind='day', guides=['day-noon', 'day-sun-climb', 'day-latitude'],
       about='With a pinhole board the class marks the Sun at local noon, day after day, taking turns at lunchtime. The marks give our longitude, the Sun’s climb through the spring, the Earth’s tilt and our latitude.',
       steps=[(5, 'Start', 'Check the pinhole board, make the afternoon marks, and choose your lunchtime turns', 1), (10, 'First look', 'Longitude from noon times; the Sun’s climb', 1),
              (26, 'Wrap up', 'Tilt and latitude from the whole term’s marks', 0)]),
  dict(id='eratosthenes', title='Spring-break Eratosthenes', short='Spring-break Eratosthenes', kind='day', guides=['day-eratosthenes'],
       about='Over spring break you measure the noon Sun wherever you are, with a card, a thread and a ruler. Your professor or volunteers measure it in Richmond on the same day. A place far north or south of Richmond, put next to Richmond, gives the size of the Earth. If you stay near Richmond, measure too: in class you join somebody who was far away. If nobody was far enough, the class takes the two places farthest apart, and says how uncertain the answer is.',
       steps=[(12, 'Start', 'What to measure on Wednesday, March 10, or the next sunny day', None), (14, 'Results', 'The class’s measurements, together', 1)]),
  dict(id='jupiter-moons', title='Jupiter’s moons: 14 nights', short='Jupiter’s moons', kind='scope', guides=['skynet-jupiter-moons'],
       about='One picture of Jupiter a night for two weeks. The moons’ back-and-forth gives their periods, and with them the mass of Jupiter.',
       steps=[(13, 'Request', 'One picture a night for two weeks', None), (15, 'Check', 'Log what has come back', None), (16, 'Check', 'Log what has come back', None),
              (18, 'Measure', 'Weighing Jupiter with your 14 nights', 1)]),
  dict(id='asteroid', title='The astronomical unit from an asteroid', short='Asteroid parallax', kind='scope', guides=['skynet-asteroid-parallax'],
       about='The same asteroid photographed on the same night from Chile and from North America sits in slightly different places among the stars. That shift gives the astronomical unit in kilometers.',
       steps=[(19, 'Request', 'Your professor asks for the asteroid from both sites every night from April 1 to 7. Watch tonight’s pair go in', None), (20, 'Measure', 'The astronomical unit in km from your asteroid', 1)]),
  dict(id='observing', title='The observing project', short='Observing project', kind='scope', guides=['skynet-observing-project'],
       about='Each group observes something the class has not observed, and presents its image, how it was edited, what was measured in it, and its history and the people involved.',
       steps=[(18, 'Start', 'Groups form and choose something the class has not observed', None), (20, 'Request', 'Groups send their image requests', None),
              (22, 'Work time', 'Check the images that have come back; ask again if needed', 1), (24, 'Work time', 'Edit your image and measure something in it', 1),
              (25, 'Work time', 'The history: who observed it first, and who was involved', 1), (26, 'Work time', 'Put the presentation together', 1),
              (27, 'Present', 'Each group presents', 0)]),
]
for _p in PROJECTS:
    for _n, _m, _t, _b in _p['steps']: assert _b is None or _b < len(TUTH['classes'][_n - 1][0]), (_p['id'], _n)

# The calendar's units: runs of classes on one theme, each its own color (my grouping of the approved map, 2026-12-15;
# change freely). (first class, last class, name)
UNITS = [(1, 6, 'The sky'), (7, 10, 'The ancient distance ladder'), (11, 17, 'The planets and Kepler'),
         (18, 20, 'Gravity and the size of the solar system'), (21, 28, 'The solar system and the observing project')]
FINAL = 'Final exam in exam week (May 10 to 13; the day and time are set by the registrar)'
# what to bring to class, by the kind of block (the class page shows the kinds of that day's blocks); a class's own page
# source (pages/class/s1-NN.html) can say more
BRING = {'lab': 'A laptop: the planetarium runs in the browser.', 'sky': 'A laptop, and your Skynet login.',
         'out': 'Clothes for outside.', 'test': 'A pencil.', 'act': 'A laptop or tablet, if you have one.'}
# What a class needs beyond its kind of block, and its own minutes (the class pages read these, as for the draft semester)
BRING_FOR = {14: ['A charged laptop: the planetarium runs in the browser.', 'Your spring-break noon numbers, with the photo of your sheet.',
                  'Paper, a ruler and a protractor, to draw your Sun triangle and read its angle.']}
# as in the class plans (intro-astronomy class-plans/plans.py: the minutes of its I and P blocks, to the nearest 5); classes without a line: MINUTES
MINUTES_FOR = {n: (f'about {a} minutes', f'about {80 - a} minutes') for n, a in {1: 40, 2: 25, 3: 30, 4: 65, 5: 35, 6: 40, 7: 35, 8: 30, 9: 40, 10: 40, 11: 35, 12: 40, 13: 35,
               14: 40, 15: 40, 16: 70, 18: 30, 19: 40, 20: 25, 21: 65, 22: 40, 23: 40, 24: 40, 25: 40}.items()}
# class -> the planetarium activity the class does together, from the front: marked so, not “do this one”
FROM_FRONT = {9: {'half-moon'}, 10: {'sun-apsides'}}
# Class days whose planetarium activities are extras: Kepler's triangulation of Mars is not required work (Seth, 2026-12-21)
EXTRA_LABS = {14}

# What each project hands in, its points and the class at whose start it is due: the project pages and the class pages show
# them, and intro-astronomy/moodle/make_course.py stops if its uploads say otherwise. `guides`: whose hand-in sheet to upload.
HANDIN = {
  'first-images': dict(points=40, due=4), 'moon': dict(points=40, due=20), 'venus': dict(points=40, due=14),
  'noon': dict(points=40, due=27, guides=['day-sun-climb', 'day-latitude'], note='The sheet of part 1 (noon, true north and longitude) is not handed in. Keep it: part 3 uses its numbers.'), 'eratosthenes': dict(points=40, due=15),
  'jupiter-moons': dict(points=40, due=19), 'asteroid': dict(points=40, due=21),
}
OBSERVING_HANDIN = [
  ('The proposal', 20, 19, 'One page for the group, uploaded by one of you: what you will observe, and why the class has not observed it yet.', 'proposal'),
  ('The slides and the talk', 150, 27, 'Your group’s slides, uploaded by Monday, May 3, 8:00 p.m. All three of you speak in class.', 'talk'),
]
assert UNITS[0][0] == 1 and UNITS[-1][1] == len(TUTH['classes']) and all(a[1] + 1 == b[0] for a, b in zip(UNITS, UNITS[1:]))

# Labs the old plan had that are NOT part of Spring 2027 (Seth, 2026-12-15): the color pictures from red, green and blue
# images wait for Spring 2028. This term every science image is black and white; a project group that wants a color
# picture can learn to make one as part of its project. Left out of the class pages and the master calendar.
NOT_THIS_TERM = {'skynet-color-images'}
