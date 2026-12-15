const { chromium } = require('playwright-core');
(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const [w, h, name] of [[2160, 2880, '3x4'], [2880, 2160, '4x3']]) {
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    page.on('pageerror', e => console.log('ERR', e.message));
    await page.goto('file://' + __dirname + '/page.html'); await page.waitForFunction(() => window.ready === true, null, { timeout: 120000 });
    await page.evaluate(([w, h]) => window.renderCover(w, h), [w, h]);
    await (await page.$('#out')).screenshot({ path: `${__dirname}/../KIRO_3D_cover_${name}.png` });
    console.log('done', name); await page.close();
  }
  await browser.close();
})();
