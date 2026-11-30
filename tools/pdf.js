// 사용: node tools/pdf.js → out/page-NN.pdf 생성 (A4, 배경 인쇄, 여백 0)
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const root = path.resolve(__dirname, '..');
  const ids = fs.readdirSync(path.join(root, process.env.PAGES || 'pages')).filter(f => /^\d+\.html$/.test(f)).map(f => f.slice(0, 2)).sort();
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const id of ids) {
    await p.goto('file://' + path.join(root, process.env.PAGES || 'pages', id + '.html'), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(root, process.env.OUT || 'out', `page-${id}.pdf`), format: 'A4', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 }, preferCSSPageSize: true });
    console.log('pdf', id);
  }
  await b.close();
})();
