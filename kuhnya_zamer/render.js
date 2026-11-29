const { chromium } = require('/opt/node-tools/node_modules/playwright');
const { execFileSync } = require('child_process');
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
  const p = await b.newPage({ viewport: { width: 1588, height: 1123 }, deviceScaleFactor: 2 });
  const out = [];
  for (const n of ['list1', 'list2']) {
    await p.goto('file://' + __dirname + '/' + n + '.svg');
    await p.screenshot({ path: __dirname + '/' + n + '.png' });
    await p.pdf({ path: __dirname + '/' + n + '.pdf', width: '420mm', height: '297mm', printBackground: true, pageRanges: '1' });
    out.push(__dirname + '/' + n + '.pdf');
  }
  await b.close();
  execFileSync('pdfunite', [...out, __dirname + '/kuhnya_zamer.pdf']);
  out.forEach(f => require('fs').unlinkSync(f));
})();
