// bridge/steps.js: an astronomy Bridge shown as short steps, one at a time, with reading checks (Seth, 2026-12-20:
// "astronomy bridges will also get the staged completion"). Adapted from the Physics 1 pilot (intro-physics-i
// afterclass/engine/steps.js, 2026-12-18): the same step list, Continue, checks and teacher unlock. Source:
// pages/bridge/steps.js (copied to bridge/ by the build); the rules for writing checks are in pages/bridge/STEPS.md.
//
// - Only on a Bridge whose build made steps (<main data-steps="s1-NN"> holding <div class="st-step">); other pages are
//   untouched. Without JavaScript the page is the ordinary scrolling Bridge, every sentence whole.
// - A step's Continue stays gray until every reading check in it is right and every real video in it has been started
//   (an empty "Video to come" space does not count). Pressing the gray button says what is left and goes to it.
// - A reading check is a blank in the page's sentence and three words to drag into it (Seth, 2026-12-31: "you have to drag into the
//   blanks instead of just clicking"), or a question under a Try this list, whose choices are clicked. A wrong one costs nothing
//   ("Not quite" and why; a dragged word goes back); the right one stays. Never graded, never sent anywhere.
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

  // Dragging. The same words as in intro-physics-i afterclass/engine/dragblank.js, whose head explains it: change both.
/* DRAGBLANK */
/** group: the checks of one pool, [{ panel, blank, opts (buttons by choice number), ok (the right one's number), fb (feedback line), done(),
 *  right(byKeyboard), wrong(k, byKeyboard) }]. -> { size(), refresh(), split() } */
