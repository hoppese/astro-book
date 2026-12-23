// The drag figures of the second semester's Bridges (activity/s2-figs.js).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { STARS, middle, august, near, times, say, STAR, TEAMS, hx, hy, hT, hL, sayT, sayL, cx, cc } from '../activity/s2-figs.js';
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
test('hrplot: five teams share twenty stars, every star fits on the diagram, and a place reads back as its numbers', () => {
  assert.equal(TEAMS.flat().length, 20); assert.deepEqual([...new Set(TEAMS.flat())].sort(), Object.keys(STAR).sort());
  for (const [T, L] of Object.values(STAR)) { assert.ok(hx(T) > 92 && hx(T) < 628 && hy(L) > 16 && hy(L) < 424); assert.ok(Math.abs(hT(hx(T)) / T - 1) < 1e-9 && Math.abs(hL(hy(L)) / L - 1) < 1e-9); }
  assert.ok(hx(30000) < hx(3000), 'hot on the left'); assert.equal(sayT(9612), '9,600 K'); assert.equal(sayL(0.00016), '0.00016 Suns'); assert.equal(sayL(34000), '34,000 Suns');
});

test('four real clusters: enough stars, sorted, and the hot end of the band where the lesson plan says', async () => {
  const { CLUSTERS } = await import('../activity/s2-clusters.js'); assert.deepEqual(CLUSTERS.map((c) => c.name), ['NGC 2362', 'M93', 'NGC 2506', 'M67']);
  // the blue edge: the color bluer than which only a tenth of the stars within two magnitudes below the band's top lie
  const want = { 'NGC 2362': [-0.25, -0.05], M93: [0.02, 0.14], 'NGC 2506': [0.3, 0.45], M67: [0.5, 0.6] }, top = { 'NGC 2362': 8, M93: 10.5, 'NGC 2506': 14.5, M67: 12.7 };
  for (const c of CLUSTERS) { const S = c.stars; assert.ok(S.length >= 60 && S.length <= 260); for (let i = 1; i < S.length; i++) assert.ok(S[i][1] >= S[i - 1][1]);
    const q = S.filter((s) => s[1] >= top[c.name] && s[1] < top[c.name] + 2 && s[0] < 0.8).map((s) => s[0]).sort((a, b) => a - b), edge = q[Math.floor(q.length / 10)]; assert.ok(edge >= want[c.name][0] && edge <= want[c.name][1], `${c.name}: ${edge}`); }
  assert.ok(Math.abs(cc(cx(0.37)) - 0.37) < 1e-9);
});

test('five real supernovae of one kind have one light curve, moved down; the sixth does not', async () => {
  const { SUPERNOVAE: S } = await import('../activity/s2-supernovae.js'), T = S[0].days, at = (d) => { for (let i = 1; i < T.length; i++) if (d >= T[i - 1][0] && d <= T[i][0]) return T[i - 1][1] + (T[i][1] - T[i - 1][1]) * (d - T[i - 1][0]) / (T[i][0] - T[i - 1][0]); return null; };
  const fit = (s) => { let b = [9]; for (let dt = -10; dt <= 15; dt += 0.5) { const q = s.days.map(([d, m]) => [m, at(d - dt)]).filter((z) => z[1] !== null).map(([m, t]) => m - t).sort((a, c) => a - c); if (q.length < 0.6 * s.days.length) continue; const m = q[Math.floor(q.length / 2)], r = Math.sqrt(q.reduce((a, v) => a + (v - m) ** 2, 0) / q.length); if (r < b[0]) b = [r, m]; } return b; };
  const want = { 'SN 2006ax': 1.56, 'SN 2007F': 2.32, 'SN 2006az': 3.06, 'SN 2005hc': 3.8 }; for (const s of S.slice(1)) { const [r, m] = fit(s); if (s.type === 'II') assert.ok(r > 0.4); else { assert.ok(r < 0.25, `${s.name} ${r}`); assert.ok(Math.abs(m - want[s.name]) < 0.08, `${s.name} ${m}`); } }
});
