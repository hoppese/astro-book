// afterclass/engine/feedback.js: "Your feedback on this module", the last step of the last Bridge before each test and
// of the last Bridge of the course (Seth, 2026-12-23: "More of what? Less of what? And then open ended").
// Physics 1 and Physics 2 bundle this file; the astronomy site has an exact copy (astro-book pages/bridge/feedback.js):
// change one, copy it to the other. It imports nothing and brings its own styles, so it works on both.
//
// - Ungraded and optional: it knows nothing of the score or the steps, and nothing waits for it.
// - Anonymous: what is sent is the course, the module and the answers. Never the student's id, name or progress; the
//   server (grades/src/feedback.js) adds only the date. This browser remembers that it was sent, nothing else.
// - The place: <div class="fbk" data-fb="JSON"></div>, made by the build. JSON: { course, module, name, url, parts: [[id, label]] }.
// - If it cannot be sent (no network, the service not deployed yet), a line says so, and the answers stay in the boxes.
const CSS = `
.fbk { --fa: var(--acc, var(--accent, #2c5d9b)); --fg: var(--good, var(--st-good, #2a6741)); }
.fbk-anon { margin: 0 0 6px; }
.fbk fieldset { border: 0; margin: 18px 0 0; padding: 0; min-width: 0; }
.fbk legend, .fbk-l { display: block; font-size: 19px; font-weight: 700; padding: 0; margin: 0 0 8px; }
.fbk-chips { display: flex; flex-wrap: wrap; gap: 8px; }
.fbk-chip { font: inherit; font-size: 16px; min-height: 42px; padding: 4px 15px; border-radius: 99px; border: 1.5px solid var(--rule, #999); background: var(--paper, #fff); color: var(--ink, #111); cursor: pointer; }
.fbk-chip[aria-pressed="true"] { background: var(--fa); border-color: var(--fa); color: var(--paper, #fff); font-weight: 600; }
.fbk-chip:focus-visible, .fbk-send:focus-visible, .fbk input:focus-visible, .fbk textarea:focus-visible { outline: 2px solid var(--fa); outline-offset: 2px; }
.fbk input, .fbk textarea { box-sizing: border-box; display: block; width: 100%; max-width: 640px; font: inherit; font-size: 16px; padding: 8px 11px; border: 1px solid var(--rule, #999); border-radius: 8px; background: var(--paper, #fff); color: var(--ink, #111); }
.fbk input { margin-top: 10px; } .fbk-l { margin-top: 18px; }
.fbk-foot { display: flex; flex-wrap: wrap; gap: 8px 14px; align-items: center; margin: 14px 0 0; }
.fbk-send { font: inherit; font-weight: 700; font-size: 17px; padding: 9px 20px; border-radius: 8px; border: 1px solid var(--fa); background: var(--fa); color: var(--paper, #fff); cursor: pointer; }
.fbk-send:disabled { opacity: .6; cursor: default; }
.fbk-say { margin: 0; flex: 1 1 220px; } .fbk-say:empty { display: none; }
.fbk-thanks { font-size: 19px; font-weight: 700; color: var(--fg); margin: 6px 0; }
@media print { .fbk { display: none; } }`;

export const sentKey = (d) => `feedback-sent:${d.course}:${d.module}`;
export const SAY = {
  anon: 'Optional and not graded. It is anonymous: your answers are saved with the course, the module and the date, never your name or ID.',
  empty: 'Tap something or write a line first.',
  sending: 'Sending…',
  failed: 'Could not send it. Please try again later. Your Bridge is not affected.',
  thanks: 'Thanks, sent.',
  preview: 'Preview: nothing was sent.',
};
const TIMEOUT = 12000;

/** What is sent: these fields and no others. */
export const payload = (d, a) => ({ course: d.course, module: d.module, more: a.more, less: a.less, moreText: a.moreText.trim(), lessText: a.lessText.trim(), other: a.other.trim() });
export const isEmpty = (p) => !(p.more.length || p.less.length || p.moreText || p.lessText || p.other);

