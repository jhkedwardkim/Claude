const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const strip = f => fs.readFileSync(f, 'utf8');
  let html = fs.readFileSync('guide.html', 'utf8')
    .replace('{{DWG1}}', strip('dwg1_tip_retainer.svg'))
    .replace('{{DWG2}}', strip('dwg2_valve_pin_bushing.svg'));
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1587, height: 1123 }, deviceScaleFactor: 2 });
  await pg.setContent(html);
  await pg.waitForTimeout(500);
  await pg.pdf({ path: '핫러너_연습도면.pdf', width: '420mm', height: '297mm', printBackground: true });
  // guide page previews
  const pages = await pg.$$('.page');
  await pages[1].screenshot({ path: 'guide1.png' });
  await pages[3].screenshot({ path: 'guide2.png' });
  await b.close();
})();
