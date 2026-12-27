# PHYS 115: Encounters with the Cosmos (course site)

The student site of Seth Hopper's introductory astronomy course at Earlham College, Spring 2027 (Tuesdays and Thursdays,
2:30 to 3:50 p.m., 28 classes). Published by GitHub Pages from the root of `main` at
**https://hoppese.github.io/astro-book/**.

What students find here, all from one flat top bar (Calendar · Bridges · Labs · Book · Sprints · Planetarium):

| Address | What it is |
|---|---|
| `index.html` | The **calendar** (front page). A click on a class shows a summary card with an Open button; a Bridge chip opens that Bridge. |
| `class/s1-NN.html` | One page per **class**: what it is about, its two blocks, what to bring, the links needed in class. |
| `bridge/s1-NN.html` | The **Bridges**, one between each pair of classes (the main thing students do). Bridge NN comes after class NN and is due at the start of class NN+1. |
| `book/index.html`, `book/<id>.html` | The **book**: one chapter per topic, linked from the Bridges. Every chapter is open all term. The front page is its contents by unit; `book/book-index.html` is its index; every page can search the book. |
| `labs/index.html` | The lab guides, by class. The guides themselves live in astro-labs (below). |
| `sprints/index.html` | The astronomy games of the Weekly Sprint. |
| `plan/s1-NN.html` | For the instructor, not linked from student pages: the **80-minute lesson plan** of a class, once written (`plan/index.html` lists them). |

## Build

    python3 build.py              # rebuilds every page above, in place
    python3 tools/linkcheck.py    # every internal link and every /astro-labs/... link must resolve (add --labs to check astro-labs' guides too)
    python3 tools/preview.py      # http://localhost:8112/astro-book/ : this site and astro-labs side by side, as on GitHub Pages
    python3 tools/check_tuth.py   # Spring 2027 is Tue/Thu everywhere: the map, the built pages, and astro-labs' project guides and old MWF pages
    python3 tools/master.py       # Seth's private master calendar, written into ../intro-astronomy/schedule/master.html

Commit the built pages with their sources: GitHub Pages serves exactly what is in the repository (`.nojekyll` keeps it
from processing anything).

## Editing in the browser

Double-click `edit/Edit the course site.command` (or `python3 edit/serve.py`, port 8137) and flip the Edit switch on a
Bridge, a class page, a lesson plan or a book chapter. Each Save rewrites the source, rebuilds, and makes one commit here; it is pushed
only when the repository has a GitHub remote. A page's History shows its earlier versions with the changes marked.

## Where things are

- `pages/bridge/s1-NN.html`: the written Bridges (sources), and `bridge.css`. Bridges without a source are built as short
  outlines that say plainly they are not written yet. House style is in `src/bridge_build.py`.
- All 27 Bridges are **stepped**: one step at a time, with ungraded fill-in-the-blank reading checks that unlock
  Continue (the graded questions stay in Moodle, untouched). The rules for writing checks and choosing steps, and what is
  saved where, are in `pages/bridge/STEPS.md`; `src/bridge_steps.py` builds them, `pages/bridge/steps.js` runs them.
  Teacher view: add `?preview=teacher` to a Bridge's address. Tests: `python3 -m unittest discover tests` and
  `node --test tests/*.test.js`.
- `pages/class/s1-NN.html`: optional, the "More for this class" part of a class page (links Seth adds).
- `MAIN` in `src/course_build.py`: the one planetarium activity each class page marks "do this one"; the others are marked optional.
- `pages/plan/s1-NN.html`: the instructor's 80-minute lesson plans (Today's ideas, then Project time), built by
  `src/plan_build.py`; `pages/plan/PLAN-TEMPLATE.md` is the template and its conventions. `tools/check_tuth.py` checks each
  written plan adds to 80 minutes with both parts; `tools/master.py` links them.
- `pages/book/<id>.html`: the chapters; `pages/book/BOOK.md` is the chapter standard; `pages/book/figs/` the still figures
  (a script per chapter); `book/ix/<id>.js` the interactive figures, `book/book.js` and `book/ix/kit.js` their shared code.
- `src/bookfind.py`: the book's contents page, index and search, made by every build (never edited by hand); `book/find.js`
  and `book/find.css` run them on the page; `src/index-terms.json` adds or removes index entries. The three code files are
  the same in physics1-book: change one, copy it to the other. Tests: `tests/test_bookfind.py`, `tests/find.test.js`.
- `src/schedule.py`: **the live schedule** (`TUTH`: the 28 classes, two blocks each, and what each draws on), the units
  that color the calendar, the final exam line, what to bring by kind of block.
- `src/mwf_plan.py`: the old Monday/Wednesday/Friday plan, frozen; the schedule names its classes for their labs and chapters.
- `src/book_data.py`: the book's chapters. `src/common.py`: page head, top bar, Dig deeper layout, addresses in astro-labs.
- `guide.css`, `guide.js`, `bodies.js`: the look and the figure kit shared with the planetarium's lab guides (copies;
  see below). `site.css`: the calendar, class, Labs and Sprints pages.

## The link with astro-labs

The planetarium, its lab guides and the sims stay in the **astro-labs** repository
(https://hoppese.github.io/astro-labs/). Both sites are on the same origin, so this site reaches them by absolute path,
`/astro-labs/...`, and sims load in their frames at the right height on the Bridges. To build a copy that works from
anywhere else: `ASTRO_LABS=https://hoppese.github.io/astro-labs/ python3 build.py`. The list of labs and guides is read
from `../astro-labs/planetarium/guide/labs.json` (written by astro-labs' build) when that folder is there, and kept in
`src/labs.json` for building without it. The lab guides carry this site's top bar (astro-labs
`planetarium/tools/guide/coursebar.py`); the old astro-labs addresses of the course pages send readers here.

`guide.css`, `guide.js` and `bodies.js` are copies of astro-labs `planetarium/guide/`. The top-bar rules in `guide.css`
must stay the same in both; after changing a lab-guide figure in astro-labs that the book uses, copy `guide.js` (and
`bodies.js`) across.

## History

Split out of astro-labs on 2026-12-15 (astro-labs commit 3e1e8be and before: `planetarium/tools/guide/bridge_build.py`,
`book_build.py`, `book_data.py`, `tags.py`, `course_data.py`, `bridge/`, `book/`, `edit/`). The full history of those
files is in astro-labs; they were copied here, not moved with their history. The old MWF class pages, lesson plans and
homework pages are in the private course repository, archive/old-mwf-plan (they are the source for Bridges 4 to 27).

## Public

Everything here is public. No test or quiz questions, answer keys, lab answers, solutions or student data: those live
in the private course repository (`intro-astronomy`). OpenStax is linked, never copied.
