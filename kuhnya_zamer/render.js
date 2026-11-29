// 1) 3D-рендер аксонометрии + проекция точек; 2) листы SVG → PDF
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
(async () => {
  const d = __dirname;
  execFileSync('python3', [d + '/model.py']);
  execFileSync('python3', [d + '/sheet.py', 'points']);
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium',
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 4800, height: 3200 } });
  p.on('pageerror', e => console.log('err:', e.message));
  await p.goto('file://' + d + '/render.html');
  const data = JSON.parse(fs.readFileSync(d + '/model.json'));
  await p.evaluate(data => window.go(data), data);
  await p.waitForFunction('window.DONE === true');
  await (await p.$('#out')).screenshot({ path: d + '/axo.png' });
  const pts = JSON.parse(fs.readFileSync(d + '/points.json'));
  fs.writeFileSync(d + '/proj.json', JSON.stringify(await p.evaluate(pts => window.project(pts), pts)));
  await p.close();
  execFileSync('python3', [d + '/sheet.py']);
  const q = await b.newPage({ viewport: { width: 1588, height: 1123 }, deviceScaleFactor: 2 });
  const out = [];
  for (const n of ['list1', 'list2', 'list3', 'list4']) {
    if (n === 'list3') {
      execFileSync('convert', [d + '/list2.png', '-crop', '1780x1000+290+300', '-resize', '1600x', d + '/kp/drawing.jpg']);
      execFileSync('convert', [d + '/axo.png', '-trim', '-resize', '2400x', d + '/kp/axo.jpg']);
      execFileSync('python3', [d + '/kp.py']);
    }
    await q.goto('file://' + d + '/' + n + '.svg');
    await q.screenshot({ path: d + '/' + n + '.png' });
    await q.pdf({ path: d + '/' + n + '.pdf', width: '420mm', height: '297mm', printBackground: true, pageRanges: '1' });
    out.push(d + '/' + n + '.pdf');
  }
  await b.close();
  execFileSync('pdfunite', [out[0], out[1], d + '/kuhnya_chertezh.pdf']);
  execFileSync('pdfunite', [out[2], out[3], d + '/kuhnya_kp.pdf']);
  out.forEach(f => fs.unlinkSync(f));
})();
