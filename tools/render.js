// 사용: node tools/render.js [쪽번호...]  → out/NN.png 생성, 넘침 검사
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const root = path.resolve(__dirname, '..');
  const ids = process.argv.slice(2).length ? process.argv.slice(2)
    : fs.readdirSync(path.join(root, process.env.PAGES || 'pages')).filter(f => /^\d+\.html$/.test(f)).map(f => f.slice(0, 2)).sort();
  fs.mkdirSync(path.join(root, process.env.OUT || 'out'), { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 1 });
  for (const id of ids) {
    await p.goto('file://' + path.join(root, process.env.PAGES || 'pages', id + '.html'), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    const r = await p.evaluate(() => {
      const pg = document.querySelector('.page'), pr = pg.getBoundingClientRect();
      const cs = getComputedStyle(pg), padB = parseFloat(cs.paddingBottom), padR = parseFloat(cs.paddingRight);
      const bad = [];
      pg.querySelectorAll('*').forEach(el => {
        const r = el.getBoundingClientRect();
        if (!r.width && !r.height) return;
        if (r.bottom > pr.bottom - Math.min(padB, 45) + 0.5 || r.right > pr.right - Math.min(padR, 45) + 0.5)
          bad.push(el.tagName + ' ' + (el.textContent || '').trim().slice(0, 30) + ` b=${r.bottom.toFixed(0)} r=${r.right.toFixed(0)}`);
        if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflow !== 'visible') bad.push('clip ' + el.tagName);
      });
      const last = Math.max(...[...pg.children].map(c => c.getBoundingClientRect().bottom));
      return { bad: bad.slice(0, 8), contentBottom: Math.round(last), fonts: [...document.fonts].filter(f => f.status === 'loaded').length };
    });
    await p.screenshot({ path: path.join(root, process.env.OUT || 'out', id + '.png') });
    console.log(id, JSON.stringify(r));
  }
  await b.close();
})();
