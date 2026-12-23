// Class 5 of the draft second semester: only one order of the seven cards passes, and the shuffled start is not it.
const test = require('node:test'), assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
test('one order passes: strongest helium first, molecules last, nothing comes back', async () => {
  const src = fs.readFileSync(path.join(__dirname, '../activity/s2-sort-spectra.js'), 'utf8'), M = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64'));
  const perm = (a) => (a.length < 2 ? [a] : a.flatMap((x, i) => perm([...a.slice(0, i), ...a.slice(i + 1)]).map((r) => [x, ...r]))), ok = perm([0, 1, 2, 3, 4, 5, 6]).filter((o) => !M.firstBreak(o));
  assert.equal(ok.length, 1); assert.deepEqual(ok[0].map((i) => M.NAMES[i]), ['Alnitak', 'Rigel', 'Sirius', 'Procyon', 'Capella', 'Aldebaran', 'Betelgeuse']);
  assert.ok(M.firstBreak(M.START)); assert.equal(M.NAMES[7], 'the Sun'); assert.deepEqual([...M.START].sort(), [0, 1, 2, 3, 4, 5, 6]);
});
