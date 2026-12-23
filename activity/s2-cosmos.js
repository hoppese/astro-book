// activity/s2-cosmos.js: the figures of the last classes of Astronomy 2 (draft). A page holds <div data-s2cos="name">; this file fills
// it in. Nothing is graded or sent; the Hubble plot keeps what is typed in this browser only.
//   lightclock: a pulse of light between two mirrors, as we see it when the clock flies past. The path is counted in squares.
//   squeeze:    the Sun made smaller and smaller, and the speed that would be needed to get away from its surface.
//   radio:      five made-up radio signals from the Milky Way's hydrogen. The student drags a line to the edge of each one.
//   redshift:   one hydrogen line of the galaxies in which the class-22 supernovae went off, at their real redshifts.
//   hubble:     speed against distance, from the student's own numbers, and a line through the corner to turn.
import { SUPERNOVAE } from './s2-supernovae.js';
const NS = 'http://www.w3.org/2000/svg';
const el = (t, a = {}, ...k) => { const e = document.createElementNS(NS, t); for (const [x, v] of Object.entries(a)) e.setAttribute(x, v); e.append(...k); return e; };
const h = (t, a = {}, ...k) => { const e = document.createElement(t); for (const [x, v] of Object.entries(a)) x.startsWith('on') ? e.addEventListener(x.slice(2), v) : e.setAttribute(x, v); e.append(...k); return e; };
const txt = (x, y, t, a = {}) => el('text', { x, y, fill: '#c9dafb', 'font-size': 14, 'font-family': 'system-ui, sans-serif', ...a }, t);
const board = (w, ht, label) => el('svg', { viewBox: `0 0 ${w} ${ht}`, role: 'img', 'aria-label': label, tabindex: 0, style: 'width:100%;height:auto;background:#10131c;border-radius:8px;display:block;touch-action:none;user-select:none;-webkit-user-select:none;cursor:ew-resize' });
const btn = (t, f) => h('button', { type: 'button', class: 's2c-btn', onclick: f }, t);
/** Dragging and arrow keys on a board: set(x) with x in the board's own units, step(+1 or -1, large). */
function drag(svg, set, step) {
  let on = false; const at = (ev) => { const r = svg.getBoundingClientRect(), v = svg.viewBox.baseVal; set((ev.clientX - r.left) / r.width * v.width, (ev.clientY - r.top) / r.height * v.height); };
  svg.addEventListener('pointerdown', (ev) => { on = true; svg.setPointerCapture(ev.pointerId); at(ev); }); svg.addEventListener('pointermove', (ev) => { if (on) at(ev); });
  for (const n of ['pointerup', 'pointercancel']) svg.addEventListener(n, () => { on = false; });
  svg.addEventListener('keydown', (ev) => { const d = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1 }[ev.key]; if (!d) return; ev.preventDefault(); step(d, ev.shiftKey); });
}

