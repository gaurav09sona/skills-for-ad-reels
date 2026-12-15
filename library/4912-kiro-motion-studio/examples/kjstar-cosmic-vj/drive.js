const { chromium } = require('playwright-core'); const fs = require('fs'); const { spawn } = require('child_process');
(async () => {
  const mode = process.argv[2];
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('console', m => console.log('PAGE', m.text())); page.on('pageerror', e => console.log('ERR', e.message));
  await page.goto('file://' + __dirname + '/page.html'); await page.waitForFunction(() => window.ready === true, null, { timeout: 120000 });
  const out = await page.$('#out');
  if (mode === 'stills') {
    const times = process.argv[3].split(',').map(Number), S = Number(process.argv[5] || 1);
    for (const t of times) { const t0 = Date.now(); await page.evaluate(([t, S]) => window.renderFrame(t, S), [t, S]); await out.screenshot({ path: `${process.argv[4]}/s_${t.toFixed(2)}.jpg`, type: 'jpeg', quality: 90 }); console.log(t, Date.now() - t0, 'ms'); }
  } else {
    const FPS = 60, from = Number(process.argv[4]), to = Number(process.argv[5]), S = Number(process.argv[6] || 4), outF = process.argv[3];
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', outF], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let fi = from; fi < to; fi++) {
      const tt = fi / FPS, fast = (tt > 2.6 && tt < 5.5) || (tt > 17.7 && tt < 20.7) || (tt > 25.5 && tt < 28.3); await page.evaluate(([t, S]) => window.renderFrame(t, S, 1 / 100), [tt, fast ? S : 1]);
      const buf = await out.screenshot({ type: 'jpeg', quality: 96 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (fi % 60 === 0) console.log(`frame ${fi}/${to} ${((Date.now() - t0) / 1000).toFixed(1)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); fs.writeFileSync(outF + '.done', 'ok');
  }
  await browser.close();
})();
