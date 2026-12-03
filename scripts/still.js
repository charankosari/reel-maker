// node still.js t1 t2 ... — writes check/still_<t>.jpg
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const TL = JSON.parse(fs.readFileSync('timeline.json', 'utf8'));
  const br = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const pg = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  await pg.goto('file://' + path.resolve('stage.html'));
  await pg.evaluate(x => window.setTL(x), TL); await pg.evaluate(() => document.fonts.ready);
  fs.mkdirSync('check', { recursive: true });
  for (const t of process.argv.slice(2)) { await pg.evaluate(t => window.render(t), +t); await pg.screenshot({ path: `check/still_${t}.jpg`, type: 'jpeg', quality: 80 }); }
  await br.close();
})();
