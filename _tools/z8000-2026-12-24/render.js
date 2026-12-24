// Render each plan SVG to PNG with the site's own font (Inter Tight).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const dir = path.join(__dirname, 'out');
const font = path.resolve(__dirname, '../../fonts/intertight.woff2');
(async () => {
  const names = JSON.parse(fs.readFileSync(path.join(dir, 'svg/names.json')));
  const only = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 1080 }, deviceScaleFactor: 1 });
  fs.mkdirSync(path.join(dir, 'png'), { recursive: true });
  for (const n of names) {
    if (only.length && !only.some(o => n.includes(o))) continue;
    const s = fs.readFileSync(path.join(dir, 'svg', n + '.svg'), 'utf8');
    await p.setContent(`<style>@font-face{font-family:"Inter Tight";src:url(file://${font})}body{margin:0}</style>${s}`);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(50);
    await p.screenshot({ path: path.join(dir, 'png', n + '.png') });
  }
  await b.close();
})();
