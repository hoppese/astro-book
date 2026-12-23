// activity/s2-figs.js: small figures to work with on the Bridges of Astronomy 2 (draft). A page holds <figure data-s2fig="name">;
// this file fills it in. Nothing is graded, saved or sent.
//   drift: three pictures of a near star (February, August, the next February). The student drags a cross to where the star would
//          have been in August had it only drifted; then the jump is drawn, and they read it off the squares.
//   hrplot: an empty H-R diagram. The student picks a team, drags each of its stars to the place its two numbers say (they are read
//          out while dragging) and keeps it there; after the fourth, the other teams' stars can be shown. Kept in this browser only.
//   clusters: four real star clusters, V against B - V. The student drags a line to the hot end of the band and reads its color, with
//          the reddening by dust taken away or not (activity/s2-clusters.js).
//   supernovae: real light curves; the student drags a near supernova's curve onto a far one's dots (activity/s2-supernovae.js).
//   magslide: a slider from 0 to 5 magnitudes, and how many times as bright that is (two discs whose areas are in that ratio).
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

// Magnitudes apart -> times as bright (5 magnitudes = 100 times), as it is written: 2.5, 6.3, 16, 40, 100.
export const times = (d) => 100 ** (d / 5);
export const say = (t) => (t < 10 ? t.toFixed(t < 2 ? 2 : 1) : String(Math.round(t)));
function magslide(fig) {
  const big = 62, dim = el('circle', { cy: 75, fill: '#ffe7ad' }), svg = el('svg', { viewBox: '0 0 420 170', role: 'img', 'aria-label': 'Two stars drawn as discs. The areas show how much light each one sends.', style: 'width:100%;max-width:520px;height:auto;background:#10131c;border-radius:8px;display:block' },
    el('circle', { cx: 110, cy: 75, r: big, fill: '#ffe7ad' }), dim), lab = (x, t) => el('text', { x, y: 160, fill: '#c9dafb', 'text-anchor': 'middle', 'font-size': 14, 'font-family': 'system-ui, sans-serif' }, t);
  svg.append(lab(110, 'brighter star'), lab(310, 'fainter star')); dim.setAttribute('cx', 310);
  const r = h('input', { type: 'range', min: 0, max: 5, step: 0.05, value: 1.3, 'aria-label': 'Magnitudes apart', style: 'width:100%;max-width:520px;display:block;margin:12px 0 4px' }), out = h('p', { 'aria-live': 'polite', style: 'margin:4px 0;font-size:1.05em' });
  const draw = () => { const d = +r.value, t = times(d); dim.setAttribute('r', big / Math.sqrt(t)); out.replaceChildren(h('b', {}, `${d.toFixed(2)} magnitudes apart`), ': one is ', h('b', {}, `${say(t)} times`), ' as bright as the other.'); };
  r.addEventListener('input', draw); fig.replaceChildren(svg, r, out); draw();
}

// The class's twenty stars: what the planetarium's photometer gives with the page's own method (table of colors; brightness and
// distance against chi-1 Orionis), measured December 2026. T in kelvin, L compared with chi-1 Orionis, which is almost a Sun.
export const STAR = { 'Sirius': [9600, 19], 'Aldebaran': [4050, 140], 'Lalande 21185': [3560, 0.005], 'Rigel': [12300, 45000], 'Regulus': [14100, 126], 'Pollux': [4630, 28], 'Ran': [5000, 0.25], 'Wezen': [6170, 34000],
  'Procyon': [6490, 6.5], 'Betelgeuse': [3700, 12000], 'Bellatrix': [20200, 990], 'Groombridge 1618': [3990, 0.041], 'Vega': [9700, 43], 'Capella': [4790, 120], 'Mirzam': [26300, 2800], 'Van Maanen’s Star': [6200, 0.00016],
  'σ Ori': [32000, 2500], 'Polaris': [6270, 2100], 'Tabit': [6400, 2.6], 'Castor': [8900, 40] };
