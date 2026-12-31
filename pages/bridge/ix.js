// pages/bridge/ix.js (copied to bridge/ix.js): the Bridges' own interactive figures, loaded only on a Bridge that uses one.
// Built on the book's kit (book/ix/kit.js: how a figure is written). A Bridge may also use any chapter's figure by its name.
import { define, kk, handle, grab, f, clamp } from '../book/ix/kit.js';

// ------------------------------------------------------------------ bridge-moonlight (Bridge 1)
// One idea: light takes time. A flash goes from the Earth to the Moon; sizes, distance and speed are all to scale, and Run
// plays it in real time.
const KM = 384000, C = 300000, X0 = 40, PX = 640 / KM, T = KM / C;
define('bridge-moonlight', {
  title: 'A flash of light on its way from the Earth to the Moon, to scale and in real time', w: 720, h: 118,
  state: { t: 0 }, play: { key: 't', rate: 1, max: T },
  sliders: [{ key: 't', label: 'Time since the flash', min: 0, max: T, step: 0.01, fmt: (v) => `${f(v, 2)} s`, steppers: false }],
  render(s) {
    const k = kk(s), x = X0 + C * s.t * PX, xm = X0 + KM * PX, sky = 'fill="#e8edf6" font-family="var(--sans)" font-size="21"';
    return `<rect x="0" y="0" width="720" height="118" rx="8" fill="#0d1628"/>` +
      `<line x1="${X0}" y1="52" x2="${f(x)}" y2="52" stroke="#ffd36b" stroke-opacity="0.55" stroke-width="2"/>` +
      k.earth(X0, 52, 12700 / 2 * PX, { lon: -60, lat: 10 }) + k.moon(xm, 52, 3474 / 2 * PX, {}) +
      `<circle cx="${f(x)}" cy="52" r="7" fill="#ffd36b" fill-opacity="0.35"/><circle cx="${f(x)}" cy="52" r="3" fill="#fff3cf"/>` +
      `<text x="${X0 - 24}" y="98" ${sky}>Earth</text><text x="${xm + 24}" y="98" text-anchor="end" ${sky}>Moon</text>`;
  },
  readout(s) {
    if (s.t <= 0) return '<p>The flash is about to leave the Earth.</p>';
    if (s.t >= T - 0.005) return `<p>It is at the Moon: 384,000 km in about <b>${f(T, 1)} seconds</b>.</p>`;
    return `<p>After ${f(s.t, 2)} s the light has gone <b>${(Math.round(C * s.t / 1000) * 1000).toLocaleString('en-US')} km</b>.</p>`;
  },
});

// ------------------------------------------------------------------ bridge-same-time (Bridge 3)
// One idea: at the same clock time each evening the stars stand 1° farther west, so each star crosses the meridian 4 minutes
// earlier. Orion from latitude 40° N, looking south, degrees to scale. On February 8, 2027 Orion's Belt (its middle star) crosses
// Richmond's meridian at 9:00 p.m. EST, to within a minute or two. The slider stops at 10 days: a graded question goes on.
const ORION = [[89.2, 7.4, 3.6, '#ffb27a'], [79.0, -8.2, 3.8, '#cfe0ff'], [81.7, 6.4, 2.8, '#dfe8ff'], [83.4, -0.3, 2.5, '#dfe8ff'], [84.4, -1.2, 2.8, '#dfe8ff'],
  [85.5, -1.9, 2.6, '#dfe8ff'], [87.2, -9.7, 2.5, '#dfe8ff']];
