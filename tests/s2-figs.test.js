// The drag figures of the second semester's Bridges (activity/s2-figs.js).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { STARS, middle, august, near, times, say } from '../activity/s2-figs.js';
test('drift: every dot is on the grid, the middle is on no dot, and the jump is what is left after half the drift', () => {
  for (const s of STARS) {
    const E = [s.f[0] + s.d[0], s.f[1] + s.d[1]], A = august(s), M = middle(s);
    for (const p of [s.f, E, A, M]) { assert.ok(p[0] >= 1 && p[0] <= 14 && p[1] >= 1 && p[1] <= 8, JSON.stringify([s, p])); }
    for (const p of [s.f, E, A]) assert.ok(!near(M, p) && Math.hypot(M[0] - p[0], M[1] - p[1]) > 1.5);
    assert.ok(Math.abs((s.f[0] + E[0]) / 2 - M[0]) < 1e-9);
  }
});
test('magslide: the slider says what the table of the Bridges says', () => {
  assert.deepEqual([1, 2, 3, 4, 5].map((d) => say(times(d))), ['2.5', '6.3', '16', '40', '100']);
  assert.equal(say(times(0)), '1.00'); assert.equal(say(times(0.35)), '1.38');
});
