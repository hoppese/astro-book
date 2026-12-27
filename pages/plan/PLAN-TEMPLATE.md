# The 80-minute lesson plan: template and conventions

Settled 2026-12-20 with the first batch (classes 1 to 7). Later batches (8 to 14, 15 to 21, 22 to 28) follow it.
Read `s1-03.html` or `s1-05.html` as worked examples.

## Where plans live

- Source: `pages/plan/s1-NN.html`, an HTML fragment of `<section id="...">` blocks (the convention of the old 50-minute
  plans, now in the private course repository, archive/old-mwf-plan). A leading `<!-- ... -->` comment says what it was regrouped from.
- Built: `plan/s1-NN.html` by `src/plan_build.py` (run `python3 build.py`), and `plan/index.html` listing all 28.
- For the instructor, public, and **not linked from any student page**. The master calendar (`tools/master.py`) links
  each written plan and flips "80-minute plan not written" by itself when the source appears.
- Editable in the browser like the Bridges (`edit/serve.py`, kind `plan`).
- The builder adds everything that comes from `src/schedule.py`, so a plan never repeats it by hand: date, title, unit,
  the blocks of each part, the project steps of the day, the Bridges before and after, and "Draws on old plans" with links.
  Change the schedule there, never in a plan.

## The sections, in order

| id | Heading | What goes in it |
|---|---|---|
| `question` | The day's question | One question in `<p class="bigq"><b>…</b></p>`, then one or two sentences tying it to the unit's big question (the distance ladder). |
| `goals` | By the end of class, students can | 2 to 4 items, each an observable "students can …". |
| `before` | Before class | `<h3>What students did</h3>`: the Prep of Bridge n−1, linked (`../bridge/s1-NN.html`), in one or two sentences. `<h3>Materials and setup</h3>`: decks, objects, what to check days ahead (Skynet images, the board), tabs to have open on the projector, the Kickoff open at 2:30, and a **fallback** for anything that needs weather, telescopes or images. |
| `flow` | The 80 minutes | The run of the class: one `<table class="plan-flow">` (below). |
| `explore` | Details: … | The sky links, sim settings and activity steps the flow refers to, with the questions to ask. |
| `watch` | Watch for | Misconceptions and slips, each with the move that fixes it. |
| `exit` | Exit ticket | The prompt only. **No model answer.** |
| `after` | After class | Bridge n, linked, in one line: what its Practice and Prep ask. Then any project reminders. |
| `timing` | If short on time, if ahead | What to cut first (and what never to cut), and what to add. |
| `regrouped` | From the old plans | Kept / Changed / Dropped, one line each, with the reason for each drop. |

## The run of the class

```html
<table class="plan-flow">
  <tr class="part ideas"><th colspan="2">Today’s ideas<span>2:30 to 3:10 · 40 min</span></th></tr>
  <tr><td>2:30–2:36</td><td><b>Kickoff</b> (2 points, Moodle)
    <ul class="seg">
      <li><i>Screen:</i> what is on the projector or laptops (name the tool and link it).</li>
      <li><i>Students:</i> what they do.</li>
      <li><i>Teacher:</i> what you do.</li>
      <li class="end"><i>Done when:</i> the end state, checkable by eye.</li>
    </ul></td></tr>
  …
  <tr class="part project"><th colspan="2">Project time<span>3:10 to 3:50 · 40 min</span></th></tr>
  …
</table>
```

- Clock times, p.m., with an en dash: `2:30–2:36`. No gaps, no overlaps, 2:30 to 3:50, 80 minutes.
- Two parts, in order: **Today's ideas**, then **Project time**. The header's times and minutes match its rows. Aim for
  about 40 and 40; the schedule sometimes forces otherwise (class 4: 61 and 19), and the header says so honestly.
- Every segment has the four labels: **Screen**, **Students**, **Teacher**, **Done when**. Someone who was not in the
  planning must be able to run it from the plan alone.
- Today's ideas opens with the **Kickoff** (from class 2 on): 6 minutes of class, 2 points, in Moodle (it closes at 2:45, 15 minutes after class starts: Seth, 2026-12-22), on the Prep of Bridge n−1,
  described by topic only ("three questions on the phases and the two kinds of month"), never the questions.
- The shape of Today's ideas: Kickoff, **Predict** (a commitment before any explanation, on a pair whiteboard or by hands),
  **Explore** (the planetarium or a sim, students driving), **Mini-lecture** (titled "Mini-lecture: …", 10 minutes or
  less), **Apply** (think-pair-share on a new case).
- Project time carries the project step(s) the schedule places on the class (`PROJECTS` in `src/schedule.py`), named in
  the segment title, e.g. "(Moon project, Check)". Short steps such as resubmitting a Skynet request get their own
  3-minute segment. When the schedule has no step, use Project time for a running project's real work and say which.
- The class ends with the **Exit ticket**: 5 minutes, typed into the ungraded exit-ticket form.
- `tools/check_tuth.py` checks all of the above that a script can (times, parts, Kickoff, exit ticket, mini-lecture
  length, the four labels, the sections, the Bridge links, lab ids).

## House rules

- **No paper.** Nothing is handed in on paper. Predictions and drawings go on pair mini whiteboards (held up, never
  collected); guesses by show of hands or typed; exit tickets typed. The class's own measurements go into Astro Data.
- **Public page.** No quiz or test questions, no answer keys, no model answers to exit tickets, and never a number an
  activity or project asks students to find (a latitude, a circumference, a measured width). Explanations the Bridges
  already state publicly may be used.
- **Mini-lectures 10 minutes or less**; no long lectures. Class is predict, explore, make sense, apply, exit.
- The planetarium is the main tool. Sky links are written `/astro-labs/planetarium/?t=…` (UTC) with `lat`, `lon`,
  `place`, `tz`; activities `/astro-labs/planetarium/?lab=<id>`; guides `/astro-labs/planetarium/guide/<id>.html`; sims
  `/astro-labs/<sim>/`. Recompute every date-bound link for the Tue/Thu date (the old plans' dates are the MWF ones):
  astronomy-engine is in astro-labs (`planetarium/tools/check-env.mjs`). Say in Details what the link shows, checked.
- Prefer the class's real sky that week, and next week's real sky for predictions students can then go out and check.
- Non-majors, about 90 minutes per Bridge outside class: math honest but light; ratios "new over old".
- American spelling; no astrology; Seth's decks are named as he names them (e.g. `Seasons.key`).

## Regrouping from the old 50-minute plans

Two or three old plans never concatenate into one class. Keep one prediction, one Kickoff, one exit ticket, the best
activity, and the mini-lecture that the next Bridge practices. Read the Bridges on both sides first: the Prep before
the class must prepare what the class uses, and the Practice after it must practice what the class did. Where they
disagree, do not rewrite the Bridge; note the mismatch for Seth. Move what does not fit into an "if ahead" note or drop
it, and say why under "From the old plans". Jigsaws of two activities usually become one activity for everyone plus an
extension, unless the Bridge practices both.

Checks after writing a batch, in astro-book:

    python3 build.py && python3 tools/check_tuth.py && python3 tools/linkcheck.py --labs && python3 tools/master.py