const LINES = [[0, 2], [2, 3], [3, 4], [4, 5], [5, 0], [3, 1], [5, 6], [1, 6]], SC = 9.2, MX = 210, DAYS = 10;
define('bridge-same-time', {
  title: 'Orion at 9 p.m., evening after evening, looking south', w: 440, h: 330,
  state: { d: 0 }, sliders: [{ key: 'd', label: 'Evenings later', min: 0, max: DAYS, step: 1, fmt: (v) => String(v) }],
  drag(h, p, s) { s.d = clamp(Math.round((p.x - MX) / SC), 0, DAYS); }, key(h, d, s) { s.d = clamp(s.d + Math.sign(d), 0, DAYS); },
  render(s) {
    const yOf = (dec) => 168 - (dec + 1.2) * SC, xOf = (ra) => MX + (84.4 - ra) * SC + s.d * SC;
    const P = ORION.map(([ra, dec, r, c]) => [xOf(ra), yOf(dec), r, c]), t = (x, y, w, o = '') => `<text x="${f(x)}" y="${f(y)}" fill="#e8edf6" font-family="var(--sans)" font-size="16" ${o}>${w}</text>`;
    let o = `<rect x="0" y="0" width="440" height="330" rx="8" fill="#0d1628"/><rect x="0" y="286" width="440" height="44" fill="#3b4a38"/>`;
    o += `<line x1="${MX}" y1="30" x2="${MX}" y2="286" stroke="#7fd08a" stroke-width="1.6"/>` + t(MX, 22, 'the meridian', 'text-anchor="middle" style="fill:#9be0a5"');
    if (s.d) o += `<line x1="${MX}" y1="168" x2="${f(P[4][0])}" y2="168" stroke="#ffd36b" stroke-width="2"/>`;
    let g = LINES.map(([a, b]) => `<line x1="${f(P[a][0])}" y1="${f(P[a][1])}" x2="${f(P[b][0])}" y2="${f(P[b][1])}" stroke="#8fa3c8" stroke-opacity="0.5" stroke-width="1.2"/>`).join('');
    g += P.map(([x, y, r, c]) => `<circle cx="${f(x)}" cy="${f(y)}" r="${r}" fill="${c}"/>`).join('') + `<circle cx="${f(P[4][0])}" cy="${f(P[4][1])}" r="9" fill="none" stroke="#ffd36b" stroke-width="1.8"/>`;
    o += handle('orion', 'Orion: arrow keys move on one evening', g + grab(P[4][0], P[4][1], 60));
    o += t(14, 313, 'east') + t(MX, 313, 'south', 'text-anchor="middle" font-weight="700"') + t(426, 313, 'west', 'text-anchor="end"');
    return o + t(14, 24, '9:00 p.m.') + t(14, 46, s.d ? `February ${8 + s.d}` : 'February 8');
  },
  readout(s) {
    if (!s.d) return '<p>February 8, 9:00 p.m.: the middle star of Orion’s Belt is on the meridian, due south.</p>';
    return `<p>${s.d === 1 ? 'One evening' : s.d + ' evenings'} later, at 9:00 p.m., the ringed star is already <b>${s.d}°</b> past the meridian. It crossed <b>${4 * s.d} minutes</b> earlier, at 8:${String(60 - 4 * s.d).padStart(2, '0')}.</p>`;
  },
});

// ------------------------------------------------------------------ bridge-half-moon (Bridge 9)
// One idea: by eye you cannot catch the moment of half Moon, and a few hours early or late move the Sun a long way. A MADE-UP moon
// whose sun is 12 times farther (exactly half lit at 10 p.m., at 85.2°); it moves 0.5° an hour away from its sun, as ours does. The
// real angle and the real ratio are the lab's answers, and are not here.
const HK = 12, HT0 = 10, HR = Math.PI / 180, HALF = Math.acos(1 / HK) / HR;
const hAng = (t) => HALF + 0.5 * (t - HT0), hRat = (t) => 1 / Math.cos(hAng(t) * HR);
function hLit(t) {                                            // the lit fraction: from the angle at the moon in the true triangle
  const a = hAng(t) * HR, S = [HK * Math.cos(a), HK * Math.sin(a)], u = [S[0] - 1, S[1]];      // the Earth at 0, the moon at (1, 0)
  return (1 - u[0] / Math.hypot(...u)) / 2;
}
const clockOf = (t) => { const h = Math.floor(t + 1e-6), m = Math.round((t - h) * 60), H = (h + 23) % 12 + 1; return `${H}:${String(m).padStart(2, '0')} ${h >= 12 ? 'a.m.' : 'p.m.'}`; };
define('bridge-half-moon', {
  title: 'When is this moon exactly half lit?', w: 440, h: 300,
  state: { t: 4, show: false },
  sliders: [{ key: 't', label: 'Time', min: 4, max: 15, step: 0.25, fmt: clockOf }],
  buttons: [['Show the exact moment', (s) => { s.show = !s.show; }, 'show']],
  render(s) {
    const k = kk(s), W = (x, y, w, o = '') => `<text x="${f(x)}" y="${f(y)}" fill="#e8edf6" font-family="var(--sans)" font-size="16" ${o}>${w}</text>`;
    const X0 = 34, SC = 14.4, xs = X0 + hRat(s.t) * SC, y = 236;
    let o = `<rect x="0" y="0" width="440" height="300" rx="8" fill="#0d1628"/>` + k.moon(220, 104, 78, { sun: 0, lit: hLit(s.t) });
    if (s.show) o += `<line x1="220" y1="14" x2="220" y2="194" stroke="#ffd36b" stroke-width="1.6" stroke-dasharray="6 5"/>`;
    o += `<line x1="${X0}" y1="${y}" x2="424" y2="${y}" stroke="#8fa3c8" stroke-opacity="0.6" stroke-width="1.4"/>` + k.earth(X0, y, 7, { lat: 90 }) + k.moon(X0 + SC, y, 4, {});
    if (s.show) o += `<circle cx="${f(X0 + HK * SC)}" cy="${y}" r="14" fill="none" stroke="#ffd36b" stroke-width="1.8" stroke-dasharray="4 3"/>` + W(X0 + HK * SC, y + 38, 'where it really is', 'text-anchor="middle" style="fill:#ffd36b"');
    o += k.sun(xs, y, 9) + W(14, y + 38, 'Earth, moon') + W(xs, y - 24, `its sun would be ${f(hRat(s.t), hRat(s.t) < 10 ? 1 : 0)} times farther`, `text-anchor="${xs > 330 ? 'end' : xs < 130 ? 'start' : 'middle'}"`);
    return o;
  },
  readout(s) {
    const a = hAng(s.t), r = hRat(s.t), d = s.t - HT0, n = Math.abs(d), h = `${n % 1 ? f(n, 2) : n} hour${n === 1 ? '' : 's'}`;
    let o = `<p>At ${clockOf(s.t)} the angle between this moon and its sun is <b>${a.toFixed(1)}°</b>. If this were the exact half, the sun would be <b>${f(r, r < 10 ? 1 : 0)} times</b> farther than the moon.</p>`;
    if (s.show) o += d === 0 ? '<p><b>That is the exact moment:</b> the edge is straight, and 12 times is right.</p>' : `<p>The exact moment is 10:00 p.m., so you are <b>${h} ${d < 0 ? 'early' : 'late'}</b>. The right answer is 12 times.</p>`;
    return o;
  },
});

