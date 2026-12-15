// Run from test_export_pptx.py with an empty temporary directory.
const { chromium } = require('playwright-core');
const { join } = require('node:path');
const { pathToFileURL } = require('node:url');
const { writeFileSync } = require('node:fs');
const example = require('./editor-example.cjs');

async function save(channel, dir) {
  const path = join(dir, 'rain.edit.html');
  writeFileSync(path, example());
  const browser = await chromium.launch({ channel });
  try {
    const page = await browser.newPage({ offline: true });
    page.setDefaultTimeout(5000);
    await page.goto(pathToFileURL(path).href);
    await page.keyboard.press('PageDown');
    await page.keyboard.press('e');
    await page.locator('#yard h1').fill('雨后的操场');
    await page.getByRole('button', { name: '本页前移' }).click();
    const saved = page.waitForEvent('download');
    await page.getByRole('button', { name: '导出纯放映稿' }).click();
    await (await saved).saveAs(join(dir, 'rain.show.html'));
  } finally {
    await browser.close();
  }
}
save(process.argv[2], process.argv[3]).catch(error => { console.error(error); process.exitCode = 1; });