function dragBlanks(doc, group) {
  const win = doc.defaultView || globalThis, host = group[0].panel, pool = host.querySelector('.rc-opts'), many = group.length > 1;
  const calm = () => { try { return win.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } };
  const chips = [], open = () => group.filter((c) => !c.done());
  for (const c of group) c.opts.forEach((b, k) => chips.push({ c, k, b }));
  for (let i = chips.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [chips[i], chips[j]] = [chips[j], chips[i]]; }
  for (const x of chips) pool.append(x.b);
  if (many) {
    host.classList.add('rc-pool');
    host.querySelector('.rc-k').textContent = 'Drag into the blanks';
    group.forEach((c, i) => { c.blank.setAttribute('data-n', i + 1); if (i) c.panel.classList.add('rc-joined'); });
  }
  const keep = (c) => { if (c.fb.offsetHeight) c.fb.style.minHeight = c.fb.offsetHeight + 'px'; };   // (its line never gets shorter under a word being dragged)
  const say = (c, html, bad) => { for (const o of open()) { keep(o); if (o !== c) o.fb.innerHTML = ''; } c.fb.className = 'rc-fb' + (bad ? ' bad' : ''); c.fb.innerHTML = html; };
  const hint = (words) => { const c = open()[0]; if (c) say(c, words); };

  /** The word x goes into the blank of c. True if it stays. */
  function drop(x, c, keys) {
    keep(c);
    if (x.c !== c && x.b.innerHTML !== c.opts[c.ok].innerHTML) { say(c, 'That one is for the other blank.', true); if (keys) x.b.focus(); return false; }
    if (x.c === c && x.k !== c.ok) { c.wrong(x.k, keys); return false; }
    c.right(keys); refresh();
    return true;
  }
  /** A shared pool stays while one of its blanks is empty. */
  function refresh() { host.classList.toggle('rc-open', many && open().length > 0); }

  // ---- the keyboard's way: pick up, then choose the blank
  let held = null;
  function letGo() {
    if (!held) return;
    held.b.classList.remove('rc-held'); held.b.setAttribute('aria-pressed', 'false'); held = null;
    for (const c of group) { c.blank.classList.remove('rc-wait'); for (const a of ['role', 'tabindex', 'aria-label']) c.blank.removeAttribute(a); }
  }
  function pick(x) {
    const again = held === x; letGo();
    if (again) { hint(''); return; }
    held = x; x.b.classList.add('rc-held'); x.b.setAttribute('aria-pressed', 'true');
    hint(open().length > 1 ? 'Picked up. Tab to a blank, Enter puts it there. Escape puts it back.' : 'Picked up. Enter puts it in the blank. Escape puts it back.');
    open().forEach((c) => {
      c.blank.classList.add('rc-wait'); c.blank.setAttribute('role', 'button'); c.blank.setAttribute('tabindex', '0');
      c.blank.setAttribute('aria-label', `Blank${many ? ' ' + (group.indexOf(c) + 1) : ''}: put “${x.b.textContent.trim()}” here`);
    });
    open()[0].blank.focus?.();
  }
  const place = (c) => { if (!held || c.done()) return; const x = held; letGo(); drop(x, c, true); };
  const escape = (e) => { if (e.key !== 'Escape' || !held) return; e.preventDefault(); const x = held; letGo(); hint(''); x.b.focus(); };
  for (const c of group) {
    c.blank.addEventListener('click', () => place(c));
    c.blank.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); place(c); } else escape(e); });
  }

  // ---- mouse, pen, finger
  let d = null;   // the drag under way: { x, id, x0, y0, px, py, dx, dy, ghost, near, raf }
  const reach = (r, g) => Math.max(r.left - g.right, g.left - r.right, r.top - g.bottom, g.top - r.bottom);   // (gap between two boxes; negative: they overlap)
  function move() {
    const g = d.ghost, w = g.offsetWidth, vw = doc.documentElement.clientWidth;
    const left = Math.max(4, Math.min(vw - w - 4, d.px - d.dx)), top = d.py - d.dy;
    g.style.transform = `translate(${left}px, ${top}px)`;
    const box = { left, top, right: left + w, bottom: top + g.offsetHeight }, mx = left + w / 2, my = (box.top + box.bottom) / 2;
    let best = null, far = Infinity;
    for (const c of open()) {
      const r = c.blank.getBoundingClientRect(), on = d.px > r.left - 16 && d.px < r.right + 16 && d.py > r.top - 16 && d.py < r.bottom + 16;
      if (!on && reach(r, box) > 6) continue;
      const q = Math.hypot(mx - (r.left + r.right) / 2, my - (r.top + r.bottom) / 2);
      if (q < far) { far = q; best = c; }
    }
    if (best !== d.near) { d.near?.blank.classList.remove('rc-near'); best?.blank.classList.add('rc-near'); d.near = best; }
  }
  /** Near the top or bottom edge the page scrolls, for a blank that is out of sight. */
  function edge() {
    if (!d?.ghost) return;
    const h = win.innerHeight, v = d.py < 56 ? (d.py - 56) / 5 : d.py > h - 56 ? (d.py - h + 56) / 5 : 0;
    if (v) { win.scrollBy(0, v); move(); }
    d.raf = win.requestAnimationFrame(edge);
  }
  function lift(touch) {
    const r = d.x.b.getBoundingClientRect(), g = doc.createElement('span');
    g.className = 'rc-opt rc-ghost'; g.innerHTML = d.x.b.innerHTML; g.setAttribute('aria-hidden', 'true');
    g.style.width = r.width + 'px'; g.style.minHeight = r.height + 'px';
    doc.body.append(g);
    d.ghost = g; d.dx = d.x0 - r.left; d.dy = d.y0 - r.top + (touch ? 26 : 0);   // (above the finger, so it can be read)
    d.x.b.classList.add('rc-lift');
    letGo(); hint(''); for (const c of open()) c.blank.classList.add('rc-wait');
    d.raf = win.requestAnimationFrame(edge);
  }
  function end(dropped) {
    const t = d; d = null;
    if (!t?.ghost) return;
    win.cancelAnimationFrame(t.raf);
    for (const c of group) c.blank.classList.remove('rc-wait', 'rc-near');
    const stays = dropped && t.near ? drop(t.x, t.near, false) : false;
    const gone = () => { t.ghost.remove(); t.x.b.classList.remove('rc-lift'); };
    if (stays || calm()) { gone(); return; }
    const r = t.x.b.getBoundingClientRect();
    t.ghost.classList.add('rc-back'); t.ghost.style.transform = `translate(${r.left}px, ${r.top}px)`;
    setTimeout(gone, 240);
  }
  for (const x of chips) {
    const b = x.b; let virtual = false, dragged = false;
    b.setAttribute('aria-pressed', 'false');
    b.addEventListener('pointerdown', (e) => {
      virtual = (!e.width && !e.height) || (e.width === 1 && e.height === 1 && !e.pressure);   // (a screen reader's press, not a hand's)
      dragged = false;
      if (b.disabled || e.button > 0 || e.isPrimary === false || d) return;
      d = { x, id: e.pointerId, x0: e.clientX, y0: e.clientY, px: e.clientX, py: e.clientY, near: null };
      try { b.setPointerCapture(e.pointerId); } catch (err) { /* old browser */ }
    });
    b.addEventListener('pointermove', (e) => {
      if (!d || d.x !== x || d.id !== e.pointerId) return;
      d.px = e.clientX; d.py = e.clientY;
      if (!d.ghost) { if (Math.hypot(d.px - d.x0, d.py - d.y0) < 6) return; dragged = true; lift(e.pointerType !== 'mouse'); }
      move();
    });
    b.addEventListener('pointerup', (e) => { if (d && d.x === x && d.id === e.pointerId) end(true); });
    for (const t of ['pointercancel', 'lostpointercapture']) b.addEventListener(t, (e) => { if (d && d.x === x && d.id === e.pointerId) end(false); });
    b.addEventListener('contextmenu', (e) => { if (d) e.preventDefault(); });
    b.addEventListener('keydown', (e) => { if (d && e.key === 'Escape') end(false); else escape(e); });
    b.addEventListener('click', (e) => {
      if (b.disabled || (dragged && e.detail)) return;   // (the click that ends a drag)
      if (!e.detail || virtual) { virtual = false; pick(x); return; }   // (Enter, Space or a screen reader)
      hint(many ? 'Drag it into its blank in the sentence.' : 'Drag it into the blank in the sentence.');
    });
  }

  /** Each blank gets the room its longest choice needs, and the feedback line the room "Right" needs: nothing moves later. */
  function size() {
    for (const c of group) {
      if (c.done() || !c.blank.getClientRects?.().length) continue;
      const block = c.blank.closest('li, p, figcaption, dd, td, th') || c.blank.parentNode, s = win.getComputedStyle(block);
      const room = Math.floor(block.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight));
      if (!(room > 0)) continue;
      const t = doc.createElement('span'); t.className = 'rc-blank rc-in rc-measure';
      c.blank.after(t);
      const words = [...c.opts.map((b) => b.innerHTML), c.words], each = (f) => Math.max(...words.map((w) => { t.innerHTML = `<span>${w}</span>`; return f(t.getBoundingClientRect()); }));
      const w = Math.min(room, Math.ceil(each((r) => r.width)) + 1);
      t.style.width = w + 'px';
      const h = Math.ceil(each((r) => r.height));
      t.remove();
      c.blank.style.width = w + 'px'; c.blank.style.height = h + 'px';
      if (c.fb.getClientRects().length) { const f = c.fb.cloneNode(false); f.className = 'rc-fb good'; f.style.cssText = 'visibility:hidden;min-height:0'; f.innerHTML = c.praise; c.fb.after(f); c.fb.style.minHeight = f.offsetHeight + 'px'; f.remove(); }
    }
  }
  if (win.ResizeObserver) { const o = new win.ResizeObserver(size); for (const x of chips) o.observe(x.b); }   // (shown, resized, formulas or fonts ready)
  refresh();
  /** Every choice back under its own check (the teacher's view). */
  function split() {
    for (const c of group) { for (const b of c.opts) c.panel.querySelector('.rc-opts').append(b); c.panel.classList.remove('rc-joined', 'rc-pool', 'rc-open'); }
  }
  return { size, refresh, split };
}
/** Checks whose panels follow each other directly (blanks of one paragraph) share a pool. checks: [{ panel, blank, ... }] in page order. */
function blankGroups(checks) {
  const out = [];
  for (const c of checks) {
    const last = out[out.length - 1], prev = c.panel.previousElementSibling;
    if (last && prev && last[last.length - 1].panel === prev) last.push(c); else out.push([c]);
  }
  return out;
}
/* /DRAGBLANK */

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
    // a narrow page shows the steps, then the sim: the question about the sim goes under it, and back beside it on a wide page
    const narrow = window.matchMedia && matchMedia('(max-width: 1179px)');
    const pairs = [...main.querySelectorAll('.sim-pair')].map((pair) => ({ pair, q: pair.querySelector('.rc-li > .rc-try') })).filter((x) => x.q).map((x) => ({ ...x, home: x.q.parentNode }));
    const settle = () => pairs.forEach((x) => { const to = narrow.matches ? x.pair : x.home; if (x.q.parentNode !== to) to.append(x.q); });
    if (narrow) { settle(); narrow.addEventListener && narrow.addEventListener('change', settle); }
    const tasks = panels.map((p) => ({ id: p.getAttribute('data-rc'), step: stepOf(p), kind: p.classList.contains('rc-try') ? 'try' : 'blank', el: p }))
      .concat(videos.map((f, i) => ({ id: 'video:' + i, step: stepOf(f), kind: 'video', el: f })));
    const M = model(tasks, S, store.get());
    const persist = () => { if (!M.unlocked) store.set(M.save()); };
    let cur = M.f;

    const solvers = new Map(), drags = [];
    for (const p of panels) {
      const id = p.getAttribute('data-rc'), v = p.getAttribute('data-v');
      const opts = [...p.querySelectorAll('.rc-opt')], fb = p.querySelector('.rc-fb');
      const ans = main.querySelector(`.rc-ans[data-rc="${id}"]`), tryit = p.classList.contains('rc-try');
      const why = (k) => { const w = p.querySelector(`.rc-why[data-k="${k}"]`); return w ? w.innerHTML : ''; };
      const ok = opts.findIndex((b, k) => isRight(id, k, v));
      let blank = null;
      if (ans) {
        blank = el('span', { class: 'rc-blank' }, el('span', { class: 'sr' }, 'blank, its choices are below'));
        ans.parentNode.insertBefore(blank, ans);
        ans.classList.add('rc-hide');
      }
      let done = false;
      const praise = '✓ ' + (tryit ? 'Right.' : 'Right: the sentence is filled in.') + (why(ok) ? ' ' + why(ok) : '');
      const solve = (how) => {
        if (done && how !== 'teacher') return; done = true;
        p.classList.add('rc-done');
        if (how === 'teacher') p.classList.add('rc-teacher');
        opts.forEach((b, k) => { b.disabled = true; b.classList.toggle('rc-yes', k === ok); if (how === 'teacher' && k !== ok) b.classList.add('rc-no'); b.setAttribute('aria-pressed', k === ok ? 'true' : 'false'); });
        fb.className = 'rc-fb good';
        fb.innerHTML = how === 'teacher' ? '✓ The right choice (teacher view).' + (why(ok) ? ' ' + why(ok) : '') : praise;
        if (how === 'teacher') p.querySelectorAll('.rc-why').forEach((w) => { if (+w.getAttribute('data-k') !== ok) { w.hidden = false; w.classList.add('rc-why-t'); } });
        if (ans) { ans.classList.remove('rc-hide'); ans.classList.add('rc-filled'); }
        if (blank && how === 'student') { p.classList.add('rc-here'); blank.replaceChildren(ans); blank.classList.add('rc-in'); }   // (dropped now: the word stays in its box and the panel keeps its place, so nothing on the page moves)
        else if (blank && !blank.classList.contains('rc-in')) blank.remove();
        if (how === 'student' && M.complete(id)) persist();
      };
      solvers.set(id, solve);
      const right = (had) => { solve('student'); paint(); if (had) { fb.setAttribute('tabindex', '-1'); fb.focus({ preventScroll: true }); } };   // (the button is gray now: the keyboard goes on from what it says)
      const wrong = (k, had) => {
        const b = opts[k];
        b.classList.add('rc-no'); b.disabled = true; b.setAttribute('aria-pressed', 'false');
        fb.className = 'rc-fb bad';
        fb.innerHTML = '<b>Not quite.</b> ' + (why(k) || (tryit ? 'Look again, then pick another.' : 'Read the sentence again, then try another.'));
        const next = opts.find((o) => !o.disabled); if (next && had) next.focus();
      };
      if (blank) drags.push({ id, panel: p, blank, opts, ok, fb, praise, words: ans.innerHTML, done: () => done, right, wrong });
      else opts.forEach((b, k) => b.addEventListener('click', () => { if (done || b.disabled) return; const had = doc.activeElement === b; if (k === ok) right(had); else wrong(k, had); }));
      p.hidden = false;
      if (M.done.has(id)) solve('saved');
    }
    // the blanks are filled by dragging; the blanks of one paragraph share their words
    const pools = blankGroups(drags).map((g) => { for (const c of g) tasks.find((t) => t.id === c.id).el = g[0].panel; return dragBlanks(doc, g); });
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
      el('p', { class: 'st-how' }, 'One step at a time. Drag the right words into the blanks as you read (not graded): then Continue opens. You can always go back. Your progress is kept in this browser.'));
    if (teacher) {
      const ub = el('button', { type: 'button', class: 'st-btn st-unlock' }, 'Unlock all steps');
      const tb = el('p', { class: 'st-teacher' }, el('b', {}, 'Teacher view.'), ub, el('span', { class: 'st-teacher-say' }, 'Opens every step and shows the right choice of every check. Students do not get this button.'));
      ub.addEventListener('click', () => {
        M.unlock(); ub.disabled = true; ub.textContent = 'All steps unlocked';
        tb.querySelector('.st-teacher-say').textContent = 'Every step is open and every check shows its right choice (green) and the wrong ones with their reasons, on this screen only: nothing is saved.';
        for (const s of solvers.values()) s('teacher');
        for (const q of pools) q.split();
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
      for (const q of pools) q.size();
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
