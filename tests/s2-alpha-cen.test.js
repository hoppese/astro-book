// Class 10 of the draft second semester: the three pictures hold a parallax of 0.75 arcseconds, and the background does not move.
const test = require('node:test'), assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const load = () => import('data:text/javascript;base64,' + fs.readFileSync(path.join(__dirname, '../activity/s2-alpha-cen.js')).toString('base64'));
test('halfway point, jump, half, one over: 1.3 parsecs', async () => {
  const { DATA } = await load(), [a, b, c] = DATA.places, m = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2], p = Math.hypot(b[0] - m[0], b[1] - m[1]) * DATA.scale / 2;
  assert.ok(Math.abs(p - 0.75) < 0.01, String(p)); assert.ok(Math.abs(3.26 / p - 4.35) < 0.08);
});
test('the drawn star sits where the data say, in every picture', async () => {
  const { DATA, render } = await load(); for (const i of [0, 1, 2]) { const g = render(i), [x, y] = DATA.places[i]; let s = 0, sx = 0, sy = 0; for (let b = -6; b <= 6; b++) for (let a = -6; a <= 6; a++) { const v = Math.max(0, g[(Math.round(y) + b) * DATA.w + Math.round(x) + a] - 150); s += v; sx += v * (Math.round(x) + a); sy += v * (Math.round(y) + b); } assert.ok(Math.hypot(sx / s - x, sy / s - y) < 0.6, `${i}: ${sx / s} ${sy / s}`); }
});