export const TEAMS = [['Sirius', 'Aldebaran', 'Lalande 21185', 'Rigel'], ['Regulus', 'Pollux', 'Ran', 'Wezen'], ['Procyon', 'Betelgeuse', 'Bellatrix', 'Groombridge 1618'], ['Vega', 'Capella', 'Mirzam', 'Van Maanen’s Star'], ['σ Ori', 'Polaris', 'Tabit', 'Castor']];
const HW = 640, HH = 480, BX = [92, 628], BY = [16, 424], LT = [Math.log(42000), Math.log(2500)], LL = [Math.log(1e6), Math.log(1e-5)], mix = (a, b, f) => a + (b - a) * f;
export const hx = (T) => mix(BX[0], BX[1], (Math.log(T) - LT[0]) / (LT[1] - LT[0])), hy = (L) => mix(BY[0], BY[1], (Math.log(L) - LL[0]) / (LL[1] - LL[0]));
export const hT = (x) => Math.exp(mix(LT[0], LT[1], (x - BX[0]) / (BX[1] - BX[0]))), hL = (y) => Math.exp(mix(LL[0], LL[1], (y - BY[0]) / (BY[1] - BY[0])));
const round2 = (v) => { const p = 10 ** (Math.floor(Math.log10(v)) - 1); return Math.round(v / p) * p; };
export const sayT = (T) => (Math.round(T / (T < 10000 ? 50 : 200)) * (T < 10000 ? 50 : 200)).toLocaleString('en-US') + ' K';
export const sayL = (L) => (L >= 10 ? Math.round(round2(L)).toLocaleString('en-US') : String(+round2(L).toFixed(6))) + (round2(L) === 1 ? ' Sun' : ' Suns');
/** Places for the names beside their dots: stars = [{x, y, name, size, first: [dx, dy, anchor]}] in order of drawing, dots = every dot [x, y, r],
    boxes = what stands there already. Each name takes the first place (its own `first`, then around the dot, then farther out) where it covers nothing. */
