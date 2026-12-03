// node render.js <t_start> <t_end> <out.mp4>  — screenshots stage.html frames and encodes them
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
(async () => {
  const [a, b, out] = process.argv.slice(2);
  const TL = JSON.parse(fs.readFileSync('timeline.json', 'utf8'));
  const f0 = Math.round(+a * TL.fps), f1 = Math.round(+b * TL.fps);
  const br = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const pg = await br.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await pg.goto('file://' + path.resolve('stage.html'));
  await pg.evaluate(x => window.setTL(x), TL);
  await pg.evaluate(() => document.fonts.ready);
  const tmp = out.replace(/\.mp4$/, '.part.mp4');
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(TL.fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(TL.fps), tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = f0; f < f1; f++) {
    await pg.evaluate(t => window.render(t), f / TL.fps);
    const buf = await pg.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  const code = await new Promise(r => ff.on('close', r));
  await br.close();
  if (code === 0) fs.renameSync(tmp, out); else process.exit(1);
})();