/** Fill every feedback place of the page. opts: { preview: true (nothing is ever sent or remembered), url, doc, store, fetch } */
export function mountFeedback(opts = {}) {
  const doc = opts.doc || globalThis.document;
  const hosts = doc?.querySelectorAll ? [...doc.querySelectorAll('.fbk[data-fb]')] : [];
  if (!hosts.length) return [];
  let store = opts.store; if (!store) { try { store = globalThis.localStorage; } catch { store = null; } }
  const send = opts.fetch || ((...a) => globalThis.fetch(...a));
  const el = (tag, cls, text) => { const e = doc.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const st = el('style', '', CSS); (doc.head || doc.body).append(st);
  return hosts.map((host, n) => {
    const d = JSON.parse(host.getAttribute('data-fb'));
    const url = opts.url || d.url;
    const thanks = () => { const p = el('p', 'fbk-thanks', SAY.thanks); p.setAttribute('role', 'status'); host.replaceChildren(p); };
    let was = false; try { was = !opts.preview && !!store?.getItem(sentKey(d)); } catch { /* no storage */ }
    if (was) { thanks(); return { host }; }

    const picked = { more: new Set(), less: new Set() }, chips = { more: {}, less: {} }, line = {};
    const set = (side, id, on) => { picked[side][on ? 'add' : 'delete'](id); chips[side][id].setAttribute('aria-pressed', on ? 'true' : 'false'); };
    const ask = (side, title, hint) => {
      const fs = el('fieldset'), row = el('div', 'fbk-chips');
      for (const [id, label] of d.parts) {
        const b = el('button', 'fbk-chip', label); b.setAttribute('type', 'button'); b.setAttribute('aria-pressed', 'false');
        // the same part cannot be wanted more and less: the last tap counts
        b.addEventListener('click', () => { const on = !picked[side].has(id); set(side, id, on); if (on) set(side === 'more' ? 'less' : 'more', id, false); say(''); });
        chips[side][id] = b; row.append(b);
      }
      const i = line[side] = el('input'); i.setAttribute('type', 'text'); i.setAttribute('maxlength', '200'); i.setAttribute('autocomplete', 'off');
      i.setAttribute('placeholder', 'Something else, or which one? (optional)'); i.setAttribute('aria-label', hint);
      fs.append(el('legend', '', title), row, i);
      return fs;
    };
    const more = ask('more', 'More of what?', 'More of what, in your own words (optional)'), less = ask('less', 'Less of what?', 'Less of what, in your own words (optional)');
    const lab = el('label', 'fbk-l', 'Anything else?'), box = el('textarea'); lab.setAttribute('for', `fbk-o${n}`); box.id = `fbk-o${n}`; box.setAttribute('rows', '3'); box.setAttribute('maxlength', '1500');
    const btn = el('button', 'fbk-send', 'Send'), out = el('p', 'fbk-say'), foot = el('div', 'fbk-foot');
    btn.setAttribute('type', 'button'); out.setAttribute('aria-live', 'polite'); foot.append(btn, out);
    const say = (t) => { out.textContent = t; };
    host.replaceChildren(el('p', 'fbk-anon', SAY.anon), more, less, lab, box, foot);

    async function go() {
      if (btn.disabled) return;
      const ids = (s) => d.parts.map((p) => p[0]).filter((id) => picked[s].has(id));
      const p = payload(d, { more: ids('more'), less: ids('less'), moreText: line.more.value || '', lessText: line.less.value || '', other: box.value || '' });
      if (isEmpty(p)) { say(SAY.empty); return; }
      if (opts.preview) { say(SAY.preview); return; }
      btn.disabled = true; say(SAY.sending);
      const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), TIMEOUT);
      let ok = false;
      try { const r = await send(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(p), signal: ctl.signal, credentials: 'omit', referrerPolicy: 'no-referrer' }); ok = !!r.ok; } catch { /* no network, no service */ }
      clearTimeout(timer);
      if (!ok) { btn.disabled = false; say(SAY.failed); return; }
      try { store?.setItem(sentKey(d), '1'); } catch { /* no storage: it is sent all the same */ }
      thanks();
    }
    btn.addEventListener('click', go);
    return { host, go, chips, line, box, btn, out };
  });
}