export function namePlaces(stars, dots, boxes, [x0, x1, y0, y1]) {
  const taken = [...boxes], over = (a, b) => Math.max(0, Math.min(a[1], b[1]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[2], b[2]));
  const round = [[9, 5, 'start'], [-9, 5, 'end'], [0, -10, 'middle'], [0, 20, 'middle'], [8, -7, 'start'], [-8, -7, 'end'], [8, 16, 'start'], [-8, 16, 'end']], far = [16, 26, 38, 54, 72].flatMap((d) => [[d, -d, 'start'], [-d, -d, 'end'], [d, d + 8, 'start'], [-d, d + 8, 'end'], [0, -d - 6, 'middle'], [0, d + 16, 'middle']]);
  return stars.map((s) => {
    const w = 0.57 * s.size * s.name.length, box = ([dx, dy, a]) => { const x = s.x + dx - (a === 'end' ? w : a === 'middle' ? w / 2 : 0); return [x, x + w, s.y + dy - 0.8 * s.size, s.y + dy + 0.22 * s.size]; };
    const cost = (c) => { const b = box(c); return taken.reduce((n, q) => n + over(b, q), 0) + dots.reduce((n, [x, y, r]) => n + over(b, [x - r, x + r, y - r, y + r]), 0) + (b[0] < x0 || b[1] > x1 || b[2] < y0 || b[3] > y1 ? 400 : 0); };
    let best = null, least = Infinity; for (const c of [...(s.first ? [s.first] : []), ...round, ...far]) { const k = cost(c); if (k < least) { best = c; least = k; } if (!k) break; }
    taken.push(box(best)); return { at: best, box: box(best), clear: least === 0 };
  });
}
function hrplot(fig) {
  const KEY = 'a2-hrplot'; let S = { team: 0, put: {}, all: false }; try { S = { ...S, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { /* a private window */ }
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch { /* ditto */ } };
  let cur = null, pos = [360, 220], drag = false;
  const svg = el('svg', { viewBox: `0 0 ${HW} ${HH}`, tabindex: 0, role: 'application', 'aria-label': 'H-R diagram: drag the star to its place, or use the arrow keys', style: 'width:100%;height:auto;background:#10131c;border-radius:8px;touch-action:none;user-select:none;-webkit-user-select:none;display:block' });
  const txt = (x, y, t, a = 'middle', c = '#aeb9d0', z = 14) => el('text', { x, y, 'text-anchor': a, fill: c, 'font-size': z, 'font-family': 'system-ui, sans-serif', style: 'paint-order:stroke;stroke:#10131c;stroke-width:3px' }, t);
  const out = h('p', { 'aria-live': 'polite', style: 'min-height:3em;margin:10px 0 6px' }), team = h('select', { 'aria-label': 'Your team', style: 'font:inherit;padding:6px;margin:0 10px 8px 0' }, ...TEAMS.map((_, k) => h('option', { value: k }, `Team ${k + 1}`)));
  const stars = h('div', {}), ok = h('button', { type: 'button', class: 's2f-btn' }, 'Put it here'), all = h('button', { type: 'button', class: 's2f-btn' }, 'Show the other teams’ stars'), wipe = h('button', { type: 'button', class: 's2f-btn' }, 'Start again');
  const SIDE = { Regulus: [-9, 5, 'end'], 'Groombridge 1618': [-9, 14, 'end'], 'Lalande 21185': [-9, 8, 'end'], 'σ Ori': [-4, -11, 'middle'], Mirzam: [6, -9, 'start'], Capella: [-9, 5, 'end'], Vega: [8, -8, 'start'], Sirius: [-9, 14, 'end'], Castor: [10, 8, 'start'], Tabit: [-9, 12, 'end'], Procyon: [-9, 0, 'end'] };
  const near4 = () => TEAMS[S.team].every((n) => S.put[n]);
  function draw() {
    const g = []; for (const T of [30000, 20000, 10000, 7000, 5000, 4000, 3000]) g.push(el('line', { x1: hx(T), x2: hx(T), y1: BY[0], y2: BY[1], stroke: '#262d40' }), txt(hx(T), 443, T.toLocaleString('en-US')));
    for (const [L, t] of [[1e6, '1,000,000'], [1e4, '10,000'], [100, '100'], [1, '1 (Sun)'], [0.01, '0.01'], [0.0001, '0.0001']]) g.push(el('line', { x1: BX[0], x2: BX[1], y1: hy(L), y2: hy(L), stroke: '#262d40' }), txt(BX[0] - 7, hy(L) + 5, t, 'end'));
    g.push(txt(360, 468, 'surface temperature (K): hot on the left'), el('g', { transform: 'rotate(-90 12 220)' }, txt(12, 224, 'luminosity (Suns)')));
    g.push(el('circle', { cx: hx(5800), cy: hy(1), r: 7, fill: '#ffd84d' }), txt(hx(5800) + 11, hy(1) + 16, 'Sun', 'start', '#ffd84d'));
    const mine = TEAMS[S.team].filter((n) => S.put[n] && n !== cur).map((n) => ({ name: n, at: S.put[n], size: 13, r: 6, dot: '#ff9d5c', c: '#ffc49a' }));
    const show = [...mine, ...(S.all && near4() ? Object.entries(STAR).filter(([n]) => !TEAMS[S.team].includes(n)).map(([name, at]) => ({ name, at, size: 12, r: 5, dot: '#8fb2e8', c: '#8fb2e8' })) : [])].map((s) => ({ ...s, x: hx(s.at[0]), y: hy(s.at[1]), first: SIDE[s.name] }));
    const sun = [hx(5800), hy(1)], place = namePlaces(show, [...show.map((s) => [s.x, s.y, s.r]), [...sun, 7]], [[sun[0] + 11, sun[0] + 36, sun[1] + 5, sun[1] + 19]], [BX[0], BX[1], BY[0], BY[1]]);
    show.forEach((s, k) => { const [dx, dy, a] = place[k].at; if (Math.abs(dy) > 21) g.push(el('line', { x1: s.x, y1: s.y, x2: s.x + dx, y2: s.y + dy - (dy > 0 ? 10 : -2), stroke: s.dot, opacity: 0.6 })); g.push(el('circle', { cx: s.x, cy: s.y, r: s.r, fill: s.dot }), txt(s.x + dx, s.y + dy, s.name, a, s.c, s.size)); });
    if (cur) g.push(el('path', { d: `M${pos[0]} ${pos[1]}V${BY[1]}M${pos[0]} ${pos[1]}H${BX[0]}`, stroke: '#fff', 'stroke-dasharray': '3 5', opacity: 0.6 }), el('circle', { cx: pos[0], cy: pos[1], r: 9, fill: '#ff9d5c', stroke: '#fff', 'stroke-width': 2 }));
    svg.replaceChildren(...g);
    stars.replaceChildren(...TEAMS[S.team].map((n) => h('button', { type: 'button', class: 's2f-btn', 'aria-pressed': String(n === cur), style: n === cur ? 'background:#ff9d5c;color:#10131c' : '', onclick: () => { cur = n; pos = S.put[n] ? [hx(S.put[n][0]), hy(S.put[n][1])] : [360, 220]; draw(); } }, (S.put[n] ? '✓ ' : '') + n)));
    ok.hidden = !cur; all.hidden = !near4() || S.all;
    if (cur) out.replaceChildren(h('b', {}, cur), ': ', h('b', {}, sayT(hT(pos[0]))), ' and ', h('b', {}, sayL(hL(pos[1]))), '. Drag until these are your two numbers.');
    else if (!out.dataset.note) out.textContent = near4() ? 'All four are on the diagram.' : 'Press a star’s name, then drag its dot.';
    delete out.dataset.note;
  }
  const at = (ev) => { const r = svg.getBoundingClientRect(); pos = [Math.max(BX[0], Math.min(BX[1], (ev.clientX - r.left) / r.width * HW)), Math.max(BY[0], Math.min(BY[1], (ev.clientY - r.top) / r.height * HH))]; draw(); };
  svg.addEventListener('pointerdown', (ev) => { if (!cur) return; drag = true; svg.setPointerCapture(ev.pointerId); at(ev); }); svg.addEventListener('pointermove', (ev) => { if (drag) at(ev); });
  for (const n of ['pointerup', 'pointercancel']) svg.addEventListener(n, () => { drag = false; });
  svg.addEventListener('keydown', (ev) => { const m = { ArrowLeft: [-2, 0], ArrowRight: [2, 0], ArrowUp: [0, -2], ArrowDown: [0, 2] }[ev.key]; if (!m || !cur) return; ev.preventDefault(); pos = [Math.max(BX[0], Math.min(BX[1], pos[0] + m[0])), Math.max(BY[0], Math.min(BY[1], pos[1] + m[1]))]; draw(); });
  ok.addEventListener('click', () => {
    const n = cur, T = hT(pos[0]), L = hL(pos[1]), [t, l] = STAR[n], far = Math.max(T / t, t / T) > 1.25 ? 'temperature' : Math.max(L / l, l / L) > 2.5 ? 'luminosity' : ''; S.put[n] = [T, L]; cur = null; keep(); out.dataset.note = 1;
    out.textContent = far ? `${n} is on the diagram, but check its ${far} once more: other teams found something quite different. Press its name to move it.` : `${n} is on the diagram.${near4() ? ' That was the last of your four.' : ''}`; draw(); });
  team.value = S.team; team.addEventListener('change', () => { S.team = +team.value; S.all = false; cur = null; keep(); draw(); });
  all.addEventListener('click', () => { S.all = true; keep(); draw(); }); wipe.addEventListener('click', () => { S = { team: S.team, put: {}, all: false }; cur = null; keep(); draw(); });
  fig.replaceChildren(h('label', {}, 'Your team: ', team), stars, svg, out, h('div', {}, ok, all, wipe)); draw();
}
// Four real clusters. The line's color is B - V as seen, or with the dust's share taken away.
const CW = 560, CH = 470, CX = [56, 548], CY = [14, 418], CC = [-0.4, 1.6];
export const cx = (c) => mix(CX[0], CX[1], (c - CC[0]) / (CC[1] - CC[0])), cc = (x) => mix(CC[0], CC[1], (x - CX[0]) / (CX[1] - CX[0]));
async function clusters(fig) {
  const { CLUSTERS } = await import('./s2-clusters.js'); let k = 0, line = 1.2, clean = false, drag = false;
  const svg = el('svg', { viewBox: `0 0 ${CW} ${CH}`, tabindex: 0, role: 'slider', 'aria-label': 'Color of the line, B minus V', 'aria-valuemin': -0.4, 'aria-valuemax': 1.6, style: 'width:100%;max-width:640px;height:auto;background:#10131c;border-radius:8px;touch-action:none;user-select:none;-webkit-user-select:none;display:block' });
  const txt = (x, y, t, a = 'middle', c = '#aeb9d0', z = 14) => el('text', { x, y, 'text-anchor': a, fill: c, 'font-size': z, 'font-family': 'system-ui, sans-serif' }, t), out = h('p', { 'aria-live': 'polite', style: 'min-height:2em;margin:10px 0 6px' });
  const btn = CLUSTERS.map((c, i) => h('button', { type: 'button', class: 's2f-btn', onclick: () => { k = i; line = 1.2; draw(); } }, c.name)), box = h('input', { type: 'checkbox', onchange: () => { clean = box.checked; draw(); } });
  function draw() {
    const C = CLUSTERS[k], d = clean ? C.dust : 0, V = C.stars.map((s) => s[1]), a = Math.floor(Math.min(...V)) - 0.3, b = Math.ceil(Math.max(...V)), y = (v) => mix(CY[0], CY[1], (v - a) / (b - a)), g = [], shown = line.toFixed(2);
    for (let c = -0.2; c < 1.5; c += 0.2) g.push(el('line', { x1: cx(c), x2: cx(c), y1: CY[0], y2: CY[1], stroke: '#2b3246' }), txt(cx(c), CY[1] + 20, (Math.abs(c) < 0.01 ? 0 : c).toFixed(1)));
    for (let v = Math.ceil(a); v <= b; v++) g.push(el('line', { x1: CX[0], x2: CX[1], y1: y(v), y2: y(v), stroke: '#1f2536' }), txt(CX[0] - 8, y(v) + 5, String(v), 'end'));
    g.push(txt((CX[0] + CX[1]) / 2, CH - 8, 'across: B − V, hot on the left · up: V, bright at the top'));
    for (const [c, v] of C.stars) if (c - d > CC[0]) g.push(el('circle', { cx: cx(c - d).toFixed(1), cy: y(v).toFixed(1), r: 2.6, fill: c - d < 0.2 ? '#a9c6ff' : c - d < 0.6 ? '#fff4d6' : '#ffc48a' }));
    g.push(el('line', { x1: cx(line), x2: cx(line), y1: CY[0], y2: CY[1], stroke: '#7be0a0', 'stroke-width': 2.5 }), el('circle', { cx: cx(line), cy: CY[1] - 12, r: 10, fill: '#7be0a0' }));
    svg.replaceChildren(...g); svg.setAttribute('aria-valuenow', shown); btn.forEach((q, i) => { q.style.background = i === k ? '#1a5fb4' : ''; q.style.color = i === k ? '#fff' : ''; q.setAttribute('aria-pressed', i === k); });
    out.replaceChildren(h('b', {}, C.name), `, real stars. The line is at B − V = `, h('b', {}, shown.replace('-', '−')), clean ? `. The dust’s share, ${C.dust.toFixed(2)}, is taken away.` : `. (As we see it, through the dust.)`);
  }
  const at = (ev) => { const r = svg.getBoundingClientRect(); line = Math.round(Math.max(-0.4, Math.min(1.6, cc((ev.clientX - r.left) / r.width * CW))) * 100) / 100; draw(); };
  svg.addEventListener('pointerdown', (ev) => { drag = true; svg.setPointerCapture(ev.pointerId); at(ev); }); svg.addEventListener('pointermove', (ev) => { if (drag) at(ev); }); for (const n of ['pointerup', 'pointercancel']) svg.addEventListener(n, () => { drag = false; });
  svg.addEventListener('keydown', (ev) => { const m = { ArrowLeft: -0.01, ArrowRight: 0.01 }[ev.key]; if (!m) return; ev.preventDefault(); line = Math.round(100 * Math.max(-0.4, Math.min(1.6, line + m * (ev.shiftKey ? 10 : 1)))) / 100; draw(); });
  fig.replaceChildren(h('div', {}, ...btn), svg, h('label', { style: 'display:block;margin:10px 0 0' }, box, ' Take the dust’s share away'), out); draw();
}
// Real supernovae. The student drags the near one's light curve (green) onto a far one's dots: the shift is the difference in magnitudes.
const NW = 560, NH = 440, NX = [48, 548], ND = [-18, 88], NY = [16, 392], NM = [13, 21];
export const nx = (d) => mix(NX[0], NX[1], (d - ND[0]) / (ND[1] - ND[0])), ny = (m) => mix(NY[0], NY[1], (m - NM[0]) / (NM[1] - NM[0]));
async function supernovae(fig) {
  const { SUPERNOVAE: SN } = await import('./s2-supernovae.js'); let k = 1, dm = 0, dd = 0, from = null;
  const svg = el('svg', { viewBox: `0 0 ${NW} ${NH}`, tabindex: 0, role: 'application', 'aria-label': 'Light curves. Arrow keys move the green curve.', style: 'width:100%;max-width:640px;height:auto;background:#10131c;border-radius:8px;touch-action:none;user-select:none;-webkit-user-select:none;display:block;cursor:grab' });
  const txt = (x, y, t, a = 'middle', c = '#aeb9d0') => el('text', { x, y, 'text-anchor': a, fill: c, 'font-size': 14, 'font-family': 'system-ui, sans-serif' }, t), out = h('p', { 'aria-live': 'polite', style: 'min-height:2em;margin:10px 0 6px' });
  const btn = SN.slice(1).map((c, i) => h('button', { type: 'button', class: 's2f-btn', onclick: () => { k = i + 1; dm = 0; dd = 0; draw(); } }, c.name));
  function draw() {
    const g = []; for (let d = 0; d <= 80; d += 20) g.push(el('line', { x1: nx(d), x2: nx(d), y1: NY[0], y2: NY[1], stroke: '#1f2536' }), txt(nx(d), NY[1] + 19, String(d)));
    for (let m = 13; m <= 21; m++) g.push(el('line', { x1: NX[0], x2: NX[1], y1: ny(m), y2: ny(m), stroke: '#2b3246' }), txt(NX[0] - 7, ny(m) + 5, String(m), 'end'));
    g.push(txt((NX[0] + NX[1]) / 2, NH - 8, 'across: days · up: V, bright at the top'));
    for (const [d, m] of SN[k].days) g.push(el('circle', { cx: nx(d).toFixed(1), cy: ny(m).toFixed(1), r: 4, fill: '#ffd27a' }));
    const P = SN[0].days.map(([d, m]) => [nx(d + dd), ny(m + dm)]); g.push(el('polyline', { points: P.map((q) => q.map((v) => v.toFixed(1)).join()).join(' '), fill: 'none', stroke: '#7be0a0', 'stroke-width': 2 }), ...P.map((q) => el('circle', { cx: q[0].toFixed(1), cy: q[1].toFixed(1), r: 3.5, fill: '#10131c', stroke: '#7be0a0', 'stroke-width': 2 })));
    svg.replaceChildren(...g); btn.forEach((q, i) => { q.style.background = i === k - 1 ? '#1a5fb4' : ''; q.style.color = i === k - 1 ? '#fff' : ''; q.setAttribute('aria-pressed', i === k - 1); });
    out.replaceChildren('Yellow: ', h('b', {}, SN[k].name), '. Green: SN 2003du, moved ', h('b', {}, `${Math.abs(dm).toFixed(2)} magnitudes ${dm < 0 ? 'up' : 'down'}`), `, and ${Math.abs(dd).toFixed(0)} ${Math.abs(dd).toFixed(0) === '1' ? 'day' : 'days'} to the ${dd < 0 ? 'left' : 'right'}.`);
  }
  const move = (a, b) => { dd = Math.max(-15, Math.min(25, a)); dm = Math.max(-1, Math.min(6, b)); draw(); };
  svg.addEventListener('pointerdown', (ev) => { from = [ev.clientX, ev.clientY, dd, dm]; svg.setPointerCapture(ev.pointerId); });
  svg.addEventListener('pointermove', (ev) => { if (!from) return; const s = NW / svg.getBoundingClientRect().width; move(from[2] + (ev.clientX - from[0]) * s * (ND[1] - ND[0]) / (NX[1] - NX[0]), from[3] + (ev.clientY - from[1]) * s * (NM[1] - NM[0]) / (NY[1] - NY[0])); }); for (const n of ['pointerup', 'pointercancel']) svg.addEventListener(n, () => { from = null; });
  svg.addEventListener('keydown', (ev) => { const m = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -0.02], ArrowDown: [0, 0.02] }[ev.key]; if (!m) return; ev.preventDefault(); const q = ev.shiftKey && m[1] ? 10 : 1; move(dd + m[0], dm + q * m[1]); });
  fig.replaceChildren(h('div', {}, ...btn), svg, out); draw();
}
if (typeof document !== 'undefined') {
  document.head.append(h('style', {}, '.s2f-btn{font:inherit;font-weight:600;padding:8px 16px;margin:0 8px 6px 0;border-radius:8px;border:1px solid currentColor;background:none;color:inherit;cursor:pointer}.s2f-btn[hidden]{display:none}'));
  for (const f of document.querySelectorAll('[data-s2fig]')) ({ drift, magslide, hrplot, clusters, supernovae })[f.dataset.s2fig]?.(f);
}
