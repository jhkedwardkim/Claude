const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1587, height: 1123 }, deviceScaleFactor: 2 });
  for (const n of process.argv.slice(2)) {
    const svg = fs.readFileSync(n + '.svg', 'utf8').replace('width="420mm" height="297mm"', 'width="1587" height="1123"');
    await pg.setContent(`<html><body style="margin:0">${svg}</body></html>`);
    await pg.waitForTimeout(300);
    await pg.screenshot({ path: n + '.png' });
  }
  await b.close();
})();
