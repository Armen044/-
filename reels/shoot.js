const { chromium } = require('/opt/node-tools/node_modules/playwright');
(async () => {
  const dir = __dirname;
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  for (const s of ['1_detali', '2_korpus', '3_gotovo']) {
    await p.goto('file://' + dir + '/_' + s + '.html');
    await p.waitForTimeout(3500);
    await p.screenshot({ path: dir + '/kadr_' + s + '.png' });
  }
  console.log('errors', JSON.stringify(errs));
  await b.close();
})();
