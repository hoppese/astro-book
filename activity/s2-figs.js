// activity/s2-figs.js: small figures to work with on the Bridges of Astronomy 2 (draft). A page holds <figure data-s2fig="name">;
// this file fills it in. Nothing is graded, saved or sent.
//   drift: three pictures of a near star (February, August, the next February). The student drags a cross to where the star would
//          have been in August had it only drifted; then the jump is drawn, and they read it off the squares.
const NS = 'http://www.w3.org/2000/svg';
const el = (t, a = {}, ...k) => { const e = document.createElementNS(NS, t); for (const [x, v] of Object.entries(a)) e.setAttribute(x, v); e.append(...k); return e; };
const h = (t, a = {}, ...k) => { const e = document.createElement(t); for (const [x, v] of Object.entries(a)) x.startsWith('on') ? e.addEventListener(x.slice(2), v) : e.setAttribute(x, v); e.append(...k); return e; };

// Each star: the first February, the drift in one year, the jump (all in squares). The middle never falls on a dot; no two alike.
export const STARS = [
  { f: [2, 2], d: [8, 2], j: [2, 3] }, { f: [13, 2], d: [-6, 4], j: [3, -2] }, { f: [3, 7], d: [6, -4], j: [-3, -2] },
  { f: [2, 5], d: [10, -2], j: [0, 3] }, { f: [12, 7], d: [-8, 0], j: [1, -4] },
];
export const middle = (s) => [s.f[0] + s.d[0] / 2, s.f[1] + s.d[1] / 2];
export const august = (s) => { const m = middle(s); return [m[0] + s.j[0], m[1] + s.j[1]]; };
export const near = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]) <= 0.75;

const W = 15, H = 9, S = 34, px = ([x, y]) => [x * S, (H - y) * S];
function drift(fig) {
  let k = 0, cross, done, drag = false;
  const svg = el('svg', { viewBox: `0 0 ${W * S} ${H * S}`, role: 'img', style: 'width:100%;height:auto;background:#10131c;border-radius:8px;touch-action:none;display:block', 'aria-label': 'Three pictures of one star laid on top of each other, on a grid of squares' });
  const say = h('p', { 'aria-live': 'polite', style: 'min-height:3.2em;margin:10px 0 6px' });
  const check = h('button', { type: 'button', class: 's2f-btn' }, 'Check my cross'), next = h('button', { type: 'button', class: 's2f-btn', hidden: '' }, 'Another star');
  const text = (p, t, c, dx = 0, dy = -14) => el('text', { x: px(p)[0] + dx, y: px(p)[1] + dy, fill: c, 'text-anchor': 'middle', 'font-size': 15, 'font-family': 'system-ui, sans-serif', style: 'paint-order:stroke;stroke:#10131c;stroke-width:4px' }, t);
  const dot = (p, c) => el('circle', { cx: px(p)[0], cy: px(p)[1], r: 7, fill: c });
  function draw() {
    const s = STARS[k], A = august(s), E = [s.f[0] + s.d[0], s.f[1] + s.d[1]], M = middle(s), g = [];
    for (let x = 0; x <= W; x++) g.push(el('line', { x1: x * S, x2: x * S, y1: 0, y2: H * S, stroke: '#2b3246' }));
    for (let y = 0; y <= H; y++) g.push(el('line', { y1: y * S, y2: y * S, x1: 0, x2: W * S, stroke: '#2b3246' }));
    if (done) {
      const [a, b] = [px(s.f), px(E)], [m, u] = [px(M), px(A)];
      g.push(el('line', { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: '#8fb2e8', 'stroke-dasharray': '6 5', 'stroke-width': 2 }), el('line', { x1: m[0], y1: m[1], x2: u[0], y2: u[1], stroke: '#ffcf5a', 'stroke-width': 4 }));
    }
    g.push(dot(s.f, '#8fb2e8'), dot(E, '#8fb2e8'), dot(A, '#ff9d5c'));
    g.push(text(s.f, 'February', '#c9dafb'), text(E, 'next February', '#c9dafb', 0, 26), text(A, 'August', '#ffc49a', 0, A[1] > 8 ? 26 : -14));
    const c = px(cross); g.push(el('path', { d: `M${c[0] - 11} ${c[1]}h22M${c[0]} ${c[1] - 11}v22`, stroke: done ? '#7be0a0' : '#fff', 'stroke-width': 3.5, 'stroke-linecap': 'round' }));
    svg.replaceChildren(...g);
  }
  const start = () => { cross = [1, 1]; done = false; next.hidden = true; check.hidden = false; say.textContent = 'Drag the white cross to where the star would have been in August, had it only drifted.'; draw(); };
  const at = (ev) => { const r = svg.getBoundingClientRect(), q = (v, m) => Math.round(Math.max(0, Math.min(m, v)) * 2) / 2; cross = [q((ev.clientX - r.left) / r.width * W, W), q(H - (ev.clientY - r.top) / r.height * H, H)]; draw(); };
  svg.addEventListener('pointerdown', (ev) => { if (done) return; drag = true; svg.setPointerCapture(ev.pointerId); at(ev); });
  svg.addEventListener('pointermove', (ev) => { if (drag && !done) at(ev); });
  for (const n of ['pointerup', 'pointercancel']) svg.addEventListener(n, () => { drag = false; });
  svg.setAttribute('tabindex', '0');
  svg.addEventListener('keydown', (ev) => { const m = { ArrowLeft: [-0.5, 0], ArrowRight: [0.5, 0], ArrowUp: [0, 0.5], ArrowDown: [0, -0.5] }[ev.key]; if (!m || done) return; ev.preventDefault(); cross = [Math.max(0, Math.min(W, cross[0] + m[0])), Math.max(0, Math.min(H, cross[1] + m[1]))]; draw(); });
  check.addEventListener('click', () => {
    const s = STARS[k];
    if (near(cross, middle(s))) { done = true; check.hidden = true; next.hidden = false; say.textContent = 'Yes: half a year is half the drift. The yellow line, from there to where the star really was, is the jump. Its parallax is half of that line.'; draw(); }
    else say.textContent = near(cross, august(s)) ? 'That is where it really was in August. Where would it have been with no jump? Use the two Februaries.' : 'Not there yet. By August, half of the year’s drift has happened. What place is halfway between the two blue dots?';
  });
  next.addEventListener('click', () => { k = (k + 1) % STARS.length; start(); });
  fig.replaceChildren(svg, say, h('div', {}, check, next)); start();
}
if (typeof document !== 'undefined') {
  document.head.append(h('style', {}, '.s2f-btn{font:inherit;font-weight:600;padding:8px 16px;margin:0 8px 6px 0;border-radius:8px;border:1px solid currentColor;background:none;color:inherit;cursor:pointer}.s2f-btn[hidden]{display:none}'));
  for (const f of document.querySelectorAll('[data-s2fig]')) ({ drift })[f.dataset.s2fig]?.(f);
}
