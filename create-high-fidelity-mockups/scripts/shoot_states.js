// shoot_states.js - screenshot every state of every high-fidelity page and collect page errors.
//   node shoot_states.js <IA folder> <out dir> [--sizes 1440x900,390x844] [--only HF-APR-21]
// Needs Playwright (npm i -D playwright, or a global install). Writes <out>/<page>_<state>_<w>.png and <out>/report.json;
// prints one line per page and exits 1 if any page threw an error. Look at every picture before calling a set done.
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const [, , dir, out, ...rest] = process.argv;
if (!dir || !out) { console.error('usage: node shoot_states.js <IA folder> <out dir> [--sizes 1440x900,390x844] [--only <prefix>]'); process.exit(2); }
const arg = (k, d) => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : d; };
const sizes = arg('--sizes', '1440x900').split(',').map(s => s.split('x').map(Number));
const only = arg('--only', '');
(async () => {
  fs.mkdirSync(out, {recursive: true});
  const files = fs.readdirSync(dir).filter(f => /^HF-.*\.html$/.test(f) && f.startsWith(only || 'HF-')).sort();
  const b = await chromium.launch(); const report = []; let bad = 0;
  for (const f of files) {
    const html = fs.readFileSync(path.join(dir, f), 'utf8');
    const m = /data-states="([^"]*)"/.exec(html);
    const states = (m ? m[1] : '').split('|').filter(Boolean).map(x => x.split(':')[0]);
    for (const [w, h] of sizes) {
      const p = await b.newPage({viewport: {width: w, height: h}});
      const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', c => { if (c.type() === 'error') errs.push(c.text()); });
      for (const s of (states.length ? states : [''])) {
        await p.goto('file://' + path.resolve(dir, f) + (s ? '#' + s : '')); await p.waitForTimeout(250);
        const shot = path.join(out, `${f.replace(/\.html$/, '')}_${s || 'default'}_${w}.png`);
        await p.screenshot({path: shot, fullPage: true});
        const overflow = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
        report.push({page: f, state: s, width: w, shot, overflow, errors: errs.slice()});
      }
      if (errs.length) bad++;
      console.log(`${f} @${w}: ${states.length || 1} states, ${errs.length ? 'ERRORS ' + JSON.stringify(errs.slice(0, 3)) : 'ok'}`);
      await p.close();
    }
  }
  fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify(report, null, 1));
  const of = report.filter(r => r.overflow);
  if (of.length) console.log('horizontal overflow:', of.map(r => `${r.page}#${r.state}@${r.width}`).join(', '));
  await b.close(); process.exit(bad ? 1 : 0);
})();
