// bridge/steps.js: an astronomy Bridge shown as short steps, one at a time, with reading checks (Seth, 2026-12-20:
// "astronomy bridges will also get the staged completion"). Adapted from the Physics 1 pilot (intro-physics-i
// afterclass/engine/steps.js, 2026-12-18): the same step list, Continue, checks and teacher unlock. Source:
// pages/bridge/steps.js (copied to bridge/ by the build); the rules for writing checks are in pages/bridge/STEPS.md.
//
// - Only on a Bridge whose build made steps (<main data-steps="s1-NN"> holding <div class="st-step">); other pages are
//   untouched. Without JavaScript the page is the ordinary scrolling Bridge, every sentence whole.
// - A step's Continue stays gray until every reading check in it is right and every real video in it has been started
//   (an empty "Video to come" space does not count). Pressing the gray button says what is left and goes to it.
// - A reading check is a blank in the page's sentence (or a question under a Try this list) with 2 or 3 choices. A
//   wrong pick costs nothing ("Not quite" and why); the right one fills the sentence in. Never graded, never sent anywhere.
// - The graded questions are in Moodle: nothing here gates them. Progress is saved in this browser only (localStorage,
//   per Bridge): { c: the ids of the checks done (and "video:N" for videos started), f: the furthest step reached }.
//   Another device or browser starts again at step 1.
// - ?preview=teacher: "Unlock all steps", which opens every step and shows every check's right choice (nothing saved).
(function () {
  'use strict';

  /** FNV-1a, 32 bits, 8 hex digits (the same as src/bridge_steps.py fnv). A check's right choice k is stored as fnv(id|k). */
  function fnv(s) {
    let h = 0x811c9dc5;
    const b = new TextEncoder().encode(s);
    for (let i = 0; i < b.length; i++) { h ^= b[i]; h = Math.imul(h, 0x01000193) >>> 0; }
    return ('0000000' + h.toString(16)).slice(-8);
  }
  const isRight = (id, k, v) => fnv(id + '|' + k) === v;

  /** The saved progress, cleaned: { c: Set of known ids, f: furthest step index in 0..S-1 }. */
  function readSaved(raw, known, S) {
    let o = null;
    try { o = typeof raw === 'string' ? JSON.parse(raw) : raw; } catch (e) { o = null; }
    const c = new Set();
    if (o && Array.isArray(o.c)) for (const id of o.c) if (known.has(id)) c.add(id);
    const f = o && Number.isInteger(o.f) && o.f > 0 ? Math.min(o.f, Math.max(S - 1, 0)) : 0;
    return { c, f };
  }

  /** What is left in a step, in plain words. '' when nothing. */
  function leftText({ blanks = 0, tries = 0, videos = 0 }) {
    const parts = [];
    if (blanks) parts.push(blanks === 1 ? 'fill in the blank' : `fill in the ${blanks} blanks`);
    if (tries) parts.push(tries === 1 ? 'answer “What did you see?”' : `answer the ${tries} “What did you see?” questions`);
    if (videos) parts.push(videos === 1 ? 'start the video' : `start the ${videos} videos`);
    if (!parts.length) return '';
    return 'To unlock Continue: ' + (parts.length === 1 ? parts[0] : parts.slice(0, -1).join(', ') + ' and ' + parts[parts.length - 1]) + '.';
  }

  /** The step logic without the page. tasks: [{ id, step, kind: 'blank' | 'try' | 'video' }], S steps, saved progress. */
  function model(tasks, S, saved) {
    const known = new Set(tasks.map((t) => t.id));
    const x = readSaved(saved, known, S);
    let unlocked = false;
    const m = {
      S, get f() { return x.f; }, done: x.c, get unlocked() { return unlocked; },
      left(k) {
        const out = { blanks: 0, tries: 0, videos: 0, first: null };
        for (const t of tasks) if (t.step === k && !x.c.has(t.id)) { out[t.kind === 'blank' ? 'blanks' : t.kind === 'try' ? 'tries' : 'videos']++; out.first = out.first || t.id; }
        out.text = leftText(out);
        return out;
      },
      canContinue(k) { return unlocked || !m.left(k).text; },
      reachable(k) { return k >= 0 && k < S && (unlocked || k <= x.f); },
      complete(id) { if (!known.has(id) || x.c.has(id)) return false; x.c.add(id); return true; },
      /** Continue from step k: true (and the furthest step moves on) if allowed. */
      advance(k) { if (k >= S - 1 || !m.canContinue(k)) return false; if (k + 1 > x.f) x.f = k + 1; return true; },
      unlock() { unlocked = true; },
      save() { return JSON.stringify({ c: [...x.c], f: x.f }); },
    };
    return m;
  }

  const api = { fnv, isRight, readSaved, leftText, model };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }
  const doc = document, main = doc.querySelector('main[data-steps]');
  if (!main) return;
  try { mount(); } catch (e) { console.error('steps: showing the whole page instead', e); doc.body.classList.remove('st-on'); }

  function mount() {
    const el = (tag, attrs, ...kids) => { const n = doc.createElement(tag); for (const a in attrs || {}) n.setAttribute(a, attrs[a]); for (const k of kids) if (k != null) n.append(k); return n; };
    const steps = [...main.querySelectorAll('.st-step')];
    if (steps.length < 2) return;
    const S = steps.length, KEY = 'phys115-bridge-steps:' + main.getAttribute('data-steps');
    const teacher = new URLSearchParams(location.search).get('preview') === 'teacher';
    const stepOf = (n) => steps.findIndex((st) => st.contains(n));
    const store = { get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } },
      set(v) { try { localStorage.setItem(KEY, v); } catch (e) { /* private browsing: this visit only */ } } };

    // ---------------------------------------------------------------- the tasks: checks, and videos to start
    const panels = [...main.querySelectorAll('.rc[data-rc]')];
    const videos = [...main.querySelectorAll('figure.vidf:not(.vid-todo)')].filter((f) => stepOf(f) >= 0);
    const tasks = panels.map((p) => ({ id: p.getAttribute('data-rc'), step: stepOf(p), kind: p.classList.contains('rc-try') ? 'try' : 'blank', el: p }))
      .concat(videos.map((f, i) => ({ id: 'video:' + i, step: stepOf(f), kind: 'video', el: f })));
    const M = model(tasks, S, store.get());
    const persist = () => { if (!M.unlocked) store.set(M.save()); };
    let cur = M.f;

    const solvers = new Map();
    for (const p of panels) {
      const id = p.getAttribute('data-rc'), v = p.getAttribute('data-v');
      const opts = [...p.querySelectorAll('.rc-opt')], fb = p.querySelector('.rc-fb');
      const ans = main.querySelector(`.rc-ans[data-rc="${id}"]`), tryit = p.classList.contains('rc-try');
      const why = (k) => { const w = p.querySelector(`.rc-why[data-k="${k}"]`); return w ? w.innerHTML : ''; };
      const ok = opts.findIndex((b, k) => isRight(id, k, v));
      let blank = null;
      if (ans) {
        blank = el('span', { class: 'rc-blank' }, el('span', { class: 'sr' }, 'blank, fill it in below'));
        if (ans.getAttribute('data-n')) blank.setAttribute('data-n', ans.getAttribute('data-n'));
        ans.parentNode.insertBefore(blank, ans);
        ans.classList.add('rc-hide');
      }
      let done = false;
      const solve = (how) => {
        if (done && how !== 'teacher') return; done = true;
        p.classList.add('rc-done');
        if (how === 'teacher') p.classList.add('rc-teacher');
        opts.forEach((b, k) => { b.disabled = true; b.classList.toggle('rc-yes', k === ok); if (how === 'teacher' && k !== ok) b.classList.add('rc-no'); b.setAttribute('aria-pressed', k === ok ? 'true' : 'false'); });
        fb.className = 'rc-fb good';
        fb.innerHTML = '✓ ' + (how === 'teacher' ? 'The right choice (teacher view).' : tryit ? 'Right.' : 'Right: the sentence is filled in.') + (why(ok) ? ' ' + why(ok) : '');
        if (how === 'teacher') p.querySelectorAll('.rc-why').forEach((w) => { if (+w.getAttribute('data-k') !== ok) { w.hidden = false; w.classList.add('rc-why-t'); } });
        if (blank) { blank.remove(); blank = null; }
        if (ans) { ans.classList.remove('rc-hide'); ans.classList.add('rc-filled'); }
        if (how === 'student' && M.complete(id)) persist();
      };
      solvers.set(id, solve);
      opts.forEach((b, k) => b.addEventListener('click', () => {
        if (done || b.disabled) return;
        if (k === ok) { const had = doc.activeElement === b; solve('student'); paint(); if (had) { fb.setAttribute('tabindex', '-1'); fb.focus({ preventScroll: true }); } return; }   // (the button is gray now: the keyboard goes on from what it says)
        b.classList.add('rc-no'); b.disabled = true; b.setAttribute('aria-pressed', 'false');
        fb.className = 'rc-fb bad';
        fb.innerHTML = '<b>Not quite.</b> ' + (why(k) || (tryit ? 'Look again, then pick another.' : 'Read the sentence again, then pick another.'));
        const next = opts.find((o) => !o.disabled); if (next && doc.activeElement === b) next.focus();
      }));
      p.hidden = false;
      if (M.done.has(id)) solve('saved');
    }
    videos.forEach((f, i) => {
      if (M.done.has('video:' + i)) return;
      f.addEventListener('click', (e) => { if (e.target.closest('button.load') && M.complete('video:' + i)) { persist(); paint(); } });
    });

    // ---------------------------------------------------------------- the step list at the top, and each step's foot
    const title = (k) => steps[k].getAttribute('data-title') || `Step ${k + 1}`;
    const where = el('p', { class: 'st-where' }), list = el('ol', { class: 'st-list' });
    const dots = steps.map((_, k) => {
      const b = el('button', { type: 'button', class: 'st-dot', title: title(k) }, String(k + 1));
      b.addEventListener('click', () => { if (M.reachable(k)) go(k); });
      list.append(el('li', {}, b));
      return b;
    });
    const nav = el('nav', { class: 'st-nav', 'aria-label': 'Steps of this Bridge' }, where, list,
      el('p', { class: 'st-how' }, 'One step at a time. Fill in the blanks as you read (not graded): then Continue opens. You can always go back. Your progress is kept in this browser.'));
    if (teacher) {
      const ub = el('button', { type: 'button', class: 'st-btn st-unlock' }, 'Unlock all steps');
      const tb = el('p', { class: 'st-teacher' }, el('b', {}, 'Teacher view.'), ub, el('span', { class: 'st-teacher-say' }, 'Opens every step and shows the right choice of every check. Students do not get this button.'));
      ub.addEventListener('click', () => {
        M.unlock(); ub.disabled = true; ub.textContent = 'All steps unlocked';
        tb.querySelector('.st-teacher-say').textContent = 'Every step is open and every check shows its right choice (green) and the wrong ones with their reasons, on this screen only: nothing is saved.';
        for (const s of solvers.values()) s('teacher');
        paint();
      });
      nav.append(tb);
    }
    const toc = main.querySelector('nav.btoc');
    if (toc) toc.after(nav); else main.prepend(nav);

    const quiz = doc.querySelector('a.hw-go'), num = +(main.getAttribute('data-steps').match(/\d+$/) || [0])[0];
    const feet = steps.map((st, k) => {
      const say = el('p', { class: 'st-left', id: `st-left-${k + 1}`, 'aria-live': 'polite' });
      const back = el('button', { type: 'button', class: 'st-btn st-back' }, '‹ Back');
      back.addEventListener('click', () => go(k - 1));
      if (!k) back.hidden = true;
      let goBtn = null, fin = null;
      if (k < S - 1) {
        goBtn = el('button', { type: 'button', class: 'st-btn st-go', 'aria-describedby': `st-left-${k + 1}` }, `Continue to step ${k + 2} ›`);
        goBtn.addEventListener('click', () => {
          if (!M.advance(k)) {
            const l = M.left(k);
            say.textContent = l.text; say.classList.remove('st-flash'); void say.offsetWidth; say.classList.add('st-flash');
            const t = tasks.find((x) => x.id === l.first);
            if (t) { t.el.scrollIntoView({ block: 'center', behavior: reduced() ? 'auto' : 'smooth' }); const o = t.el.querySelector('.rc-opt:not(:disabled), button.load'); if (o) o.focus({ preventScroll: true }); }
            return;
          }
          persist(); go(k + 1);
        });
      } else {
        fin = el('div', { class: 'st-fin', role: 'status' }, el('p', { class: 'st-fin-h' }, '✓ You have finished the reading for this Bridge.'),
          quiz ? el('p', {}, 'Next, the graded questions in Moodle: ', (() => { const a = quiz.cloneNode(true); a.className = ''; return a; })())
            : el('p', {}, 'Next, the graded questions. They are in Moodle: on the course page’s Schedule, tap ', el('b', {}, `Bridge ${num}`), ', then ', el('b', {}, `Open Bridge ${num} questions`), '.'));
      }
      st.append(...[fin, el('div', { class: 'st-foot' }, back, say, goBtn)].filter(Boolean));
      if (!st.hasAttribute('tabindex')) st.setAttribute('tabindex', '-1');
      return { say, goBtn };
    });

    function paint() {
      where.replaceChildren(el('b', {}, `Step ${cur + 1} of ${S}`), ' · ', title(cur));
      dots.forEach((b, k) => {
        b.classList.toggle('cur', k === cur); b.classList.toggle('done', k !== cur && k < M.f && !M.left(k).text);
        b.disabled = !M.reachable(k);
        b.setAttribute('aria-label', `Step ${k + 1}: ${title(k)}${k === cur ? ' (this step)' : M.reachable(k) ? '' : ' (not open yet)'}`);
        if (k === cur) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
      });
      const f = feet[cur], l = M.left(cur);
      if (f.goBtn) {
        const blocked = !M.canContinue(cur);
        f.goBtn.setAttribute('aria-disabled', blocked ? 'true' : 'false');
        f.goBtn.classList.toggle('st-blocked', blocked);
        f.say.classList.toggle('ok', !blocked);
        f.say.textContent = blocked ? l.text : M.unlocked && l.text ? 'Unlocked (teacher view).' : 'Ready: Continue is open.';
      }
    }
    const reduced = () => { try { return matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } };
    function go(k, { focus = true } = {}) {
      if (!M.reachable(k)) return;
      cur = k;
      steps.forEach((st, i) => st.classList.toggle('st-cur', i === k));
      paint();
      // (named before it takes the focus, so the new step's name is what a screen reader says)
      steps[k].setAttribute('role', 'group'); steps[k].setAttribute('aria-label', `Step ${k + 1} of ${S}: ${title(k)}`);
      if (!focus) return;
      nav.scrollIntoView({ block: 'start', behavior: reduced() ? 'auto' : 'smooth' });
      try { steps[k].focus({ preventScroll: true }); } catch (e) { /* old browser */ }
    }
    doc.body.classList.add('st-on');
    // a link to a place on the page (#ahead, #st-3, a term) opens its step if that step is open already; if not, a line
    // under the step list says which step the link meant. ?at=words (the links from the graded questions) then goes to the
    // paragraph or list item of that step that starts with those words, and marks it for a moment.
    const flat = (t) => t.replace(/\s+/g, ' ').trim();
    const spot = (st) => { const at = flat(new URLSearchParams(location.search).get('at') || ''); if (!at) return null;
      return [...st.querySelectorAll('li, p, td')].find((e) => flat(e.textContent).startsWith(at)) || null; };
    const notYet = el('p', { class: 'st-notyet', role: 'status' }); notYet.hidden = true; nav.append(notYet);
    const toHash = () => { let t = null; try { t = location.hash.length > 1 && doc.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) {} if (!t) return false;
      const k = t.classList && t.classList.contains('st-step') ? steps.indexOf(t) : stepOf(t) >= 0 ? stepOf(t) : t.querySelector && t.querySelector('.st-step') ? stepOf(t.querySelector('.st-step')) : -1;
      if (k < 0) return false;
      notYet.hidden = M.reachable(k);
      if (!M.reachable(k)) { notYet.textContent = `That link goes to step ${k + 1}, “${title(k)}”. It opens when you have finished the steps before it.`; return false; }
      go(k, { focus: false });
      const s = t === steps[k] ? spot(t) : null;
      if (s) { s.classList.add('st-spot'); setTimeout(() => s.classList.remove('st-spot'), 6000); s.scrollIntoView({ block: 'center' }); } else t.scrollIntoView();
      return true; };
    go(cur, { focus: false });
    toHash();
    addEventListener('hashchange', toHash);
    window.bridgeSteps = { model: M, go, get current() { return cur; }, unlock: () => { const u = nav.querySelector('.st-unlock'); if (u) u.click(); } };
  }
})();
