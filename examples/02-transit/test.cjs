const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { pathToFileURL } = require('node:url');
const { runInNewContext } = require('node:vm');

// Exercise the functions shipped in the slide, without a second implementation.
const bundled = process.argv.includes('--bundled');
const file = join(__dirname, bundled ? '../../output/02-transit.html' : 'index.html');
const source = readFileSync(file, 'utf8').match(/<script id="timetable">([\s\S]*?)<\/script>/)[1];
const { journey, clock } = runInNewContext(source + '\n({journey, clock})');
const cases = [
  // bus, platform, train, wait, destination
  [476, '08:06', '08:10',  4, '08:16'],
  [479, '08:09', '08:10',  1, '08:16'],
  [480, '08:10', '08:10',  0, '08:16'],
  [481, '08:11', '08:22', 11, '08:28'],
  [486, '08:16', '08:22',  6, '08:28'],
  [492, '08:22', '08:22',  0, '08:28']
];
for (const [start, ...expected] of cases) {
  const { platform, train, wait, end } = journey(start);
  assert.deepEqual([clock(platform), clock(train), wait, clock(end)], expected);
}
assert.throws(() => journey(493), /超出示例班次/);
assert.equal(clock(479), '07:59');
assert.equal(clock(480), '08:00');
assert.equal(journey(481).end - journey(480).end, 12);
assert.equal(journey(481).wait - journey(480).wait, 11);
console.log('Timetable boundaries passed');

async function checkBrowser(channel) {
  const { chromium } = require('playwright-core');
  const browser = await chromium.launch({ channel });
  try {
    for (const [width, height, reducedMotion] of [[1600, 900, 'no-preference'], [1024, 768, 'reduce']]) {
      const page = await browser.newPage({ offline: true, viewport: { width, height }, reducedMotion });
      const errors = [];
      page.on('request', r => {
        const url = r.url().split('#')[0];
        if (!url.startsWith('file:') || (bundled && url !== pathToFileURL(file).href)) errors.push(r.url());
      });
      page.on('requestfailed', r => errors.push(r.url()));
      page.on('pageerror', e => errors.push(e.message));
      page.on('console', m => { if (m.type() === 'error') errors.push(m.text()) });
      const press = key => page.keyboard.press(key);
      async function slide(id) {
        const active = page.locator('[data-deck-active]');
        assert.equal(await active.getAttribute('id'), id);
        const rect = await active.boundingBox();
        assert.equal(Math.round(rect.width), width);
        assert.equal(Math.round(rect.height), width * 9 / 16);
        assert.equal(Math.round(rect.y), (height - width * 9 / 16) / 2);
        assert.equal(await active.evaluate(el => el.scrollWidth <= 1920 && el.scrollHeight <= 1080), true);
        if (reducedMotion === 'reduce') assert.equal(await page.evaluate(() => document.getAnimations().length), 0);
      }
      async function trip(minute) {
        await slide('try');
        const data = journey(minute);
        const values = await page.evaluate(() => ['time', 'arrival', 'wait', 'train', 'end'].map(
          id => document.getElementById(id).textContent));
        assert.deepEqual(values, [clock(minute), clock(data.platform) + ' 到站台',
          String(data.wait), clock(data.train), clock(data.end)]);
        assert.equal(Number(await page.getAttribute('#waiting', 'width')), data.wait * 92);
      }
      const capture = async name => {
        if (process.argv.includes('--capture') && width === 1600) {
          await page.mouse.move(0, 0);
          await page.screenshot({ path: join(__dirname, name + '.png') });
        }
      };
      await page.goto(pathToFileURL(file).href);
      await slide('opening');
      await capture('opening');
      await press('PageDown');
      await slide('schedule');
      await page.mouse.click(width * .8, height / 2);
      await trip(480);
      await page.click('#later');
      await trip(481);
      await capture('missed');
      await press('Space');
      await trip(482);
      await page.click('#earlier');
      await trip(481);
      await page.click('#reset');
      await trip(480);
      await page.focus('#start');
      await press('Home');
      for (let t = 476; t <= 486; t++) {
        await trip(t);
        await press('ArrowRight');
      }
      await trip(486);
      await press('ArrowLeft');
      await trip(485);
      await press('End');
      await trip(486);
      await page.click('#reset');
      const ticks = await page.locator('.ticks').boundingBox();
      await page.mouse.move(ticks.x + ticks.width * .4, ticks.y + 1);
      await page.mouse.down();
      await page.mouse.move(ticks.x + ticks.width * .5, ticks.y + 1, { steps: 8 });
      await page.mouse.up();
      await trip(481);
      await press('Escape');
      await press('ArrowRight');
      await slide('compare');
      await capture('compare');
      await press('Space');
      await slide('close');
      await page.mouse.click(width * .1, height / 2);
      await slide('compare');
      await press('PageUp');
      await trip(481);
      await page.reload();
      await trip(480);
      await press('Home');
      await slide('opening');
      await press('f');
      await page.waitForFunction(() => !!document.fullscreenElement, null, { timeout: 3000 });
      await press('f');
      await page.waitForFunction(() => !document.fullscreenElement, null, { timeout: 3000 });
      assert.deepEqual(errors, []);
      console.log(channel, browser.version(), width, height, 'offline navigation, controls, resume and fullscreen passed');
      await page.close();
    }
  } finally {
    await browser.close();
  }
}

if (process.argv[2]) checkBrowser(process.argv[2]).catch(error => {
  console.error(error);
  process.exitCode = 1;
});
