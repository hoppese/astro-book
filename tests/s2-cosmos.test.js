// The figures of the last classes of Astronomy 2 (activity/s2-cosmos.js).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { clock, SPOTS, FAR, signal, SUNS, seen, GAL, REST, slopeAt, number, escape, SIZES, fits, TOL, PLACES, seenFrom } from '../activity/s2-cosmos.js';
test('the light clock: 3, 4, 5 at eight tenths of the speed of light', () => {
  const c = clock(0.8); assert.ok(Math.abs(c.side - 4) < 1e-9 && Math.abs(c.path - 5) < 1e-9); assert.ok(Math.abs(clock(0.6).slow - 1.25) < 1e-9); assert.equal(clock(0).path, 3); assert.ok(clock(0.97).side < 15);
});
test('the radio signals: each has its edge, at half height, at its own speed, and nothing is left above it', () => {
  SPOTS.forEach(([, V], k) => { assert.ok(signal(k, V + 15) < 0.02); const edge = signal(k, V - 14); assert.ok(edge > 0.5, `${k}: ${edge}`); assert.ok(signal(k, V) / edge > 0.35 && signal(k, V) / edge < 0.6, `${k}: ${signal(k, V) / edge}`); });
});
test('the Milky Way: about 95 billion Suns inside our orbit, three times what we see inside 60,000 light-years', () => {
  assert.ok(Math.abs(SUNS(26000, 229) / 95.8e9 - 1) < 0.01); assert.ok(Math.abs(SUNS(60000, 212) / 189.5e9 - 1) < 0.01);
  for (const [d, v] of [...SPOTS, ...FAR]) assert.ok(seen(d) < v); assert.ok(seen(60000) < 130 && seen(10000) > 200); const x = [10, 14, 18, 22, 26, 40, 60].map((d) => seen(d * 1000)); x.reduce((a, b) => { assert.ok(b < a); return b; });
});
test('the redshifts: five Type Ia galaxies, the line where their redshift puts it, and a Hubble constant between 60 and 72', () => {
  assert.equal(GAL.length, 5); const D = { 'SN 2006ax': 78, 'SN 2007F': 111, 'SN 2006az': 155, 'SN 2005hc': 219 };
  for (const g of GAL) { assert.ok(g.at > 650 && g.at < 692); const v = (Math.round(g.at * 10) / 10 - REST) / REST * 300000; if (D[g.name]) assert.ok(v / D[g.name] > 60 && v / D[g.name] < 72, `${g.name} ${v / D[g.name]}`); else assert.ok(v / 38 > 45 && v / 38 < 58); }
  assert.equal(slopeAt(70 + 550 * 200 / 250, 300 - 280 * 13000 / 16000), 65); assert.equal(slopeAt(70, 100), null); assert.equal(number('1,979'), 1979); assert.equal(number('x'), null);
});
test('squeezing the Sun: about 618 km/s today, the speed of light at 3 km', () => {
  assert.ok(Math.abs(escape(696000) - 618) < 3); assert.ok(escape(3) > 297000 && escape(2.9) > 299792); assert.ok(Math.abs(escape(6400) - 6440) < 40); SIZES.reduce((a, b) => { assert.ok(b[0] < a[0]); return b; });
});
test('the radio line is kept only near the edge, and the message says on which side it is, not by how much', () => {
  SPOTS.forEach(([, V], k) => { assert.equal(fits(k, V), ''); assert.equal(fits(k, V - TOL), ''); assert.equal(fits(k, V + TOL), ''); assert.equal(fits(k, V - TOL - 1), 'left'); assert.equal(fits(k, 60), 'left'); assert.equal(fits(k, V + TOL + 1), 'right'); });
});
test('from every galaxy all others move away, twice as far twice as fast, and no arrow leaves the picture', () => {
  PLACES.forEach((_, k) => seenFrom(k).forEach(({ i, d, ax, ay }) => { if (i === k) { assert.equal(d, 0); return; } const [x, y] = PLACES[i], [X, Y] = PLACES[k]; assert.ok((x - X) * ax + (y - Y) * ay > 0); assert.ok(Math.abs(Math.hypot(ax, ay) / d - 0.16) < 1e-9); assert.ok(x + ax > 0 && x + ax < 640 && y + ay > -10 && y + ay < 300, `${k} ${i}`); }));
});
