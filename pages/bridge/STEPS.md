# Stepped Bridges: steps and reading checks

Seth, 2026-12-20: "astronomy bridges will also get the staged completion", after the Physics 1 pilot (intro-physics-i
`afterclass/`, Bridges 1 and 2, 2026-12-18). Built by `src/bridge_steps.py`; run in the browser by `pages/bridge/steps.js`
(copied to `bridge/steps.js`). All 27 Bridges are stepped (1 to 7, 8 to 17 and 18 to 27, all on 2026-12-20); a Bridge
without a `<!--CHECKS` block would build as before.

## What a student sees

The Bridge comes one step at a time. Under the header, a box says "Step 2 of 5" with numbered buttons (steps already
reached can be opened again; later ones are grayed). Each step ends with Back and Continue. Continue stays gray until
every reading check in the step is answered right (and any real video in it has been started); pressing it while gray
says what is left and scrolls there. A blank is filled by dragging one of three words into it (Seth, 2026-12-31), with a mouse or a
finger; with the keyboard, Enter picks a word up and Enter on the blank drops it. A click alone answers nothing. Two blanks in one
paragraph share their words. A question under a Try this list is still clicked. A wrong word goes back with "Not quite." and why, and
the student tries again: it costs nothing. The last step (Memorize me) says the reading is finished and that the graded questions are in Moodle.

Never graded, never sent anywhere. Progress is kept in the browser (localStorage, key `phys115-bridge-steps:s1-NN`), so a
student on another device or browser starts the checks again. Nothing here touches the Moodle quiz. Without JavaScript
(and when printing) the page is the ordinary scrolling Bridge with every sentence whole.

Teacher: add `?preview=teacher` to the address for an "Unlock all steps" button that opens every step and shows every
check's right choice in green and the wrong ones with their reasons (on that screen only; nothing saved). It is a
public page, so a student who knows the address can use it too; that is fine for ungraded checks.

## Where the checks go

One block in the Bridge source, right after the `<!--QUESTION:...-->` line:

    <!--CHECKS (a title line: anything)
    id: back | words quoted from the page | the blank
      + the right choice
      - a wrong choice :: why it is wrong (shown after "Not quite.")
    try-id: ahead | try | words quoted from one step of a Try-this list
      ? The question about what they see…
      - a wrong choice :: what to look at again
      + the right choice
    -->

- `back` or `ahead`: the section the quoted words are in. They must be there **exactly once**, outside tags and
  comments, or the build stops with `STEPS/CHECKS: bridge N: ...`. After editing a sentence, quote its new words.
- The blank is part of the quoted words (leave it out to blank all of them). It may be a whole `<b>...</b>` or a whole
  `\( ... \)`, never half of one. Quote tags as they are written (`turning <b>counterclockwise</b>`).
- A **fill-in check** goes at the end of the list item or paragraph it quotes; a **try-it check** (`try`) becomes the
  last item of the Try-this list it quotes (a sim's `<ol class="steps">` or a Try it box's `<ol class="hw-steps">`).
- **Three choices for a blank** (the test checks it), 2 or 3 for a try-it check, exactly one `+`. Give every wrong choice a reason, and
  make sure that it is really wrong in the sentence. Mix up where the right one stands (the test fails
  when it is always first). Choices may hold math.
- Ids are letters, digits and dashes, unique in the Bridge. Progress is saved by id, so renaming an id resets only
  that check; order does not matter.

## A passage in place of a video

Seth, 2026-12-29: this term most videos wait, and a short passage takes their place; the video can come back. The passage stands right
after the video's tag, with its own step title and checks:

    <!--VIDEO:todo|Title (Seth, 3 minutes or less)-->
    <!--INSTEAD:on-->
    <!--STEP:the passage's title-->
    <!--CHECKS
    id: back | words quoted from the passage | the blank
      ...
    -->
    ... the passage: short, a figure or a small interactive where it helps ...
    <!--/INSTEAD-->

