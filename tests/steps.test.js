// tests/steps.test.js: the step logic of bridge/steps.js (source pages/bridge/steps.js), without a browser.
// Run from the repository: node --test tests/
const test = require('node:test');
const assert = require('node:assert');
const B = require('../pages/bridge/steps.js');

test('the hash agrees with the build (src/bridge_steps.py fnv)', () => {
  assert.strictEqual(B.fnv('a|0'), '574cc640');            // tests/test_bridge_steps.py has the same value
  assert.strictEqual(B.fnv('try-sky|1'), '5ca8c391');
  assert.ok(B.isRight('try-sky', 1, '5ca8c391'));
  assert.ok(!B.isRight('try-sky', 0, '5ca8c391'));
  assert.strictEqual(B.fnv('fist|0').length, 8);
  assert.strictEqual(B.fnv('°½’'), B.fnv('°½’'));          // UTF-8, as in Python
});

test('saved progress is cleaned', () => {
  const known = new Set(['a', 'b']);
  assert.deepStrictEqual([...B.readSaved('{"c":["a","zz"],"f":9}', known, 4).c], ['a']);
  assert.strictEqual(B.readSaved('{"c":["a"],"f":9}', known, 4).f, 3);
  assert.strictEqual(B.readSaved('not json', known, 4).f, 0);
  assert.strictEqual(B.readSaved(null, known, 4).c.size, 0);
  assert.strictEqual(B.readSaved('{"f":-2}', known, 4).f, 0);
  assert.strictEqual(B.readSaved('{"f":1.5}', known, 4).f, 0);
});

test('what is left, in words', () => {
  assert.strictEqual(B.leftText({}), '');
  assert.strictEqual(B.leftText({ blanks: 1 }), 'To unlock Continue: fill in the blank.');
  assert.strictEqual(B.leftText({ blanks: 2, tries: 1 }), 'To unlock Continue: fill in the 2 blanks and answer the question under Try this.');
  assert.strictEqual(B.leftText({ blanks: 2, tries: 2, videos: 1 }), 'To unlock Continue: fill in the 2 blanks, answer the 2 questions under Try this and start the video.');
});

const tasks = [{ id: 'a', step: 0, kind: 'blank' }, { id: 'b', step: 0, kind: 'try' }, { id: 'c', step: 1, kind: 'blank' }, { id: 'video:0', step: 2, kind: 'video' }];

test('Continue waits for every task of the step', () => {
  const M = B.model(tasks, 4, null);
  assert.strictEqual(M.f, 0);
  assert.ok(!M.canContinue(0));
  assert.ok(!M.advance(0));
  assert.ok(!M.reachable(1));
  assert.strictEqual(M.left(0).first, 'a');
  assert.ok(M.complete('a'));
  assert.ok(!M.complete('a'));                              // only once
  assert.ok(!M.complete('nope'));
  assert.strictEqual(M.left(0).text, 'To unlock Continue: answer the question under Try this.');
  M.complete('b');
  assert.ok(M.canContinue(0));
  assert.ok(M.advance(0));
  assert.strictEqual(M.f, 1);
  assert.ok(M.reachable(1) && !M.reachable(2));
  assert.ok(M.reachable(0));                                // back is always open
  M.complete('c'); M.advance(1);
  assert.strictEqual(M.left(2).text, 'To unlock Continue: start the video.');
  M.complete('video:0'); M.advance(2);
  assert.strictEqual(M.f, 3);
  assert.ok(!M.advance(3));                                 // the last step has no Continue
  assert.ok(M.canContinue(3));                              // Memorize me: nothing to do
});

test('progress survives a reload', () => {
  const M = B.model(tasks, 4, null);
  M.complete('a'); M.complete('b'); M.advance(0); M.complete('c');
  const again = B.model(tasks, 4, M.save());
  assert.strictEqual(again.f, 1);
  assert.ok(again.canContinue(1));
  assert.ok(!again.reachable(2));
  // a check that was later removed from the page is dropped; a new one is simply not done
  const fewer = B.model(tasks.filter((t) => t.id !== 'c').concat([{ id: 'd', step: 1, kind: 'blank' }]), 4, M.save());
  assert.ok(!fewer.canContinue(1));
});

test('the teacher unlock opens everything but is not progress', () => {
  const M = B.model(tasks, 4, null);
  M.unlock();
  assert.ok(M.reachable(3) && M.canContinue(0));
  assert.strictEqual(JSON.parse(M.save()).f, 0);
  assert.deepStrictEqual(JSON.parse(M.save()).c, []);
});
