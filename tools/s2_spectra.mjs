// tools/s2_spectra.mjs: the eight spectra of activity/s2-sort-spectra.js, from the planetarium's own model of the stars
// (astro-labs planetarium/js/spectro.js: a line's depth follows the spectral type). Written into the script between its marks.
//   node tools/s2_spectra.mjs
import fs from 'node:fs'; import { fileURLToPath } from 'node:url'; import path from 'node:path';
const here = path.dirname(fileURLToPath(import.meta.url)), labs = process.env.ASTRO_LABS_DIR || path.join(here, '../../astro-labs');
const { makeStar } = await import(path.join(labs, 'planetarium/js/spectro.js'));
const STARS = [['Capella', 'G8III'], ['Rigel', 'B8Ia'], ['Betelgeuse', 'M2Ib'], ['Sirius', 'A0V'], ['Alnitak', 'O9.5Ib'], ['Procyon', 'F5IV-V'], ['Aldebaran', 'K5III'], ['the Sun', 'G2V']];
const FROM = 385, STEP = 0.5, N = 641;                               // 385 to 705 nm
const rows = STARS.map(([name, type]) => { const s = makeStar({ type, noise: 0, rv: 0 }); let t = '';
  // the deepest point in each half nanometer, so that a thin line is not lost between two samples; 0 to 61, one character each
  for (let i = 0; i < N; i++) { let m = 1; for (let k = 0; k < 10; k++) m = Math.min(m, s.transmission(FROM + (i - 0.5 + k / 10) * STEP)); t += '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'[Math.round(m * 61)]; }
  return `  [${JSON.stringify(name)}, '${t}'],`; });
const f = path.join(here, '../activity/s2-sort-spectra.js'), src = fs.readFileSync(f, 'utf8');
fs.writeFileSync(f, src.replace(/\/\/ DATA[\s\S]*\/\/ END DATA/, () => `// DATA (tools/s2_spectra.mjs writes these lines)\nconst DATA = [\n${rows.join('\n')}\n];\n// END DATA`));
console.log(rows.length, 'spectra written');
