// The calculator (calc.js): the parser, how numbers are shown, and every conversion. node --test tests/*.test.js
const test = require('node:test'), assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const C = require('../calc.js');
const near = (a, b, rel = 1e-9, m) => assert.ok(Math.abs(a - b) <= rel * Math.abs(b) || a === b, `${m || ''} ${a} is not ${b}`);

test('arithmetic, in the usual order', () => {
  for (const [e, v] of [['2+3*4', 14], ['(2+3)*4', 20], ['2 × 3 − 4 ÷ 8', 5.5], ['10-4-3', 3], ['64/8/2', 4], ['-3^2', -9], ['(-3)^2', 9], ['2^3^2', 512], ['2^-2', 0.25],
    ['5²', 25], ['2³', 8], ['√(49)', 7], ['√49 + 2', 9], ['sqrt(2+7)', 3], ['cbrt(64)', 4], ['∛(1000)', 10], ['1/cos 60°', 2], ['1 / cos(60°)', 2], ['2√(9)', 6], ['2(3+4)', 14], ['(1+2)(3+4)', 21], ['3 x 4', 12], ['+7', 7], ['--7', 7], ['.5*8', 4],
    ['1.5e8/1e3', 150000], ['(2+3', 5], ['8 ** 2', 64], ['√16²', 16]]) near(C.evaluate(e), v, 1e-12, e);
  near(C.evaluate('2π'), 2 * Math.PI); near(C.evaluate('cos(60)'), 0.5); near(C.evaluate('atan(1)'), 45); near(C.evaluate('sin 30 * 4'), 2); near(C.evaluate('1/cos(87)'), 19.1073226, 1e-8);
});
test('words and commas', () => {
  near(C.evaluate('150 million / 384,000'), 390.625); near(C.evaluate('4.2 billion'), 4.2e9); near(C.evaluate('2 thousand million'), 2e9); near(C.evaluate('(1 + 2) million'), 3e6);
  near(C.evaluate('1,234,567'), 1234567); near(C.evaluate('3 trillion / 2 billion'), 1500); near(C.evaluate('ans * 2', 21), 42); near(C.evaluate('2 million^2'), 4e12);
});
test('mistakes get a plain message, never a crash and never code', () => {
  for (const e of ['', '2+', '*3', '2 3', '(', ')', '2)', '1/0', '√(-4)', '3,5', '12,34', '2 $ 3', 'alert(1)', 'constructor', '__proto__', 'toString()', 'hasownproperty(1)', '7 km', 'ans', '10^999', '1..2', '('.repeat(900)]) {
    assert.throws(() => C.evaluate(e), (x) => x.plain === true && x.message.length > 5, JSON.stringify(e));
  }
  const src = fs.readFileSync(path.join(__dirname, '..', 'calc.js'), 'utf8');
  assert.ok(!/\beval\s*\(|new Function|fetch\(|https?:/.test(src), 'no eval, no requests');
});
test('how a number is shown', () => {
  for (const [x, s] of [[390.625, '≈ 390.6'], [365.25, '= 365.25'], [389.0410958, '≈ 389'], [12743, '= 12,743'], [149597870.7, '≈ 149.6 million'], [150e6, '= 150 million'], [31557600, '≈ 31.56 million'], [1 / 3, '≈ 0.3333'], [0, '= 0'], [-2.5, '= −2.5'],
    [9.4607e12, '= 9.4607 trillion'], [999999.6, '≈ 1 million'], [2.5e15, '= 2,500 trillion'], [0.0000048481368, '≈ 0.000004848'], [2.5e-7, '= 250 billionths'], [1.98841e30, '≈ 1.988 × 10³⁰'], [4e-12, '= 4 × 10⁻¹²']]) assert.equal(C.eq(x), s, String(x));
});
const conv = (x, a, b) => C.convert(x, C.unit(a), C.unit(b)).value;
test('conversions, against the definitions (IAU 2012 B2, IAU 2015 B2 and B3, SI, CODATA 2022)', () => {
  for (const [x, a, b, v, rel] of [
    [1, 'au', 'km', 149597870.7], [1, 'au', 'm', 149597870700], [1, 'mile', 'km', 1.609344], [1, 'km', 'm', 1000], [1, 'light-second', 'km', 299792.458], [1, 'light-minute', 'km', 17987547.48],
    [1, 'light-year', 'km', 9460730472580.8], [1, 'light-year', 'au', 63241.077, 1e-7], [1, 'parsec', 'au', 206264.806247, 1e-11], [1, 'parsec', 'light-year', 3.26156378, 1e-8], [1, 'au', 'light-minute', 8.3167464, 1e-8], [1, 'au', 'light-second', 499.004784, 1e-8],
    [1, 'Earth radius', 'km', 6378.1], [1, 'solar radius', 'km', 695700], [1, 'solar radius', 'Earth radius', 109.076371, 1e-8], [1, 'au', 'solar radii', 215.032155, 1e-8],
    [1, 'degree', 'arcminute', 60], [1, 'degree', 'arcsecond', 3600], [1, 'arcminute', 'arcsecond', 60], [1, 'radian', 'degree', 57.2957795131, 1e-11], [1, 'radian', 'arcsecond', 206264.806247, 1e-11],
    [1, 'minute', 'second', 60], [1, 'hour', 'minute', 60], [1, 'day', 'hour', 24], [1, 'day', 'second', 86400], [1, 'year', 'day', 365.25], [1, 'year', 'second', 31557600],
    [1, 'Earth mass', 'kg', 5.97217e24, 1e-5], [1, 'solar mass', 'kg', 1.98841e30, 1e-5], [1, 'solar mass', 'Earth mass', 332946.1, 1e-5]]) { near(conv(x, a, b), v, rel, `${a} to ${b}`); near(conv(v, b, a), x, rel || 1e-9, `${b} to ${a}`); }
});
test('every pair of units of one kind converts there and back, and no other pair does', () => {
  for (const a of C.UNITS) for (const b of C.UNITS) {
    if (a.kind !== b.kind) { assert.throws(() => C.convert(1, a, b), /cannot be converted/); continue; }
    near(C.convert(C.convert(3.7, a, b).value, b, a).value, 3.7, 1e-12);
    assert.ok(C.convert(3.7, a, b).factor.length > 10);
  }
  for (const u of C.UNITS) assert.equal(C.unit(C.DEFAULT[u.one]).kind, u.kind, u.one);
});
test('what students type', () => {
  const r = (t) => { const q = C.readConvert(t); return [Number(q.x.toPrecision(9)), q.from.one, q.to && q.to.one]; };
  for (const [t, v] of [['0.7 AU', [0.7, 'au', null]], ['0.7au', [0.7, 'au', null]], ['0.7 AU to km', [0.7, 'au', 'km']], ['4 light years in au', [4, 'light-year', 'au']], ['150 million km to AU', [150e6, 'km', 'au']], ['30′', [30, 'arcminute', null]],
    ['2°', [2, 'degree', null]], ['5 ly', [5, 'light-year', null]], ['3 Earth masses to kg', [3, 'Earth mass', 'kg']], ['10 Light-Minutes', [10, 'light-minute', null]], ['2 solar radii', [2, 'solar radius', null]], ['1/2 day in hours', [0.5, 'day', 'hour']],
    ['20 min', [20, 'minute', null]], ['20 mi', [20, 'mile', null]], ['20 arcmin', [20, 'arcminute', null]], ['20 m', [20, 'm', null]], ['parsec to ly', [1, 'parsec', 'light-year']]]) assert.deepEqual(r(t), v, t);
  for (const t of ['', '5', '5 bananas', '5 km to bananas', 'km km']) assert.throws(() => C.readConvert(t), (x) => x.plain === true, t);
  const a = C.convert(0.7, C.unit('AU'), C.unit('km'));
  assert.equal(a.text, '0.7 au ≈ 104.7 million km'); assert.equal(a.factor, '1 au ≈ 149.6 million km, so multiply by 149.6 million.');
  assert.equal(C.convert(30, C.unit('arcmin'), C.unit('degrees')).factor, '1 degree = 60 arcminutes, so divide by 60.');
});

test('readings as the planetarium writes them: angles, clock times, dates', () => {
  const a = (t) => C.answer(C.work(t));
  assert.equal(a('40° 27′ 05″'), '≈ 40.4514°, which is 40° 27′ 05″');
  assert.equal(a('40 deg 27\' 5"'), a('40° 27′ 05″'));
  assert.equal(a('(40° 27′ 05″ + 41° 10′ 0″)/2'), '≈ 40.809°, which is 40° 48′ 33″');
  assert.equal(a('90° - 40° 27′'), '= 49.55°, which is 49° 33′ 00″');
  assert.equal(a('40° 30′ / 0° 30′'), '= 81');      // a ratio of two angles is a plain number
  assert.equal(a('15:11:20 − 09:41:51'), '≈ 5.49139 hours, which is 5 h 29 min 29 s');
  assert.equal(a('42 h 28 m 40 s'), '≈ 42.4778 hours, which is 42 h 28 min 40 s');
  assert.equal(a('2035-09-15 - 2020-10-13'), '= 5,450 days');
  assert.equal(a('2025-08-04 05:25:38 UTC + 73 * 42 h 28 m 40 s'), a('2025-08-04 05:25:38 + 73 * 42 h 28 m 40 s'));
  assert.throws(() => C.work('2027-02-30'), /no date/);
  assert.equal(a('cos 84°'), '≈ 0.1045');           // a bare number of degrees answers as before
});
test('degrees, arcminutes and arcseconds convert both ways', () => {
  let q = C.readConvert('40° 27′ 05″ to arcseconds');
  assert.equal(C.convert(q.x, q.from, q.to, 4, q.typed).text, '40° 27′ 05″ = 145,625 arcseconds');
  q = C.readConvert('40.4514 degrees to dms');
  assert.equal(C.convert(q.x, q.from, q.to).text, '40.4514 degrees = 40° 27′ 05″');
  q = C.readConvert('12 arcminutes'); assert.equal(q.x, 12);      // one unit alone stays that unit
});

test('sines and logs wait behind Advanced; everything the course asks for does not', () => {
  const plain = { adv: false };
  for (const e of ['cos 60', 'sin(30)', 'tan 45', 'log(3)', 'ln 2', '2 e', '5!']) assert.throws(() => C.evaluate(e, 0, undefined, plain), /Advanced|power of ten/, e);
  for (const [e, v] of [['√(49)', 7], ['∛(27)', 3], ['2^0.5', Math.SQRT2], ['2π', 2 * Math.PI], ['3.2e8/2', 1.6e8], ['150 million / 3', 5e7], ['40° 30′ / 0° 30′', 81], ['ans + 1', 1]]) near(C.evaluate(e, 0, undefined, plain), v, 1e-12, e);
  near(C.evaluate('log 1000'), 3); near(C.evaluate('ln(e)'), 1); near(C.evaluate('sin⁻¹(0.5)'), 30); near(C.evaluate('sin^-1(0.5)'), 30); near(C.evaluate('sin(π/2)', 0, undefined, { deg: false }), 1); near(C.evaluate('5!'), 120); near(C.evaluate('5⁻¹'), 0.2);
  assert.throws(() => C.evaluate('tan 90'), /no value/);
});
test('powers of ten: the ×10ˣ key makes one number, also after ÷', () => {
  const T = C.TEN;
  near(C.evaluate(`6 ÷ 3${T}8`), 2e-8); near(C.evaluate(`1.9${T}−27 × 2`), 3.8e-27); near(C.evaluate(`(6${T}8)^2`), 3.6e17); near(C.evaluate(`2${T}3²`), 4e6); near(C.evaluate('1.9 × 10²⁷'), 1.9e27); near(C.evaluate('3 × 10⁻⁴'), 3e-4); near(C.evaluate('5² million'), 25e6);
  near(C.evaluate('6 ÷ 3 × 10^8'), 2e8); assert.match(C.warn('6 ÷ 3 × 10^8'), /×10ˣ key/); assert.match(C.warn('6 / 3 × 10⁸'), /×10ˣ key/); assert.equal(C.warn(`6 ÷ 3${T}8`), ''); assert.equal(C.warn('6 ÷ 3 × 5'), '');
  assert.throws(() => C.evaluate(`3${T}`), /Finish/);
  for (const x of [0.7, 1.98841e30, -4.2e-9, 149597870.7, 1 / 3, 1e12, 123456789012]) near(C.evaluate('2 × ' + C.typed(x)), 2 * x, 1e-11, C.typed(x));
  assert.equal(C.answer(C.work('0.7 × 149597870.7'), 6, true), '≈ 1.04719 × 10⁸'); assert.equal(C.answer(C.work('2 × 3'), 6, true), '= 6 × 10⁰');
});
test('it can stand anywhere in the window, up to every edge, and never outside', () => {
  const { inside, beside } = C;
  assert.deepEqual(inside(5000, 5000, 340, 500, 1366, 700), { x: 1366 - 342, y: 198 }); assert.deepEqual(inside(-50, -50, 340, 500, 1366, 700), { x: 2, y: 2 }); assert.deepEqual(inside(900, 100, 340, 500, 390, 700), { x: 48, y: 100 }); assert.deepEqual(inside(0, 0, 340, 900, 1366, 700), { x: 2, y: 2 });
  assert.equal(beside(1200, 1366, 700, 500), null); assert.equal(beside(900, 1366, 700, 500).x, 910);
});