// ------------------------------------------------------------------ the light clock
/** Mirrors 3 squares apart; the clock flies at v (1 = light). While the light goes up it covers [sideways, path] squares, for us. */
export const clock = (v) => { const g = 1 / Math.sqrt(1 - v * v); return { side: 3 * v * g, path: 3 * g, slow: g }; };
function lightclock(fig) {
  const S = 40, W = 640, H = 200, X = 40, Y = 160, svg = el('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'A pulse of light going up between two mirrors that move to the right, on a grid of squares', style: 'width:100%;height:auto;background:#10131c;border-radius:8px;display:block' });
  const r = h('input', { type: 'range', min: 0, max: 0.97, step: 0.01, value: 0, 'aria-label': 'Speed of the clock, as a part of the speed of light', style: 'width:100%;display:block;margin:12px 0 4px' }), out = h('p', { 'aria-live': 'polite', style: 'margin:4px 0;min-height:3.2em' });
  const draw = () => { const v = +r.value, c = clock(v), g = [], x2 = X + c.side * S, y2 = Y - 3 * S;
    for (let x = 0; x <= 15; x++) g.push(el('line', { x1: X + x * S, x2: X + x * S, y1: 20, y2: Y + 20, stroke: '#2b3246' })); for (let y = 0; y <= 3; y++) g.push(el('line', { x1: X, x2: X + 15 * S, y1: Y - y * S, y2: Y - y * S, stroke: '#2b3246' }));
    const mirror = (x, y, o) => el('rect', { x: x - 26, y: y - 4, width: 52, height: 8, rx: 3, fill: '#8fb2e8', opacity: o });
    g.push(mirror(X, Y + 5, 0.55), mirror(X, y2 - 5, 0.55), mirror(x2, Y + 5, 1), mirror(x2, y2 - 5, 1), el('line', { x1: X, y1: Y, x2, y2, stroke: '#ffcf5a', 'stroke-width': 4 }), el('circle', { cx: x2, cy: y2, r: 7, fill: '#ffe7ad' }));
    if (c.side > 1) g.push(el('path', { d: `M${X} ${Y + 26}H${x2}m-8 -5l8 5l-8 5`, stroke: '#8fb2e8', 'stroke-width': 2, fill: 'none' }), txt(X + c.side * S / 2, Y + 24, 'the clock moves', { 'text-anchor': 'middle', style: 'paint-order:stroke;stroke:#10131c;stroke-width:5px' }));
    svg.replaceChildren(...g);
    out.replaceChildren('The clock flies at ', h('b', {}, `${v.toFixed(2)}`), ' of the speed of light. On the way up its light covers ', h('b', {}, `${c.path.toFixed(2)} squares`), ' for us, and always 3 squares for the pilot.', v ? ` ${c.path.toFixed(2)} divided by 3: for us one tick takes ${c.slow.toFixed(2)} times as long.` : ''); };
  r.addEventListener('input', draw); fig.replaceChildren(svg, r, out); draw();
}

// ------------------------------------------------------------------ squeezing the Sun
/** The escape speed (km/s) from the surface of a ball of one Sun, its radius r in km. At 2.95 km it is the speed of light. */
export const escape = (r) => 299792 * Math.sqrt(2.953 / r);
export const SIZES = [[696000, 'the Sun as it is'], [70000, 'as wide as Jupiter'], [6400, 'as wide as the Earth: a white dwarf'], [500, ''], [100, ''], [30, ''], [10, 'as wide as a city: a neutron star'], [6, ''], [4, ''], [3, 'light can just no longer get away: a black hole']];
function squeeze(fig) {
  const svg = el('svg', { viewBox: '0 0 640 190', role: 'img', 'aria-label': 'A ball of one Sun, and a bar for the speed needed to get away from its surface', style: 'width:100%;height:auto;background:#10131c;border-radius:8px;display:block' });
  const r = h('input', { type: 'range', min: 0, max: SIZES.length - 1, step: 1, value: 0, 'aria-label': 'Squeeze the Sun', style: 'width:100%;display:block;margin:12px 0 4px' }), out = h('p', { 'aria-live': 'polite', style: 'margin:4px 0;min-height:3.2em' });
  const draw = () => { const [R, what] = SIZES[+r.value], v = Math.min(300000, escape(R)), k = +r.value, hole = k === SIZES.length - 1, nice = Math.round(v / 10 ** (Math.floor(Math.log10(v)) - 1)) * 10 ** (Math.floor(Math.log10(v)) - 1);
    svg.replaceChildren(el('circle', { cx: 95, cy: 90, r: Math.max(3, 74 - 8 * k), fill: hole ? '#000' : '#ffcf5a', stroke: hole ? '#8fb2e8' : '#ffe7ad', 'stroke-width': 2 }), txt(95, 182, 'not to scale', { 'text-anchor': 'middle', 'font-size': 12 }), txt(200, 60, 'speed needed to get away'), el('rect', { x: 200, y: 74, width: 400, height: 26, fill: '#1c2233' }), el('rect', { x: 200, y: 74, width: 400 * v / 300000, height: 26, fill: hole ? '#ff9d5c' : '#7be0a0' }), txt(600, 120, 'speed of light', { 'text-anchor': 'end' }));
    out.replaceChildren('Radius ', h('b', {}, `${R.toLocaleString('en-US')} km`), what ? ` (${what})` : '', '. To get away from the surface: ', h('b', {}, hole ? '300,000 km/s, the speed of light' : `${nice.toLocaleString('en-US')} km/s`), '. The mass is always one Sun.'); };
  r.addEventListener('input', draw); fig.replaceChildren(svg, r, out); draw();
}

// ------------------------------------------------------------------ how fast the Milky Way turns
/** Distances from the center in light-years, speeds in km/s: rounded from published measurements (radio surveys inside the Sun's
 *  orbit; Eilers and others 2019 from about 16,000 light-years outward). The signals drawn from them are made up. */
export const SPOTS = [[10000, 215], [14000, 225], [18000, 232], [22000, 232], [26000, 229]], FAR = [[40000, 222], [60000, 212]];
const noise = (k) => { let s = 7919 * (k + 1); return () => { s = (s * 16807) % 2147483647; return s / 2147483647 - 0.5; }; };
/** The signal of spot k at speed v: bumps of gas at many speeds, and an edge at the spot's own speed (half height exactly there). */
export const signal = (k, v) => { const V = SPOTS[k][1], b = [[0.18, 14, 0.5], [0.42, 22, 0.35], [0.7, 16, 0.45], [0.97, 22, 0.62]]; let y = 0.32; b.forEach(([f, w, a], i) => { const c = V * (f + (i < 3 ? 0.03 * Math.sin(3 * k + i) : 0)); y += (a + (i < 3 ? 0.12 * Math.sin(5 * k + 2 * i) : 0)) * Math.exp(-(((v - c) / w) ** 2)); }); return y / (1 + Math.exp((v - V) / 3.2)) / (1 + Math.exp((-12 - v) / 4)); };
export const AU = 63240, SUNS = (d, v) => (v / 30) ** 2 * d * AU;     // the mass inside an orbit, compared with the Earth's (30 km/s, 1 au)
/** What the stars and gas that we see can hold: about 65 billion Suns in all, most of it inside. */
export const seen = (d) => { const x = d / 8500, M = 12e9 * (1 - Math.exp(-d / 2500)) + 53e9 * (1 - Math.exp(-x) * (1 + x)); return 30 * Math.sqrt(M / (d * AU)); };
const BX = [60, 620], bx = (v) => BX[0] + (v + 40) / 340 * (BX[1] - BX[0]), DX = (d) => 60 + d / 65000 * 560, DY = (v) => 236 - v / 280 * 210;
function radio(fig) {
  let k = 0, line = 60, shown = false; const kept = {}, svg = board(640, 250, 'Radio signal against speed'), plot = board(640, 280, 'Speed against distance from the center'), out = h('p', { 'aria-live': 'polite', style: 'margin:10px 0 6px;min-height:1.6em' }); plot.style.cursor = 'default'; plot.removeAttribute('tabindex');
  const tabs = SPOTS.map(([d], i) => btn(`${d.toLocaleString('en-US')} ly`, () => { k = i; line = kept[i] ?? 60; draw(); }));
  const keep = btn('Keep this speed', () => { kept[k] = line; const next = SPOTS.findIndex((_, i) => !(i in kept)); if (next >= 0) { k = next; line = 60; } draw(); });
  const vis = btn('Draw what the visible stars and gas would give', () => { shown = !shown; draw(); });
  const wave = SPOTS.map((_, i) => { const n = noise(i); let p = ''; for (let v = -40; v <= 300; v += 1.5) p += `${p ? 'L' : 'M'}${bx(v).toFixed(1)} ${(205 - 135 * Math.max(-0.05, signal(i, v) + 0.06 * n())).toFixed(1)}`; return p; });
  const axis = (g, x, y0, y1, t) => { g.push(el('line', { x1: x, x2: x, y1: y0, y2: y1, stroke: '#2b3246' }), txt(x, y1 + 17, t, { 'text-anchor': 'middle', 'font-size': 13 })); };
  function draw() {
    const g = []; for (let v = 0; v <= 300; v += 50) axis(g, bx(v), 20, 205, v); g.push(el('path', { d: wave[k], stroke: '#7be0a0', 'stroke-width': 2, fill: 'none' }), txt(340, 243, 'speed (km/s)', { 'text-anchor': 'middle' }), txt(16, 118, 'signal', { transform: 'rotate(-90 16 118)', 'text-anchor': 'middle' }),
      el('line', { x1: bx(line), x2: bx(line), y1: 20, y2: 205, stroke: '#ffcf5a', 'stroke-width': 3 }), txt(bx(line) + (line > 230 ? -8 : 8), 34, `${line} km/s`, { fill: '#ffcf5a', 'font-weight': 700, 'text-anchor': line > 230 ? 'end' : 'start' })); svg.replaceChildren(...g);
    const all = SPOTS.every((_, i) => i in kept), p = []; for (let d = 0; d <= 60000; d += 10000) axis(p, DX(d), 20, 236, d.toLocaleString('en-US')); for (let v = 0; v <= 250; v += 50) p.push(el('line', { x1: 60, x2: 620, y1: DY(v), y2: DY(v), stroke: '#2b3246' }), txt(52, DY(v) + 4, v, { 'text-anchor': 'end', 'font-size': 13 }));
    p.push(txt(340, 274, 'distance from the center (light-years)', { 'text-anchor': 'middle' }), txt(16, 130, 'speed (km/s)', { transform: 'rotate(-90 16 130)', 'text-anchor': 'middle' }));
    for (const [i, v] of Object.entries(kept)) p.push(el('circle', { cx: DX(SPOTS[i][0]), cy: DY(v), r: 6, fill: '#7be0a0' }));
    if (all) for (const [d, v] of FAR) p.push(el('circle', { cx: DX(d), cy: DY(v), r: 6, fill: '#8fb2e8' }), txt(DX(d), DY(v) - 12, v, { 'text-anchor': 'middle', fill: '#8fb2e8' }));
    if (all && shown) { let s = ''; for (let d = 9000; d <= 62000; d += 1000) s += `${s ? 'L' : 'M'}${DX(d).toFixed(1)} ${DY(seen(d)).toFixed(1)}`; p.push(el('path', { d: s, stroke: '#ff9d5c', 'stroke-width': 3, 'stroke-dasharray': '8 6', fill: 'none' }), txt(DX(47000), DY(seen(47000)) + 26, 'visible stars and gas alone', { fill: '#ff9d5c', 'text-anchor': 'middle' })); }
    plot.replaceChildren(...p); tabs.forEach((b, i) => { b.setAttribute('aria-pressed', i === k); b.textContent = `${SPOTS[i][0].toLocaleString('en-US')} ly${i in kept ? ` ✓ ${kept[i]}` : ''}`; }); vis.hidden = !all;
    out.textContent = all ? 'All five are kept. The two blue dots farther out were measured with stars.' : `Gas ${SPOTS[k][0].toLocaleString('en-US')} light-years from the center. Drag the yellow line halfway down the last slope.`;
  }
  drag(svg, (x) => { line = Math.round(Math.max(-40, Math.min(300, (x - BX[0]) / (BX[1] - BX[0]) * 340 - 40))); draw(); }, (d, big) => { line = Math.max(-40, Math.min(300, line + d * (big ? 10 : 1))); draw(); });
  fig.replaceChildren(h('div', {}, ...tabs), svg, out, h('div', {}, keep), plot, h('div', { style: 'margin-top:10px' }, vis)); draw();
}

// ------------------------------------------------------------------ redshifts of the supernovae's galaxies
export const REST = 656.3, GAL = SUPERNOVAE.filter((s) => s.type === 'Ia').map((s) => ({ name: s.name, z: s.z, at: REST * (1 + s.z) }));
const RX = [40, 620], N0 = 650, N1 = 692, rx = (l) => RX[0] + (l - N0) / (N1 - N0) * (RX[1] - RX[0]);
function redshift(fig) {
  let k = 0, line = 651; const svg = board(640, 230, 'The spectrum of a galaxy between 650 and 692 nanometers'), out = h('p', { 'aria-live': 'polite', style: 'margin:10px 0 6px' });
  const tabs = GAL.map((s, i) => btn(s.name, () => { k = i; line = 651; draw(); }));
  function draw() { const g = [], n = noise(k + 11), G = GAL[k]; let p = ''; const G1 = (l, c, w) => Math.exp(-(((l - c) / w) ** 2));
    for (let l = N0; l <= N1; l += 0.15) p += `${p ? 'L' : 'M'}${rx(l).toFixed(1)} ${(165 - 14 * n() - 110 * G1(l, G.at, 0.55) - 30 * G1(l, G.at * 658.3 / 656.3, 0.55)).toFixed(1)}`;
    for (let l = 650; l <= 690; l += 5) g.push(el('line', { x1: rx(l), x2: rx(l), y1: 20, y2: 185, stroke: '#2b3246' }), txt(rx(l), 203, l, { 'text-anchor': 'middle', 'font-size': 13 }));
    g.push(el('line', { x1: rx(REST), x2: rx(REST), y1: 20, y2: 185, stroke: '#ff9d5c', 'stroke-width': 2, 'stroke-dasharray': '5 5' }), txt(rx(REST) + 5, 32, 'at rest: 656.3', { fill: '#ff9d5c' }), el('path', { d: p, stroke: '#e8edf8', 'stroke-width': 1.8, fill: 'none' }), txt(330, 223, 'wavelength (nm)', { 'text-anchor': 'middle' }),
      el('line', { x1: rx(line), x2: rx(line), y1: 40, y2: 185, stroke: '#ffcf5a', 'stroke-width': 2.5 }), txt(rx(line) + (line > 680 ? -6 : 6), 54, `${line.toFixed(1)}`, { fill: '#ffcf5a', 'font-weight': 700, 'text-anchor': line > 680 ? 'end' : 'start' }));
    svg.replaceChildren(...g); tabs.forEach((b, i) => b.setAttribute('aria-pressed', i === k)); out.replaceChildren('The galaxy of ', h('b', {}, G.name), '. Your line: ', h('b', {}, `${line.toFixed(1)} nm`), `, shifted by ${(line - REST).toFixed(1).replace('-', '−')} nm.`); }
  const clamp = (l) => Math.round(Math.max(N0, Math.min(N1, l)) * 10) / 10;
  drag(svg, (x) => { line = clamp(N0 + (x - RX[0]) / (RX[1] - RX[0]) * (N1 - N0)); draw(); }, (d, big) => { line = clamp(line + d * (big ? 1 : 0.1)); draw(); });
  fig.replaceChildren(h('div', {}, ...tabs), svg, out); draw();
}

// ------------------------------------------------------------------ the Hubble plot
const HX = (d) => 70 + d / 250 * 550, HY = (v) => 300 - v / 16000 * 280;
/** The line through the corner that passes (x, y) of the board: km/s for each million parsecs, 20 to 120. */
export const slopeAt = (x, y) => { const d = (x - 70) / 550 * 250, v = (300 - y) / 280 * 16000; return d < 5 ? null : Math.round(Math.max(20, Math.min(120, v / d))); };
export const number = (s) => { const x = parseFloat(String(s).replace(/,/g, '')); return x > 0 ? x : null; };
function hubble(fig) {
  let H = 30, V; try { V = JSON.parse(localStorage.getItem('s2-hubble') || 'null'); } catch (e) { V = null; } if (!Array.isArray(V) || V.length !== GAL.length) V = GAL.map(() => ['', '']);
  const svg = board(640, 345, 'Speed against distance, with a line through the corner'), out = h('p', { 'aria-live': 'polite', style: 'margin:10px 0 6px' });
  const cell = (i, j, label) => { const b = h('input', { type: 'text', inputmode: 'decimal', autocomplete: 'off', value: V[i][j], 'aria-label': `${GAL[i].name}: ${label}`, style: 'width:7.5em;font:inherit;padding:5px 8px;border:1px solid #8a8574;border-radius:6px' }); b.addEventListener('input', () => { V[i][j] = b.value; try { localStorage.setItem('s2-hubble', JSON.stringify(V)); } catch (e) { /* private window */ } draw(); }); return h('td', {}, b); };
  const tab = h('table', { class: 'fill' }, h('tr', {}, h('th', {}, 'Galaxy of'), h('th', {}, 'Distance (million pc)'), h('th', {}, 'Speed (km/s)')), ...GAL.map((s, i) => h('tr', {}, h('td', {}, s.name), cell(i, 0, 'distance in million parsecs'), cell(i, 1, 'speed in km/s'))));
  function draw() { const g = []; for (let d = 0; d <= 250; d += 50) g.push(el('line', { x1: HX(d), x2: HX(d), y1: 20, y2: 300, stroke: '#2b3246' }), txt(HX(d), 317, d, { 'text-anchor': 'middle', 'font-size': 13 })); for (let v = 0; v <= 16000; v += 4000) g.push(el('line', { x1: 70, x2: 620, y1: HY(v), y2: HY(v), stroke: '#2b3246' }), txt(63, HY(v) + 4, v.toLocaleString('en-US'), { 'text-anchor': 'end', 'font-size': 13 }));
    const d1 = Math.min(250, 16000 / H); g.push(txt(345, 339, 'distance (million parsecs)', { 'text-anchor': 'middle' }), txt(14, 160, 'speed (km/s)', { transform: 'rotate(-90 14 160)', 'text-anchor': 'middle' }), el('line', { x1: HX(0), y1: HY(0), x2: HX(d1), y2: HY(d1 * H), stroke: '#ffcf5a', 'stroke-width': 3 }));
    let n = 0; V.forEach(([a, b], i) => { const d = number(a), v = number(b); if (!d || !v || d > 250 || v > 16000) return; n++; const left = HX(d) > 520; g.push(el('circle', { cx: HX(d), cy: HY(v), r: 6.5, fill: '#7be0a0' }), txt(HX(d) + (left ? -11 : 11), HY(v) + (left ? -8 : 16), GAL[i].name, { 'font-size': 12.5, 'text-anchor': left ? 'end' : 'start' })); });
    svg.replaceChildren(...g); out.replaceChildren(`${n} of 5 galaxies on the graph. Your line: `, h('b', {}, `${H} km/s for each million parsecs`), '.'); }
  drag(svg, (x, y) => { const s = slopeAt(x, y); if (s) { H = s; draw(); } }, (d, big) => { H = Math.max(20, Math.min(120, H + d * (big ? 10 : 1))); draw(); });
  fig.replaceChildren(tab, svg, out); draw();
}

if (typeof document !== 'undefined') {
  document.head.append(h('style', {}, '.s2c-btn{font:inherit;font-weight:600;padding:7px 13px;margin:0 8px 8px 0;border-radius:8px;border:1px solid currentColor;background:none;color:inherit;cursor:pointer}.s2c-btn[aria-pressed=true]{background:#1d3a63;color:#fff}.s2c-btn[hidden]{display:none}'));
  for (const f of document.querySelectorAll('[data-s2cos]')) ({ lightclock, squeeze, radio, redshift, hubble })[f.dataset.s2cos]?.(f);
}
