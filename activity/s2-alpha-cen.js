// activity/s2-alpha-cen.js: class 10 of Astronomy 2 (draft). Three made-up pictures of the real stars around Alpha Centauri, half a year
// apart, already lined up on the faint stars. The student marks the bright star in each, several times. The page gives only the marks and
// their average in pixels: the halfway point, the jump, the parallax and the distance are the student's work, on graph paper.
// DATA is written by tools/s2_alphacen.py (where the stars and the star's places come from).
const DATA = {"w":600,"h":450,"scale":0.4,"dates":["February 19, 2025","August 21, 2025","February 19, 2026"],"places":[[315.0,215.0],[322.97,212.56],[324.1,213.25]],"stars":[[36.2,250.1,15.1],[535.1,383.6,15.4],[292.3,432.7,14.4],[471.7,399.0,14.8],[407.9,417.5,14.9],[396.5,387.0,14.8],[369.2,308.0,14.5],[259.3,325.2,15.3],[191.2,246.3,15.3],[204.4,213.0,14.6],[195.1,207.7,15.4],[229.5,173.9,15.1],[324.8,158.3,14.7],[94.3,63.4,14.6],[546.8,172.8,14.1],[308.1,65.5,15.4],[309.9,41.0,14.4],[598.1,369.5,13.9],[590.6,213.4,14.3],[33.0,210.0,15.3],[73.8,148.3,15.3],[311.3,236.6,15.1],[255.9,442.8,15.1],[353.0,105.0,15.2],[485.6,208.8,14.9],[581.6,195.6,14.4],[597.4,296.6,13.1],[543.2,326.5,15.0]]};
const { w: W, h: H } = DATA, KEY = 'a2-alpha-cen-v1', Z = 8, BOX = 44, COLORS = ['#7dd3fc', '#fdba74', '#86efac'], NEED = 5;
const rng = (a) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** One picture as gray values 0-255: sky with noise, the faint stars, and the two bright ones (B stands 24 pixels from A in all three). */
export function render(i) {
  const e = new Float32Array(W * H).fill(38), r = rng(77 + 13 * i), s = 1.9 + 0.12 * i, dot = (x, y, F) => { const R = F > 5000 ? 70 : 14; for (let b = Math.max(0, Math.ceil(y - R)); b <= Math.min(H - 1, y + R); b++) for (let a = Math.max(0, Math.ceil(x - R)); a <= Math.min(W - 1, x + R); a++) { const q = ((a - x) ** 2 + (b - y) ** 2) / (s * s); e[b * W + a] += F * (1 + q / 3) ** -3.2; } };
  for (const [x, y, g] of DATA.stars) dot(x, y, 26 * 10 ** (-0.4 * (g - 15.5))); const [x, y] = DATA.places[i]; dot(x, y, 42000); dot(x - 5, y - 23.5, 13000);
  const g = () => { let t = 0; for (let k = 0; k < 6; k++) t += r(); return (t - 3) * 1.41; }, out = new Uint8ClampedArray(W * H); for (let k = 0; k < out.length; k++) out[k] = 255 * Math.min(1, Math.asinh(Math.max(0, e[k] - 22 + 7 * g()) / 60) / Math.asinh(1500 / 60)) ** 0.9;
  return out;
}
/** Average of marks: [x, y] or null. */
export const mean = (L) => (L.length ? [0, 1].map((k) => L.reduce((s, m) => s + m[k], 0) / L.length) : null);
export { DATA };
if (typeof document !== 'undefined') start(document.getElementById('alphacen'));
function start(root) {
  let S; try { S = JSON.parse(localStorage.getItem(KEY)); } catch { /* private window */ }
  if (!S || !S.marks) S = { marks: [[], [], []], check: [[], [], []] }; S = { pic: 0, at: [319, 214], what: 'marks', all: false, ...S };
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch { /* full or private */ } };
  const pics = [0, 1, 2].map((i) => { const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'), im = x.createImageData(W, H), g = render(i); for (let k = 0; k < g.length; k++) { im.data[4 * k] = im.data[4 * k + 1] = im.data[4 * k + 2] = g[k]; im.data[4 * k + 3] = 255; } x.putImageData(im, 0, 0); return c; });
  root.innerHTML = `<style>#alphacen{border:1px solid #cbd5e1;border-radius:10px;padding:12px;background:#0b1220;color:#e5e7eb;max-width:720px}#alphacen button{font:inherit;padding:6px 11px;border-radius:8px;border:1px solid #475569;background:#1e293b;color:#e5e7eb;cursor:pointer}#alphacen button[aria-pressed=true]{background:#e8b86a;color:#111;border-color:#e8b86a}#alphacen .bar{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 9px;align-items:center}#alphacen .two{display:flex;flex-wrap:wrap;gap:12px}#alphacen figure{max-width:100%;margin:0;padding:0;border:0;background:none;box-shadow:none}#alphacen figcaption{font-size:13px;color:#cbd5e1;margin-top:3px}#alphacen canvas{display:block;border-radius:6px;cursor:crosshair;max-width:100%;touch-action:manipulation}#alphacen table{border-collapse:collapse;margin:10px 0 0;font-size:14.5px;width:100%;color:#e5e7eb}#alphacen th,#alphacen td{border:1px solid #334155;padding:4px 8px;text-align:left;background:none;color:inherit}#alphacen .msg{min-height:1.4em;margin:8px 0 0}</style>
<div class="bar" role="group" aria-label="Which picture">${DATA.dates.map((d, i) => `<button type="button" data-pic="${i}">${d}</button>`).join('')}<button type="button" data-blink>Blink all three</button></div>
<div class="two"><figure style="width:290px"><canvas class="whole" tabindex="0" role="application" aria-label="The whole picture. The arrow keys move the magnifier (with Shift, farther)." width="${W}" height="${H}" style="width:290px"></canvas><figcaption>The whole picture. Click to choose what the magnifier shows.</figcaption></figure>
<figure style="width:${BOX * Z}px"><canvas class="mag" tabindex="0" role="application" aria-label="Magnifier, 8 times. The arrow keys move a small cross (with Shift, farther); Enter puts a mark there." width="${BOX * Z}" height="${BOX * Z}" style="width:${BOX * Z}px"></canvas><figcaption>Magnifier, 8 times. Click to put a mark.</figcaption></figure></div>
<div class="bar" style="margin-top:10px">I am marking: <button type="button" data-what="marks">Alpha Centauri</button><button type="button" data-what="check">a faint star, as a check</button><button type="button" data-undo>Undo last mark</button><label><input type="checkbox" data-all> show my marks from all three pictures</label></div>
<table></table><p class="msg" role="status"></p>`;
  const $ = (q) => root.querySelector(q), whole = $('.whole'), mag = $('.mag'), say = (t) => { $('.msg').textContent = t; }; let blink = 0, cross = null;
  const box = () => [Math.max(0, Math.min(W - BOX, Math.round(S.at[0] - BOX / 2))), Math.max(0, Math.min(H - BOX, Math.round(S.at[1] - BOX / 2)))];
  const draw = () => {
    const [bx, by] = box(), a = whole.getContext('2d'); a.drawImage(pics[S.pic], 0, 0); a.strokeStyle = '#e8b86a'; a.lineWidth = 2; a.strokeRect(bx, by, BOX, BOX);
    const m = mag.getContext('2d'); m.imageSmoothingEnabled = false; m.drawImage(pics[S.pic], bx, by, BOX, BOX, 0, 0, BOX * Z, BOX * Z);
    for (const i of S.all ? [0, 1, 2] : blink ? [] : [S.pic]) { m.strokeStyle = COLORS[i]; m.lineWidth = 1.5; for (const [x, y] of S.all && S[S.what][i].length ? [mean(S[S.what][i])] : S[S.what][i]) { const X = (x + 0.5 - bx) * Z, Y = (y + 0.5 - by) * Z, q = S.all ? 11 : 6; m.beginPath(); m.moveTo(X - q, Y); m.lineTo(X + q, Y); m.moveTo(X, Y - q); m.lineTo(X, Y + q); m.stroke(); } }
    if (cross) { const [X, Y] = cross.map((v) => v * Z); m.beginPath(); for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) { m.moveTo(X + 4 * a, Y + 4 * b); m.lineTo(X + 13 * a, Y + 13 * b); } m.strokeStyle = '#000'; m.lineWidth = 4; m.stroke(); m.strokeStyle = '#fff'; m.lineWidth = 1.6; m.stroke(); }
    root.querySelectorAll('[data-pic]').forEach((b) => b.setAttribute('aria-pressed', String(+b.dataset.pic === S.pic))); root.querySelectorAll('[data-what]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.what === S.what))); $('[data-blink]').setAttribute('aria-pressed', String(!!blink)); $('[data-all]').checked = S.all;
    const cell = (i) => { const L = S[S.what][i], c = mean(L); return c ? `<td>${L.length}</td><td>${c[0].toFixed(2)}</td><td>${(H - 1 - c[1]).toFixed(2)}</td>` : '<td>0</td><td></td><td></td>'; };
    $('table').innerHTML = `<tr><th>${S.what === 'marks' ? 'Alpha Centauri' : 'Faint star'}</th><th>marks</th><th>x, average (pixels, to the right)</th><th>y, average (pixels, up)</th></tr>` + DATA.dates.map((d, i) => `<tr><td style="color:${COLORS[i]}">${d}</td>${cell(i)}</tr>`).join('');
  };
  const spot = (c, ev, w, h) => { const r = c.getBoundingClientRect(); return [(ev.clientX - r.left) / r.width * w, (ev.clientY - r.top) / r.height * h]; };
  whole.addEventListener('click', (ev) => { S.at = spot(whole, ev, W, H); say(''); save(); draw(); });
  mag.addEventListener('click', (ev) => { cross = null; markAt(...spot(mag, ev, BOX, BOX)); });
  const markAt = (x, y) => { if (blink) { stop(); say('Blinking stopped. Choose a picture, then mark.'); return; } const [bx, by] = box(); S[S.what][S.pic].push([x + bx - 0.5, y + by - 0.5]); const n = S[S.what][S.pic].length; say(n < NEED ? `${n} of ${NEED} marks. Click the middle again, as if for the first time.` : `${n} marks in this picture. ${S[S.what].every((L) => L.length >= NEED) ? 'All three are done.' : 'Go to the next picture.'}`); save(); draw(); };
  // the same from the keyboard: the arrows move the magnifier or, in it, a small cross; Enter marks at the cross
  const ARROWS = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
  whole.addEventListener('keydown', (ev) => { const d = ARROWS[ev.key]; if (!d) return; ev.preventDefault(); const k = ev.shiftKey ? 20 : 4, [bx, by] = box(); S.at = [bx + BOX / 2 + d[0] * k, by + BOX / 2 + d[1] * k]; save(); draw(); });
  mag.addEventListener('keydown', (ev) => { const d = ARROWS[ev.key], enter = ev.key === 'Enter' || ev.key === ' '; if (!d && !enter) return; ev.preventDefault();
    if (d) { const k = ev.shiftKey ? 3 : 0.25, c = cross || [BOX / 2, BOX / 2]; cross = c.map((v, i) => Math.max(0, Math.min(BOX, v + d[i] * k))); draw(); } else { cross = cross || [BOX / 2, BOX / 2]; markAt(...cross); } });
  mag.addEventListener('blur', () => { cross = null; draw(); });
  const stop = () => { clearInterval(blink); blink = 0; draw(); };
  root.addEventListener('click', (ev) => { const b = ev.target.closest('button'); if (!b) return;
    if (b.dataset.pic) { S.pic = +b.dataset.pic; if (blink) stop(); say(''); } else if (b.dataset.what) S.what = b.dataset.what; else if ('undo' in b.dataset) S[S.what][S.pic].pop(); else if ('blink' in b.dataset) { if (blink) { stop(); return; } blink = setInterval(() => { S.pic = (S.pic + 1) % 3; draw(); }, 700); say('Watch the faint stars, then the bright one. Press again to stop.'); }
    save(); draw(); });
  $('[data-all]').addEventListener('change', (ev) => { S.all = ev.target.checked; save(); draw(); });
  draw();
}