// ------------------------------------------------------------------ bridge-epicycle (Bridge 10)
// One idea: with a circle on a circle a planet goes backward for a while, though the Earth stands still. A MADE-UP planet (as in the
// book's wanderers-overtake: 2.4 times the Earth's distance), so no lab period shows. Orange = moving west among the stars.
const EA = 2.4, EP = EA ** 1.5, ER = 116, Er = ER / EA, EX = 220, EY = 188, ETM = 2.8;
const epi = (t) => { const a = (2 * Math.PI * t) / EP + 0.5, b = 2 * Math.PI * t + Math.PI + 1.9, c = [EX + ER * Math.cos(a), EY - ER * Math.sin(a)]; return { c, p: [c[0] + Er * Math.cos(b), c[1] - Er * Math.sin(b)] }; };
const epDir = (t) => { const g = (u) => { const { p } = epi(u); return Math.atan2(-(p[1] - EY), p[0] - EX); }; const d = g(t + 0.002) - g(t - 0.002); return Math.atan2(Math.sin(d), Math.cos(d)); };
define('bridge-epicycle', {
  title: 'Ptolemy’s model: a circle on a circle', w: 440, h: 376,
  state: { t: 0 }, play: { key: 't', rate: 0.22, max: ETM },
  sliders: [{ key: 't', label: 'Time', min: 0, max: ETM, step: 0.02, fmt: (v) => `${Math.round(v * 12)} months` }],
  render(s) {
    const k = kk(s), { c, p } = epi(s.t); let g = '', b = '', last = null;
    for (let i = 0; i <= Math.round(s.t / 0.01); i++) {
      const q = epi(i * 0.01).p, back = epDir(i * 0.01) < 0;
      if (last) { const d = `M${f(last[0])},${f(last[1])}L${f(q[0])},${f(q[1])}`; if (back) b += d; else g += d; }
      last = q;
    }
    let o = k.label(EX, EY + ER + 22, 'big circle: the deferent', { size: 'md', anchor: 'middle' }) + k.orbit(EX, EY, ER, {}) + `<circle cx="${f(c[0])}" cy="${f(c[1])}" r="${f(Er)}" fill="none" stroke="#2f6db5" style="stroke:var(--ix-a,#2f6db5)" stroke-width="1.8"/><circle cx="${f(c[0])}" cy="${f(c[1])}" r="2.6" fill="#2f6db5" style="fill:var(--ix-a,#2f6db5)"/>`;
    o += `<path d="${g}" fill="none" stroke="#8a93a3" stroke-width="2"/><path d="${b}" fill="none" stroke="#d2691e" stroke-width="4" stroke-linecap="round"/>`;
    o += k.ray(EX, EY, ...p, 'sight') + k.earth(EX, EY, 13, { lat: 90 }) + `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="8" fill="#c8643c" stroke="#7c3417"/>`;
    o += k.label(EX, EY + 34, 'Earth', { size: 'md', anchor: 'middle' }) + k.label(c[0], c[1] - Er - 8, 'epicycle', { size: 'md', anchor: 'middle' });
    return o;
  },
  readout(s) { return epDir(s.t) < 0 ? '<p>In our sky the planet is moving <b>west: backward</b>.</p>' : '<p>In our sky the planet is moving <b>east</b>, as usual.</p>'; },
});
