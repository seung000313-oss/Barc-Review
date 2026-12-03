// 사용: node tools/bodytext.js <라운드 폴더> [출력 파일]
//   예) node tools/bodytext.js j15 _workspace/j15-body.txt
// 각 쪽의 본문(문단, 목록, 정의 목록, 자비스 상자, 주석) 텍스트만 모아 im-not-ai 점검용으로 저장한다.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const root = path.resolve(__dirname, '..');
  const dir = process.argv[2];
  if (!dir) { console.error('라운드 폴더를 주세요 (예: j15)'); process.exit(1); }
  const out = process.argv[3] || path.join('_workspace', `${dir}-body.txt`);
  const ids = fs.readdirSync(path.join(root, dir)).filter(f => /^\d+\.html$/.test(f)).sort();
  const b = await chromium.launch();
  const p = await b.newPage();
  let text = '';
  for (const f of ids) {
    await p.goto('file://' + path.join(root, dir, f));
    text += `## ${f}\n` + await p.evaluate(() =>
      [...document.querySelectorAll('p.b, .dl dd, .ul li, .ol li>span:last-child, .jv>span:last-child, p.n')]
        .map(e => e.innerText.trim()).join('\n')) + '\n\n';
  }
  await b.close();
  fs.mkdirSync(path.dirname(path.resolve(root, out)), { recursive: true });
  fs.writeFileSync(path.resolve(root, out), text);
  console.log(out, text.length, '자');
})();
