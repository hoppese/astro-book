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