- `on` shows the passage and hides the video's box. `off` brings the box back and hides the passage with its checks. Nothing is deleted.
- The passage teaches with its own example. It never gives the answer to a graded question of any Bridge.
- What follows the passage up to the next `<!--STEP:-->` belongs to its step, or to the step before it when the switch is off.
- Figures: a still (`<!--FIG:name-->`; the Bridges' own come from `figs/bridge.py`), or an interactive one,
  `<figure class="ix" data-ix="name">`: a book chapter's by its name (`book/ix/`), or one of the Bridges' own (`ix.js`).

## Choosing steps

- Each section is one step unless `<!--STEP:title-->` cuts it. Put a marker at the top level of a section (between
  boxes, never inside a list or a box). A marker right after the `<h2>` names the section's first step; otherwise the
  first step is titled with the section's topic. Titles get "Practice: " or "Prep: " in front.
- Natural cuts: the reading, then a sim or a Try it box with what follows it; a second topic in the Prep ("the noon
  project", "your first telescope images", "your project’s requests"). Most Bridges have 5 or 6 steps (7 where passages stand in for two videos).
- Memorize me is always the last step, and has no checks. Every other step must have at least one check (the build
  stops otherwise): join a step with nothing to do to its neighbor.

## Special Bridges

- **Before a test** (Bridge 16 before the midterm, Bridge 27 before the final): the Prep is test preparation only. Say
  that the test gives a list of formulas with no labels and the constants needed; check that, the no-notes brain dump
  ("the gaps are your study list") and how to check yourself, never the content of a test question.
- **After a test** (Bridge 17): Practice is one line, with one check on it.
- **Project weeks** (Bridges 18 to 26, the observing project): a project paragraph or list rides in the step of the
  reading or sim next to it; give it a check only when it states something to remember (the targets' hours, Plan B,
  one measurement, all the talks on one laptop), never a date or a number to copy.

- **The end of a module** (Bridge 16 before the midterm, Bridge 27 before the final): the build adds a last step after
  Memorize me, "Your feedback on this module" (`src/feedback.py`, `pages/bridge/feedback.js`): more of what, less of
  what, anything else. Optional, ungraded, anonymous. Nothing to write in the Bridge's source.

## What counts as "used"

- **Text:** its fill-in check is right.
- **A sim or a Try it box** (planetarium links, a lamp in a room, a figure in a guide): its try-it check is right. The
  build requires one for every Try-this list in a stepped Bridge. The question is answered by doing the steps, but it
  never asks for a number a graded question or a lab measures.
- **A video:** pressing Play (a "Video to come" space does not count). We cannot see how much is watched.
- **Dig deeper, the book and OpenStax links, the Moodle note:** never gated.

## Writing checks

- About one per box or idea, not per sentence: two in the reading of a step, one per sim or Try it box. Bridges have 6
  or 7 each.
- Close to the page's own words; short; the wrong choice a real confusion (clockwise, 1° a day, the penumbra), with a
  one-line reason that sends the reader back to the text.
- Never give away or rehearse a graded question: no computations, no "which sets first", no numbers the Moodle
  questions or the labs ask for. The `moodle-note` line of each section says what the graded questions are on; ask
  about the words and facts the page states instead.
- American spelling, no astrology, concise (house style of `src/bridge_build.py`).

## What is in the public page source

The blanked words are in the HTML (they are the reading, for readers without JavaScript). The right choice is stored
as a short hash (`data-v`), not as a plain index, and the wrong choices' reasons are in hidden spans, so the answers are
not in plain sight but anyone reading the source with care can work them out. That is acceptable for ungraded checks.

## Tests

    python3 -m unittest discover tests     # the build: parsing, placing, steps, loud failures, the real Bridges
    node --test tests/*.test.js            # the browser logic: hash, saved progress, the Continue gate
